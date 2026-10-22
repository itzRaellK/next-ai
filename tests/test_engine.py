"""Verifica o motor de formação de abstrações em casos controlados (plano 04, passo 4)."""

import unittest

from next_ai.abstraction.engine import AbstractionEngine, EngineConfig, Perception, Unit
from next_ai.abstraction.protocol import attempt_with_corrections, decode_action, demonstration, run_episode
from next_ai.abstraction.world import FAMILIES, Rules, Vocabulary, make_task, sample_tasks, solve


def train(engine, tasks, vocab, rules=Rules.default()):
    for task in tasks:
        attempt, corrections = attempt_with_corrections(engine, task, vocab, rules)
        engine.learn(attempt, demonstration(task, vocab, rules), corrections)


def success(engine, tasks, vocab, rules=Rules.default()):
    return sum(run_episode(engine, task, vocab, rules, 2 * len(solve(task, rules)))[1] for task in tasks) / len(tasks)


class BlindVocabulary(Vocabulary):
    """Vocabulário que denuncia qualquer tentativa de ler o nome de um ID."""

    @property
    def to_symbol(self):
        raise AssertionError("o motor não pode traduzir IDs em nomes")

    @to_symbol.setter
    def to_symbol(self, value):
        self._names = value


class PerceptionTests(unittest.TestCase):
    def test_scene_tracks_objects_marks_history_and_reveals(self):
        vocab = Vocabulary(0)
        task = make_task("chain:door>safe", 3)
        demo = demonstration(task, vocab, Rules.default())
        snapshots, final = Perception(vocab).walk(demo)
        roles = dict(task.roles)
        door, key = roles["c0"], roles["key1"]
        self.assertEqual(len(snapshots), len(solve(task)))           # uma cena antes de cada ação
        self.assertNotIn(key, snapshots[0][1].attrs)                  # a chave está dentro da porta
        self.assertEqual(final.parent[key], door)                     # foi revelada ao abrir a porta
        self.assertEqual(len(final.attrs[door]), 2)                   # tipo e padrão, como IDs
        self.assertEqual(final.last[door][0], vocab.to_id["act:pull"])


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.vocab = Vocabulary(0)

    def test_never_reads_symbol_names_while_learning_or_acting(self):
        engine = AbstractionEngine(BlindVocabulary(0), EngineConfig(), seed=0)  # mesmos IDs, sem os nomes
        train(engine, sample_tasks("train", 20, 0), self.vocab)  # o ambiente pode traduzir; o motor, não
        engine.act(self.vocab.encode([("ev:goal_open", "obj:0")]))

    def test_recovers_the_door_procedure_and_solves_new_doors(self):
        engine = AbstractionEngine(self.vocab, EngineConfig(), seed=0)
        train(engine, [make_task("open:door", seed) for seed in range(30)], self.vocab)
        library = "\n".join(engine.describe(self.vocab))
        self.assertRegex(library, r"act:turn\(alvo\) se .*kind:door")
        self.assertRegex(library, r"act:pull\(alvo\) se .*última = act:turn")
        self.assertEqual(success(engine, [make_task("open:door", seed, stream="validation") for seed in range(20)], self.vocab), 1.0)

    def test_equality_relation_transfers_to_patterns_never_seen(self):
        tasks = sample_tasks("train", 400, 0)
        unseen = sample_tasks("new_pattern", 2 * len(FAMILIES["new_pattern"]), 0, "validation")
        full = AbstractionEngine(self.vocab, EngineConfig(), seed=0)
        train(full, tasks, self.vocab)
        ablated = AbstractionEngine(self.vocab, EngineConfig(relations=False), seed=0)
        train(ablated, tasks, self.vocab)
        self.assertGreaterEqual(success(full, unseen, self.vocab), 0.8)
        self.assertLess(success(ablated, unseen, self.vocab), success(full, unseen, self.vocab) - 0.2)

    def test_actions_are_always_well_formed(self):
        engine = AbstractionEngine(self.vocab, EngineConfig(), seed=0)
        demo = demonstration(make_task("fetch:safe", 0), self.vocab, Rules.default())
        for end in range(1, len(demo) + 1):
            self.assertIsNotNone(decode_action(self.vocab, engine.act(demo[:end])))

    def test_snapshot_restores_library_and_behavior(self):
        engine = AbstractionEngine(self.vocab, EngineConfig(), seed=0)
        train(engine, sample_tasks("train", 40, 0), self.vocab)
        state = engine.snapshot()
        probe = sample_tasks("train", 10, 0, "validation")
        before = success(engine, probe, self.vocab)
        units = len(engine.units)
        train(engine, sample_tasks("train", 40, 1), self.vocab, Rules.default().changed("door-push"))
        engine.restore(state)
        self.assertEqual(len(engine.units), units)
        self.assertEqual(success(engine, probe, self.vocab), before)

    def test_a_general_unit_absorbs_its_particular_cases(self):
        general = Unit(0, action=1, explicit=False, t=0b011, p=None)
        particular = Unit(1, action=1, explicit=False, t=0b111, p=0b1)
        other_action = Unit(2, action=2, explicit=False, t=0b111, p=None)
        self.assertTrue(AbstractionEngine._subsumes(general, particular))
        self.assertFalse(AbstractionEngine._subsumes(particular, general))
        self.assertFalse(AbstractionEngine._subsumes(general, other_action))


if __name__ == "__main__":
    unittest.main()
