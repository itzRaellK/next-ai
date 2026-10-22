"""Memória procedural mínima (plano 08, etapa 5).

Um procedimento é derivado, não aprendido à parte: regras ligadas por "depende de"
(uma exige, como última ação sobre o objeto, a ação de outra) formam cadeias como
girar → puxar. Servem para inspecionar o que o motor sabe fazer e, na configuração E,
para decidir olhando só as regras que continuam uma cadeia em andamento.
"""

from next_ai.abstraction.memory.contracts import Procedure

MAX_STEPS = 6
MAX_PROCEDURES = 64


def dependencies(memory) -> tuple[dict, dict, dict]:
    """(linhagem -> linhagens de que depende, linhagem -> dependentes, ação anterior -> unidades)."""
    engine = memory.engine
    by_action: dict[int, list] = {}
    for unit in engine.units:
        by_action.setdefault(unit.action, []).append(unit)
    depends, dependents, follows = {}, {}, {}
    for unit in engine.units:
        prior = memory.literals.prior_actions(engine, unit)
        depends[unit.lineage] = sorted({other.lineage for action in prior for other in by_action.get(action, ())
                                        if other is not unit})
        for lineage in depends[unit.lineage]:
            dependents.setdefault(lineage, []).append(unit.lineage)
        for action in prior:
            follows.setdefault(action, []).append(unit)
    return depends, dependents, follows


def derive(memory) -> list[Procedure]:
    """Cadeias maximais de regras ativas, do passo sem pré-requisito até o último."""
    depends, dependents, _ = memory.dependency_index()
    units = {unit.lineage: unit for unit in memory.engine.units}
    graph = memory.graph
    found = []

    def extend(path):
        if len(found) >= MAX_PROCEDURES:
            return
        nexts = [lineage for lineage in dependents.get(path[-1], ()) if lineage not in path]
        if not nexts or len(path) == MAX_STEPS:
            if len(path) >= 2:
                uids = [units[lineage].uid for lineage in path]
                found.append(Procedure(
                    steps=tuple(path), actions=tuple(units[lineage].action for lineage in path),
                    expected=units[path[-1]].action,
                    support=min(graph.factual_confidence(uid) for uid in uids),
                    failures=sum(graph.factual(uid)[1] for uid in uids)))
            return
        for lineage in sorted(nexts):
            extend(path + [lineage])

    for lineage in sorted(units):
        if not depends.get(lineage):
            extend([lineage])
    return found


def shortcut(memory, scene):
    """Configuração E: segue a cadeia em andamento sem avaliar a biblioteca toda.

    Devolve ((unidade, ação), avaliadas) ou (None, avaliadas) quando nenhuma
    continuação é confiável o bastante; aí o motor decide como sempre.
    """
    engine = memory.engine
    _, _, follows = memory.dependency_index()
    done = {last[0] for last in scene.last.values() if last}
    candidates = {unit.uid: unit for action in done for unit in follows.get(action, ())}
    if not candidates:
        return None, 0
    feats = engine.features(scene)
    best = None
    for unit in candidates.values():
        if unit.confidence() < memory.config.procedure_confidence:
            continue
        actions = engine.fire(unit, feats)
        if actions and (best is None or engine._rank(unit) > engine._rank(best[0])):
            best = (unit, min(actions))
    return best, len(candidates)
