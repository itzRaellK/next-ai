"""Verifica o controle com memória consultável (decisões 017 e 025)."""

from dataclasses import replace
import unittest

from next_ai.abstraction.baseline import BaselineConfig
from next_ai.abstraction.protocol import attempt_with_corrections, decode_action, demonstration, run_episode
from next_ai.abstraction.retrieval_baseline import RetrievalConfig, RetrievalMemory, RetrievalTransformerLearner
from next_ai.abstraction.transformer import TransformerConfig
from next_ai.abstraction.world import Rules, Vocabulary, make_task, sample_tasks

SMALL = replace(BaselineConfig(), model=TransformerConfig(d_model=32, n_layers=1, n_heads=2, ffn_hidden=64),
                batch_size=4, steps_per_experience=1, device="cpu", use_corrections=True)


def learner(neighbors=2, memory_size=100):
    return RetrievalTransformerLearner(Vocabulary(0), RetrievalConfig(SMALL, neighbors, memory_size), seed=0)


def experience(model, task, vocab, rules=Rules.default()):
    attempt, corrections = attempt_with_corrections(model, task, vocab, rules)
    demo = demonstration(task, vocab, rules)
    model.learn(attempt, demo, corrections)
    return demo


class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.vocab = Vocabulary(0)
        self.actions = {self.vocab.to_id[f"act:{name}"] for name in ("take", "unlock", "turn", "pull", "lift", "push")}

    def test_most_similar_start_comes_last_and_ties_go_to_the_newest(self):
        memory = RetrievalMemory(48, self.actions, capacity=10)
        demos = [demonstration(make_task(family, 0), self.vocab, Rules.default())
                 for family in ("open:door", "fetch:safe", "open:drawer")]
        for index, demo in enumerate(demos):
            memory.add(demo, index)
        memory.add(list(demos[1]), 3)  # mesma tarefa, chegou depois
        found = memory.search(demos[1], 2)
        self.assertIs(found[-1], memory.items[3][0])
        self.assertEqual(found[0], demos[1])

    def test_ring_buffer_drops_the_oldest(self):
        memory = RetrievalMemory(48, self.actions, capacity=3)
        demos = [demonstration(task, self.vocab, Rules.default()) for task in sample_tasks("train", 5, 0)]
        for index, demo in enumerate(demos):
            memory.add(demo, index)
        self.assertEqual(len(memory), 3)
        self.assertEqual(sorted(item[1] for item in memory.items), [2, 3, 4])
        self.assertEqual(len(memory.search(demos[0], 5)), 3)


class InformationTests(unittest.TestCase):
    def setUp(self):
        self.vocab = Vocabulary(0)

    def test_memory_holds_only_what_was_learned_and_neighbors_come_from_the_past(self):
        model = learner()
        learned = [experience(model, task, self.vocab) for task in sample_tasks("train", 12, 0)]
        external = sample_tasks("train", 5, 0, "external")
        for task in external:  # avaliar não pode acrescentar nada à memória
            run_episode(model, task, self.vocab, Rules.default())
        self.assertEqual([item[0] for item in model.memory.items if item], learned)
        for index, (sequence, start) in enumerate(model.buffer):
            context = sequence[:start]
            self.assertEqual(sequence[start:], learned[index])
            earlier = [token for demo in learned[:index] for token in demo]
            if index == 0:
                self.assertEqual(context, [])
            for demo in learned[index:]:  # nem ela mesma nem as seguintes entram no próprio contexto
                self.assertNotEqual(context[-len(demo):], demo)
            self.assertLessEqual(len(context), len(earlier))

    def test_action_sees_the_retrieved_context_and_stays_well_formed(self):
        model = learner()
        for task in sample_tasks("train", 6, 0):
            experience(model, task, self.vocab)
        demo = demonstration(make_task("fetch:safe", 9, stream="validation"), self.vocab, Rules.default())
        first = next(i for i, token in enumerate(demo) if token in model.memory.actions)  # o começo chega inteiro
        searches = model.costs["searches"]
        for end in range(first, len(demo) + 1):
            self.assertIsNotNone(decode_action(self.vocab, model.act(demo[:end])))
        self.assertGreater(model.costs["context_tokens"], 0)
        self.assertEqual(model.costs["searches"] - searches, 1)  # uma busca por episódio

    def test_retrieved_context_never_pushes_the_episode_out_of_the_window(self):
        """Pior caso: os vizinhos mais longos e a tentativa mais longa ainda cabem no contexto, sem truncar."""
        from next_ai.abstraction.engine import AbstractionEngine, EngineConfig
        explorer = AbstractionEngine(self.vocab, EngineConfig(), seed=0)  # sem treino: erra até o limite de passos
        longest_attempt = longest_demo = 0
        for group in ("train", "chain3", "new_mechanism", "new_combination", "new_pattern"):
            for task in sample_tasks(group, 15, 0, "adaptation"):
                attempt, _ = attempt_with_corrections(explorer, task, self.vocab, Rules.default())
                longest_attempt = max(longest_attempt, len(attempt))
                longest_demo = max(longest_demo, len(demonstration(task, self.vocab, Rules.default())))
        worst = RetrievalConfig().neighbors * longest_demo + longest_attempt + 3  # + a ação corrigida
        self.assertLessEqual(worst, BaselineConfig().model.context_length)

    def test_snapshot_restores_memory_and_behavior(self):
        model = learner()
        for task in sample_tasks("train", 6, 0):
            experience(model, task, self.vocab)
        state = model.snapshot()
        probe = demonstration(make_task("open:box", 3, stream="validation"), self.vocab, Rules.default())[:12]
        before = model.act(probe)
        for task in sample_tasks("train", 6, 1):
            experience(model, task, self.vocab, Rules.default().changed("door-push"))
        model.restore(state)
        self.assertEqual(len(model.memory), 6)
        self.assertEqual(model.act(probe), before)


if __name__ == "__main__":
    unittest.main()
