"""Adaptadores entre o motor de abstrações e os contratos da memória (plano 08, etapa 1).

O motor continua com os seus formatos (unidades, memória `(cena, ação, relógio)`,
arquivo `(motivo, unidade)`); estas funções leem esses formatos sem alterá-los.
"""

from next_ai.abstraction.memory.contracts import Episode


def episode_from_memory(entry: tuple, experience: int = -1, origin: str = "desconhecida") -> Episode:
    """Converte um item da memória episódica atual num episódio do contrato B."""
    scene, action, clock = entry
    return Episode(clock, experience, origin, scene, action, None, None, False)


def archive_reasons(engine) -> dict[int, str]:
    """uid -> motivo, a partir do arquivo do motor."""
    return {unit.uid: reason for reason, unit in engine.archive}


class LiteralIndex:
    """Lê, nas condições de uma regra, de que ações anteriores ela depende.

    Uma condição "última ação sobre o objeto = (ação, resultado)" diz que a regra
    vem depois de outra que faz aquela ação: é o encadeamento que forma um procedimento.
    A tabela de literais do motor só cresce, então basta acompanhar o tamanho dela.
    """

    def __init__(self):
        self.prior: dict[int, int] = {}  # bit -> ação anterior exigida
        self.seen = 0

    def update(self, engine) -> None:
        if len(engine.literal_bit) == self.seen:
            return
        for literal, index in engine.literal_bit.items():
            if index in self.prior or len(literal) != 3:
                continue
            role, kind, value = literal
            if kind == "ultima" and value is not None:
                self.prior[index] = value[0]
        self.seen = len(engine.literal_bit)

    def prior_actions(self, engine, unit) -> set[int]:
        self.update(engine)
        mask = unit.t | (unit.p or 0)
        found = set()
        while mask:
            low = mask & -mask
            index = low.bit_length() - 1
            if index in self.prior:
                found.add(self.prior[index])
            mask ^= low
        return found
