"""Verifica a ponte sempre ativa (plano 10, v1)."""

from dataclasses import replace
import unittest

import torch

from next_ai.abstraction.baseline import BaselineConfig, TransformerLearner
from next_ai.abstraction.bridge_v1 import MemoryBridge, MemoryBridgeConfig
from next_ai.abstraction.engine import AbstractionEngine, EngineConfig
from next_ai.abstraction.protocol import attempt_with_corrections, decode_action, demonstration
from next_ai.abstraction.transformer import TransformerConfig
from next_ai.abstraction.world import Rules, Vocabulary, sample_tasks

SMALL = replace(BaselineConfig(), model=TransformerConfig(d_model=32, n_layers=1, n_heads=2, ffn_hidden=64),
                batch_size=4, steps_per_experience=1, device="cpu", use_corrections=True)


def engine_with(vocab, mode="completa"):
    net = TransformerLearner(vocab, SMALL, seed=0)
    bridge = MemoryBridge(net, MemoryBridgeConfig(mode=mode, capacity=256, log_every=1))
    return AbstractionEngine(vocab, EngineConfig(fallback="transformer"), seed=0, net=net, bridge=bridge)


def train(engine, tasks, vocab):
    for task in tasks:
        attempt, corrections = attempt_with_corrections(engine, task, vocab, Rules.default())
        engine.learn(attempt, demonstration(task, vocab, Rules.default()), corrections)


class MemoryBridgeTests(unittest.TestCase):
    def setUp(self):
        self.vocab = Vocabulary(0)

    def test_every_decision_goes_through_the_bridge_and_stays_well_formed(self):
        engine = engine_with(self.vocab)
        self.assertIn("ponte-v1-completa", engine.name)
        train(engine, sample_tasks("train", 10, 0), self.vocab)
        engine.bridge.trace = []
        demo = demonstration(sample_tasks("train", 1, 1)[0], self.vocab, Rules.default())
        steps = [end for end in range(1, len(demo) + 1)]
        for end in steps:
            self.assertIsNotNone(decode_action(self.vocab, engine.act(demo[:end])))
        self.assertEqual(len(engine.bridge.trace), len(steps))  # todas as decisões, não só as incertas

    def test_gradients_change_network_weights_and_rule_vectors(self):
        engine = engine_with(self.vocab)
        net_before = {k: v.clone() for k, v in engine.net.model.state_dict().items()}
        train(engine, sample_tasks("train", 8, 0), self.vocab)
        changed = [k for k, v in engine.net.model.state_dict().items() if not torch.equal(v, net_before[k])]
        self.assertTrue(changed)
        self.assertGreater(engine.bridge.stats["passos"], 0)
        self.assertTrue(engine.bridge.vector_log)  # o registro diz que vetores de regra mudaram
        rows = list(engine.bridge.vector_log)
        self.assertTrue(torch.equal(engine.bridge.core.keys.weight[rows].detach().cpu(),
                                    engine.bridge.act_core.keys.weight[rows]))  # cópia de ação sincronizada

    def test_memory_without_content_carries_no_information(self):
        engine = engine_with(self.vocab, "sem_conteudo")
        train(engine, sample_tasks("train", 6, 0), self.vocab)
        scene = engine.perception.walk(demonstration(sample_tasks("train", 1, 2)[0], self.vocab, Rules.default())[:8])[1]
        entries = engine.bridge.entries(engine, scene)
        keys, values, _ = engine.bridge._encode(engine.bridge.act_core, engine.net.act_model.embed, engine, entries)
        self.assertTrue(torch.allclose(values, values[:1].expand_as(values)))  # todas iguais à entrada nula

    def test_shuffled_mode_maps_rules_to_other_vectors(self):
        plain = MemoryBridge(TransformerLearner(self.vocab, SMALL, 0), MemoryBridgeConfig(capacity=64))
        shuffled = MemoryBridge(TransformerLearner(self.vocab, SMALL, 0), MemoryBridgeConfig(mode="embaralhada", capacity=64))
        self.assertNotEqual([plain.row(i) for i in range(20)], [shuffled.row(i) for i in range(20)])

    def test_snapshot_restores_bridge_vectors(self):
        engine = engine_with(self.vocab)
        train(engine, sample_tasks("train", 5, 0), self.vocab)
        state = engine.snapshot()
        weights = engine.bridge.core.query.weight.detach().clone()
        train(engine, sample_tasks("train", 5, 1), self.vocab)
        engine.restore(state)
        self.assertTrue(torch.equal(weights, engine.bridge.core.query.weight.detach()))
        self.assertTrue(torch.equal(weights.cpu(), engine.bridge.act_core.query.weight.detach()))


if __name__ == "__main__":
    unittest.main()
