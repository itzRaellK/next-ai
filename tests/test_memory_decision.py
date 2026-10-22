"""Verifica a regra de decisão de M1 a M3 com registros sintéticos (plano 08, etapa 6)."""

import unittest

from next_ai.abstraction.memory.decision import decide


def record(seed, retention, mastered=10, e90=8, train=0.95, duration=60.0, evaluated=None):
    few_shot = {f"chain3/f{i}": {"group": "chain3", "e90": 2 if i < mastered else None} for i in range(12)}
    result = {"seed": seed, "status": "ok", "machine": {"host": "pc"}, "protocol": {"shots": [0, 64]},
              "curve": {"500": 0.8, "1000": 0.9}, "train_success": train, "counterfactual": {}, "few_shot": few_shot,
              "rule_change": {"e90": e90}, "retention": retention, "duration_s": duration}
    if evaluated is not None:
        result["mmn"] = {"costs": {"evaluated_per_decision": evaluated}}
    return result


def runs(c_retention=0.9, b_retention=0.8, e_evaluated=10.0):
    seeds = range(5)
    return {
        "A": {s: record(s, 0.8) for s in seeds},
        "B": {s: record(s, b_retention, evaluated=30.0) for s in seeds},
        "C": {s: record(s, c_retention, evaluated=30.0) for s in seeds},
        "D": {s: record(s, 0.95, evaluated=30.0) for s in seeds},
        "E": {s: record(s, 0.95, evaluated=e_evaluated) for s in seeds},
    }


class DecisionTests(unittest.TestCase):
    def test_clear_gains_are_supported(self):
        result = decide(runs())
        self.assertEqual([result[m]["verdict"] for m in ("M1", "M2", "M3")], ["apoiada", "apoiada", "apoiada"])

    def test_no_gain_refutes_and_cost_without_saving_refutes_m3(self):
        result = decide(runs(c_retention=0.8, e_evaluated=40.0))
        self.assertEqual(result["M1"]["verdict"], "refutada")
        self.assertEqual(result["M3"]["verdict"], "refutada")

    def test_links_layer_that_changes_results_invalidates_everything(self):
        result = decide(runs(b_retention=0.7))
        self.assertEqual(result["verdict"], "invalido")


if __name__ == "__main__":
    unittest.main()
