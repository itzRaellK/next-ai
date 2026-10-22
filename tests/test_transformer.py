"""Verifica a referência com unidades fixas antes do treino real."""

from dataclasses import replace
import math
import unittest

import torch

from next_ai.abstraction.baseline import BaselineConfig, TransformerLearner
from next_ai.abstraction.protocol import decode_action, demonstration
from next_ai.abstraction.transformer import IGNORE_INDEX, Transformer, TransformerConfig, parameter_breakdown
from next_ai.abstraction.world import SYMBOLS, Rules, Vocabulary, make_task


TINY = TransformerConfig(vocab_size=len(SYMBOLS), context_length=128, d_model=32, n_layers=2, n_heads=4, ffn_hidden=64)


class TransformerTests(unittest.TestCase):
    def setUp(self):
        torch.manual_seed(0)
        self.model = Transformer(TINY)

    def test_shape_and_context_limit(self):
        logits, loss = self.model(torch.randint(0, TINY.vocab_size, (3, 10)))
        self.assertEqual(logits.shape, (3, 10, TINY.vocab_size))
        self.assertIsNone(loss)
        with self.assertRaisesRegex(ValueError, "excede o contexto"):
            self.model(torch.zeros(1, TINY.context_length + 1, dtype=torch.long))

    def test_future_tokens_do_not_change_past_predictions(self):
        ids = torch.randint(0, TINY.vocab_size, (1, 12))
        changed = ids.clone()
        changed[0, 8:] = (changed[0, 8:] + 1) % TINY.vocab_size
        with torch.no_grad():
            before, after = self.model(ids)[0], self.model(changed)[0]
        torch.testing.assert_close(before[:, :8], after[:, :8])
        self.assertFalse(torch.allclose(before[:, 8:], after[:, 8:]))

    def test_kv_cache_matches_full_recomputation(self):
        ids = torch.randint(0, TINY.vocab_size, (1, 15))
        with torch.no_grad():
            full, _ = self.model(ids)
            first, cache = self.model.extend(ids[:, :6])
            second, cache = self.model.extend(ids[:, 6:7], cache)
            third, _ = self.model.extend(ids[:, 7:], cache)
        torch.testing.assert_close(torch.cat((first, second, third), dim=1), full, rtol=1e-4, atol=1e-5)

    def test_parameter_count_matches_formula(self):
        c = TINY
        per_layer = 2 * c.d_model + 4 * c.d_model ** 2 + 3 * c.d_model * c.ffn_hidden
        expected = c.vocab_size * c.d_model + c.n_layers * per_layer + c.d_model
        self.assertEqual(parameter_breakdown(self.model)["total"], expected)
        self.assertEqual(expected, sum(p.numel() for p in self.model.parameters()))

    def test_initial_loss_is_close_to_uniform_guess_and_gradients_flow(self):
        ids = torch.randint(0, TINY.vocab_size, (4, 20))
        # Rótulos independentes da entrada: com pesos amarrados, a rede começa
        # levemente inclinada a repetir o próprio token.
        labels = torch.randint(0, TINY.vocab_size, (4, 20))
        labels[:, :5] = IGNORE_INDEX
        _, loss = self.model(ids, labels)
        self.assertLess(abs(loss.item() - math.log(TINY.vocab_size)), 0.3)
        loss.backward()
        for name, param in self.model.named_parameters():
            with self.subTest(name=name):
                self.assertTrue(torch.isfinite(param.grad).all())
                self.assertGreater(param.grad.abs().sum().item(), 0)


class LearnerTests(unittest.TestCase):
    def setUp(self):
        self.vocab = Vocabulary(0)
        config = BaselineConfig(model=TINY, batch_size=4, steps_per_experience=1, device="cpu", lr=3e-3)
        self.learner = TransformerLearner(self.vocab, config, seed=0)
        self.task = make_task("open:door", 0)
        self.demo = demonstration(self.task, self.vocab, Rules.default())

    def test_default_network_covers_every_symbol_of_the_world(self):
        learner = TransformerLearner(self.vocab, BaselineConfig(device="cpu"), seed=0)
        self.assertGreaterEqual(learner.model.embed.num_embeddings, self.vocab.size)
        with self.assertRaises(ValueError):
            TransformerLearner(self.vocab, BaselineConfig(model=replace(TINY, vocab_size=self.vocab.size - 1), device="cpu"))

    def test_actions_are_always_well_formed(self):
        observed = self.demo[:6]
        for _ in range(5):
            action = self.learner.act(observed)
            self.assertIsNotNone(decode_action(self.vocab, action))
            observed = observed + action

    def test_memorizes_one_demonstration(self):
        """Sanidade: se nem uma demonstração for decorada, há erro na rede ou na perda."""
        for _ in range(150):
            self.learner.learn([], self.demo)
        world_events = self.vocab.decode(self.demo)
        first_action = world_events.index(next(s for s in world_events if s.startswith("act:")))
        predicted = self.learner.act(self.demo[:first_action])
        self.assertEqual(predicted, self.demo[first_action:first_action + 2])

    def test_corrections_only_train_the_corrected_action(self):
        _, labels = self.learner._batch([([5, 6, 7, 8, 9], 3), [1, 2, 3]])
        self.assertEqual(labels[0].tolist(), [IGNORE_INDEX, IGNORE_INDEX, 8, 9])
        self.assertEqual(labels[1].tolist(), [2, 3, IGNORE_INDEX, IGNORE_INDEX])

    def test_dagger_option_stores_corrections_and_snapshot_keeps_them(self):
        config = BaselineConfig(model=TINY, batch_size=4, steps_per_experience=1, device="cpu", use_corrections=True)
        learner = TransformerLearner(self.vocab, config, seed=0)
        state = learner.snapshot()
        learner.learn(self.demo, self.demo, [(6, self.demo[6:8])])
        self.assertEqual(len(learner.corrections), 1)
        learner.restore(state)
        self.assertEqual(learner.corrections, [])
        self.learner.learn(self.demo, self.demo, [(6, self.demo[6:8])])  # sem a opção, ignora
        self.assertEqual(self.learner.corrections, [])

    def test_act_threads_apply_only_while_acting(self):
        """Agir com 1 thread não pode mudar as threads usadas no resto do processo."""
        previous = torch.get_num_threads()
        torch.set_num_threads(2)
        try:
            self.learner.act(self.demo[:6])
            self.assertEqual(torch.get_num_threads(), 2)
        finally:
            torch.set_num_threads(previous)

    def test_snapshot_restores_behavior(self):
        state = self.learner.snapshot()
        before = self.learner.act(self.demo[:6])
        for _ in range(50):
            self.learner.learn([], self.demo)
        self.learner.restore(state)
        self.assertEqual(self.learner.act(self.demo[:6]), before)
        self.assertEqual(len(self.learner.buffer), 0)


if __name__ == "__main__":
    unittest.main()
