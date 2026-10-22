"""Verifica recuperação, consolidação e procedimentos da MMN (plano 08, etapas 3 a 5)."""

import random
import unittest

from next_ai.abstraction.engine import AbstractionEngine, EngineConfig, Unit
from next_ai.abstraction.memory import CONFIGURATIONS, MemoryConfig, MorphogenicMemory, consolidation
from next_ai.abstraction.protocol import decode_action, demonstration
from next_ai.abstraction.world import Rules, Vocabulary, make_task, sample_tasks
from tests.test_engine import success, train


class ReservoirTests(unittest.TestCase):
    def test_reservoir_samples_the_whole_history_not_the_recent_end(self):
        memory = MorphogenicMemory(MemoryConfig(consolidation=True, reservoir=20, seed=0))
        for index in range(2000):
            consolidation.reserve(memory, 0, index, ("acao",))
        kept = sorted(scene for scene, _ in memory.reservoirs[0])
        self.assertEqual(len(kept), 20)
        self.assertLess(kept[len(kept) // 2], 1500)  # a mediana não fica presa aos casos recentes

    def test_memory_never_consumes_the_engine_random_generator(self):
        vocab = Vocabulary(0)
        engine = AbstractionEngine(vocab, EngineConfig(), seed=0, memory=MorphogenicMemory(CONFIGURATIONS["reorganizacao"]))
        state = random.Random(0).getstate()
        engine.mmn.rng.random()
        self.assertEqual(engine.rng.getstate(), state)


class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.vocab = Vocabulary(0)

    def _trained(self, label):
        engine = AbstractionEngine(self.vocab, EngineConfig(), seed=0, memory=MorphogenicMemory(CONFIGURATIONS[label]))
        train(engine, sample_tasks("train", 120, 0), self.vocab)
        return engine

    def test_retrieval_uses_only_well_supported_archived_versions(self):
        engine = self._trained("recuperacao")
        graph, mmn = engine.mmn.graph, engine.mmn
        for negative, uid in mmn.archived_ranked:
            hits, misses = graph.factual(uid)
            self.assertEqual(graph.records[uid].state, "arquivada")
            self.assertGreaterEqual(hits + misses, mmn.config.min_support)
            self.assertAlmostEqual(-negative, graph.factual_confidence(uid))
        self.assertGreater(mmn.costs["retrieval_checks"], 0)
        self.assertLessEqual(len(mmn.recalled), mmn.config.retrieve_limit)

    def test_working_memory_is_bounded_and_records_the_choice(self):
        engine = self._trained("recuperacao")
        tokens = demonstration(make_task("fetch:safe", 3, stream="validation"), self.vocab, Rules.default())
        for end in range(1, len(tokens) + 1):
            self.assertIsNotNone(decode_action(self.vocab, engine.act(tokens[:end])))
            working = engine.mmn.last_working
            if working is not None:
                self.assertLessEqual(len(working.retrieved), working.capacity)

    def test_all_configurations_keep_actions_well_formed_and_graph_coherent(self):
        for label in ("recuperacao", "reorganizacao", "procedimentos"):
            with self.subTest(label=label):
                engine = self._trained(label)
                self.assertEqual(engine.mmn.graph.check_integrity(engine), [])
                probe = sample_tasks("train", 20, 0, "validation")
                self.assertGreaterEqual(success(engine, probe, self.vocab), 0.5)


class ProcedureTests(unittest.TestCase):
    def test_door_procedure_is_derived_and_shortcut_follows_it(self):
        vocab = Vocabulary(0)
        engine = AbstractionEngine(vocab, EngineConfig(), seed=0, memory=MorphogenicMemory(CONFIGURATIONS["procedimentos"]))
        train(engine, [make_task("open:door", seed) for seed in range(30)], vocab)
        turn, pull = vocab.to_id["act:turn"], vocab.to_id["act:pull"]
        self.assertTrue(any(p.actions[-2:] == (turn, pull) for p in engine.mmn.procedures()))
        self.assertEqual(success(engine, [make_task("open:door", s, stream="validation") for s in range(10)], vocab), 1.0)
        self.assertGreater(engine.mmn.costs["shortcut_used"], 0)

    def test_reactivated_rule_is_new_and_linked_to_the_archived_one(self):
        vocab = Vocabulary(0)
        engine = AbstractionEngine(vocab, EngineConfig(), seed=0, memory=MorphogenicMemory(CONFIGURATIONS["reorganizacao"]))
        mmn = engine.mmn
        old = Unit(engine.next_uid, action=1, explicit=False, t=0, p=None)
        engine.next_uid += 1
        mmn.graph.add_record(old, "nova", 0)
        mmn.graph.archive(old.uid, "refutada")
        mmn.recalled[old.uid] = [20, 0]
        consolidation.maybe_reactivate(mmn, old.uid)
        (new,) = engine.units
        self.assertNotEqual(new.uid, old.uid)
        self.assertEqual(new.origin, "reativada")
        links = mmn.graph.neighbors(("regra", old.uid), ("reativa",))
        self.assertEqual([other for _, other in links], [("regra", new.uid)])
        self.assertEqual(mmn.graph.records[old.uid].state, "arquivada")


if __name__ == "__main__":
    unittest.main()
