"""Verifica os contratos e o grafo da Rede Morfogênica de Memória (plano 08, etapas 1 e 2)."""

import unittest

from next_ai.abstraction.engine import AbstractionEngine, EngineConfig, Unit
from next_ai.abstraction.memory import CONFIGURATIONS, MorphogenicMemory
from next_ai.abstraction.memory.adapters import episode_from_memory
from next_ai.abstraction.memory.graph import MemoryGraph
from next_ai.abstraction.world import Rules, Vocabulary, make_task, sample_tasks
from tests.test_engine import success, train


class ContractTests(unittest.TestCase):
    def test_lineage_defaults_to_uid_and_survives_copies(self):
        from dataclasses import replace
        unit = Unit(7, action=1, explicit=False, t=0b1, p=None)
        self.assertEqual(unit.lineage, 7)
        self.assertEqual(replace(unit, uid=9).lineage, 7)

    def test_current_memory_format_still_readable(self):
        episode = episode_from_memory(("cena", (1, 2), 5))
        self.assertEqual((episode.eid, episode.scene, episode.action), (5, "cena", (1, 2)))

    def test_configurations_are_cumulative(self):
        self.assertEqual([CONFIGURATIONS[k].label for k in ("ligacoes", "recuperacao", "reorganizacao", "procedimentos")],
                         ["ligacoes", "recuperacao", "reorganizacao", "procedimentos"])
        self.assertTrue(CONFIGURATIONS["procedimentos"].consolidation and CONFIGURATIONS["procedimentos"].retrieval)


class GraphTests(unittest.TestCase):
    def test_evidence_beyond_the_cap_becomes_a_count(self):
        graph = MemoryGraph(evidence_cap=3)
        graph.add_record(Unit(0, action=1, explicit=False, t=1, p=None), "nova", 0)
        for eid in range(10):
            graph.add_evidence(0, eid, hit=eid % 5 != 0)
        self.assertEqual(graph.factual(0), (8, 2))
        self.assertEqual(len(graph.evidence[0]["confirma"]), 3)
        self.assertEqual(graph.evidence_of(0, "confirma")["summarized"], 8)  # nenhum episódio guardado no grafo

    def test_links_keep_strength_and_support_apart(self):
        graph = MemoryGraph()
        link = graph.link(("regra", 1), "generaliza", ("regra", 0), clock=3)
        link.strength += 5
        graph.link(("regra", 1), "generaliza", ("regra", 0), clock=4)
        self.assertEqual((link.support, link.strength), (2.0, 5))

    def test_restore_does_not_share_state_with_the_saved_point(self):
        graph = MemoryGraph()
        graph.add_record(Unit(0, action=1, explicit=False, t=1, p=None), "nova", 0)
        state = graph.snapshot()
        graph.add_evidence(0, 1, hit=True)
        graph.restore(state)
        graph.add_evidence(0, 2, hit=False)
        graph.restore(state)
        self.assertEqual(graph.factual(0), (0, 0))


class LinkedEngineTests(unittest.TestCase):
    def setUp(self):
        self.vocab = Vocabulary(0)

    def test_links_only_configuration_decides_exactly_like_the_engine(self):
        tasks = sample_tasks("train", 60, 0)
        probe = sample_tasks("train", 20, 0, "validation")
        plain = AbstractionEngine(self.vocab, EngineConfig(), seed=0)
        linked = AbstractionEngine(self.vocab, EngineConfig(), seed=0, memory=MorphogenicMemory())
        train(plain, tasks, self.vocab)
        train(linked, tasks, self.vocab)
        self.assertEqual(plain.describe(self.vocab), linked.describe(self.vocab))
        self.assertEqual(success(plain, probe, self.vocab), success(linked, probe, self.vocab))
        self.assertEqual(plain.rng.getstate(), linked.rng.getstate())
        self.assertEqual(linked.mmn.graph.check_integrity(linked), [])

    def test_every_version_keeps_its_lineage_and_history(self):
        engine = AbstractionEngine(self.vocab, EngineConfig(), seed=0, memory=MorphogenicMemory())
        train(engine, sample_tasks("train", 80, 0), self.vocab)
        graph = engine.mmn.graph
        self.assertEqual({r.uid for r in graph.records.values() if r.state == "arquivada"},
                         {unit.uid for _, unit in engine.archive})
        revised = [r for r in graph.records.values() if r.version > 0]
        self.assertTrue(revised)
        for record in revised:  # a versão anterior continua no grafo e aponta para a sucessora
            previous = graph.versions(record.lineage)[record.version - 1]
            self.assertEqual(previous.state, "arquivada")
            self.assertIn(previous.successor, {r.uid for r in graph.versions(record.lineage)})

    def test_snapshot_restores_graph_and_behavior(self):
        engine = AbstractionEngine(self.vocab, EngineConfig(), seed=0, memory=MorphogenicMemory(CONFIGURATIONS["reorganizacao"]))
        train(engine, sample_tasks("train", 40, 0), self.vocab)
        state = engine.snapshot()
        size = engine.mmn.graph.size()
        probe = sample_tasks("train", 10, 0, "validation")
        before = success(engine, probe, self.vocab)
        train(engine, sample_tasks("train", 40, 1), self.vocab, Rules.default().changed("door-push"))
        engine.restore(state)
        self.assertEqual(engine.mmn.graph.size(), size)
        self.assertEqual(engine.mmn.graph.check_integrity(engine), [])
        self.assertEqual(success(engine, probe, self.vocab), before)


class MilestoneTests(unittest.TestCase):
    """Marco 1: a regra sabe o que a sustenta, o que a contradiz e o que depende dela."""

    def setUp(self):
        self.vocab = Vocabulary(0)
        self.engine = AbstractionEngine(self.vocab, EngineConfig(), seed=0, memory=MorphogenicMemory())
        train(self.engine, [make_task("open:door", seed) for seed in range(30)], self.vocab)
        self.pull, self.turn = self.vocab.to_id["act:pull"], self.vocab.to_id["act:turn"]

    def _pull_after_turn(self):
        mmn = self.engine.mmn
        return [u for u in self.engine.units
                if u.action == self.pull and self.turn in mmn.literals.prior_actions(self.engine, u)]

    def test_rule_records_support_dependencies_and_procedures(self):
        mmn = self.engine.mmn
        (pull,) = self._pull_after_turn()[:1]
        affected = mmn.affected_by(pull.uid)
        self.assertGreater(len(affected["supporting"]["episodes"]), 0)
        self.assertTrue(all(ep.action[0] == self.pull for ep in affected["supporting"]["episodes"]))
        turn_lineages = {u.lineage for u in self.engine.units if u.action == self.turn}
        self.assertTrue(set(affected["depends_on"]) & turn_lineages)
        self.assertTrue(any(p.actions[-2:] == (self.turn, self.pull) for p in affected["procedures"]))

    def test_contradiction_is_located_and_history_is_kept(self):
        mmn = self.engine.mmn
        lineage = self._pull_after_turn()[0].lineage
        before = {r.uid for r in mmn.graph.versions(lineage)}
        changed = Rules.default().changed("door-push")  # a porta agora abre girando e empurrando
        train(self.engine, [make_task("open:door", seed) for seed in range(30, 60)], self.vocab, changed)
        versions = mmn.graph.versions(lineage)
        self.assertTrue(before <= {r.uid for r in versions})        # nenhuma versão some
        self.assertGreater(mmn.provenance(lineage)["totals"]["contradiz"], 0)
        self.assertGreater(mmn.provenance(lineage)["totals"]["confirma"], 0)  # a evidência antiga continua lá
        contradicted = [r for r in versions if mmn.graph.factual(r.uid)[1]]
        located = mmn.affected_by(contradicted[0].uid)["contradicting"]
        self.assertTrue(all(ep.action[0] != self.pull for ep in located["episodes"]))
        self.assertEqual(mmn.graph.check_integrity(self.engine), [])
        self.assertEqual(success(self.engine, [make_task("open:door", s, stream="validation") for s in range(10)],
                                 self.vocab, changed), 1.0)


if __name__ == "__main__":
    unittest.main()
