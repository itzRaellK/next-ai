"""Teste da ponte sempre ativa (plano 10, v1), com registro do porquê de cada decisão.

Braços, treinados pelo mesmo caminho do protocolo (DAgger 0,9) e avaliados **sem
demonstração** das famílias reservadas:
- A: acoplado atual (as regras decidem quando confiáveis);
- M: ponte sempre ativa, completa;
- S: ponte com a correspondência regra → vetor embaralhada desde o treino;
- Z: ponte sem conteúdo (mesmas partes e parâmetros, nenhuma informação nas entradas).

Saídas em experiments/<mundo>/diagnostics/ponte-v1/:
- resumo.json: sucesso por conjunto e braço, decisões por fonte e tipo, com acerto;
- decisoes-<braço>.jsonl.gz: toda ação, com a ação que a rede escolheria sem a memória,
  as regras na memória e a atenção sobre cada uma;
- vetores-<braço>.json: que vetores de regra o gradiente mudou, quanto, e se a perda caiu;
- explicacoes.md: uma amostra legível (os nomes são traduzidos só para o relatório).

    NEXT_AI_WORLD=v3-atualidades python -m scripts.run_bridge_v1_test --seed 0
"""

import argparse
from collections import defaultdict
from dataclasses import replace
import gzip
import json
import random
import re
import time

from next_ai.abstraction import world as world_module
from next_ai.abstraction.baseline import BaselineConfig, TransformerLearner
from next_ai.abstraction.bridge_v1 import MemoryBridge, MemoryBridgeConfig
from next_ai.abstraction.engine import AbstractionEngine, EngineConfig
from next_ai.abstraction.protocol import ROOT, ProtocolConfig, _Run, code_version, decode_action, external_tasks, machine_info
from next_ai.abstraction.world import FAMILIES, WORLD_VERSION, Rules, Vocabulary, World, sample_tasks, solve, solve_from
from next_ai.live import LiveRun

ARMS = {"A": None, "M": "completa", "S": "embaralhada", "Z": "sem_conteudo"}


def make(seed: int, vocab: Vocabulary, mode):
    net_config = replace(BaselineConfig(), recent_fraction=0.5, use_corrections=True, correction_fraction=0.9)
    net = TransformerLearner(vocab, net_config, seed)
    bridge = MemoryBridge(net, MemoryBridgeConfig(mode=mode, seed=seed)) if mode else None
    return AbstractionEngine(vocab, EngineConfig(fallback="transformer"), seed, net, bridge=bridge)


def train(engine, seed: int, experiences: int, live=None):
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


def describe(task, vocab, action) -> str:
    if action is None:
        return "ação malformada"
    name = vocab.to_symbol[action[0]].split(":")[1] if isinstance(action[0], int) else action[0]
    objs = [task.objects[slot] if slot < len(task.objects) else None for slot in action[1:]]
    return f"{name}({', '.join('?' if o is None else f'{o.kind} {concept(o.pattern)}' for o in objs)})"


def describe_rule(engine, vocab, lineage) -> str:
    unit = next((u for u in engine.units if u.lineage == lineage), None)
    if unit is None:
        unit = next((u for _, u in reversed(engine.archive) if u.lineage == lineage), None)
    if unit is None:
        return f"linhagem {lineage}"
    saved = engine.units
    engine.units = [unit]
    try:
        text = engine.describe(vocab)[0]
    finally:
        engine.units = saved
    names = getattr(world_module, "CONCEPTS", None)
    if names:
        text = re.sub(r"pattern:(\d+)", lambda m: names[int(m.group(1))], text)
    keep = [p for p in text.split("; ") if any(w in p for w in ("kind", "atributo1", "igual", "confiança", "(alvo"))]
    return "; ".join(keep)[:260]


def remaining(world):
    plan = solve_from(world)
    return None if plan is None else len(plan)


def evaluate(engine, vocab, tasks, rules, arm, log, samples) -> dict:
    calls = {"rede": 0}
    original = engine.net.act

    def spy(observed):
        calls["rede"] += 1
        return original(observed)

    engine.net.act = spy
    bridge = engine.bridge
    counts = defaultdict(lambda: [0, 0])
    changed = defaultdict(lambda: [0, 0])  # tipo -> [memória mudou, total]
    wins = 0
    try:
        for number, task in enumerate(tasks):
            world = World(task, rules, 2 * len(solve(task, rules)))
            observed = vocab.encode(world.reset())
            while not world.done:
                before_net, before_trace = calls["rede"], len(bridge.trace) if bridge else 0
                ids = engine.act(list(observed))
                action = decode_action(vocab, ids)
                if bridge is not None:
                    source, decision = "ponte-v1", bridge.trace[-1]
                else:
                    source, decision = ("rede" if calls["rede"] > before_net else "regra"), None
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
                entry = {"braco": arm, "tarefa": number, "familia": task.family, "passo": world.steps, "fonte": source,
                         "tipo": kind, "acao": describe(task, vocab, action), "aproximou": good}
                if decision is not None:
                    changed[kind][0] += decision["memoria_mudou"]
                    changed[kind][1] += 1
                    plain = decode_action(vocab, decision["sem_memoria"])
                    entry.update({"sem_memoria": describe(task, vocab, plain), "memoria_mudou": decision["memoria_mudou"],
                                  "abertura": decision["abertura"], "atencao_nula": decision["atencao_nula"],
                                  "memoria": [{"regra": describe_rule(engine, vocab, e["lineage"]),
                                               "propoe": describe(task, vocab, decode_action(vocab, engine.perception_ids(e["action"]))),
                                               "confianca": round(e["confidence"], 3), "violacoes": e["violations"],
                                               "atencao": e["atencao"]} for e in decision["entradas"][:6]]})
                    if kind == "chave" and decision["memoria_mudou"] and len(samples) < 30:
                        samples.append(entry)
                log.write(json.dumps(entry, ensure_ascii=False) + "\n")
                observed += vocab.encode(world.step(action))
            wins += world.success
    finally:
        engine.net.act = original
    return {"sucesso": wins / len(tasks), "tarefas": len(tasks),
            "acoes": {f"{s}/{k}": {"acoes": n, "certas": ok, "taxa": round(ok / n, 3) if n else None}
                      for (s, k), (n, ok) in sorted(counts.items())},
            "memoria_mudou": {k: {"mudou": a, "decisoes": b, "fracao": round(a / b, 3)} for k, (a, b) in changed.items()}}


def vector_report(engine, vocab) -> list:
    bridge = engine.bridge
    owner = bridge.lineage_of_row()
    rows = sorted(bridge.vector_log.items(), key=lambda item: -item[1]["gradiente"])[:25]
    return [{"regra": describe_rule(engine, vocab, owner[row]) if row in owner else f"linha {row}",
             "atualizacoes_registradas": data["atualizacoes"], "gradiente_total": round(data["gradiente"], 4),
             "variacao_media_da_perda": round(data["delta_perda"] / data["atualizacoes"], 4)} for row, data in rows]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--experiences", type=int, default=6000)
    parser.add_argument("--tasks", type=int, default=30)
    parser.add_argument("--arms", default="AMSZ")
    args = parser.parse_args()
    vocab, rules = Vocabulary(0), Rules.default()
    directory = ROOT / "experiments" / WORLD_VERSION / "diagnostics" / "ponte-v1"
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
    stages = [f"Braço {arm}" for arm in args.arms]
    with LiveRun(f"teste-ponte-v1-s{args.seed}", stages=stages, total=args.experiences, budget_s=7200) as live:
        for stage, arm in enumerate(args.arms):
            live.stage(stage)
            began = time.perf_counter()
            engine = make(args.seed, vocab, ARMS[arm])
            run = train(engine, args.seed, args.experiences, live)
            data = {"treino_s": round(time.perf_counter() - began, 1), "correcoes": run.teacher_queries}
            if engine.bridge is not None:
                engine.bridge.trace = []
            began = time.perf_counter()
            with gzip.open(directory / f"decisoes-{arm}.jsonl.gz", "wt", encoding="utf-8") as log:
                for name, tasks in sets.items():
                    data[name] = evaluate(engine, vocab, tasks, rules, arm, log, samples if arm == "M" else [])
            data["avaliacao_s"] = round(time.perf_counter() - began, 1)
            if engine.bridge is not None:
                data["ponte"] = dict(engine.bridge.stats)
                (directory / f"vetores-{arm}.json").write_text(
                    json.dumps(vector_report(engine, vocab), ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
            result["bracos"][arm] = data
            live.log(f"{arm}: pares novos {data['pares_novos_com_chave']['sucesso']:.2f}, treino em {data['treino_s'] / 60:.1f} min")
            (directory / "resumo.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        live.end("ok", **{f"pares_novos_{a}": result["bracos"][a]["pares_novos_com_chave"]["sucesso"] for a in result["bracos"]})
    write_explanations(directory / "explicacoes.md", samples)
    for arm, data in result["bracos"].items():
        print(f"== {arm}: " + ", ".join(f"{name} {data[name]['sucesso']:.2f}" for name in sets) + f"  (treino {data['treino_s'] / 60:.1f} min)")
    print("Registros em", directory)


def write_explanations(path, samples) -> None:
    lines = ["# Explicações: decisões de chave em que a memória mudou a escolha (braço M, amostra)", "",
             "Para cada decisão: o que a rede faria sem a memória, o que fez com ela, e as regras que a memória trouxe, "
             "com a atenção que cada uma recebeu. Nomes traduzidos só para leitura.", ""]
    for e in samples:
        lines += [f"## Tarefa {e['tarefa']} ({e['familia']}), passo {e['passo']}",
                  f"- Sem a memória, a rede faria: **{e['sem_memoria']}**",
                  f"- Com a memória, fez: **{e['acao']}**; aproximou da solução: {'sim' if e['aproximou'] else 'não'}",
                  f"- Abertura da memória (g): {e['abertura']}; atenção na entrada nula: {e['atencao_nula']}", "",
                  "| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |", "|---|---|---|---|---|"]
        for m in e["memoria"]:
            lines.append(f"| {m['regra'].replace('|', '/')} | {m['propoe']} | {m['confianca']} | {m['violacoes']} | {m['atencao']} |")
        lines.append("")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
