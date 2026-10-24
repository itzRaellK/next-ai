"""Verifica o núcleo de decisão conjunta (plano 11, fase 2)."""

import unittest

from next_ai.abstraction.baseline import BaselineConfig, TransformerLearner
from next_ai.abstraction.core import CoreConfig, UnifiedCore
from next_ai.abstraction.engine import AbstractionEngine, EngineConfig
from next_ai.abstraction.plastic import PlasticConfig, PlasticNetwork
from next_ai.abstraction.protocol import attempt_with_corrections, decode_action, demonstration
from next_ai.abstraction.world import Rules, Vocabulary, make_task, sample_tasks

from tests.test_engine import BlindVocabulary
from tests.test_transformer import TINY


def build(vocab, sources=("rede", "regras", "plastica")):
    net = TransformerLearner(vocab, BaselineConfig(model=TINY, batch_size=4, steps_per_experience=1, device="cpu",
                                                  use_corrections=True), seed=0)
    plastic = PlasticNetwork(PlasticConfig(vocab_size=vocab.size)) if "plastica" in sources else None
    engine = AbstractionEngine(vocab, EngineConfig(fallback="transformer"), 0, net, plastic=plastic)
    return UnifiedCore(engine, CoreConfig(sources=sources))


def train(core, vocab, count):
    rules = Rules.default()
    for task in sample_tasks("train", count, 0):
        attempt, corrections = attempt_with_corrections(core, task, vocab, rules)
        core.learn(attempt, demonstration(task, vocab, rules), corrections)


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.vocab = Vocabulary(0)

    def test_decisions_are_well_formed_and_explained(self):
        core = build(self.vocab)
        core.recording = True
        demo = demonstration(make_task("fetch:safe", 0), self.vocab, Rules.default())
        for end in (6, 12, len(demo)):
            self.assertIsNotNone(decode_action(self.vocab, core.act(demo[:end])))
        entry = core.trace[-1]
        self.assertEqual(set(entry["contribuicao"]), {"rede", "regras", "plastica"})
        self.assertIn("sozinha", entry)

    def test_combination_weights_learn_from_teacher_corrections(self):
        core = build(self.vocab)
        before = core.w.copy()
        train(core, self.vocab, 15)
        self.assertGreater(core.stats["atualizacoes"], 0)
        self.assertFalse((core.w == before).all())

    def test_ablation_removes_the_source_from_the_combination(self):
        core = build(self.vocab, ("rede", "regras"))
        self.assertEqual(core.name, "nucleo-sem-plastica")
        train(core, self.vocab, 10)
        self.assertEqual(core.weights()["plastica"], 0.0)

    def test_net_branches_do_not_disturb_its_cache(self):
        core = build(self.vocab)
        demo = demonstration(make_task("open:safe", 1), self.vocab, Rules.default())
        first = core._net_logp(demo[:10])
        second = core._net_logp(demo[:10])
        self.assertEqual(first, second)

    def test_never_reads_symbol_names(self):
        blind = BlindVocabulary(0)
        net = TransformerLearner(blind, BaselineConfig(model=TINY, batch_size=4, steps_per_experience=1, device="cpu"), 0)
        engine = AbstractionEngine(blind, EngineConfig(fallback="transformer"), 0, net,
                                   plastic=PlasticNetwork(PlasticConfig(vocab_size=blind.size)))
        train(UnifiedCore(engine), self.vocab, 8)

    def test_snapshot_restores_weights(self):
        core = build(self.vocab)
        train(core, self.vocab, 6)
        state = core.snapshot()
        weights = core.w.copy()
        train(core, self.vocab, 6)
        core.restore(state)
        self.assertTrue((core.w == weights).all())


if __name__ == "__main__":
    unittest.main()
