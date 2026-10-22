"""Aplica a regra de decisão do plano 08 aos registros de experiments/<versão>/runs/mmn/.

Para cada configuração (A a E) e semente, usa o registro mais recente.
"""

import json

from next_ai.abstraction.memory.decision import decide, evaluated, mastered, oscillation, readapt
from next_ai.abstraction.protocol import ROOT
from next_ai.abstraction.world import WORLD_VERSION

LABELS = {"motor": "A", "motor-mmn-ligacoes": "B", "motor-mmn-recuperacao": "C",
          "motor-mmn-reorganizacao": "D", "motor-mmn-procedimentos": "E"}


def load() -> dict:
    runs = {}
    for path in sorted((ROOT / "experiments" / WORLD_VERSION / "runs" / "mmn").glob("*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        label = LABELS.get(record["learner"])
        if label:
            runs.setdefault(label, {})[record["seed"]] = record  # ordem do nome: o mais recente fica
    return runs


def main():
    runs = load()
    print("Config  semente  acerto  retencao  dominadas  E90 regra  oscilacao  avaliadas/decisao  tempo(s)")
    for label in "ABCDE":
        for seed, r in sorted(runs.get(label, {}).items()):
            cost = f"{evaluated(r):.1f}" if "mmn" in r else "-"
            print(f"{label:6}  {seed:7}  {r.get('train_success', 0):.2f}    {r.get('retention', 0):.2f}      "
                  f"{mastered(r):3}        {readapt(r) - 1:5.0f}      {oscillation(r):.3f}      {cost:>8}        "
                  f"{r['duration_s']:.0f}")
    print(json.dumps(decide(runs), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
