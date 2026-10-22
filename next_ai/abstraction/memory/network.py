"""Rede Morfogênica de Memória: liga o motor ao grafo e aos mecanismos (plano 08).

O motor chama os ganchos abaixo nos pontos em que a biblioteca muda e na hora de
agir. Com a configuração padrão (B, "ligacoes"), a rede só registra: o motor decide
exatamente como sem ela. As configurações C, D e E ativam recuperação,
consolidação e procedimentos, uma camada de cada vez.
"""

import random

from next_ai.abstraction.memory import consolidation, procedural, retrieval, working
from next_ai.abstraction.memory.adapters import LiteralIndex
from next_ai.abstraction.memory.contracts import Episode, MemoryConfig
from next_ai.abstraction.memory.graph import MemoryGraph


class MorphogenicMemory:
    def __init__(self, config: MemoryConfig = MemoryConfig()):
        self.config = config
        self.graph = MemoryGraph(config.evidence_cap)
        self.rng = random.Random(config.seed)  # nunca o gerador do motor: B precisa decidir igual a A
        self.literals = LiteralIndex()
        self.engine = None
        self.experience = 0
        self.reservoirs: dict[int, list] = {}   # linhagem -> acertos amostrados de toda a história (D)
        self.seen: dict[int, int] = {}
        self.recalled: dict[int, list] = {}     # uid arquivado em uso -> [acertos, erros] desde a recuperação
        self.archived_ranked: list = []         # (-suporte factual, uid) das arquivadas recuperáveis
        self.archived_key: dict[int, tuple] = {}
        self.stats = {"reactivated": 0}
        # Custos medidos na execução inteira; não voltam com `restore`.
        self.costs = {"decisions": 0, "evaluated": 0, "retrieval_checks": 0, "retrieved_used": 0, "shortcut_used": 0}
        self.last_working = None
        self._index = None

    def attach(self, engine) -> None:
        self.engine = engine

    @property
    def label(self) -> str:
        return self.config.label

    # ------------------------------------------------------------------
    # Ganchos de aprendizado

    def on_learn(self) -> None:
        self.experience += 1

    def on_example(self, scene, action, origin, feats, firing, predicted, chosen) -> None:
        engine, graph = self.engine, self.graph
        eid = engine.clock
        graph.add_episode(Episode(eid, self.experience, origin, scene, action,
                                  predicted.uid if predicted is not None else None, chosen, chosen == action))
        if engine.config.evidence:
            for unit, actions in firing:
                hit = action in actions
                graph.add_evidence(unit.uid, eid, hit)
                if hit and self.config.consolidation:
                    consolidation.reserve(self, unit.lineage, scene, action)
        for uid in list(self.recalled):  # versões recuperadas também são testadas: a evidência decide se ficam
            actions = engine.fire(graph.records[uid].unit, feats)
            if not actions:
                continue
            hit = action in actions
            graph.add_evidence(uid, eid, hit)
            self.recalled[uid][0 if hit else 1] += 1
            retrieval.rank_archived(self, uid)
            if self.config.consolidation:
                consolidation.maybe_reactivate(self, uid)

    def on_evict(self, oldest_live: int) -> None:
        self.graph.evict(oldest_live)

    def on_create(self, unit) -> None:
        self.graph.add_record(unit, unit.origin, self.engine.clock)
        self.graph.link(("ep", self.engine.clock), "origina", ("regra", unit.uid), self.engine.clock)

    def on_generalize(self, old, new, absorbed) -> None:
        self._replace(old, new, "generaliza", "generalizada")
        for other in absorbed:
            self.graph.link(("regra", new.uid), "absorve", ("regra", other.uid), self.engine.clock)
            self.graph.archive(other.uid, "absorvida", successor=new.uid)
            if self.config.consolidation:
                consolidation.merge(self, new.lineage, other.lineage)
            self._ranked(other.uid)

    def on_revise(self, old, new) -> None:
        self._replace(old, new, "revisa", "revisada")

    def on_archive(self, unit, reason: str) -> None:
        self.graph.archive(unit.uid, reason)
        self._ranked(unit.uid)

    def _replace(self, old, new, kind: str, reason: str) -> None:
        graph = self.graph
        graph.add_record(new, new.origin, self.engine.clock, graph.records[old.uid].version + 1)
        graph.link(("regra", new.uid), kind, ("regra", old.uid), self.engine.clock)
        graph.archive(old.uid, reason, successor=new.uid)
        self._ranked(old.uid)

    def _ranked(self, uid: int) -> None:
        if self.config.retrieval:
            retrieval.rank_archived(self, uid)

    def history(self, unit) -> list:
        """Casos extras que uma revisão precisa respeitar (D); vazio nas outras configurações."""
        return consolidation.history(self, unit) if self.config.consolidation else []

    def recall(self, uid: int) -> None:
        stats = self.recalled.pop(uid, [0, 0])
        self.recalled[uid] = stats
        while len(self.recalled) > self.config.retrieve_limit:
            del self.recalled[next(iter(self.recalled))]

    # ------------------------------------------------------------------
    # Ganchos de decisão

    def shortcut(self, scene):
        if not self.config.procedures:
            return None
        found, evaluated = procedural.shortcut(self, scene)
        self.costs["evaluated"] += evaluated
        if found is not None:
            self.costs["decisions"] += 1
            self.costs["shortcut_used"] += 1
        return found

    def consult(self, observed, scene, unit, action, evaluated: int):
        self.costs["decisions"] += 1
        self.costs["evaluated"] += evaluated
        if not self.config.retrieval:
            return unit, action
        if unit is not None and unit.confidence() >= self.engine.config.confidence:
            return unit, action
        memory = working.build(self, observed, scene, unit)
        found = retrieval.retrieve(self, scene, unit, memory)
        self.last_working = memory
        if found is None:
            return unit, action
        self.costs["retrieved_used"] += 1
        return found

    # ------------------------------------------------------------------
    # Consultas

    def dependency_index(self):
        if self._index is None or self._index[0] != self.graph.version:
            self._index = (self.graph.version, procedural.dependencies(self))
        return self._index[1]

    def procedures(self):
        return procedural.derive(self)

    def provenance(self, lineage: int) -> dict:
        """O que sustenta e o que contradiz uma linhagem, somando as suas versões."""
        totals = {"confirma": 0, "contradiz": 0}
        episodes = {"confirma": [], "contradiz": []}
        for record in self.graph.versions(lineage):
            for kind in totals:
                found = self.graph.evidence_of(record.uid, kind)
                totals[kind] += len(found["episodes"]) + found["summarized"]
                episodes[kind] += found["episodes"]
        return {"totals": totals, "episodes": episodes}

    def affected_by(self, uid: int) -> dict:
        """Tudo o que uma contradição nesta regra pode atingir."""
        record = self.graph.records[uid]
        depends, dependents, _ = self.dependency_index()
        lineage = record.lineage
        return {
            "lineage": lineage,
            "versions": [r.uid for r in self.graph.versions(lineage)],
            "supporting": self.graph.evidence_of(uid, "confirma"),
            "contradicting": self.graph.evidence_of(uid, "contradiz"),
            "depends_on": depends.get(lineage, []),
            "dependents": dependents.get(lineage, []),
            "procedures": [p for p in self.procedures() if lineage in p.steps],
        }

    def summary(self, vocab=None, limit: int = 20) -> dict:
        procedures = self.procedures()
        names = (lambda value: vocab.to_symbol.get(value, str(value))) if vocab is not None else str
        decisions = self.costs["decisions"]
        return {
            "config": self.config.to_dict(), "graph": self.graph.size(), "stats": dict(self.stats),
            "costs": {**self.costs, "evaluated_per_decision": self.costs["evaluated"] / decisions if decisions else 0.0},
            "procedures": len(procedures),
            "top_procedures": [" -> ".join(names(a) for a in p.actions) + f"  [suporte {p.support:.2f}]"
                               for p in sorted(procedures, key=lambda p: -p.support)[:limit]],
        }

    # ------------------------------------------------------------------
    # Estado

    def snapshot(self) -> dict:
        return {
            "graph": self.graph.snapshot(), "experience": self.experience, "rng": self.rng.getstate(),
            "reservoirs": {k: list(v) for k, v in self.reservoirs.items()}, "seen": dict(self.seen),
            "recalled": {k: list(v) for k, v in self.recalled.items()},
            "archived_ranked": list(self.archived_ranked), "archived_key": dict(self.archived_key),
            "stats": dict(self.stats),
        }

    def restore(self, state: dict) -> None:
        self.graph.restore(state["graph"])
        self.experience = state["experience"]
        self.rng.setstate(state["rng"])
        self.reservoirs = {k: list(v) for k, v in state["reservoirs"].items()}
        self.seen = dict(state["seen"])
        self.recalled = {k: list(v) for k, v in state["recalled"].items()}
        self.archived_ranked = list(state["archived_ranked"])
        self.archived_key = dict(state["archived_key"])
        self.stats = dict(state["stats"])
        self._index = None  # as unidades do motor foram trocadas por cópias
