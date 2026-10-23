"""Aprendiz de referência com unidades fixas: Transformer treinado como um LLM.

Aprende prevendo o próximo token das demonstrações (ações e consequências
juntas) e age escolhendo o próximo token mais provável, restrito ao formato
de uma ação. Cumpre a interface `Learner` do protocolo.
"""

import copy
from dataclasses import asdict, dataclass, field, replace
import random

import torch

from next_ai.abstraction.transformer import IGNORE_INDEX, Transformer, TransformerConfig, parameter_breakdown
from next_ai.abstraction.world import ACTIONS, MAX_OBJECTS, Vocabulary, obj_symbol


@dataclass(frozen=True)
class BaselineConfig:
    model: TransformerConfig = field(default_factory=TransformerConfig)
    lr: float = 1e-3
    weight_decay: float = 0.01
    batch_size: int = 32
    steps_per_experience: int = 2
    buffer_size: int = 20000
    recent_fraction: float = 0.0  # parte do lote tirada das demonstrações mais recentes
    recent_window: int = 64
    use_corrections: bool = False  # DAgger: aprender também nos estados que a própria rede visitou
    correction_fraction: float = 0.5  # parte do lote tirada das correções, quando usadas
    correction_buffer_size: int = 100000
    grad_clip: float = 1.0
    device: str = "auto"      # onde treinar
    act_device: str = "cpu"   # onde agir: um token por vez é mais rápido na CPU para redes pequenas
    # Threads da CPU ao agir. Operações de um token são pequenas demais para dividir entre
    # núcleos: no Ryzen 5 3600, 1 thread levou a ação de 331 para 217 ms por experiência.
    act_threads: int | None = 1

    def to_dict(self) -> dict:
        return asdict(self)


class TransformerLearner:
    name = "transformer-fixo"

    def __init__(self, vocab: Vocabulary, config: BaselineConfig = BaselineConfig(), seed: int = 0):
        torch.manual_seed(seed)
        self.rng = random.Random(seed)
        if config.model.vocab_size != vocab.size:  # mundos com outro vocabulário (plano 09); o v2 tem 48
            config = replace(config, model=replace(config.model, vocab_size=vocab.size))
        self.config = config
        device = config.device
        if device == "auto":
            device = "cuda" if torch.cuda.is_available() else "cpu"
        self.device = torch.device(device)
        self.model = Transformer(config.model).to(self.device)
        self.act_device = torch.device(config.act_device)
        # Cópia usada para agir; é sincronizada com a de treino quando os pesos mudam.
        self.act_model = self.model if self.act_device == self.device else Transformer(config.model).to(self.act_device)
        self._stale = self.act_model is not self.model
        # AdamW: ajusta cada peso com passo adaptado ao histórico do seu gradiente.
        fused = self.device.type == "cuda"  # junta as atualizações em poucas operações
        self.optimizer = torch.optim.AdamW(self.model.parameters(), lr=config.lr, weight_decay=config.weight_decay, fused=fused)
        self.buffer: list[list[int]] = []
        # Correções guardadas como (tentativa, posição, ação), sem copiar o prefixo.
        self.corrections: list[tuple[list[int], int, list[int]]] = []
        self.action_ids = torch.tensor([vocab.to_id[f"act:{name}"] for name in ACTIONS], device=self.act_device)
        self.object_ids = torch.tensor([vocab.to_id[obj_symbol(slot)] for slot in range(MAX_OBJECTS)], device=self.act_device)
        self.unlock_id = vocab.to_id["act:unlock"]
        self.vocab = vocab
        self._reset_cache()

    def parameters(self) -> dict[str, int]:
        return parameter_breakdown(self.model)

    def learn(self, attempt: list[int], demonstration: list[int], corrections: list = ()) -> None:
        """A tentativa só entra pelas correções: imitar as próprias falhas ensinaria erros.

        Sem correções, aprende só com a demonstração. Com `use_corrections`
        (DAgger), também aprende a ação certa nos estados que ela mesma visitou,
        com perda apenas nos tokens dessa ação.
        """
        self._reset_cache()  # pesos vão mudar; o cache calculado com os antigos perde a validade
        self._stale = self.act_model is not self.model
        self.buffer.append(demonstration)
        if len(self.buffer) > self.config.buffer_size:
            self.buffer.pop(self.rng.randrange(len(self.buffer) - 1))
        if self.config.use_corrections:
            self.corrections += [(attempt, position, action) for position, action in corrections]
            excess = len(self.corrections) - self.config.correction_buffer_size
            if excess > 0:
                del self.corrections[:excess]
        for _ in range(self.config.steps_per_experience):
            slots = self.config.batch_size - 1
            corrected = round(slots * self.config.correction_fraction) if self.corrections else 0
            recent = round((slots - corrected) * self.config.recent_fraction)
            batch = [demonstration]
            batch += self.rng.choices(self.buffer[-self.config.recent_window:], k=recent)
            batch += self.rng.choices(self.buffer, k=slots - corrected - recent)
            batch += [(seen[:position] + action, position)
                      for seen, position, action in self.rng.choices(self.corrections, k=corrected)]
            self._train_step(batch)

    def _batch(self, items: list):
        """Itens são sequências (perda em todos os tokens) ou (sequência, início da perda)."""
        limit = self.config.model.context_length + 1
        sequences, starts = [], []
        for item in items:
            sequence, start = item if isinstance(item, tuple) else (item, 0)
            if len(sequence) > limit:  # corta o começo, preservando o alvo
                start = max(start - (len(sequence) - limit), 0)
                sequence = sequence[-limit:]
            sequences.append(sequence)
            starts.append(start)
        length = max(len(sequence) for sequence in sequences) - 1
        inputs = torch.zeros((len(sequences), length), dtype=torch.long)
        labels = torch.full((len(sequences), length), IGNORE_INDEX, dtype=torch.long)
        for row, sequence in enumerate(sequences):
            # O rótulo de cada posição é o token seguinte. O preenchimento fica no
            # fim e, como a atenção é causal, não interfere nas posições reais.
            inputs[row, :len(sequence) - 1] = torch.tensor(sequence[:-1])
            labels[row, :len(sequence) - 1] = torch.tensor(sequence[1:])
            labels[row, :max(starts[row] - 1, 0)] = IGNORE_INDEX  # o rótulo i prevê o token i + 1
        return inputs.to(self.device), labels.to(self.device)

    def action_positions(self, sequence: list[int]) -> list[bool]:
        """Marca os tokens que pertencem a ações (o tipo e seus objetos)."""
        marks, remaining = [], 0
        action_ids = set(self.action_ids.tolist())
        for token in sequence:
            if token in action_ids:
                remaining = 3 if token == self.unlock_id else 2
            marks.append(remaining > 0)
            remaining = max(remaining - 1, 0)
        return marks

    @torch.no_grad()
    def evaluate_loss(self, sequences: list[list[int]]) -> dict:
        """Perda média em todos os tokens e só nos de ação, sem alterar pesos."""
        self.model.eval()
        inputs, labels = self._batch(sequences)
        logits, _ = self.model(inputs)
        losses = torch.nn.functional.cross_entropy(
            logits.transpose(1, 2), labels, ignore_index=IGNORE_INDEX, reduction="none")
        valid = labels != IGNORE_INDEX
        action = torch.zeros_like(valid)
        for row, sequence in enumerate(sequences):
            marks = self.action_positions(sequence)[1:]  # o rótulo da posição i é o token i + 1
            action[row, :len(marks)] = torch.tensor(marks[:action.shape[1]], device=self.device)
        action &= valid
        return {"all": float(losses[valid].mean()), "action": float(losses[action].mean()),
                "observation": float(losses[valid & ~action].mean())}

    def _train_step(self, sequences: list[list[int]]) -> None:
        self.model.train()
        _, loss = self.model(*self._batch(sequences))
        self.optimizer.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(self.model.parameters(), self.config.grad_clip)
        self.optimizer.step()

    def _reset_cache(self):
        self._cached: list[int] = []
        self._kv = None
        self._last = None
        self._last_hidden = None  # estado interno do último token (usado pela ponte sempre ativa)

    @torch.no_grad()
    def _next_logits(self, sequence: list[int]) -> torch.Tensor:
        """Logits do próximo token, reaproveitando o KV cache quando o episódio só cresceu."""
        context = self.config.model.context_length
        if len(sequence) > context:
            self._reset_cache()
            sequence = sequence[-context:]
        if sequence == self._cached:
            return self._last
        if sequence[:len(self._cached)] != self._cached or len(sequence) < len(self._cached):
            self._reset_cache()
        new = torch.tensor([sequence[len(self._cached):]], device=self.act_device)
        logits, self._kv = self.act_model.extend(new, self._kv)
        self._cached, self._last = list(sequence), logits[0, -1]
        self._last_hidden = self.act_model.last_hidden[0, -1]
        return self._last

    def _choose(self, sequence: list[int], allowed: torch.Tensor) -> int:
        logits = self._next_logits(sequence)
        return int(allowed[logits[allowed].argmax()])

    def act(self, observed: list[int]) -> list[int]:
        """Decodificação gulosa: uma ação e um alvo; destrancar pede também a chave."""
        threads = self.config.act_threads if self.act_device.type == "cpu" else None
        if not threads:
            return self._act(observed)
        previous = torch.get_num_threads()
        torch.set_num_threads(threads)
        try:
            return self._act(observed)
        finally:
            torch.set_num_threads(previous)

    def _act(self, observed: list[int]) -> list[int]:
        if self._stale:
            self.act_model.load_state_dict(self.model.state_dict())
            self._stale = False
        self.act_model.eval()
        action = self._choose(observed, self.action_ids)
        target = self._choose(observed + [action], self.object_ids)
        if action != self.unlock_id:
            return [action, target]
        return [action, target, self._choose(observed + [action, target], self.object_ids)]

    def snapshot(self) -> object:
        return {
            "model": copy.deepcopy(self.model.state_dict()),
            "optimizer": copy.deepcopy(self.optimizer.state_dict()),
            "buffer": list(self.buffer),
            "corrections": list(self.corrections),
            "rng": self.rng.getstate(),
        }

    def restore(self, state: object) -> None:
        self._reset_cache()
        self._stale = self.act_model is not self.model
        self.model.load_state_dict(state["model"])
        self.optimizer.load_state_dict(state["optimizer"])
        self.buffer = list(state["buffer"])
        self.corrections = list(state["corrections"])
        self.rng.setstate(state["rng"])
