"""Aprendiz de referência com unidades fixas: Transformer treinado como um LLM.

Aprende prevendo o próximo token das demonstrações (ações e consequências
juntas) e age escolhendo o próximo token mais provável, restrito ao formato
de uma ação. Cumpre a interface `Learner` do protocolo.
"""

import copy
from dataclasses import asdict, dataclass, field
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
    grad_clip: float = 1.0
    device: str = "auto"      # onde treinar
    act_device: str = "cpu"   # onde agir: um token por vez é mais rápido na CPU para redes pequenas

    def to_dict(self) -> dict:
        return asdict(self)


class TransformerLearner:
    name = "transformer-fixo"

    def __init__(self, vocab: Vocabulary, config: BaselineConfig = BaselineConfig(), seed: int = 0):
        torch.manual_seed(seed)
        self.rng = random.Random(seed)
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
        self.action_ids = torch.tensor([vocab.to_id[f"act:{name}"] for name in ACTIONS], device=self.act_device)
        self.object_ids = torch.tensor([vocab.to_id[obj_symbol(slot)] for slot in range(MAX_OBJECTS)], device=self.act_device)
        self.unlock_id = vocab.to_id["act:unlock"]
        self.vocab = vocab
        self._reset_cache()

    def parameters(self) -> dict[str, int]:
        return parameter_breakdown(self.model)

    def learn(self, attempt: list[int], demonstration: list[int]) -> None:
        """Só a demonstração entra na perda: imitar as próprias falhas ensinaria erros."""
        self._reset_cache()  # pesos vão mudar; o cache calculado com os antigos perde a validade
        self._stale = self.act_model is not self.model
        self.buffer.append(demonstration)
        if len(self.buffer) > self.config.buffer_size:
            self.buffer.pop(self.rng.randrange(len(self.buffer) - 1))
        for _ in range(self.config.steps_per_experience):
            recent = round((self.config.batch_size - 1) * self.config.recent_fraction)
            batch = [demonstration]
            batch += self.rng.choices(self.buffer[-self.config.recent_window:], k=recent)
            batch += self.rng.choices(self.buffer, k=self.config.batch_size - 1 - recent)
            self._train_step(batch)

    def _batch(self, sequences: list[list[int]]):
        limit = self.config.model.context_length + 1
        sequences = [sequence[:limit] for sequence in sequences]
        length = max(len(sequence) for sequence in sequences) - 1
        inputs = torch.zeros((len(sequences), length), dtype=torch.long)
        labels = torch.full((len(sequences), length), IGNORE_INDEX, dtype=torch.long)
        for row, sequence in enumerate(sequences):
            # O rótulo de cada posição é o token seguinte. O preenchimento fica no
            # fim e, como a atenção é causal, não interfere nas posições reais.
            inputs[row, :len(sequence) - 1] = torch.tensor(sequence[:-1])
            labels[row, :len(sequence) - 1] = torch.tensor(sequence[1:])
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
        return self._last

    def _choose(self, sequence: list[int], allowed: torch.Tensor) -> int:
        logits = self._next_logits(sequence)
        return int(allowed[logits[allowed].argmax()])

    def act(self, observed: list[int]) -> list[int]:
        """Decodificação gulosa: uma ação e um alvo; destrancar pede também a chave."""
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
            "rng": self.rng.getstate(),
        }

    def restore(self, state: object) -> None:
        self._reset_cache()
        self._stale = self.act_model is not self.model
        self.model.load_state_dict(state["model"])
        self.optimizer.load_state_dict(state["optimizer"])
        self.buffer = list(state["buffer"])
        self.rng.setstate(state["rng"])
