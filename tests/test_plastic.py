"""Verifica a rede associativa plástica e o predicado dela no motor (plano 11)."""

import unittest

from next_ai.abstraction.engine import AbstractionEngine, EngineConfig
from next_ai.abstraction.plastic import PlasticConfig, PlasticNetwork
from next_ai.abstraction.protocol import attempt_with_corrections, demonstration
from next_ai.abstraction.world import Rules, Vocabulary, sample_tasks

from tests.test_engine import BlindVocabulary


class PlasticNetworkTests(unittest.TestCase):
    def test_one_observation_creates_an_association(self):
        net = PlasticNetwork(PlasticConfig())
        net.observe(1, 2)
        self.assertGreater(net.score(1, 2), max(net.score(1, other) for other in range(3, 20)))

    def test_chained_associations_reach_a_pair_never_seen_together(self):
        net = PlasticNetwork(PlasticConfig())
        net.observe(1, 2)   # 1 é um tipo de 2
        net.observe(2, 3)   # 2 é um tipo de 3
        unseen = net.score(1, 3)
        self.assertGreater(unseen, max(net.score(1, other) for other in range(4, 20)))

    def test_slow_mode_never_writes_fast_weights(self):
        net = PlasticNetwork(PlasticConfig(mode="lenta"))
        net.observe(1, 2, negatives=[5])
        self.assertEqual(abs(net.F).sum(), 0.0)
        self.assertEqual(net.stats["escritas_rapidas"], 0)

    def test_shuffled_mode_stores_the_wrong_partner(self):
        net = PlasticNetwork(PlasticConfig(mode="embaralhada"))
        net.observe(1, 2)
        wrong = int(net._permutation[2])
        self.assertGreater(net.score(1, wrong), net.score(1, 2))

    def test_snapshot_restores_both_weight_sets(self):
        net = PlasticNetwork(PlasticConfig())
        net.observe(1, 2)
        state = net.snapshot()
        before = net.score(1, 2)
        net.observe(1, 7)
        net.restore(state)
        self.assertAlmostEqual(net.score(1, 2), before)


class EnginePredicateTests(unittest.TestCase):
    def train(self, engine, vocab, count=60):
        rules = Rules.default()
        for task in sample_tasks("train", count, 0):
            attempt, corrections = attempt_with_corrections(engine, task, vocab, rules)
            engine.learn(attempt, demonstration(task, vocab, rules), corrections)

    def test_network_is_taught_and_its_table_invalidates_the_cache(self):
        vocab = Vocabulary(0)
        engine = AbstractionEngine(vocab, EngineConfig(), 0, plastic=PlasticNetwork(PlasticConfig()))
        engine.plastic_every = 10
        version = engine.version
        self.train(engine, vocab, 30)
        self.assertGreater(engine.plastic.stats["positivos"], 0)
        self.assertTrue(engine._plastic_table)
        self.assertGreater(engine.version, version)
        self.assertIn("plastica", engine.name)

    def test_never_reads_symbol_names_with_the_network(self):
        engine = AbstractionEngine(BlindVocabulary(0), EngineConfig(), 0, plastic=PlasticNetwork(PlasticConfig()))
        engine.plastic_every = 5
        self.train(engine, Vocabulary(0), 20)

    def test_snapshot_restores_the_network_and_its_table(self):
        vocab = Vocabulary(0)
        engine = AbstractionEngine(vocab, EngineConfig(), 0, plastic=PlasticNetwork(PlasticConfig()))
        engine.plastic_every = 10
        self.train(engine, vocab, 20)
        state = engine.snapshot()
        table = dict(engine._plastic_table)
        self.train(engine, vocab, 20)
        engine.restore(state)
        self.assertEqual(engine._plastic_table, table)

    def test_without_the_network_the_engine_has_no_new_literal(self):
        vocab = Vocabulary(0)
        engine = AbstractionEngine(vocab, EngineConfig(), 0)
        self.train(engine, vocab, 30)
        self.assertFalse(any(literal[0] == "associa" for literal in engine.literal_bit))


if __name__ == "__main__":
    unittest.main()
