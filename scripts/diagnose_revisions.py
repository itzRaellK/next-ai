"""Diagnóstico das revisões que antecedem perdas de competência (plano 08, decisão 024).

Refaz, com a configuração B (só registro, decisões idênticas ao motor), o treino e
a fase de mudança de regra do protocolo, onde a retenção é medida. Depois:

1. lista as linhagens de regras que mudaram na fase (criadas, revisadas,
   generalizadas, absorvidas ou refutadas) e de onde vieram as contradições;
2. intervém: a partir do estado final, desfaz a mudança de uma linhagem por vez
   (volta à versão de antes da fase, ou remove a regra criada nela) e mede quanto
   da retenção volta e quanto do acerto nas portas se perde. Isso separa a causa
   provável de uma simples coincidência no tempo.

O diagnóstico traduz IDs em nomes só para o relatório; o motor nunca os lê.
"""

import argparse
from dataclasses import replace
import json
import random

from next_ai.abstraction.engine import AbstractionEngine, EngineConfig
from next_ai.abstraction.memory import MemoryConfig, MorphogenicMemory
from next_ai.abstraction.protocol import (
    ROOT, ProtocolConfig, _Run, _shots_to_mastery, code_version, counterfactual_score, external_tasks, machine_info,
)
from next_ai.abstraction.world import FAMILIES, RULE_CHANGES, WORLD_VERSION, Rules, Vocabulary, sample_tasks
from next_ai.live import LiveRun


def train_like_protocol(seed: int, config: ProtocolConfig, vocab: Vocabulary):
    """O mesmo caminho de `run_protocol` até o ponto salvo após o treino."""
    random.seed(seed)
    engine = AbstractionEngine(vocab, EngineConfig(), seed, None, MorphogenicMemory(MemoryConfig(seed=seed)))
    run = _Run(engine, config)
    rules = Rules.default()
    validation = sample_tasks("train", 2 * len(FAMILIES["train"]), seed, "validation")
    training = sample_tasks("train", config.train_experiences, seed, "train")
    for index, task in enumerate(training, 1):
        run.experience(task, rules)
        if index % config.checkpoint_every == 0 or index == len(training):
            run.success(validation, rules)
    train_tasks = [task for family in FAMILIES["train"] for task in external_tasks(config, "train", family)]
    run.success(train_tasks, rules)
    counterfactual_score(run, train_tasks, rules)
    return engine, run


def kind_of(vocab, scene, slot) -> str:
    return vocab.to_symbol[scene.attrs[slot][0]].split(":")[1]


def render(engine, vocab, unit) -> str:
    saved = engine.units
    engine.units = [unit]
    try:
        return engine.describe(vocab)[0]
    finally:
        engine.units = saved


def diagnose(seed: int, config: ProtocolConfig, live=None) -> dict:
    vocab = Vocabulary(config.vocab_seed)
    engine, run = train_like_protocol(seed, config, vocab)
    trained = engine.snapshot()
    trained_clock = engine.clock
    before = {unit.lineage: replace(unit, support=list(unit.support)) for unit in engine.units}
    if live:
        live.stage(1)

    changed = Rules.default().changed(config.rule_change)
    kinds = set(RULE_CHANGES[config.rule_change])
    affected = [f for f in FAMILIES["train"] if kinds & set(f.split(":")[1].split(">"))]
    unaffected = [f for f in FAMILIES["train"] if f not in affected]
    keep_tasks = [task for family in unaffected for task in external_tasks(config, "train", family)]
    door_tasks = [task for family in affected for task in external_tasks(config, "train", family)]
    retention_before = run.success(keep_tasks, changed)  # conhecimento que não depende da porta
    engine.restore(trained)
    readapt = _shots_to_mastery(run, "train", affected, changed, seed)
    final = engine.snapshot()
    retention = run.success(keep_tasks, changed)
    graph = engine.mmn.graph
    after = {unit.lineage: unit for unit in engine.units}

    # 1. O que mudou na fase.
    touched = sorted({record.lineage for record in graph.records.values() if record.created_at > trained_clock}
                     | {lineage for lineage in before if lineage not in after or after[lineage].uid != before[lineage].uid})
    events = []
    for lineage in touched:
        versions = graph.versions(lineage)
        start = before[lineage].uid if lineage in before else None
        phase = [r for r in versions if r.created_at > trained_clock or r.uid == start]
        contradictions = {}
        lost_cover = {}
        for record in phase:
            for episode in graph.evidence_of(record.uid, "contradiz")["episodes"]:
                if episode.eid > trained_clock:
                    key = kind_of(vocab, episode.scene, episode.action[1])
                    contradictions[key] = contradictions.get(key, 0) + 1
        if lineage in before:
            for episode in graph.evidence_of(before[lineage].uid, "confirma")["episodes"]:
                if episode.eid <= trained_clock:
                    key = kind_of(vocab, episode.scene, episode.action[1])
                    lost_cover[key] = lost_cover.get(key, 0) + 1
        final_record = versions[-1]
        events.append({
            "lineage": lineage,
            "change": ("criada" if lineage not in before else
                       final_record.reason if final_record.state == "arquivada" else "nova versão"),
            "before": render(engine, vocab, before[lineage]) if lineage in before else None,
            "after": render(engine, vocab, after[lineage]) if lineage in after else None,
            "path": [(r.uid, r.origin, r.state, r.reason) for r in phase],
            "phase_contradictions_by_target": contradictions,
            "confirmed_before_by_target": lost_cover,
        })

    # 2. Intervenções: desfazer uma linhagem por vez.
    def measure(units) -> tuple[float, float]:
        engine.restore(final)
        engine.units = units
        return run.success(keep_tasks, changed), run.success(door_tasks, changed)

    base_keep, base_door = measure(list(engine.units))
    for event in events:
        lineage = event["lineage"]
        engine.restore(final)
        units = [unit for unit in engine.units if unit.lineage != lineage]
        if lineage in before:
            units.append(replace(before[lineage], support=list(before[lineage].support)))
        keep, door = measure(units)
        event["revert"] = {"retention": keep, "door": door,
                           "retention_gain": keep - base_keep, "door_change": door - base_door}
        if live:
            live.log(f"linhagem {lineage}: retenção {keep - base_keep:+.2f}, portas {door - base_door:+.2f}")
    everything = measure([replace(u, support=list(u.support)) for u in before.values()])
    events.sort(key=lambda e: -e["revert"]["retention_gain"])
    return {
        "seed": seed, "protocol": {"train_experiences": config.train_experiences, "rule_change": config.rule_change},
        "code": code_version(), "machine": machine_info(), "world_version": WORLD_VERSION,
        "retention_before_phase": retention_before, "retention": retention, "retention_check": base_keep,
        "door_success_after": base_door, "readapt_e90": readapt["e90"],
        "revert_everything": {"retention": everything[0], "door": everything[1]},
        "library": {"before": len(before), "after": len(after), "touched": len(touched)},
        "events": events,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    config = ProtocolConfig()
    with LiveRun(f"diagnostico-revisoes-s{args.seed}", stages=["Treino", "Mudança de regra e intervenções"]) as live:
        live.stage(0)
        result = diagnose(args.seed, config, live)
    directory = ROOT / "experiments" / WORLD_VERSION / "diagnostics" / "revisoes"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"revisoes-seed{args.seed}.json"
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"semente {args.seed}: retenção antes da fase {result['retention_before_phase']:.2f}, depois {result['retention']:.2f}"
          f" (conferência {result['retention_check']:.2f}); portas {result['door_success_after']:.2f};"
          f" desfazer tudo: {result['revert_everything']}")
    for event in result["events"][:6]:
        print(f"  linhagem {event['lineage']} ({event['change']}): retenção {event['revert']['retention_gain']:+.2f},"
              f" portas {event['revert']['door_change']:+.2f}; contradições {event['phase_contradictions_by_target']}")
    print("Registro:", path)


if __name__ == "__main__":
    main()
