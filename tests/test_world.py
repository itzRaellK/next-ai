"""Verifica o mundo sintético do plano 04 antes de qualquer aprendiz existir."""

import unittest

from next_ai.abstraction.world import (
    DEFAULT_OPENING, FAMILIES, GROUPS, NEW_KINDS, RESERVED_LOCK_PAIRS, RESERVED_PAIRS, RESERVED_PATTERNS, SYMBOLS, TRAIN_PATTERNS,
    Obj, Rules, Task, Vocabulary, World, counterfactual, equality_needed, make_task, rollout, sample_tasks, solve,
)


def manual_task(objects, goal):
    return Task("manual", "train", 0, tuple(objects), goal, ())


def patterns_of(task):
    return {obj.pattern for obj in task.objects if obj.pattern is not None}


class FamilyTests(unittest.TestCase):
    def test_train_never_contains_reserved_structure(self):
        for family in FAMILIES["train"]:
            goal, spec = family.split(":")
            chain = tuple(spec.split(">"))
            with self.subTest(family=family):
                self.assertNotEqual(goal, "chain3")
                self.assertFalse(set(chain) & set(NEW_KINDS))
                self.assertNotIn(chain, RESERVED_PAIRS)

    def test_groups_are_nonempty_and_disjoint_except_new_pattern(self):
        for group in GROUPS:
            self.assertTrue(FAMILIES[group])
        structural = [group for group in GROUPS if group not in ("train", "new_pattern", "new_pairing")]  # new_relation incluso
        for group in structural:
            self.assertFalse(set(FAMILIES[group]) & set(FAMILIES["train"]))
        self.assertEqual(FAMILIES["new_pattern"], FAMILIES["train"])
        self.assertLessEqual(set(FAMILIES["new_pairing"]), set(FAMILIES["train"]))

    def test_patterns_follow_the_group(self):
        for group in GROUPS:
            allowed = set(RESERVED_PATTERNS if group == "new_pattern" else TRAIN_PATTERNS)
            for task in sample_tasks(group, 40, seed=3):
                with self.subTest(group=group, family=task.family):
                    self.assertLessEqual(patterns_of(task), allowed)
                    self.assertEqual(task.split, "train" if group == "train" else "reserved")

    def test_lock_patterns_do_not_depend_on_kind_except_reserved_pairs(self):
        locks = {kind: set() for kind in RESERVED_LOCK_PAIRS}
        keys = set()
        for task in sample_tasks("train", 800, seed=4):
            for obj in task.objects:
                if obj.kind in locks:
                    locks[obj.kind].add(obj.pattern)
                elif obj.kind == "key":
                    keys.add(obj.pattern)
        for kind, reserved in RESERVED_LOCK_PAIRS.items():
            self.assertEqual(locks[kind], set(TRAIN_PATTERNS) - set(reserved))
        self.assertEqual(keys, set(TRAIN_PATTERNS))  # padrões reservados em pares continuam treinados
        for task in sample_tasks("new_pairing", 80, seed=4):
            for obj in task.objects:
                if obj.kind in RESERVED_LOCK_PAIRS:
                    self.assertIn(obj.pattern, RESERVED_LOCK_PAIRS[obj.kind])

    def test_equality_is_needed_in_most_key_choices_but_not_everywhere(self):
        tasks = sample_tasks("train", 1500, seed=5)
        cases = [case for task in tasks for case in equality_needed(task)]
        self.assertGreaterEqual(sum(cases) / len(cases), 0.5)
        self.assertGreater(sum(not equality_needed(task) for task in tasks) / len(tasks), 0.2)

    def test_counterfactual_changes_only_which_key_fits(self):
        found = 0
        for task in sample_tasks("train", 300, seed=6):
            twin = counterfactual(task)
            if twin is None:
                continue
            found += 1
            self.assertEqual([(o.kind, o.inside) for o in task.objects], [(o.kind, o.inside) for o in twin.objects])
            self.assertEqual(task.goal, twin.goal)
            changed = [i for i, (a, b) in enumerate(zip(task.objects, twin.objects)) if a.pattern != b.pattern]
            self.assertTrue(changed and all(task.objects[i].kind == "key" for i in changed))
            plans = [solve(task), solve(twin)]
            self.assertTrue(rollout(task, plans[0])[1] and rollout(twin, plans[1])[1])
            used = [{action[2] for action in plan if action[0] == "unlock"} for plan in plans]
            self.assertNotEqual(used[0], used[1])
        self.assertGreater(found, 100)

    def test_family_must_belong_to_group(self):
        with self.assertRaises(ValueError):
            make_task("open:chest", 0, "train")


class LabelTests(unittest.TestCase):
    """Teste de nível 2 (decisão 024): só a igualdade com a etiqueta indica o recipiente certo."""

    def test_label_matches_only_the_container_with_the_gem(self):
        for task in sample_tasks("new_relation", 60, seed=5):
            with self.subTest(family=task.family, seed=task.seed):
                kind = task.family.split(":")[1]
                roles = dict(task.roles)
                label = task.objects[roles["label"]]
                same_kind = [slot for slot, obj in enumerate(task.objects) if obj.kind == kind]
                self.assertGreaterEqual(len(same_kind), 2)
                matching = [slot for slot, obj in enumerate(task.objects) if obj.kind != "label" and obj.pattern == label.pattern]
                self.assertEqual(matching, [roles["target"]])
                self.assertEqual(task.objects[roles["gem"]].inside, roles["target"])
                self.assertEqual(len(solve(task)), len(DEFAULT_OPENING[kind]) + 1)

    def test_labels_cannot_be_taken_or_opened(self):
        task = make_task("label:box", 0, "new_relation")
        world = World(task)
        world.reset()
        label = dict(task.roles)["label"]
        self.assertEqual(world.step(("take", label))[-1], ("ev:fail",))
        self.assertEqual(world.step(("lift", label))[-1], ("ev:fail",))


class GenerationTests(unittest.TestCase):
    def test_generation_is_deterministic(self):
        self.assertEqual(sample_tasks("train", 30, seed=7), sample_tasks("train", 30, seed=7))
        self.assertNotEqual(sample_tasks("train", 30, seed=7), sample_tasks("train", 30, seed=8))

    def test_every_family_is_solvable_and_plan_succeeds(self):
        for group in GROUPS:
            for family in FAMILIES[group]:
                for seed in range(2):
                    task = make_task(family, seed, group)
                    with self.subTest(group=group, family=family, seed=seed):
                        plan = solve(task)
                        self.assertIsNotNone(plan)
                        _, success = rollout(task, plan)
                        self.assertTrue(success)

    def test_goal_matches_roles_and_slots_are_shuffled(self):
        firsts = set()
        for task in sample_tasks("train", 40, seed=1):
            roles = dict(task.roles)
            expected = roles["gem"] if task.goal[0] == "hold" else roles[max(r for r in roles if r.startswith("c"))]
            self.assertEqual(task.goal[1], expected)
            firsts.add(roles["c0"])
        self.assertGreater(len(firsts), 1)


class MechanicsTests(unittest.TestCase):
    def test_wrong_order_fails_and_resets_progress(self):
        world = World(manual_task([Obj("door", 1)], ("open", 0)))
        self.assertEqual(world.step(("pull", 0))[-1], ("ev:fail",))
        self.assertEqual(world.step(("turn", 0))[-1], ("ev:ok",))
        self.assertEqual(world.step(("lift", 0))[-1], ("ev:fail",))
        self.assertEqual(world.step(("pull", 0))[-1], ("ev:fail",))  # progresso reiniciado
        world.step(("turn", 0))
        events = world.step(("pull", 0))
        self.assertIn(("ev:opened", "obj:0"), events)
        self.assertTrue(world.success)

    def test_key_works_by_matching_pattern_only(self):
        task = manual_task([Obj("cabinet", 4), Obj("key", 5), Obj("key", 4)], ("open", 0))
        world = World(task)
        world.step(("take", 1))
        self.assertEqual(world.step(("unlock", 0, 1))[-1], ("ev:fail",))
        self.assertEqual(world.step(("unlock", 0, 2))[-1], ("ev:fail",))  # chave não segurada
        world.step(("take", 2))
        self.assertEqual(world.step(("unlock", 0, 2))[-1], ("ev:ok",))
        world.step(("pull", 0))
        self.assertTrue(world.success)

    def test_contents_are_hidden_until_opened(self):
        task = manual_task([Obj("box", 2), Obj("gem", None, 0)], ("hold", 1))
        world = World(task)
        start = world.reset()
        self.assertNotIn(("ev:see", "obj:1", "kind:gem", "pattern:none"), start)
        self.assertEqual(world.step(("take", 1))[-1], ("ev:fail",))
        self.assertIn(("ev:see", "obj:1", "kind:gem", "pattern:none"), world.step(("lift", 0)))
        self.assertEqual(world.step(("take", 1))[-2:], [("ev:held", "obj:1"), ("ev:success",)])

    def test_unknown_actions_are_rejected_and_steps_are_limited(self):
        world = World(manual_task([Obj("door", 1)], ("open", 0)), max_steps=2)
        with self.assertRaises(ValueError):
            world.step(("kick", 0))
        with self.assertRaises(ValueError):
            world.step(("turn", 99))
        world.step(("pull", 0))
        self.assertEqual(world.step(("pull", 0))[-1], ("ev:timeout",))
        with self.assertRaises(RuntimeError):
            world.step(("turn", 0))

    def test_rule_change_breaks_old_plan_and_new_plan_exists(self):
        task = make_task("open:door", 0)
        plan = solve(task)
        changed = Rules.default().changed("door-push")
        self.assertFalse(rollout(task, plan, changed)[1])
        new_plan = solve(task, changed)
        self.assertTrue(rollout(task, new_plan, changed)[1])
        self.assertIn("push", {action[0] for action in new_plan})


class VocabularyTests(unittest.TestCase):
    def test_ids_are_a_shuffled_bijection(self):
        vocab = Vocabulary(seed=0)
        self.assertEqual(sorted(vocab.to_id.values()), list(range(len(SYMBOLS))))
        self.assertNotEqual([vocab.to_id[s] for s in SYMBOLS], list(range(len(SYMBOLS))))
        self.assertNotEqual(Vocabulary(seed=0).to_id, Vocabulary(seed=1).to_id)

    def test_every_emitted_symbol_round_trips(self):
        vocab = Vocabulary(seed=0)
        for group in GROUPS:
            for task in sample_tasks(group, 10, seed=2):
                events, _ = rollout(task, solve(task))
                symbols = [symbol for event in events for symbol in event]
                self.assertEqual(vocab.decode(vocab.encode(events)), symbols)


if __name__ == "__main__":
    unittest.main()
