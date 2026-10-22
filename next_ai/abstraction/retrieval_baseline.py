"""Controle com memória consultável (decisões 017 e 025): Transformer que consulta experiências ao agir.

É a mesma rede, o mesmo treino e o mesmo DAgger da referência. A única diferença
é o contexto: antes do episódio atual, entram as `neighbors` demonstrações mais
parecidas que o aprendiz já recebeu. A rede treina nesse mesmo formato (com a
perda só no episódio atual), para aprender a usar o que a memória traz.

Serve para separar duas explicações de uma vantagem do motor de abstrações:
recuperar experiências parecidas, que este controle também faz, ou formar
regras reutilizáveis, que só o motor faz.

Regras de informação:
- a memória só guarda demonstrações que o aprendiz recebeu em `learn`, com a
  experiência de origem; tarefas de avaliação nunca entram;
- os vizinhos de uma demonstração são escolhidos quando ela chega, entre as
  anteriores, ou seja, entre o que estava disponível naquele momento;
- a busca usa só o começo observado do episódio (objetivo e objetos vistos,
  antes da primeira ação), igual para treino e ação.

Sem ID livre no vocabulário, não há separador: cada episódio começa com um
evento de objetivo e termina com o de sucesso, e isso já marca as fronteiras.
"""

from dataclasses import asdict, dataclass, field
import time

import torch

from next_ai.abstraction.baseline import BaselineConfig, TransformerLearner
from next_ai.abstraction.world import Vocabulary


@dataclass(frozen=True)
class RetrievalConfig:
    base: BaselineConfig = field(default_factory=BaselineConfig)
    neighbors: int = 2         # demonstrações recuperadas por episódio
    memory_size: int = 20000   # demonstrações consultáveis; as mais antigas saem primeiro

    def to_dict(self) -> dict:
        return asdict(self)


class RetrievalMemory:
    """Demonstrações recebidas e a chave de busca de cada uma (contagem de IDs do começo do episódio).

    Buffer circular: a mais antiga dá lugar à nova. A busca é um produto de matrizes
    sobre as chaves normalizadas (semelhança de cosseno), sem ordenar em Python.
    """

    def __init__(self, vocab_size: int, actions: set[int], capacity: int):
        self.vocab_size, self.actions, self.capacity = vocab_size, actions, capacity
        self.items: list = [None] * capacity          # (demonstração, experiência de origem)
        self.keys = torch.zeros((capacity, vocab_size), dtype=torch.float64)
        self.stamps = torch.full((capacity,), -1, dtype=torch.float64)  # ordem de chegada; -1: vazio
        self.count = 0

    def key(self, tokens: list[int]) -> torch.Tensor:
        vector = torch.zeros(self.vocab_size, dtype=torch.float64)
        for token in tokens:
            if token in self.actions:
                break  # só o que se vê antes de agir
            vector[token] += 1
        return vector / vector.norm().clamp(min=1e-12)

    def __len__(self) -> int:
        return min(self.count, self.capacity)

    def search(self, tokens: list[int], k: int) -> list[list[int]]:
        """As k demonstrações mais parecidas, da menos para a mais parecida (a melhor fica junto do episódio)."""
        k = min(k, len(self))
        if k <= 0:
            return []
        scores = torch.round((self.keys @ self.key(tokens)) * 1e6)
        # Desempate exato pela chegada: a mais recente ganha. 2**21 > número de experiências do protocolo.
        ranked = torch.where(self.stamps >= 0, scores * 2.0 ** 21 + self.stamps, torch.tensor(-1.0, dtype=torch.float64))
        best = torch.topk(ranked, k).indices.tolist()
        return [self.items[i][0] for i in reversed(best)]

    def add(self, demonstration: list[int], experience: int) -> None:
        slot = self.count % self.capacity
        self.items[slot] = (demonstration, experience)
        self.keys[slot] = self.key(demonstration)
        self.stamps[slot] = self.count
        self.count += 1

    def state(self) -> dict:
        return {"items": list(self.items), "keys": self.keys.clone(), "stamps": self.stamps.clone(), "count": self.count}

    def load(self, state: dict) -> None:
        self.items, self.count = list(state["items"]), state["count"]
        self.keys, self.stamps = state["keys"].clone(), state["stamps"].clone()


class RetrievalTransformerLearner(TransformerLearner):
    name = "transformer-memoria"

    def __init__(self, vocab: Vocabulary, config: RetrievalConfig = RetrievalConfig(), seed: int = 0):
        super().__init__(vocab, config.base, seed)
        self.retrieval = config
        self.memory = RetrievalMemory(config.base.model.vocab_size, set(self.action_ids.tolist()), config.memory_size)
        self.experience = 0
        self._context_for: tuple | None = None  # (começo do episódio, contexto recuperado)
        # Custos medidos na execução inteira; não voltam com `restore`.
        self.costs = {"acts": 0, "searches": 0, "search_s": 0.0, "act_tokens": 0, "context_tokens": 0, "train_tokens": 0}

    def _retrieved(self, observed: list[int]) -> list[int]:
        """Contexto recuperado para o episódio; a busca roda uma vez por episódio."""
        start = []
        for token in observed:
            if token in self.memory.actions:
                break
            start.append(token)
        start = tuple(start)
        if self._context_for is None or self._context_for[0] != start:
            began = time.perf_counter()
            context = [token for demo in self.memory.search(list(start), self.retrieval.neighbors) for token in demo]
            self.costs["searches"] += 1
            self.costs["search_s"] += time.perf_counter() - began
            self._context_for = (start, context)
        return self._context_for[1]

    def _act(self, observed: list[int]) -> list[int]:
        context = self._retrieved(observed)
        self.costs["acts"] += 1
        self.costs["act_tokens"] += len(observed)
        self.costs["context_tokens"] += len(context)
        return super()._act(context + observed)

    def learn(self, attempt: list[int], demonstration: list[int], corrections: list = ()) -> None:
        """Mesmo lote da referência, com cada item precedido do que a memória traria naquele momento."""
        self._reset_cache()
        self._stale = self.act_model is not self.model
        config = self.config
        # Tentativa e demonstração começam pela mesma observação: o contexto é o que a ação viu,
        # buscado antes de a demonstração entrar na memória.
        context = self._retrieved(attempt or demonstration)  # sem DAgger, a tentativa pode vir vazia
        self.experience += 1
        self.memory.add(demonstration, self.experience)
        self._context_for = None
        item = (context + demonstration, len(context))
        self.buffer.append(item)
        if len(self.buffer) > config.buffer_size:
            self.buffer.pop(self.rng.randrange(len(self.buffer) - 1))
        if config.use_corrections:
            self.corrections += [(context + attempt, len(context) + position, action)
                                 for position, action in corrections]
            excess = len(self.corrections) - config.correction_buffer_size
            if excess > 0:
                del self.corrections[:excess]
        for _ in range(config.steps_per_experience):
            slots = config.batch_size - 1
            corrected = round(slots * config.correction_fraction) if self.corrections else 0
            recent = round((slots - corrected) * config.recent_fraction)
            batch = [item]
            batch += self.rng.choices(self.buffer[-config.recent_window:], k=recent)
            batch += self.rng.choices(self.buffer, k=slots - corrected - recent)
            batch += [(seen[:position] + action, position)
                      for seen, position, action in self.rng.choices(self.corrections, k=corrected)]
            self.costs["train_tokens"] += sum(len(sequence) for sequence, _ in batch)
            self._train_step(batch)

    def snapshot(self) -> object:
        state = super().snapshot()
        state.update(memory=self.memory.state(), experience=self.experience)
        return state

    def restore(self, state: object) -> None:
        super().restore(state)
        self.memory.load(state["memory"])
        self.experience = state["experience"]
        self._context_for = None

    def summary(self) -> dict:
        costs = dict(self.costs)
        acts = max(costs["acts"], 1)
        costs["context_per_act"] = costs["context_tokens"] / acts   # tokens recuperados que a rede lê a mais
        costs["episode_per_act"] = costs["act_tokens"] / acts       # tokens do próprio episódio
        return {"config": {"neighbors": self.retrieval.neighbors, "memory_size": self.retrieval.memory_size},
                "memory_items": len(self.memory), "memory_key_bytes": self.memory.keys.element_size()
                * self.memory.keys.nelement(), "costs": costs}
