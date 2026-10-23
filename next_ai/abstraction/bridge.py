"""Ponte neural v0 (plano 10): árbitro aprendível entre as regras do motor e a rede.

Age só no motor acoplado, nas decisões em que nenhuma regra confiável se aplica
(quando, sem a ponte, a rede decidiria sozinha). Nessas decisões:

1. Candidatas: a ação que a rede escolheria e as ações de regras que se aplicam com
   pouca confiança ou que **quase** se aplicam (no máximo `max_violations` condições a
   menos, como na analogia do motor).
2. Pontuação de cada candidata: uma combinação aprendida de (a) a probabilidade que a
   rede dá à ação, (b) a confiança e (c) as condições violadas da regra que a propõe, e
   (d) a **relevância** dessa regra para a situação: s = (W_q z)ᵀ k_u / √d, onde z é o
   estado interno do Transformer e k_u um vetor aprendido por linhagem de regra
   (a "atenção sobre conceitos" da proposta).
3. Aprendizado: com as correções do professor nos estados em que a ponte agiu
   (entropia cruzada sobre as candidatas). Começa preferindo a escolha da rede, para
   partir do comportamento do acoplado e só se afastar dele com evidência.

Cada decisão pode ser registrada (`trace`), com as candidatas e as notas, para
explicar por que a ação foi escolhida. O controle `shuffle` embaralha os vetores k_u
entre as regras: se a ponte ganhar mesmo assim, a relevância não está fazendo o que
pensamos.
"""

from dataclasses import asdict, dataclass
import math
import random

import torch


@dataclass(frozen=True)
class BridgeConfig:
    dim: int = 32                # dimensão de W_q z e de k_u
    max_candidates: int = 8      # candidatas vindas de regras, além da escolha da rede
    max_violations: int = 1      # "quase se aplica": até esta quantidade de condições a menos
    lr: float = 3e-3
    capacity: int = 50000        # linhagens com vetor próprio
    net_prior: float = 3.0       # vantagem inicial da escolha da rede (some se a evidência mandar)

    def to_dict(self) -> dict:
        return asdict(self)


class NeuralBridge(torch.nn.Module):
    FEATURES = ("logp_rede", "confianca_regra", "violacoes", "escolha_da_rede")

    def __init__(self, d_model: int, config: BridgeConfig = BridgeConfig(), seed: int = 0):
        super().__init__()
        generator = torch.Generator().manual_seed(seed)
        self.config = config
        self.query = torch.nn.Linear(d_model, config.dim, bias=False)
        torch.nn.init.normal_(self.query.weight, std=0.02, generator=generator)
        self.keys = torch.nn.Parameter(torch.randn(config.capacity, config.dim, generator=generator) * 0.02)
        self.weights = torch.nn.Parameter(torch.tensor([1.0, 1.0, -1.0, config.net_prior]))
        self.optimizer = torch.optim.Adam(self.parameters(), lr=config.lr)
        self.rows: dict[int, int] = {}       # linhagem -> linha de `keys`
        self.permutation = None              # controle: linhas embaralhadas
        self.pending: dict[int, dict] = {}   # posição na tentativa -> decisão a corrigir
        self.trace = None                    # lista: registra cada decisão quando não é None
        self.stats = {"decisoes": 0, "escolheu_regra": 0, "atualizacoes": 0, "sem_candidata_certa": 0}

    # ------------------------------------------------------------------
    def row(self, lineage: int) -> int:
        if lineage not in self.rows:
            self.rows[lineage] = len(self.rows) % self.config.capacity
        index = self.rows[lineage]
        return int(self.permutation[index]) if self.permutation is not None else index

    def shuffle(self, seed: int = 0) -> None:
        """Controle: cada regra passa a usar o vetor de outra."""
        order = list(range(self.config.capacity))
        random.Random(seed).shuffle(order)
        self.permutation = torch.tensor(order)

    def _kind_mask(self, engine) -> int:
        """Bits das condições de tipo do objeto (atributo 0): uma analogia nunca pode violá-las.

        Sem isso, "destrancar o cofre" virava candidata para destrancar uma chave (achado no
        primeiro registro de decisões, 23/10/2026).
        """
        if getattr(self, "_kinds", (None, 0))[0] != len(engine.literal_bit):
            mask = 0
            for literal, index in engine.literal_bit.items():
                if len(literal) == 4 and literal[1] == "atributo" and literal[2] == 0:
                    mask |= 1 << index
            self._kinds = (len(engine.literal_bit), mask)
        return self._kinds[1]

    def candidates(self, engine, scene) -> list[dict]:
        """Ações de regras com pouca confiança ou que quase se aplicam, das mais fortes às mais fracas.

        "Quase se aplica": faltam no máximo `max_violations` condições, e nenhuma delas é o tipo
        de um objeto (a regra do cofre não vira regra da chave).
        """
        visible, targets, partners = engine.features(scene)
        kinds = self._kind_mask(engine)
        best = {}

        def gap(condition: int, mask: int) -> int:
            missing = condition & ~mask
            return self.config.max_violations + 1 if missing & kinds else missing.bit_count()

        for unit in engine.units:
            for target in visible:
                missing_t = gap(unit.t, targets[target])
                if missing_t > self.config.max_violations:
                    continue
                if unit.explicit:
                    options = [(gap(unit.p, partners[(target, key)]), (unit.action, target, key))
                               for key in visible if key != target]
                elif unit.p is None:
                    options = [(0, (unit.action, target))]
                else:
                    gaps = [gap(unit.p, partners[(target, other)]) for other in visible if other != target]
                    options = [(min(gaps), (unit.action, target))] if gaps else []
                for missing_p, action in options:
                    violations = missing_t + missing_p
                    if violations > self.config.max_violations:
                        continue
                    key = (violations, -unit.confidence())
                    if action not in best or key < best[action][0]:
                        best[action] = (key, unit)
        ranked = sorted(best.items(), key=lambda item: item[1][0])[: self.config.max_candidates]
        return [{"action": action, "unit": unit, "violations": key[0], "confidence": unit.confidence()}
                for action, (key, unit) in ranked]

    def _net_scores(self, engine, observed: list[int], actions: list[tuple]):
        """Log-probabilidade que a rede dá a cada ação e o estado interno z, numa só passagem."""
        net = engine.net
        ids = [[engine.perception_ids(action)] for action in actions]
        sequences = [observed + seq[0] for seq in ids]
        limit = net.config.model.context_length
        if max(len(s) for s in sequences) > limit:
            return None, None
        length = max(len(s) for s in sequences)
        batch = torch.zeros((len(sequences), length), dtype=torch.long)
        for row, sequence in enumerate(sequences):
            batch[row, :len(sequence)] = torch.tensor(sequence)
        previous = torch.get_num_threads()
        torch.set_num_threads(1)
        try:
            with torch.no_grad():
                net.act_model.eval()
                hidden, logits = net.act_model.hidden_and_logits(batch.to(net.act_device))
        finally:
            torch.set_num_threads(previous)
        action_ids, object_ids = net.action_ids.cpu(), net.object_ids.cpu()
        scores = []
        for row, sequence in enumerate(sequences):
            total = 0.0
            for offset in range(len(sequence) - len(observed)):
                position = len(observed) - 1 + offset
                allowed = action_ids if offset == 0 else object_ids
                row_logits = logits[row, position].cpu()[allowed]
                token = sequence[len(observed) + offset]
                total += float(torch.log_softmax(row_logits, 0)[(allowed == token).nonzero()[0, 0]])
            scores.append(total)
        return torch.tensor(scores), hidden[0, len(observed) - 1].cpu()

    def _score(self, features: torch.Tensor, rows: list, z: torch.Tensor) -> torch.Tensor:
        relevance = torch.zeros(len(rows))
        mask = torch.tensor([r is not None for r in rows])
        if mask.any():
            keys = self.keys[torch.tensor([r for r in rows if r is not None])]
            relevance[mask] = keys @ self.query(z) / math.sqrt(self.config.dim)
        return features @ self.weights + relevance

    def decide(self, engine, observed: list[int], scene) -> list[int]:
        net_ids = engine.net.act(observed)  # a escolha da rede, como no acoplado sem ponte
        net_action = engine.perception_action(net_ids)
        options = [c for c in self.candidates(engine, scene) if c["action"] != net_action]
        if not options:
            return net_ids
        actions = ([net_action] if net_action is not None else []) + [c["action"] for c in options]
        logp, z = self._net_scores(engine, observed, actions)
        if logp is None:
            return net_ids
        rows, features = [], []
        if net_action is not None:
            rows.append(None)
            features.append([0.0, 0.0, 2.0, 1.0])
        for c in options:
            rows.append(self.row(c["unit"].lineage))
            features.append([0.0, c["confidence"], float(c["violations"]), 0.0])
        features = torch.tensor(features)
        features[:, 0] = logp
        with torch.no_grad():
            scores = self._score(features, rows, z)
        choice = int(scores.argmax())
        self.stats["decisoes"] += 1
        chosen = actions[choice]
        if net_action is None or choice > 0:
            self.stats["escolheu_regra"] += 1
        if len(self.pending) > 400:  # avaliação: ninguém corrige; não acumular
            self.pending.clear()
        self.pending[len(observed)] = {"actions": actions, "features": features, "rows": rows, "z": z}
        if self.trace is not None:
            self.trace.append({
                "posicao": len(observed), "escolhida": choice, "escolha_da_rede": net_action is not None,
                "candidatas": [{"acao": action, "linhagem": (None if i == 0 and net_action is not None else options[i - (net_action is not None)]["unit"].lineage),
                                "logp_rede": float(features[i, 0]), "confianca_regra": float(features[i, 1]),
                                "violacoes": float(features[i, 2]), "nota": float(scores[i])}
                               for i, action in enumerate(actions)]})
        return engine.perception_ids(chosen)

    def learn(self, engine, corrections) -> None:
        """Entropia cruzada sobre as candidatas, nos estados em que a ponte agiu e o professor corrigiu."""
        if not self.pending:
            return
        losses = []
        for position, ids in corrections:
            decision = self.pending.get(position)
            if decision is None:
                continue
            teacher = engine.perception_action(ids)
            correct = [i for i, action in enumerate(decision["actions"]) if action == teacher]
            if not correct:
                self.stats["sem_candidata_certa"] += 1
                continue
            scores = self._score(decision["features"], decision["rows"], decision["z"])
            losses.append(-torch.logsumexp(scores[correct], 0) + torch.logsumexp(scores, 0))
        self.pending.clear()
        if losses:
            self.optimizer.zero_grad(set_to_none=True)
            torch.stack(losses).mean().backward()
            self.optimizer.step()
            self.stats["atualizacoes"] += 1

    def snapshot(self) -> dict:
        return {"state": {k: v.clone() for k, v in self.state_dict().items()},
                "optimizer": self.optimizer.state_dict(), "rows": dict(self.rows)}

    def restore(self, state: dict) -> None:
        self.load_state_dict(state["state"])
        self.optimizer.load_state_dict(state["optimizer"])
        self.rows = dict(state["rows"])
        self.pending.clear()
