"""Consolidação e reorganização (plano 08, etapa 4, configuração D).

Dois mecanismos, ambos reversíveis e sem apagar evidência:

1. **Revisão com a história toda.** O motor revisa uma regra exigindo que a nova
   versão continue valendo nos seus 24 acertos mais recentes. Depois de uma mudança
   do mundo, esses acertos tendem a ser todos do mesmo tipo de objeto, e a revisão
   pode excluir, sem perceber, casos antigos que continuam certos (perda de retenção).
   Aqui cada linhagem guarda uma amostra uniforme de **todos** os seus acertos
   (amostragem de reservatório), e a revisão precisa respeitá-la também.
2. **Reativação.** Uma versão arquivada que a recuperação voltou a usar e que a
   evidência nova confirma (precisão de aceitação do motor) volta à biblioteca como
   regra nova, ligada à antiga por "reativa".
"""

from dataclasses import replace

from next_ai.abstraction.memory.retrieval import rank_archived


def reserve(memory, lineage: int, scene, action: tuple) -> None:
    """Amostragem de reservatório: cada acerto da história tem a mesma chance de ficar."""
    cases = memory.reservoirs.setdefault(lineage, [])
    memory.seen[lineage] = memory.seen.get(lineage, 0) + 1
    if len(cases) < memory.config.reservoir:
        cases.append((scene, action))
    else:
        index = memory.rng.randrange(memory.seen[lineage])
        if index < memory.config.reservoir:
            cases[index] = (scene, action)


def merge(memory, into: int, source: int) -> None:
    """A regra geral herda a história das que absorveu."""
    for scene, action in memory.reservoirs.get(source, ()):
        reserve(memory, into, scene, action)


def history(memory, unit) -> list:
    return list(memory.reservoirs.get(unit.lineage, ()))


def maybe_reactivate(memory, uid: int) -> None:
    engine, graph = memory.engine, memory.graph
    hits, misses = memory.recalled[uid]
    if hits + misses < memory.config.min_support or (hits + 1) / (hits + misses + 2) < engine.config.accept:
        return
    old = graph.records[uid].unit
    unit = replace(old, uid=engine.next_uid, lineage=engine.next_uid, hits=float(hits), misses=float(misses),
                   tests=hits + misses, origin="reativada", support=[])
    engine.next_uid += 1
    engine.units.append(unit)
    del memory.recalled[uid]
    graph.add_record(unit, "reativada", engine.clock)
    graph.link(("regra", unit.uid), "reativa", ("regra", uid), engine.clock, support=float(hits))
    memory.reservoirs[unit.lineage] = list(memory.reservoirs.get(old.lineage, ()))
    memory.seen[unit.lineage] = len(memory.reservoirs[unit.lineage])
    memory.stats["reactivated"] += 1
    rank_archived(memory, uid)
