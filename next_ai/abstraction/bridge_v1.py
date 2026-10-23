"""Ponte sempre ativa (plano 10, v1): a memória de regras entra no estado interno da rede.

A cada decisão do motor acoplado, em vez de "regra ou rede":

    α = softmax((W_q h)·K / √d),   m = α·V,   h' = h + g·W_m m,   g = σ(w_g·h + b)

h é o estado interno do Transformer no ponto da decisão; a ação (tipo e objetos) é
lida de h' pela mesma cabeça de saída da rede. As entradas da memória (K, V) são as
regras do motor que se aplicam ou quase se aplicam à cena (no máximo `max_violations`
condições a menos, nunca o tipo do objeto), até `max_entries`, mais uma entrada nula.
Cada entrada soma:
- o vetor aprendido da regra (k_u na chave, v_u no valor), por linhagem;
- a embedding da própria rede para a ação e os objetos propostos (pesos compartilhados);
- a confiança e as condições que faltam (só no valor).

Aprendizado: depois do treino normal da rede, a cada experiência, uma passagem com
gradiente pela rede inteira e pela memória, nos estados corrigidos pelo professor, com a
perda nas ações do professor lidas de h'. Os gradientes mudam os pesos do Transformer e
os vetores da memória; as regras continuam formadas e verificadas pelo motor.

Modos (controles do plano 10):
- "completa": como acima;
- "embaralhada": cada regra usa o vetor de outra, desde o treino;
- "sem_conteudo": mesmas partes e parâmetros, mas as entradas não carregam regra, ação
  nem confiança (todas iguais à entrada nula), então a memória não informa nada.

Registros: cada decisão pode ser gravada (`trace`) com as entradas, a atenção, a abertura
g, a ação escolhida e a que a rede escolheria sem a memória. No treino, a cada
`log_every` atualizações, grava que vetores de regra o gradiente mudou, quanto, e se a
perda no mesmo lote caiu depois da mudança.
"""

from dataclasses import asdict, dataclass
import math
import random

import torch
from torch import nn

MODES = ("completa", "embaralhada", "sem_conteudo")


@dataclass(frozen=True)
class MemoryBridgeConfig:
    mode: str = "completa"
    max_entries: int = 16
    max_violations: int = 1
    capacity: int = 8192          # linhagens com vetor próprio; a linha `capacity` é a entrada nula
    lr: float = 1e-3
    max_corrections: int = 16     # estados corrigidos usados por experiência no passo com memória
    log_every: int = 20
    seed: int = 0

    def __post_init__(self):
        if self.mode not in MODES:
            raise ValueError(f"Modo desconhecido: {self.mode}.")

    def to_dict(self) -> dict:
        return asdict(self)


class _Core(nn.Module):
    """Parâmetros da ponte: vetores das regras e as projeções da atenção e da escrita."""

    def __init__(self, d_model: int, capacity: int, seed: int):
        super().__init__()
        generator = torch.Generator().manual_seed(seed)
        self.keys = nn.Embedding(capacity + 1, d_model, sparse=True)
        self.values = nn.Embedding(capacity + 1, d_model, sparse=True)
        self.feature = nn.Linear(2, d_model)
        self.query = nn.Linear(d_model, d_model, bias=False)
        self.write = nn.Linear(d_model, d_model, bias=False)
        self.gate = nn.Linear(d_model, 1)
        for module in (self.keys, self.values, self.feature, self.query, self.write):
            nn.init.normal_(module.weight, std=0.02, generator=generator)
        nn.init.zeros_(self.feature.bias)
        nn.init.zeros_(self.gate.weight)
        nn.init.constant_(self.gate.bias, -1.0)  # começa com a memória entrando pouco (g ≈ 0,27)

    def inject(self, hidden, keys, values, mask):
        """hidden [B, d], keys/values [B, M, d], mask [B, M] -> h', atenção [B, M], abertura [B]."""
        scores = torch.einsum("bd,bmd->bm", self.query(hidden), keys) / math.sqrt(hidden.shape[-1])
        attention = torch.softmax(scores.masked_fill(~mask, -1e9), dim=-1)
        memory = torch.einsum("bm,bmd->bd", attention, values)
        gate = torch.sigmoid(self.gate(hidden)).squeeze(-1)
        return hidden + gate[:, None] * self.write(memory), attention, gate


class MemoryBridge:
    always = True  # o motor consulta a ponte em todas as decisões

    def __init__(self, net, config: MemoryBridgeConfig = MemoryBridgeConfig()):
        self.net, self.config = net, config
        d = net.config.model.d_model
        self.core = _Core(d, config.capacity, config.seed).to(net.device)        # treino
        self.act_core = _Core(d, config.capacity, config.seed)                   # ação, na CPU
        self.act_core.load_state_dict({k: v.cpu() for k, v in self.core.state_dict().items()})
        dense = [p for name, p in self.core.named_parameters() if not name.startswith(("keys", "values"))]
        self.dense_opt = torch.optim.Adam(dense, lr=config.lr)
        self.sparse_opt = torch.optim.SparseAdam([self.core.keys.weight, self.core.values.weight], lr=config.lr)
        self.rows: dict[int, int] = {}
        order = list(range(config.capacity))
        random.Random(f"embaralhada|{config.seed}").shuffle(order)
        self.permutation = order if config.mode == "embaralhada" else None
        self.rng = random.Random(config.seed)
        self.trace = None
        self.kinds = (None, 0)
        self.stats = {"decisoes": 0, "memoria_mudou": 0, "passos": 0, "abertura_media": 0.0}
        self.vector_log: dict[int, dict] = {}   # linha -> {atualizacoes, gradiente, delta_perda}

    # ------------------------------------------------------------------
    # Entradas da memória

    def row(self, lineage: int) -> int:
        if lineage not in self.rows:
            self.rows[lineage] = len(self.rows) % self.config.capacity
        row = self.rows[lineage]
        return self.permutation[row] if self.permutation is not None else row

    def _kind_mask(self, engine) -> int:
        if self.kinds[0] != len(engine.literal_bit):
            mask = 0
            for literal, index in engine.literal_bit.items():
                if len(literal) == 4 and literal[1] == "atributo" and literal[2] == 0:
                    mask |= 1 << index
            self.kinds = (len(engine.literal_bit), mask)
        return self.kinds[1]

    def entries(self, engine, scene) -> list[dict]:
        """Regras que se aplicam ou quase se aplicam (nunca violando o tipo do objeto), das mais fortes às mais fracas."""
        visible, targets, partners = engine.features(scene)
        kinds, limit = self._kind_mask(engine), self.config.max_violations
        best = {}

        def gap(condition, mask):
            missing = condition & ~mask
            return limit + 1 if missing & kinds else missing.bit_count()

        for unit in engine.units:
            for target in visible:
                missing_t = gap(unit.t, targets[target])
                if missing_t > limit:
                    continue
                if unit.explicit:
                    options = [(gap(unit.p, partners[(target, key)]), (unit.action, target, key)) for key in visible if key != target]
                elif unit.p is None:
                    options = [(0, (unit.action, target))]
                else:
                    gaps = [gap(unit.p, partners[(target, other)]) for other in visible if other != target]
                    options = [(min(gaps), (unit.action, target))] if gaps else []
                for missing_p, action in options:
                    violations = missing_t + missing_p
                    if violations <= limit:
                        key = (violations, -unit.confidence())
                        if (unit.lineage, action) not in best or key < best[(unit.lineage, action)][0]:
                            best[(unit.lineage, action)] = (key, unit, action)
        ranked = sorted(best.values(), key=lambda item: item[0])[: self.config.max_entries]
        return [{"lineage": unit.lineage, "action": action, "confidence": unit.confidence(), "violations": key[0]}
                for key, unit, action in ranked]

    def _encode(self, core, embed, engine, entries):
        """Chaves, valores e máscara das entradas (com a entrada nula na posição 0)."""
        device = embed.weight.device
        null = self.config.capacity
        content = self.config.mode != "sem_conteudo"
        rows = [null] + [self.row(e["lineage"]) if content else null for e in entries]
        keys = core.keys(torch.tensor(rows, device=device))
        values = core.values(torch.tensor(rows, device=device))
        if content and entries:
            tokens = torch.zeros((len(entries), 3), dtype=torch.long, device=device)
            present = torch.zeros((len(entries), 3), dtype=torch.bool, device=device)
            for i, e in enumerate(entries):
                ids = engine.perception_ids(e["action"])
                tokens[i, : len(ids)] = torch.tensor(ids, device=device)
                present[i, : len(ids)] = True
            proposed = (embed(tokens) * present[..., None]).sum(1)
            features = torch.tensor([[e["confidence"], float(e["violations"])] for e in entries], device=device)
            keys = keys + torch.cat([torch.zeros_like(proposed[:1]), proposed])
            values = values + torch.cat([torch.zeros_like(proposed[:1]), proposed + core.feature(features)])
        mask = torch.ones(len(rows), dtype=torch.bool, device=device)
        return keys, values, mask

    # ------------------------------------------------------------------
    # Decisão

    def act(self, engine, observed: list[int], scene) -> list[int]:
        net = self.net
        if net._stale:
            net.act_model.load_state_dict(net.model.state_dict())
            net._stale = False
        net.act_model.eval()
        previous = torch.get_num_threads()
        torch.set_num_threads(1)
        try:
            with torch.no_grad():
                entries = self.entries(engine, scene)
                keys, values, mask = self._encode(self.act_core, net.act_model.embed, engine, entries)
                chosen, plain, steps = [], [], []
                sequence = list(observed)
                for position in range(3):
                    logits = net._next_logits(sequence)
                    hidden = net._last_hidden
                    mixed, attention, gate = self.act_core.inject(hidden[None], keys[None], values[None], mask[None])
                    allowed = net.action_ids if position == 0 else net.object_ids
                    token = int(allowed[net.act_model.lm_head(mixed)[0][allowed].argmax()])
                    plain.append(int(allowed[logits[allowed].argmax()]))
                    chosen.append(token)
                    steps.append((attention[0], float(gate[0])))
                    sequence.append(token)
                    if position == 1 and chosen[0] != net.unlock_id:
                        break
        finally:
            torch.set_num_threads(previous)
        changed = plain[: len(chosen)] != chosen
        self.stats["decisoes"] += 1
        self.stats["memoria_mudou"] += changed
        self.stats["abertura_media"] += (steps[0][1] - self.stats["abertura_media"]) / self.stats["decisoes"]
        if self.trace is not None:
            attention = steps[0][0].tolist()
            self.trace.append({"escolhida": chosen, "sem_memoria": plain[: len(chosen)], "memoria_mudou": changed,
                               "abertura": round(steps[0][1], 3), "atencao_nula": round(attention[0], 3),
                               "entradas": [{**e, "atencao": round(a, 3)} for e, a in zip(entries, attention[1:])]})
        return chosen

    # ------------------------------------------------------------------
    # Aprendizado

    def _loss(self, engine, batch, items, hidden):
        losses = []
        net = self.net
        action_ids, object_ids = net.action_ids.to(net.device), net.object_ids.to(net.device)
        for row, (position, ids, keys, values, mask) in enumerate(items):
            for offset, token in enumerate(ids):
                h = hidden[row, position - 1 + offset][None]
                mixed, _, _ = self.core.inject(h, keys[None], values[None], mask[None])
                allowed = action_ids if offset == 0 else object_ids
                logits = net.model.lm_head(mixed)[0][allowed]
                target = (allowed == token).nonzero()[0, 0]
                losses.append(nn.functional.cross_entropy(logits[None], target[None]))
        return torch.stack(losses).mean()

    def learn(self, engine, attempt: list[int], corrections) -> None:
        corrections = [(p, ids) for p, ids in corrections if engine.perception_action(ids) is not None and p > 0]
        if not corrections:
            return
        if len(corrections) > self.config.max_corrections:
            corrections = self.rng.sample(corrections, self.config.max_corrections)
        net = self.net
        limit = net.config.model.context_length
        wanted = {p: ids for p, ids in corrections if p + len(ids) <= limit}
        if not wanted:
            return
        scenes = {position: scene for position, scene, _ in engine.perception.walk(attempt, set(wanted))[0]}
        net.model.train()
        items, sequences = [], []
        for position, ids in sorted(wanted.items()):
            entries = self.entries(engine, scenes[position])
            keys, values, mask = self._encode(self.core, net.model.embed, engine, entries)
            items.append((position, ids, keys, values, mask))
            sequences.append(attempt[:position] + list(ids))
        length = max(len(s) for s in sequences)
        batch = torch.zeros((len(sequences), length), dtype=torch.long)
        for row, sequence in enumerate(sequences):
            batch[row, : len(sequence)] = torch.tensor(sequence)
        batch = batch.to(net.device)
        hidden, _ = net.model.hidden_and_logits(batch)
        loss = self._loss(engine, batch, items, hidden)
        net.optimizer.zero_grad(set_to_none=True)
        self.dense_opt.zero_grad(set_to_none=True)
        self.sparse_opt.zero_grad(set_to_none=True)
        loss.backward()
        logging = self.config.log_every and self.stats["passos"] % self.config.log_every == 0
        touched = self._touched_rows()
        if logging:
            grads = self.core.keys.weight.grad.coalesce()
            norms = dict(zip(grads.indices()[0].tolist(), grads.values().norm(dim=1).tolist()))
        torch.nn.utils.clip_grad_norm_(net.model.parameters(), net.config.grad_clip)
        net.optimizer.step()
        self.dense_opt.step()
        self.sparse_opt.step()
        self.stats["passos"] += 1
        net._stale = True
        net._reset_cache()
        self._sync(touched)
        if logging:
            with torch.no_grad():
                hidden, _ = net.model.hidden_and_logits(batch)
                delta = float(self._loss(engine, batch, items, hidden)) - float(loss)
            for row, norm in norms.items():
                if row == self.config.capacity:
                    continue
                entry = self.vector_log.setdefault(row, {"atualizacoes": 0, "gradiente": 0.0, "delta_perda": 0.0})
                entry["atualizacoes"] += 1
                entry["gradiente"] += norm
                entry["delta_perda"] += delta

    def _touched_rows(self) -> list[int]:
        grad = self.core.keys.weight.grad
        rows = set(grad.coalesce().indices()[0].tolist()) if grad is not None else set()
        grad = self.core.values.weight.grad
        rows |= set(grad.coalesce().indices()[0].tolist()) if grad is not None else set()
        return sorted(rows)

    def _sync(self, rows: list[int]) -> None:
        """Copia para a cópia de ação as projeções e só as linhas de vetor que mudaram."""
        with torch.no_grad():
            for name in ("feature", "query", "write", "gate"):
                source, target = getattr(self.core, name), getattr(self.act_core, name)
                for param, mirror in zip(source.parameters(), target.parameters()):
                    mirror.copy_(param.detach().cpu())
            if rows:
                index = torch.tensor(rows)
                self.act_core.keys.weight[index] = self.core.keys.weight[index.to(self.core.keys.weight.device)].detach().cpu()
                self.act_core.values.weight[index] = self.core.values.weight[index.to(self.core.values.weight.device)].detach().cpu()

    # ------------------------------------------------------------------
    def lineage_of_row(self) -> dict[int, int]:
        inverse = {}
        for lineage in self.rows:
            inverse.setdefault(self.row(lineage), lineage)
        return inverse

    def snapshot(self) -> dict:
        return {"core": {k: v.clone() for k, v in self.core.state_dict().items()},
                "dense": self.dense_opt.state_dict(), "sparse": self.sparse_opt.state_dict(), "rows": dict(self.rows)}

    def restore(self, state: dict) -> None:
        self.core.load_state_dict(state["core"])
        self.act_core.load_state_dict({k: v.cpu() for k, v in state["core"].items()})
        self.dense_opt.load_state_dict(state["dense"])
        self.sparse_opt.load_state_dict(state["sparse"])
        self.rows = dict(state["rows"])
