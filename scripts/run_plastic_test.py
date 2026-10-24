"""Experimentos do plano 11: rede associativa plástica.

    previsao (PP1): a rede aprende com as demonstrações e prevê, sem agir, qual chave
        abre cada fechadura nos pares novos. Braços P (plástica), L (só pesos lentos) e
        E (embaralhada), mais o acaso.
    ensaio (PP2): o motor acoplado recebe a rede como predicado candidato. Braços A
        (acoplado atual), P (com a rede plástica) e E (com a embaralhada), avaliados sem
        demonstração, como no plano 10.
    nucleo (PU, fase 2): o núcleo de decisão conjunta combina motor, Transformer e rede
        plástica numa única resposta. Braços U (completo) e U-p (sem a rede plástica),
        com o registro de quem contribuiu com o quê em cada decisão.

O mundo vem da variável NEXT_AI_WORLD (v3-taxonomia ou v3-atualidades):

    NEXT_AI_WORLD=v3-taxonomia python -m scripts.run_plastic_test previsao
    NEXT_AI_WORLD=v3-taxonomia python -m scripts.run_plastic_test ensaio
"""

import argparse
from dataclasses import replace
import gzip
import json
import time

from collections import defaultdict

from next_ai.abstraction.baseline import BaselineConfig, TransformerLearner
from next_ai.abstraction.core import CoreConfig, UnifiedCore
from next_ai.abstraction.engine import AbstractionEngine, EngineConfig, Perception
from next_ai.abstraction.plastic import PlasticConfig, PlasticNetwork, unlock_example
from next_ai.abstraction.protocol import (
    ROOT, ProtocolConfig, code_version, decode_action, demonstration, external_tasks, machine_info,
)
from next_ai.abstraction.world import (
    CONTAINER_KINDS, FAMILIES, WORLD_VERSION, Rules, Vocabulary, World, pattern_symbol, sample_tasks, solve, solve_from,
)
from next_ai.live import LiveRun
from scripts.run_bridge_v1_test import evaluate, train

MODES = {"P": "plastica", "L": "lenta", "E": "embaralhada"}
DIRECTORY = ROOT / "experiments" / WORLD_VERSION / "diagnostics" / "rede-plastica"


def keyed_families(rules: Rules) -> list[str]:
    return [f for f in FAMILIES["new_pattern"] if any(rules.needs_key(k) for k in f.split(":")[1].split(">"))]


def key_choices(tasks: list, vocab: Vocabulary, rules: Rules) -> list:
    """Cada fechadura com 2 ou mais chaves candidatas na tarefa: (IDs das chaves, ID da fechadura, quais abrem)."""
    choices = []
    for task in tasks:
        world = World(task, rules)
        keys = [slot for slot, obj in enumerate(task.objects) if obj.kind == "key"]
        locks = [slot for slot, obj in enumerate(task.objects) if obj.kind in CONTAINER_KINDS and rules.needs_key(obj.kind)]
        for lock in locks:
            good = [world.compatible(key, lock) for key in keys]
            if len(keys) >= 2 and any(good):
                choices.append(([vocab.to_id[pattern_symbol(task.objects[k].pattern)] for k in keys],
                                vocab.to_id[pattern_symbol(task.objects[lock].pattern)], good))
    return choices


def first_choice(net: PlasticNetwork, choices: list) -> dict:
    tokens = sorted({t for keys, lock, _ in choices for t in keys + [lock]})
    table = net.table(tokens)
    hits = chance = 0.0
    for keys, lock, good in choices:
        scores = [table[(key, lock)] for key in keys]
        hits += good[max(range(len(keys)), key=lambda i: (scores[i], -i))]
        chance += sum(good) / len(good)
    return {"acerto": round(hits / len(choices), 4), "acaso": round(chance / len(choices), 4), "decisoes": len(choices)}


def prediction(args) -> None:
    vocab, rules = Vocabulary(0), Rules.default()
    perception = Perception(vocab)
    config = replace(ProtocolConfig(), eval_tasks_per_family=args.tasks)
    held = key_choices([t for f in keyed_families(rules) for t in external_tasks(config, "new_pattern", f)], vocab, rules)
    seen = key_choices([t for f in FAMILIES["train"] for t in external_tasks(config, "train", f)][::5], vocab, rules)
    nets = {arm: PlasticNetwork(PlasticConfig(mode=mode, seed=args.seed, vocab_size=vocab.size)) for arm, mode in MODES.items()}
    marks = sorted({250, 1000, args.experiences})
    result = {"experimento": "previsao", "world_version": WORLD_VERSION, "seed": args.seed, "code": code_version(),
              "machine": machine_info(), "curva": {}}
    began = time.perf_counter()
    for index, task in enumerate(sample_tasks("train", args.experiences, args.seed, "train"), 1):
        for _, scene, action in perception.walk(demonstration(task, vocab, rules))[0]:
            found = unlock_example(scene, action, perception.unlock) if action else None
            if found:
                for net in nets.values():
                    net.observe(*found)
        if index in marks:
            result["curva"][index] = {arm: {"pares_novos": first_choice(net, held), "pares_de_treino": first_choice(net, seen)}
                                      for arm, net in nets.items()}
            row = result["curva"][index]
            print(f"{index:5} demonstracoes | pares novos: " + "  ".join(f"{a} {row[a]['pares_novos']['acerto']:.3f}" for a in nets)
                  + f"  (acaso {row['P']['pares_novos']['acaso']:.3f}) | treino: "
                  + "  ".join(f"{a} {row[a]['pares_de_treino']['acerto']:.3f}" for a in nets), flush=True)
    result["duracao_s"] = round(time.perf_counter() - began, 1)
    result["redes"] = {arm: net.stats for arm, net in nets.items()}
    DIRECTORY.mkdir(parents=True, exist_ok=True)
    (DIRECTORY / "previsao.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("Registro:", DIRECTORY / "previsao.json")


def make(seed: int, vocab: Vocabulary, mode):
    net_config = replace(BaselineConfig(), recent_fraction=0.5, use_corrections=True, correction_fraction=0.9)
    plastic = PlasticNetwork(PlasticConfig(mode=mode, seed=seed, vocab_size=vocab.size)) if mode else None
    return AbstractionEngine(vocab, EngineConfig(fallback="transformer"), seed, TransformerLearner(vocab, net_config, seed),
                             plastic=plastic)


def units_with_predicate(engine, vocab) -> list[str]:
    bits = [index for literal, index in engine.literal_bit.items() if literal[0] == "associa"]
    found = []
    for unit in engine.units:
        mask = unit.t | (unit.p or 0)
        if any(mask >> bit & 1 for bit in bits):
            saved, engine.units = engine.units, [unit]
            try:
                found.append(engine.describe(vocab)[0][:400])
            finally:
                engine.units = saved
    return found


def rehearsal(args) -> None:
    vocab, rules = Vocabulary(0), Rules.default()
    config = replace(ProtocolConfig(), eval_tasks_per_family=args.tasks)
    sets = {
        "pares_novos_com_chave": [t for f in keyed_families(rules) for t in external_tasks(config, "new_pattern", f)],
        "cadeias_de_3": [t for f in FAMILIES["chain3"] for t in external_tasks(config, "chain3", f)],
        "treino": [t for f in FAMILIES["train"] for t in external_tasks(config, "train", f)][::5],
    }
    arms = {"A": None, "P": "plastica", "E": "embaralhada"}
    result = {"experimento": "ensaio", "world_version": WORLD_VERSION, "seed": args.seed, "experiences": args.experiences,
              "code": code_version(), "machine": machine_info(), "bracos": {}}
    DIRECTORY.mkdir(parents=True, exist_ok=True)
    with LiveRun(f"rede-plastica-{WORLD_VERSION}-s{args.seed}", stages=[f"Braço {a}" for a in arms],
                 total=args.experiences, budget_s=7200) as live:
        for stage, (arm, mode) in enumerate(arms.items()):
            live.stage(stage)
            began = time.perf_counter()
            engine = make(args.seed, vocab, mode)
            run = train(engine, args.seed, args.experiences, live)
            if engine.plastic is not None:
                engine.refresh_plastic()
            data = {"treino_s": round(time.perf_counter() - began, 1), "correcoes": run.teacher_queries,
                    "regras": len(engine.units)}
            with gzip.open(DIRECTORY / f"decisoes-{arm}.jsonl.gz", "wt", encoding="utf-8") as log:
                for name, tasks in sets.items():
                    data[name] = evaluate(engine, vocab, tasks, rules, arm, log, [])
            if engine.plastic is not None:
                data["rede"] = dict(engine.plastic.stats)
                data["regras_com_o_predicado"] = units_with_predicate(engine, vocab)
            result["bracos"][arm] = data
            live.log(f"{arm}: pares novos {data['pares_novos_com_chave']['sucesso']:.2f}")
            (DIRECTORY / "ensaio.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                                                  encoding="utf-8", newline="\n")
        live.end("ok", **{f"pares_novos_{a}": result["bracos"][a]["pares_novos_com_chave"]["sucesso"] for a in result["bracos"]})
    for arm, data in result["bracos"].items():
        extra = f", regras com o predicado {len(data['regras_com_o_predicado'])}" if "regras_com_o_predicado" in data else ""
        print(f"== {arm}: " + ", ".join(f"{name} {data[name]['sucesso']:.2f}" for name in sets)
              + f"  (treino {data['treino_s'] / 60:.1f} min{extra})")
    print("Registros em", DIRECTORY)


def approaches(world, action, plan) -> bool:
    """A ação aproxima da solução? (Só para avaliar; o aprendiz não vê isto.)"""
    after = world.copy()
    after.step(action)
    if after.success:
        return True
    if after.done or plan is None:
        return False
    rest = solve_from(after)
    return rest is not None and len(rest) == len(plan) - 1


def evaluate_core(core, vocab, tasks, rules, arm, log) -> dict:
    """Sucesso e, por decisão, quem contribuiu com o quê: tipo, fonte decisiva, concordância de cada fonte."""
    core.recording, core.trace = True, []
    wins = 0
    by_type = defaultdict(lambda: {"acoes": 0, "certas": 0})
    decisive = defaultdict(lambda: {"acoes": 0, "certas": 0})
    agree = defaultdict(lambda: {"opina": 0, "concorda": 0, "concorda_certas": 0, "discorda": 0,
                                 "discorda_certas": 0, "sozinha_certas": 0})
    contribution = defaultdict(lambda: defaultdict(float))
    for number, task in enumerate(tasks):
        world = World(task, rules, 2 * len(solve(task, rules)))
        observed = vocab.encode(world.reset())
        while not world.done:
            ids = core.act(list(observed))
            entry = core.trace[-1]
            action = decode_action(vocab, ids)
            if action is None:
                observed += vocab.encode(world.fail_step())
                continue
            target = task.objects[action[1]] if action[1] < len(task.objects) else None
            is_key = action[0] == "unlock" or (action[0] == "take" and target is not None and target.kind == "key")
            kind = "chave" if is_key else "procedimento"
            plan = solve_from(world)
            good = approaches(world, action, plan)
            by_type[kind]["acoes"] += 1
            by_type[kind]["certas"] += good
            source = entry["decisiva"] or "empate"
            decisive[(kind, source)]["acoes"] += 1
            decisive[(kind, source)]["certas"] += good
            for s, value in entry["contribuicao"].items():
                contribution[kind][s] += abs(value)
            for s, same in entry["concorda"].items():
                if same is None:
                    continue
                stats = agree[(kind, s)]
                stats["opina"] += 1
                if same:
                    stats["concorda"] += 1
                    stats["concorda_certas"] += good
                else:
                    stats["discorda"] += 1
                    stats["discorda_certas"] += good
                    solo = decode_action(vocab, core.engine.perception_ids(entry["sozinha"][s]))
                    if solo is not None:
                        stats["sozinha_certas"] += approaches(world, solo, plan)
            log.write(json.dumps({"braco": arm, "tarefa": number, "familia": task.family, "tipo": kind, "aproximou": good,
                                  "decisiva": source, "margem": round(entry["margem"], 3),
                                  "contribuicao": {k: round(v, 3) for k, v in entry["contribuicao"].items()},
                                  "concorda": entry["concorda"]}, ensure_ascii=False) + "\n")
            observed += vocab.encode(world.step(action))
        wins += world.success
    core.recording, core.trace = False, []
    total = {kind: sum(v.values()) or 1.0 for kind, v in contribution.items()}
    return {
        "sucesso": wins / len(tasks), "tarefas": len(tasks),
        "acoes": {k: dict(v, taxa=round(v["certas"] / v["acoes"], 3)) for k, v in by_type.items()},
        "fonte_decisiva": {f"{k}/{s}": dict(v, taxa=round(v["certas"] / v["acoes"], 3)) for (k, s), v in sorted(decisive.items())},
        "parcela_da_contribuicao": {k: {s: round(v / total[k], 3) for s, v in c.items()} for k, c in contribution.items()},
        "cada_fonte_sozinha": {f"{k}/{s}": dict(v, acerto_sozinha=round((v["concorda_certas"] + v["sozinha_certas"]) / v["opina"], 3))
                               for (k, s), v in sorted(agree.items()) if v["opina"]},
    }


def unified(args) -> None:
    vocab, rules = Vocabulary(0), Rules.default()
    config = replace(ProtocolConfig(), eval_tasks_per_family=args.tasks)
    sets = {
        "pares_novos_com_chave": [t for f in keyed_families(rules) for t in external_tasks(config, "new_pattern", f)],
        "cadeias_de_3": [t for f in FAMILIES["chain3"] for t in external_tasks(config, "chain3", f)],
        "treino": [t for f in FAMILIES["train"] for t in external_tasks(config, "train", f)][::5],
    }
    arms = {"U": ("rede", "regras", "plastica"), "U-p": ("rede", "regras")}
    if args.arms:
        arms = {a: arms[a] for a in args.arms.split(",")}
    result = {"experimento": "nucleo", "world_version": WORLD_VERSION, "seed": args.seed, "experiences": args.experiences,
              "code": code_version(), "machine": machine_info(), "bracos": {}}
    DIRECTORY.mkdir(parents=True, exist_ok=True)
    with LiveRun(f"nucleo-{WORLD_VERSION}-s{args.seed}", stages=[f"Braço {a}" for a in arms],
                 total=args.experiences, budget_s=7200) as live:
        for stage, (arm, sources) in enumerate(arms.items()):
            live.stage(stage)
            began = time.perf_counter()
            engine = make(args.seed, vocab, "plastica" if "plastica" in sources else None)
            core = UnifiedCore(engine, CoreConfig(sources=sources))
            run = train(core, args.seed, args.experiences, live)
            if engine.plastic is not None:
                engine.refresh_plastic()
            data = {"treino_s": round(time.perf_counter() - began, 1), "correcoes": run.teacher_queries,
                    "regras": len(engine.units), "pesos_da_combinacao": core.weights(), "nucleo": dict(core.stats)}
            with gzip.open(DIRECTORY / f"nucleo-decisoes-{arm}.jsonl.gz", "wt", encoding="utf-8") as log:
                for name, tasks in sets.items():
                    data[name] = evaluate_core(core, vocab, tasks, rules, arm, log)
            result["bracos"][arm] = data
            live.log(f"{arm}: pares novos {data['pares_novos_com_chave']['sucesso']:.2f}, treino {data['treino_s'] / 60:.1f} min")
            (DIRECTORY / f"nucleo{args.tag}.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                                                             encoding="utf-8", newline="\n")
        live.end("ok", **{f"pares_novos_{a}": result["bracos"][a]["pares_novos_com_chave"]["sucesso"] for a in result["bracos"]})
    for arm, data in result["bracos"].items():
        print(f"== {arm}: " + ", ".join(f"{name} {data[name]['sucesso']:.2f}" for name in sets)
              + f"  (treino {data['treino_s'] / 60:.1f} min; pesos {data['pesos_da_combinacao']})")
    print("Registros em", DIRECTORY)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("experimento", choices=("previsao", "ensaio", "nucleo"))
    parser.add_argument("--arms", default="", help="só no nucleo: braços separados por vírgula (padrão: todos)")
    parser.add_argument("--tag", default="", help="sufixo do arquivo de resumo do nucleo")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--experiences", type=int, default=6000)
    parser.add_argument("--tasks", type=int, default=30)
    args = parser.parse_args()
    {"previsao": prediction, "ensaio": rehearsal, "nucleo": unified}[args.experimento](args)


if __name__ == "__main__":
    main()
