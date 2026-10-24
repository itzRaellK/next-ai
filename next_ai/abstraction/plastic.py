"""Rede associativa plástica (plano 11): pesos rápidos com estado próprio.

Aprende relações entre valores de atributos (por exemplo, "esta chave abre aquela
fechadura") a partir das ações de destrancar do professor, sem escolher ações. Duas
camadas de pesos sobre códigos aleatórios fixos de cada ID:

- pesos lentos W: bilinear, por gradiente (regressão logística), com positivos e negativos;
- pesos rápidos F: escrita associativa por correção de erro, com decaimento, nos dois
  sentidos: F <- (1 - λ)F + η (v - F k) kᵀ / (|k|² + ε).

A nota de um par sai de uma dinâmica recorrente sobre W_ef = W + αF: a partir do código
da chave, a ativação percorre as associações por alguns passos, e a nota é o quanto ela
chega ao código da fechadura. Encadear associações alcança pares que nunca apareceram
juntos (o pai do pai; o país parecido com outro país).

A rede só vê IDs inteiros. Os braços de controle usam a mesma estrutura: "lenta" desliga
F; "embaralhada" escreve cada associação com a fechadura trocada por uma permutação
fixa desde o início.
"""

from dataclasses import asdict, dataclass

import numpy as np


@dataclass(frozen=True)
class PlasticConfig:
    mode: str = "plastica"   # "plastica", "lenta" (sem F) ou "embaralhada" (associações erradas)
    dim: int = 128
    eta: float = 0.3         # força da escrita rápida
    decay: float = 1e-4      # esquecimento dos pesos rápidos a cada escrita
    slow_lr: float = 0.05    # aprendizado lento de W
    alpha: float = 1.0       # peso de F em W_ef
    hops: int = 3            # passos da dinâmica recorrente
    gamma: float = 0.5       # peso de cada passo a mais
    vocab_size: int = 256    # teto de IDs, para a permutação do braço embaralhado
    seed: int = 0

    def to_dict(self) -> dict:
        return asdict(self)


class PlasticNetwork:
    def __init__(self, config: PlasticConfig = PlasticConfig()):
        if config.mode not in ("plastica", "lenta", "embaralhada"):
            raise ValueError(f"Modo desconhecido: {config.mode}.")
        self.config = config
        rng = np.random.default_rng(config.seed)
        self._codes = rng.standard_normal((config.vocab_size, config.dim))
        self._codes /= np.linalg.norm(self._codes, axis=1, keepdims=True)
        self._permutation = rng.permutation(config.vocab_size)
        self.W = np.zeros((config.dim, config.dim))
        self.F = np.zeros((config.dim, config.dim))
        self.stats = {"positivos": 0, "negativos": 0, "escritas_rapidas": 0}

    def code(self, token: int) -> np.ndarray:
        return self._codes[token]

    # ------------------------------------------------------------------
    # Aprendizado

    def observe(self, key: int, lock: int, negatives: list[int] = ()) -> None:
        """Um par compatível (chave, fechadura) visto no professor e chaves que ele não usou."""
        if self.config.mode == "embaralhada":
            lock = int(self._permutation[lock])
            negatives = list(negatives)  # as erradas continuam erradas; só o conteúdo positivo é trocado
        k, v = self.code(key), self.code(lock)
        if self.config.mode != "lenta":
            self._write(k, v)
            self._write(v, k)
            self.stats["escritas_rapidas"] += 2
        self._slow_step(k, v, 1.0)
        self.stats["positivos"] += 1
        for other in negatives:
            if other != key:
                self._slow_step(self.code(other), v, 0.0)
                self.stats["negativos"] += 1

    def _write(self, k: np.ndarray, v: np.ndarray) -> None:
        c = self.config
        self.F *= (1 - c.decay)
        self.F += c.eta * np.outer(v - self.F @ k, k) / (k @ k + 1e-8)

    def _slow_step(self, k: np.ndarray, v: np.ndarray, label: float) -> None:
        p = 1.0 / (1.0 + np.exp(-(v @ self.W @ k)))
        self.W += self.config.slow_lr * (label - p) * np.outer(v, k)

    # ------------------------------------------------------------------
    # Previsão

    def effective(self) -> np.ndarray:
        if self.config.mode == "lenta":
            return self.W
        return self.W + self.config.alpha * self.F

    def activation(self, key: int, weights: np.ndarray | None = None) -> np.ndarray:
        """Ativação acumulada ao percorrer as associações a partir da chave."""
        weights = self.effective() if weights is None else weights
        c = self.config
        h, total, scale = self.code(key), np.zeros(c.dim), 1.0
        for _ in range(c.hops):
            h = weights @ h
            norm = np.linalg.norm(h)
            if norm < 1e-12:
                break
            h = h / norm
            total += scale * h
            scale *= c.gamma
        return total

    def score(self, key: int, lock: int) -> float:
        return float(self.code(lock) @ self.activation(key))

    def table(self, tokens: list[int]) -> dict[tuple[int, int], float]:
        """Notas de todos os pares (chave, fechadura) entre os IDs dados, com uma única W_ef."""
        weights = self.effective()
        codes = {token: self.code(token) for token in tokens}
        result = {}
        for key in tokens:
            a = self.activation(key, weights)
            for lock in tokens:
                result[(key, lock)] = float(codes[lock] @ a)
        return result

    def snapshot(self) -> object:
        return {"W": self.W.copy(), "F": self.F.copy(), "stats": dict(self.stats)}

    def restore(self, state: object) -> None:
        self.W, self.F, self.stats = state["W"].copy(), state["F"].copy(), dict(state["stats"])


def unlock_example(scene, action: tuple, unlock_id: int):
    """De um "destrancar(fechadura, chave)" do professor: (chave, fechadura, outras chaves visíveis do mesmo tipo).

    Usa só a cena percebida (IDs dos atributos); devolve None se a ação não for um destrancar completo.
    """
    if action[0] != unlock_id or len(action) != 3:
        return None
    lock, key = action[1], action[2]
    if lock not in scene.attrs or key not in scene.attrs:
        return None
    key_attrs, lock_attrs = scene.attrs[key], scene.attrs[lock]
    if len(key_attrs) < 2 or len(lock_attrs) < 2:
        return None
    others = [attrs[1] for slot, attrs in scene.attrs.items()
              if slot != key and len(attrs) >= 2 and attrs[0] == key_attrs[0]]
    return key_attrs[1], lock_attrs[1], others
