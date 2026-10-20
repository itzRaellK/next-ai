"""Verifica relacoes, informacao ausente e separacao das formulacoes."""

from copy import deepcopy
import unittest

from scripts.prepare_office_data import build_dataset, normalize


class PrepareOfficeDataTests(unittest.TestCase):
    def setUp(self):
        self.seed = {
            "schema_version": 1, "fictional": True, "reference_date": "2026-10-20",
            "people": [
                {"id": "ana", "name": "Ana Silva", "sector": "Atendimento", "tasks": ["solicitar documentos"], "unit": "Almenara"},
                {"id": "carla", "name": "Carla", "sector": None, "tasks": ["receber ligações"], "unit": "Ipatinga"},
                {"id": "jonas", "name": "Jonas", "sector": None, "tasks": ["Solicitar documentos"], "unit": "Governador Valadares"},
            ],
        }
        self.data = build_dataset(self.seed)

    def test_shared_task_preserves_both_people_and_units(self):
        record = next(row for row in self.data["train"] if row["kind"] == "owners" and normalize(row["expected"]["task"]) == "solicitar documentos")
        self.assertEqual({(person["person_id"], person["unit"]) for person in record["expected"]["owners"]}, {("ana", "Almenara"), ("jonas", "Governador Valadares")})
        self.assertIn("Ana Silva (Almenara)", record["answer"])
        self.assertIn("Jonas (Governador Valadares)", record["answer"])

    def test_unit_filter_excludes_other_people(self):
        rows = [row for row in self.data["train"] if row["kind"] == "owners_by_unit" and normalize(row["expected"]["task"]) == "solicitar documentos"]
        almenara = next(row for row in rows if row["expected"]["unit_filter"] == "Almenara")
        self.assertEqual([person["person_id"] for person in almenara["expected"]["owners"]], ["ana"])
        ipatinga = next(row for row in rows if row["expected"]["unit_filter"] == "Ipatinga")
        self.assertFalse(ipatinga["answerable"])
        self.assertEqual(ipatinga["expected"]["owners"], [])

    def test_unknown_sector_is_not_inferred_from_activity(self):
        row = next(row for row in self.data["train"] if row["group_id"] == "sector:carla")
        self.assertIsNone(row["expected"]["sector"])
        self.assertFalse(row["answerable"])

    def test_questions_and_templates_are_disjoint_but_facts_are_known(self):
        previous_questions, previous_templates = set(), set()
        train_groups = {row["group_id"] for row in self.data["train"]}
        for split in ("train", "validation", "test"):
            rows = self.data[split]
            questions = {normalize(row["question"]) for row in rows}
            templates = {row["template_id"] for row in rows}
            self.assertEqual(len(rows), len(questions))
            self.assertFalse(previous_questions & questions)
            self.assertFalse(previous_templates & templates)
            self.assertEqual({row["group_id"] for row in rows}, train_groups)
            previous_questions |= questions
            previous_templates |= templates

    def test_generation_is_deterministic_and_does_not_mutate_seed(self):
        original = deepcopy(self.seed)
        self.assertEqual(self.data, build_dataset(self.seed))
        self.assertEqual(original, self.seed)

    def test_duplicate_identifiers_are_rejected(self):
        self.seed["people"][1]["id"] = "ana"
        with self.assertRaises(ValueError):
            build_dataset(self.seed)

    def test_first_name_is_not_shortened_when_ambiguous(self):
        self.seed["people"][1]["name"] = "Ana Souza"
        rows = build_dataset(self.seed)["train"]
        self.assertFalse(any(row["question"] == "Qual é o setor de Ana?" for row in rows))


if __name__ == "__main__":
    unittest.main()
