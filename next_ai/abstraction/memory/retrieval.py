"""Recuperação associativa (plano 08, etapa 3, configuração C).

Quando nenhuma regra confiável se aplica, o motor isolado age com a melhor que
tiver, por analogia ou explorando. Aqui, antes disso, a memória de trabalho busca
pelas ligações versões arquivadas que já foram bem sustentadas pela evidência:
as versões anteriores da mesma linhagem e as regras que ela absorveu ou revisou,
até `hops` passos. Na falta de ponto de partida, as arquivadas com mais suporte.

A escolha lê só o suporte factual. A força associativa registra o uso da ligação
para recuperar e nunca entra na confiança.
"""

import bisect

RULE_LINKS = ("generaliza", "revisa", "absorve", "reativa")


def _candidates(memory, seed_lineage: int | None) -> list[int]:
    graph, limit = memory.graph, memory.config.retrieve_limit
    if seed_lineage is None:
        return [uid for _, uid in memory.archived_ranked[: limit * 4]]
    found, frontier, seen = [], [], set()
    for record in graph.versions(seed_lineage):
        frontier.append(("regra", record.uid))
        seen.add(record.uid)
    for _ in range(memory.config.hops):
        nxt = []
        for node in frontier:
            for link, other in graph.neighbors(node, RULE_LINKS):
                if other[0] == "regra" and other[1] not in seen:
                    seen.add(other[1])
                    nxt.append(other)
                    link.strength += 1
        frontier = nxt
    for uid in sorted(seen):
        if graph.records[uid].state == "arquivada":
            found.append(uid)
    return found


def retrieve(memory, scene, unit, working):
    """(unidade, ação) recuperada, ou None se nada arquivado supera a decisão atual."""
    engine, graph, config = memory.engine, memory.graph, memory.config
    threshold = engine.config.confidence
    current = unit.confidence() if unit is not None else 0.0
    feats = engine.features(scene)
    options = []
    for uid in _candidates(memory, unit.lineage if unit is not None else None):
        hits, misses = graph.factual(uid)
        support = graph.factual_confidence(uid)
        if hits + misses >= config.min_support and support >= threshold and support > current:
            options.append((-support, uid))
    options.sort()
    for negative, uid in options[: config.retrieve_limit]:
        memory.costs["retrieval_checks"] += 1
        candidate = graph.records[uid].unit
        actions = engine.fire(candidate, feats)
        working.retrieved.append((uid, -negative))
        if actions:
            working.chosen = uid
            memory.recall(uid)
            return candidate, min(actions)
    return None


def rank_archived(memory, uid: int) -> None:
    """Mantém as versões arquivadas ordenadas pelo suporte factual (para a busca sem ponto de partida)."""
    ranked, keys = memory.archived_ranked, memory.archived_key
    if uid in keys:
        del ranked[bisect.bisect_left(ranked, keys.pop(uid))]
    hits, misses = memory.graph.factual(uid)
    if memory.graph.records[uid].state == "arquivada" and hits + misses >= memory.config.min_support:
        keys[uid] = (-memory.graph.factual_confidence(uid), uid)
        bisect.insort(ranked, keys[uid])
