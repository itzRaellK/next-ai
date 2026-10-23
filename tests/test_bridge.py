"""Verifica a ponte neural v0 (plano 10)."""

from dataclasses import replace
import unittest

import torch

from next_ai.abstraction.baseline import BaselineConfig, TransformerLearner
from next_ai.abstraction.bridge import BridgeConfig, NeuralBridge
from next_ai.abstraction.engine import AbstractionEngine, EngineConfig
from next_ai.abstraction.protocol import attempt_with_corrections, decode_action, demonstration
from next_ai.abstraction.transformer import Transformer, TransformerConfig
from next_ai.abstraction.world import Rules, Vocabulary, sample_tasks

SMALL = replace(BaselineConfig(), model=TransformerConfig(d_model=32, n_layers=1, n_heads=2, ffn_hidden=64),
                batch_size=4, steps_per_experience=1, device="cpu", use_corrections=True)


def coupled(vocab, bridge=True):
    net = TransformerLearner(vocab, SMALL, seed=0)
    ponte = NeuralBridge(SMALL.model.d_model, BridgeConfig(capacity=500), seed=0) if bridge else None
    return AbstractionEngine(vocab, EngineConfig(fallback="transformer"), seed=0, net=net, bridge=ponte)


def train(engine, tasks, vocab):
    for task in tasks:
        attempt, corrections = attempt_with_corrections(engine, task, vocab, Rules.default())
        engine.learn(attempt, demonstration(task, vocab, Rules.default()), corrections)


class BridgeTests(unittest.TestCase):
    def setUp(self):
        self.vocab = Vocabulary(0)

    def test_hidden_state_comes_with_the_same_logits(self):
        model = Transformer(TransformerConfig(d_model=32, n_layers=1, n_heads=2, ffn_hidden=64))
        ids = torch.randint(0, 48, (2, 10))
        hidden, logits = model.hidden_and_logits(ids)
        self.assertEqual(hidden.shape, (2, 10, 32))
        self.assertTrue(torch.allclose(logits, model(ids)[0], atol=1e-6))

    def test_bridge_acts_only_without_a_confident_rule(self):
        engine = coupled(self.vocab)
        calls = []
        original = engine.bridge.decide
        engine.bridge.decide = lambda *a: calls.append(1) or original(*a)
        train(engine, sample_tasks("train", 15, 0), self.vocab)
        decisions = calls.copy()
        confident = [u for u in engine.units if u.confidence() >= engine.config.confidence]
        self.assertTrue(decisions)                     # sem regra confiável no começo: a ponte age
        engine.decide = lambda scene: (confident[0], (confident[0].action, 0)) if confident else (None, None)
        calls.clear()
        if confident:
            engine.act(demonstration(sample_tasks("train", 1, 0)[0], self.vocab, Rules.default())[:6])
            self.assertEqual(calls, [])                # com regra confiável, a ponte nem é chamada

    def test_actions_stay_well_formed_and_bridge_learns(self):
        engine = coupled(self.vocab)
        before = engine.bridge.weights.detach().clone()
        train(engine, sample_tasks("train", 25, 0), self.vocab)
        self.assertGreater(engine.bridge.stats["atualizacoes"], 0)
        self.assertFalse(torch.equal(before, engine.bridge.weights.detach()))
        demo = demonstration(sample_tasks("train", 1, 1)[0], self.vocab, Rules.default())
        for end in range(1, len(demo) + 1):
            self.assertIsNotNone(decode_action(self.vocab, engine.act(demo[:end])))

    def test_shuffle_changes_which_vector_each_rule_uses(self):
        bridge = NeuralBridge(32, BridgeConfig(capacity=50), seed=0)
        plain = [bridge.row(lineage) for lineage in range(20)]
        bridge.shuffle(1)
        self.assertNotEqual(plain, [bridge.row(lineage) for lineage in range(20)])

    def test_snapshot_restores_bridge(self):
        engine = coupled(self.vocab)
        train(engine, sample_tasks("train", 10, 0), self.vocab)
        state = engine.snapshot()
        weights = engine.bridge.weights.detach().clone()
        train(engine, sample_tasks("train", 10, 1), self.vocab)
        engine.restore(state)
        self.assertTrue(torch.equal(weights, engine.bridge.weights.detach()))


if __name__ == "__main__":
    unittest.main()
