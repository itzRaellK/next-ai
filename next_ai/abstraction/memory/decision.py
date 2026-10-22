"""Regra de decisão das hipóteses M1 a M3 da MMN (plano 08, etapa 6).

Registrada em 22/10/2026, antes de qualquer execução da comparação. Não alterar
depois que existirem resultados; uma mudança vira emenda registrada no plano 08.

Configurações: A (motor atual), B (ligações), C (recuperação), D (reorganização),
E (procedimentos). Todas com o protocolo registrado do plano 04, 5 sementes, na
mesma máquina e nas mesmas condições de carga.
"""

from dataclasses import dataclass
import math

from next_ai.abstraction.protocol import RESERVED_GROUPS

IDENTITY_KEYS = ("curve", "train_success", "counterfactual", "few_shot", "rule_change", "retention")


@dataclass(frozen=True)
class MemoryDecisionRule:
    seeds: tuple = (0, 1, 2, 3, 4)
    min_wins: int = 4                 # sementes em que a variante precisa superar a comparada
    min_gain: float = 0.02            # ganho médio mínimo na medida principal
    mastery_slack: int = 1            # famílias reservadas dominadas que podem faltar, por semente
    readapt_slack: float = 1.5        # D/C na média geométrica de (E90 da mudança de regra + 1)
    max_cost_ratio: float = 2.0       # tempo médio contra A
    procedure_cost: float = 0.7       # E: regras avaliadas por decisão, no máximo 70% das de D
    procedure_tolerance: float = 0.02  # E: perda média tolerada em acerto e retenção
    procedure_failure: float = 0.05


def mastered(record: dict) -> int:
    return sum(entry["e90"] is not None for entry in record["few_shot"].values() if entry["group"] in RESERVED_GROUPS)


def readapt(record: dict) -> float:
    e90 = record["rule_change"].get("e90")
    return (2 * max(record["protocol"]["shots"]) if e90 is None else e90) + 1


def oscillation(record: dict) -> float:
    """Medida secundária de instabilidade: variação média entre pontos seguidos da validação."""
    values = [record["curve"][key] for key in sorted(record["curve"], key=int)]
    return sum(abs(b - a) for a, b in zip(values, values[1:])) / max(len(values) - 1, 1)


def evaluated(record: dict) -> float:
    return record["mmn"]["costs"]["evaluated_per_decision"]


def _mean(values) -> float:
    values = list(values)
    return sum(values) / len(values)


def _geomean(values) -> float:
    values = list(values)
    return math.exp(sum(math.log(v) for v in values) / len(values))


def validate(runs: dict, rule: MemoryDecisionRule = MemoryDecisionRule()) -> list[str]:
    """runs: configuração -> {semente: registro}. Devolve os motivos de invalidez."""
    reasons = []
    machines, protocols = set(), set()
    for label in "ABCDE":
        records = runs.get(label, {})
        if set(records) != set(rule.seeds):
            reasons.append(f"{label}: sementes {sorted(records)} em vez de {list(rule.seeds)}")
        for record in records.values():
            if record["status"] != "ok":
                reasons.append(f"{label}/s{record['seed']}: {record['status']}")
            machines.add(record["machine"]["host"])
            protocols.add(repr(sorted(record["protocol"].items())))
    if len(machines) > 1 or len(protocols) > 1:
        reasons.append("máquinas ou protocolos diferentes entre as execuções")
    for seed in rule.seeds:
        a, b = runs.get("A", {}).get(seed), runs.get("B", {}).get(seed)
        if a and b and any(a.get(key) != b.get(key) for key in IDENTITY_KEYS):
            reasons.append(f"B difere de A na semente {seed}: defeito da camada de registro")
    return reasons


def _compare(x: dict, y: dict, a: dict, rule: MemoryDecisionRule, readaptation: bool) -> dict:
    seeds = rule.seeds
    gains = [x[s]["retention"] - y[s]["retention"] for s in seeds]
    wins = sum(g > 0 for g in gains)
    mastery_ok = [mastered(x[s]) >= mastered(y[s]) - rule.mastery_slack for s in seeds]
    cost = _mean(x[s]["duration_s"] for s in seeds) / _mean(a[s]["duration_s"] for s in seeds)
    ratio = _geomean(readapt(x[s]) for s in seeds) / _geomean(readapt(y[s]) for s in seeds)
    summary = {"retention_gain": _mean(gains), "wins": wins, "mastery_ok": sum(mastery_ok), "cost_vs_A": cost,
               "readapt_ratio": ratio, "oscillation": (_mean(oscillation(x[s]) for s in seeds),
                                                       _mean(oscillation(y[s]) for s in seeds))}
    if _mean(gains) <= 0 or len(seeds) - sum(mastery_ok) >= 2:
        return {"verdict": "refutada", **summary}
    if (wins >= rule.min_wins and _mean(gains) >= rule.min_gain and all(mastery_ok) and cost <= rule.max_cost_ratio
            and (not readaptation or ratio <= rule.readapt_slack)):
        return {"verdict": "apoiada", **summary}
    return {"verdict": "inconclusiva", **summary}


def decide(runs: dict, rule: MemoryDecisionRule = MemoryDecisionRule()) -> dict:
    reasons = validate(runs, rule)
    if reasons:
        return {"verdict": "invalido", "reasons": reasons}
    A, C, D, E = (runs[label] for label in "ACDE")
    result = {"M1": _compare(C, A, A, rule, readaptation=False), "M2": _compare(D, C, A, rule, readaptation=True)}
    seeds = rule.seeds
    ratios = [evaluated(E[s]) / evaluated(D[s]) for s in seeds]
    accuracy = _mean(D[s]["train_success"] - E[s]["train_success"] for s in seeds)
    retention = _mean(D[s]["retention"] - E[s]["retention"] for s in seeds)
    mastery_ok = sum(mastered(E[s]) >= mastered(D[s]) - rule.mastery_slack for s in seeds)
    summary = {"cost_ratio": _mean(ratios), "accuracy_loss": accuracy, "retention_loss": retention,
               "mastery_ok": mastery_ok}
    if _mean(ratios) >= 1 or accuracy > rule.procedure_failure or retention > rule.procedure_failure:
        result["M3"] = {"verdict": "refutada", **summary}
    elif (sum(r <= rule.procedure_cost for r in ratios) >= rule.min_wins and accuracy <= rule.procedure_tolerance
          and retention <= rule.procedure_tolerance and mastery_ok == len(seeds)):
        result["M3"] = {"verdict": "apoiada", **summary}
    else:
        result["M3"] = {"verdict": "inconclusiva", **summary}
    return result
