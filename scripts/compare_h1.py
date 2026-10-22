"""Resume a comparação de H1 de uma máquina e aplica a regra de decisão registrada.

Para cada aprendiz e semente, usa o registro mais recente de
experiments/<versão>/runs/h1-<máquina>/. A regra é `protocol.decide`, sem
alterações: o motor (isolado e acoplado) contra cada referência (Transformer e
Transformer com memória). Com --outra, compara também com outra máquina: a
qualidade deve coincidir (no motor isolado, exatamente) e os tempos dão o benchmark.
"""

import argparse
import json
import math

from next_ai.abstraction.protocol import RESERVED_GROUPS, ROOT, decide
from next_ai.abstraction.world import WORLD_VERSION

ORDER = ("transformer-fixo", "transformer-memoria", "motor", "motor-transformer")


def load(machine: str, quick: bool = False) -> dict:
    runs = {}
    folder = ROOT / "experiments" / WORLD_VERSION / "runs" / f"h1-{machine}" / ("quick" if quick else "")
    for path in sorted(folder.glob("*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        if "learner" in record and "seed" in record:
            runs.setdefault(record["learner"], {})[record["seed"]] = record
    return runs


def mastered(record: dict) -> int:
    return sum(e["e90"] is not None for e in record.get("few_shot", {}).values() if e["group"] in RESERVED_GROUPS)


def mean(values):
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else float("nan")


def table(runs: dict) -> None:
    print(f"{'aprendiz':20} {'sem':>3} {'estado':10} {'acerto':>6} {'reten':>6} {'domin':>5} {'E90 regra':>9} "
          f"{'exper':>6} {'correções':>9} {'min':>6}")
    for learner in ORDER:
        for seed, r in sorted(runs.get(learner, {}).items()):
            print(f"{learner:20} {seed:3} {r['status'][:10]:10} {r.get('train_success', math.nan):6.2f} "
                  f"{r.get('retention', math.nan):6.2f} {mastered(r):5} {str(r.get('rule_change', {}).get('e90')):>9} "
                  f"{r['experiences']:6} {r['teacher_queries']:9} {r['duration_s'] / 60:6.1f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--maquina", required=True)
    parser.add_argument("--outra", help="outra máquina, para o benchmark")
    parser.add_argument("--rapido", action="store_true", help="registros do protocolo reduzido (só benchmark)")
    args = parser.parse_args()
    runs = load(args.maquina, args.rapido)
    table(runs)
    print("\nProtocolo reduzido: só benchmark; a regra de H1 não se aplica." if args.rapido
          else "\nRegra de decisão de H1 (protocol.decide):")
    for dynamic in ("motor", "motor-transformer"):
        for baseline in ("transformer-fixo", "transformer-memoria"):
            if dynamic in runs and baseline in runs and not args.rapido:
                result = decide(list(runs[baseline].values()), list(runs[dynamic].values()))
                groups = {g: (round(v["ratio"], 3), v["outcome"]) for g, v in result.get("groups", {}).items()}
                print(f"  {dynamic} contra {baseline}: {result['verdict']}  {result.get('reasons', '')}  {groups}")
    if args.outra:
        other = load(args.outra, args.rapido)
        print(f"\nBenchmark: tempo médio por execução (min), {args.maquina} x {args.outra}")
        for learner in ORDER:
            a, b = runs.get(learner, {}), other.get(learner, {})
            common = sorted(set(a) & set(b))
            if not common:
                continue
            same = sum(all(a[s].get(k) == b[s].get(k) for k in ("train_success", "few_shot", "retention")) for s in common)
            ta, tb = mean(a[s]["duration_s"] for s in common) / 60, mean(b[s]["duration_s"] for s in common) / 60
            print(f"  {learner:20} {ta:6.1f} x {tb:6.1f}  (razão {ta / tb:.2f}); qualidade idêntica em {same} de {len(common)} sementes")


if __name__ == "__main__":
    main()
