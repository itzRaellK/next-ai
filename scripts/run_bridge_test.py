"""Teste da ponte neural v0 (plano 10), com registro do porquê de cada decisão.

Braços, todos com o motor acoplado ao Transformer (DAgger 0,9), treinados pelo mesmo
caminho do protocolo e avaliados **sem demonstração** das famílias reservadas:
- A: acoplado atual (sem ponte);
- P: acoplado + ponte;
- C: o mesmo P, com os vetores das regras embaralhados (controle).

Para cada ação da avaliação, grava quem decidiu ("regra", "rede", "ponte→rede" ou
"ponte→regra"), o tipo (escolha de chave ou procedimento) e se aproximou da solução.
Nas decisões da ponte, grava também as candidatas, as notas e as regras envolvidas.

Saídas em experiments/<mundo>/diagnostics/ponte/: resumo.json, decisoes-<braço>.jsonl.gz
e explicacoes.md (uma amostra traduzida para leitura; o aprendiz nunca vê os nomes).

    NEXT_AI_WORLD=v3-atualidades python -m scripts.run_bridge_test --seed 0
"""

import argparse
from collections import defaultdict
from dataclasses import replace
import gzip
import json
import random
import time

from next_ai.abstraction import world as world_module
from next_ai.abstraction.baseline import BaselineConfig, TransformerLearner
from next_ai.abstraction.bridge import BridgeConfig, NeuralBridge
from next_ai.abstraction.engine import AbstractionEngine, EngineConfig
from next_ai.abstraction.protocol import ROOT, ProtocolConfig, _Run, code_version, decode_action, external_tasks, machine_info
from next_ai.abstraction.world import FAMILIES, WORLD_VERSION, Rules, Vocabulary, World, sample_tasks, solve, solve_from
from next_ai.live import LiveRun


def make(seed: int, vocab: Vocabulary, bridge: bool):
    net_config = replace(BaselineConfig(), recent_fraction=0.5, use_corrections=True, correction_fraction=0.9)
    net = TransformerLearner(vocab, net_config, seed)
    ponte = NeuralBridge(net.config.model.d_model, BridgeConfig(), seed) if bridge else None
    return AbstractionEngine(vocab, EngineConfig(fallback="transformer"), seed, net, bridge=ponte)


def train(engine, seed: int, experiences: int, live=None, label=""):
    random.seed(seed)
    config = replace(ProtocolConfig(), train_experiences=experiences, time_limit_s=5400.0)
    run, rules = _Run(engine, config), Rules.default()
    for index, task in enumerate(sample_tasks("train", experiences, seed, "train"), 1):
        run.experience(task, rules)
        if live:
            live.progress(index, experiences)
    return run


def concept(value) -> str:
    names = getattr(world_module, "CONCEPTS", None)
    return "—" if value is None else (names[value] if names else f"padrão {value}")


def describe(task, vocab: Vocabulary, action) -> str:
    """Ação legível: nome e objetos com tipo e conceito (só para o relatório)."""
    if action is None:
        return "ação malformada"
    name = vocab.to_symbol[action[0]].split(":")[1] if isinstance(action[0], int) else action[0]
    parts = []
    for slot in action[1:]:
        obj = task.objects[slot] if slot < len(task.objects) else None
        parts.append("?" if obj is None else f"{obj.kind} {concept(obj.pattern)}")
    return f"{name}({', '.join(parts)})"


def remaining(world) -> int | None:
    plan = solve_from(world)
    return None if plan is None else len(plan)


def evaluate(engine, vocab: Vocabulary, tasks: list, rules: Rules, arm: str, log, samples: list) -> dict:
    calls = {"rede": 0}
    original = engine.net.act

    def spy(observed):
        calls["rede"] += 1
        return original(observed)

    engine.net.act = spy
    bridge = engine.bridge
    counts = defaultdict(lambda: [0, 0])
    wins = 0
    try:
        for number, task in enumerate(tasks):
            world = World(task, rules, 2 * len(solve(task, rules)))
            observed = vocab.encode(world.reset())
            while not world.done:
                net_before = calls["rede"]
                trace_before = len(bridge.trace) if bridge is not None else 0
                ids = engine.act(list(observed))
                action = decode_action(vocab, ids)
                used_bridge = bridge is not None and len(bridge.trace) > trace_before
                if used_bridge:
                    decision = bridge.trace[-1]
                    source = "ponte→rede" if decision["escolha_da_rede"] and decision["escolhida"] == 0 else "ponte→regra"
                else:
                    source = "rede" if calls["rede"] > net_before else "regra"
                if action is None:
                    counts[(source, "malformada")][0] += 1
                    observed += vocab.encode(world.fail_step())
                    continue
                target = task.objects[action[1]] if action[1] < len(task.objects) else None
                kind = "chave" if action[0] == "unlock" or (action[0] == "take" and target is not None and target.kind == "key") else "procedimento"
                distance = remaining(world)
                after = world.copy()
                after.step(action)
                good = bool(after.success or (not after.done and distance is not None and remaining(after) == distance - 1))  # episódio encerrado sem sucesso: não aproximou
                counts[(source, kind)][0] += 1
                counts[(source, kind)][1] += good
                entry = {"braco": arm, "tarefa": number, "familia": task.family, "passo": world.steps,
                         "fonte": source, "tipo": kind, "acao": describe(task, vocab, action), "aproximou": good}
                if used_bridge:
                    entry["candidatas"] = [{
                        "acao": describe(task, vocab, engine.perception_ids(c["acao"]) and decode_action(vocab, engine.perception_ids(c["acao"]))),
                        "regra": (None if c["linhagem"] is None else describe_rule(engine, vocab, c["linhagem"])),
                        "logp_rede": round(c["logp_rede"], 3), "confianca_regra": round(c["confianca_regra"], 3),
                        "violacoes": c["violacoes"], "nota": round(c["nota"], 3)} for c in decision["candidatas"]]
                    if kind == "chave" and len(samples) < 40:
                        samples.append(entry)
                log.write(json.dumps(entry, ensure_ascii=False) + "\n")
                observed += vocab.encode(world.step(action))
            wins += world.success
    finally:
        engine.net.act = original
    table = {f"{s}/{k}": {"acoes": n, "certas": ok, "taxa": round(ok / n, 3) if n else None}
             for (s, k), (n, ok) in sorted(counts.items())}
    return {"sucesso": wins / len(tasks), "tarefas": len(tasks), "acoes": table}


def describe_rule(engine, vocab: Vocabulary, lineage: int) -> str:
    unit = next((u for u in engine.units if u.lineage == lineage), None)
    if unit is None:
        return f"linhagem {lineage} (já não está na biblioteca)"
    saved = engine.units
    engine.units = [unit]
    try:
        text = engine.describe(vocab)[0]
    finally:
        engine.units = saved
    names = getattr(world_module, "CONCEPTS", None)
    if names:
        import re
        text = re.sub(r"pattern:(\d+)", lambda m: names[int(m.group(1))], text)
    keep = [p for p in text.split("; ") if any(w in p for w in ("kind", "atributo1", "igual", "confiança", "(alvo"))]
    return "; ".join(keep)[:300]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--experiences", type=int, default=16000)
    parser.add_argument("--tasks", type=int, default=30, help="tarefas externas por família na avaliação")
    args = parser.parse_args()
    vocab, rules = Vocabulary(0), Rules.default()
    directory = ROOT / "experiments" / WORLD_VERSION / "diagnostics" / "ponte"
    directory.mkdir(parents=True, exist_ok=True)
    config = replace(ProtocolConfig(), eval_tasks_per_family=args.tasks)
    keyed = [f for f in FAMILIES["new_pattern"] if any(rules.needs_key(k) for k in f.split(":")[1].split(">"))]
    sets = {
        "pares_novos_com_chave": [t for f in keyed for t in external_tasks(config, "new_pattern", f)],
        "cadeias_de_3": [t for f in FAMILIES["chain3"] for t in external_tasks(config, "chain3", f)],
        "treino": [t for f in FAMILIES["train"] for t in external_tasks(config, "train", f)][::5],
    }
    result = {"seed": args.seed, "world_version": WORLD_VERSION, "experiences": args.experiences, "code": code_version(),
              "machine": machine_info(), "bracos": {}}
    samples = []
    with LiveRun(f"teste-ponte-s{args.seed}", stages=["Treino A (sem ponte)", "Treino P (com ponte)", "Avaliação A, P e C"],
                 total=args.experiences, budget_s=7200) as live:
        engines, timing = {}, {}
        for stage, (arm, bridge) in enumerate((("A", False), ("P", True))):
            live.stage(stage)
            began = time.perf_counter()
            engines[arm] = make(args.seed, vocab, bridge)
            run = train(engines[arm], args.seed, args.experiences, live)
            timing[arm] = {"treino_s": round(time.perf_counter() - began, 1), "correcoes": run.teacher_queries}
            live.log(f"{arm}: treino em {timing[arm]['treino_s'] / 60:.1f} min")
        live.stage(2)
        for arm in ("A", "P", "C"):
            engine = engines["P" if arm != "A" else "A"]
            if engine.bridge is not None:
                engine.bridge.trace = []
                engine.bridge.permutation = None
                if arm == "C":
                    engine.bridge.shuffle(args.seed + 1)
            began = time.perf_counter()
            with gzip.open(directory / f"decisoes-{arm}.jsonl.gz", "wt", encoding="utf-8") as log:
                result["bracos"][arm] = {name: evaluate(engine, vocab, tasks, rules, arm, log, samples if arm == "P" else [])
                                         for name, tasks in sets.items()}
            result["bracos"][arm]["avaliacao_s"] = round(time.perf_counter() - began, 1)
            if arm in timing:
                result["bracos"][arm].update(timing[arm])
            if engine.bridge is not None:
                result["bracos"][arm]["ponte"] = dict(engine.bridge.stats)
            live.log(f"{arm}: pares novos {result['bracos'][arm]['pares_novos_com_chave']['sucesso']:.2f}")
        live.end("ok", **{f"pares_novos_{arm}": result["bracos"][arm]["pares_novos_com_chave"]["sucesso"] for arm in "APC"})
    (directory / "resumo.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    write_explanations(directory / "explicacoes.md", samples, result)
    for arm, data in result["bracos"].items():
        print(f"== {arm}: " + ", ".join(f"{name} {data[name]['sucesso']:.2f}" for name in sets))
    print("Registros em", directory)


def write_explanations(path, samples, result) -> None:
    lines = ["# Explicações de decisões da ponte (amostra)", "",
             "Escolhas de chave em que a ponte decidiu, no braço P. Nomes traduzidos só para leitura.", ""]
    for entry in samples:
        lines.append(f"## Tarefa {entry['tarefa']} ({entry['familia']}), passo {entry['passo']}")
        lines.append(f"Escolheu **{entry['acao']}** ({entry['fonte']}); aproximou da solução: {'sim' if entry['aproximou'] else 'não'}.")
        lines.append("")
        lines.append("| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |")
        lines.append("|---|---|---|---|---|---|")
        for c in sorted(entry["candidatas"], key=lambda c: -c["nota"]):
            rule = (c["regra"] or "— (escolha da rede)").replace("|", "/")
            lines.append(f"| {c['acao']} | {rule} | {c['logp_rede']} | {c['confianca_regra']} | {c['violacoes']} | {c['nota']} |")
        lines.append("")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
