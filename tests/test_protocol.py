"""Verifica o protocolo e a regra de decisão com aprendizes de teste.

Os aprendizes daqui não competem no experimento: o aleatório não aprende, e o
escrito à mão conhece o formato do mundo. Servem só para provar que as fases,
as medições e a decisão funcionam.
"""

import copy
import random
import unittest

from next_ai.abstraction.protocol import (
    DIAGNOSTIC_GROUPS, RESERVED_GROUPS, DecisionRule, ProtocolConfig, decide, decode_action, external_tasks, run_protocol,
)
from next_ai.abstraction.protocol import attempt_with_corrections
from next_ai.abstraction.world import FAMILIES, Rules, Vocabulary, World, action_event, make_task, sample_tasks, solve, solve_from


SMALL = ProtocolConfig(train_experiences=30, checkpoint_every=15, eval_tasks_per_family=3, shots=(0, 1, 2, 4))


class RandomLearner:
    def __init__(self, seed, vocab):
        self.rng, self.vocab = random.Random(seed), vocab

    def act(self, observed):
        name = self.rng.choice(["take", "turn", "pull", "lift", "push"])
        return [self.vocab.to_id[f"act:{name}"], self.vocab.to_id[f"obj:{self.rng.randrange(8)}"]]

    def learn(self, attempt, demonstration, corrections=()):
        pass

    def snapshot(self):
        return self.rng.getstate()

    def restore(self, state):
        self.rng.setstate(state)


class RuleLearner:
    """Aprende, pelas demonstrações, a sequência que abre cada tipo de recipiente."""

    def __init__(self, vocab):
        self.vocab = vocab
        self.sequences = {}

    def _events(self, ids):
        events = []
        for symbol in self.vocab.decode(ids):
            if symbol.startswith(("ev:", "act:")):
                events.append([symbol])
            else:
                events[-1].append(symbol)
        return events

    def learn(self, attempt, demonstration, corrections=()):
        kinds, applied = {}, {}
        for event in self._events(demonstration):
            if event[0] == "ev:see":
                kinds[event[1]] = event[2]
            elif event[0].startswith("act:") and event[0] != "act:take":
                applied.setdefault(event[1], []).append(event[0])
            elif event[0] == "ev:opened":
                self.sequences[kinds[event[1]]] = applied[event[1]]

    def act(self, observed):
        seen, opened, held, progress, goal, last = {}, set(), set(), {}, None, None
        for event in self._events(observed):
            kind = event[0]
            if kind.startswith("ev:goal"):
                goal = (kind, event[1])
            elif kind == "ev:see":
                seen[event[1]] = (event[2], event[3])
            elif kind.startswith("act:"):
                last = event[1]
            elif kind == "ev:ok":
                progress[last] = progress.get(last, 0) + 1
            elif kind == "ev:fail" and last:
                progress[last] = 0
            elif kind == "ev:opened":
                opened.add(event[1])
            elif kind == "ev:held":
                held.add(event[1])
        ids = self.vocab.to_id
        if goal[0] == "ev:goal_hold" and goal[1] in seen:
            return [ids["act:take"], ids[goal[1]]]
        for obj, (kind, pattern) in seen.items():  # pega chaves de recipientes que sabe abrir
            if kind == "kind:key" and obj not in held and any(
                    p == pattern and o not in opened and "act:unlock" in self.sequences.get(k, [])
                    for o, (k, p) in seen.items()):
                return [ids["act:take"], ids[obj]]
        targets = [goal[1]] if goal[0] == "ev:goal_open" else [o for o in seen if o not in opened]
        for obj in targets:
            kind, pattern = seen[obj]
            sequence = self.sequences.get(kind)
            if not sequence:
                continue
            step = sequence[progress.get(obj, 0)]
            if step != "act:unlock":
                return [ids[step], ids[obj]]
            key = next((k for k in held if seen[k] == ("kind:key", pattern)), None)
            if key:
                return [ids[step], ids[obj], ids[key]]
        return [ids["act:turn"], ids["obj:0"]]

    def snapshot(self):
        return copy.deepcopy(self.sequences)

    def restore(self, state):
        self.sequences = copy.deepcopy(state)


class ProtocolTests(unittest.TestCase):
    def setUp(self):
        self.vocab = Vocabulary(SMALL.vocab_seed)

    def test_decode_action_rejects_malformed_output(self):
        ids = self.vocab.to_id
        self.assertEqual(decode_action(self.vocab, [ids["act:turn"], ids["obj:2"]]), ("turn", 2))
        for bad in ([], [ids["obj:2"], ids["act:turn"]], [ids["act:turn"]], [999, 1], "x"):
            self.assertIsNone(decode_action(self.vocab, bad))

    def test_corrections_are_the_teacher_action_in_each_visited_state(self):
        task = make_task("chain:door>safe", 0)
        attempt, corrections = attempt_with_corrections(RandomLearner(0, self.vocab), task, self.vocab, Rules.default())
        self.assertGreater(len(corrections), 1)
        self.assertEqual(corrections[0][1], self.vocab.encode([action_event(solve(task)[0])]))
        # Reexecuta a tentativa: em cada posição corrigida, a correção é o 1º passo do plano dali.
        world = World(task)
        events = world.reset()
        for position, action in corrections:
            self.assertEqual(len(self.vocab.encode(events)), position)
            self.assertEqual(action, self.vocab.encode([action_event(solve_from(world)[0])]))
            chosen = decode_action(self.vocab, attempt[position:position + 3])
            if chosen is None or chosen[0] != "unlock":
                chosen = decode_action(self.vocab, attempt[position:position + 2])
            events += world.step(chosen) if chosen else world.fail_step()

    def test_external_tasks_never_appear_in_training_streams(self):
        external = {t.objects + (t.goal,) for f in FAMILIES["chain3"] for t in external_tasks(SMALL, "chain3", [f][0])}
        for stream in ("train", "validation", "adaptation"):
            tasks = sample_tasks("chain3", 200, seed=0, stream=stream)
            self.assertTrue(all(task.stream == stream for task in tasks))
            self.assertFalse(external & {t.objects + (t.goal,) for t in tasks})

    def test_random_learner_never_masters_anything(self):
        record = run_protocol(lambda seed: RandomLearner(seed, self.vocab), "random", 0, SMALL)
        self.assertEqual(record["status"], "ok")
        self.assertLess(record["train_success"], 0.2)
        self.assertTrue(all(entry["e90"] is None for entry in record["few_shot"].values()))
        self.assertGreater(record["experiences"], SMALL.train_experiences)
        self.assertGreater(record["peak_ram_bytes"], 0)
        self.assertGreater(record["machine"]["cpu_count"], 0)  # tempos só se comparam na mesma máquina
        self.assertGreater(record["teacher_queries"], 0)  # cada passo da tentativa recebe uma correção

    def test_rule_learner_shows_few_shot_learning_and_readaptation(self):
        record = run_protocol(lambda seed: RuleLearner(self.vocab), "rules", 0, SMALL)
        self.assertEqual(record["status"], "ok")
        self.assertGreaterEqual(record["train_success"], 0.9)
        shots = {key: entry["e90"] for key, entry in record["few_shot"].items()}
        self.assertEqual(shots["new_combination/chain:drawer>safe"], 0)  # combinação nova de peças conhecidas
        self.assertEqual(shots["new_pattern/chain:box>safe"], 0)         # padrões novos: relação, não pares
        self.assertEqual(shots["new_pairing/chain:box>safe"], 0)
        self.assertGreater(shots["new_mechanism/open:chest"], 0)          # mecanismo novo exige demonstração
        self.assertIsNotNone(shots["new_mechanism/open:chest"])
        # Nenhum grupo pode sobrescrever outro que usa os mesmos nomes de família.
        expected = sum(len(FAMILIES[group]) for group in RESERVED_GROUPS + DIAGNOSTIC_GROUPS)
        self.assertEqual(len(record["few_shot"]), expected)
        self.assertGreater(record["rule_change"]["e90"], 0)
        self.assertGreaterEqual(record["retention"], 0.9)

    def test_budget_violation_marks_the_run(self):
        record = run_protocol(lambda seed: RuleLearner(self.vocab), "rules", 0,
                              ProtocolConfig(train_experiences=30, time_limit_s=0.0))
        self.assertTrue(record["status"].startswith("orcamento excedido"))


class CodeVersionTests(unittest.TestCase):
    def test_results_and_documents_do_not_mark_the_code_as_modified(self):
        from next_ai.abstraction.protocol import ROOT, code_version
        probe = ROOT / "experiments" / "_detector_de_alteracoes.tmp"
        probe.write_text("resultado de teste", encoding="utf-8")
        try:
            version = code_version()
        finally:
            probe.unlink()
        self.assertFalse(any("_detector_de_alteracoes" in line for line in version["dirty_files"]))
        self.assertIn("commit", version)


def fake_record(seed, e90, duration=10.0, retention=0.95, train=0.95, status="ok"):
    few_shot = {f"{group}:{index}": {"group": group, "e90": e90} for group in RESERVED_GROUPS for index in range(3)}
    return {"seed": seed, "status": status, "train_success": train, "retention": retention,
            "duration_s": duration, "few_shot": few_shot, "protocol": {"shots": [0, 1, 2, 4, 8, 16, 32, 64]}}


class DecisionTests(unittest.TestCase):
    def runs(self, e90, **kwargs):
        # Pequena variação entre sementes, para o intervalo não ser degenerado.
        return [fake_record(seed, e90 + seed % 2, **kwargs) for seed in range(5)]

    def test_large_cheap_advantage_is_confirmed(self):
        self.assertEqual(decide(self.runs(30), self.runs(4))["verdict"], "confirmada")

    def test_no_advantage_is_refuted(self):
        self.assertEqual(decide(self.runs(8), self.runs(8))["verdict"], "refutada")

    def test_marginal_advantage_is_refuted(self):
        self.assertEqual(decide(self.runs(10), self.runs(8))["verdict"], "refutada")

    def test_expensive_advantage_is_not_a_victory(self):
        result = decide(self.runs(30), self.runs(4, duration=50.0))
        self.assertEqual(result["verdict"], "inconclusiva")
        self.assertIn("custo", result["reasons"][0])

    def test_advantage_with_forgetting_is_refuted(self):
        self.assertEqual(decide(self.runs(30), self.runs(4, retention=0.7))["verdict"], "refutada")

    def test_invalid_comparisons_are_rejected(self):
        self.assertEqual(decide(self.runs(30)[:3], self.runs(4))["verdict"], "invalido")
        self.assertEqual(decide(self.runs(30, train=0.5), self.runs(4))["verdict"], "invalido")
        self.assertEqual(decide(self.runs(30), self.runs(4, status="orcamento excedido: tempo"))["verdict"], "invalido")

    def test_unpaired_seeds_are_rejected_and_reach_is_reported(self):
        shifted = [fake_record(seed + 10, 4) for seed in range(5)]
        self.assertEqual(decide(self.runs(30), shifted)["verdict"], "invalido")
        reached = decide(self.runs(30), self.runs(4))["groups"]["chain3"]["reached"]
        self.assertEqual(reached, {"referencia": 1.0, "dinamico": 1.0})
        never = [fake_record(seed, None) for seed in range(5)]
        self.assertEqual(decide(never, self.runs(4))["groups"]["chain3"]["reached"]["referencia"], 0.0)

    def test_rule_thresholds_are_the_registered_ones(self):
        rule = DecisionRule()
        self.assertEqual((rule.min_seeds, rule.efficiency_ratio, rule.min_groups, rule.max_cost_ratio,
                          rule.retention_tolerance, rule.baseline_mastery), (5, 0.5, 3, 2.0, 0.05, 0.9))


if __name__ == "__main__":
    unittest.main()
