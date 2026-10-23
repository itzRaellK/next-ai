"""Quem decide cada ação no motor acoplado: uma regra do motor ou o Transformer (plano 09).

Treina o motor acoplado pelo mesmo caminho do protocolo e depois avalia, sem nenhuma
demonstração das famílias reservadas, registrando para cada ação:
- quem decidiu: "regra" (uma unidade confiável se aplicava) ou "rede" (o Transformer,
  chamado quando nenhuma unidade tem confiança suficiente);
- o tipo: "chave" (pegar uma chave ou destrancar) ou "procedimento" (girar, puxar,
  levantar, empurrar, pegar a gema);
- se foi certa: se aproximou o mundo da solução, segundo o planejador.

Só observa: a chamada à rede é interceptada por fora, e o comportamento não muda.
Registrar quem decide sustenta ou enfraquece a hipótese de complementaridade, mas não
mede a contribuição causal de cada parte; isso exigiria uma ablação.

    NEXT_AI_WORLD=v3-taxonomia python -m scripts.diagnose_coupled --seed 0
"""

import argparse
from collections import defaultdict
from dataclasses import replace
import json
import random

from next_ai.abstraction.baseline import BaselineConfig, TransformerLearner
from next_ai.abstraction.engine import AbstractionEngine, EngineConfig
from next_ai.abstraction.protocol import (
    ROOT, ProtocolConfig, _Run, code_version, decode_action, external_tasks, machine_info,
)
from next_ai.abstraction.world import FAMILIES, ITEM_KINDS, WORLD_VERSION, Rules, Vocabulary, World, sample_tasks, solve, solve_from
from next_ai.live import LiveRun


def train(seed: int, experiences: int, vocab: Vocabulary, live=None):
    """O mesmo caminho do protocolo até o fim do treino principal (motor acoplado, DAgger 0,9)."""
    random.seed(seed)
    net_config = replace(BaselineConfig(), recent_fraction=0.5, use_corrections=True, correction_fraction=0.9)
    engine = AbstractionEngine(vocab, EngineConfig(fallback="transformer"), seed, TransformerLearner(vocab, net_config, seed))
    config = replace(ProtocolConfig(), train_experiences=experiences, time_limit_s=5400.0)
    run, rules = _Run(engine, config), Rules.default()
    for index, task in enumerate(sample_tasks("train", experiences, seed, "train"), 1):
        run.experience(task, rules)
        if live:
            live.progress(index, experiences)
    return engine, config


def remaining(world: World) -> int | None:
    plan = solve_from(world)
    return None if plan is None else len(plan)


def evaluate(engine, vocab: Vocabulary, tasks: list, rules: Rules) -> dict:
    """Conta ações por (quem decidiu, tipo) e quantas aproximaram da solução."""
    calls = {"rede": 0}
    original = engine.net.act

    def spy(observed):
        calls["rede"] += 1
        return original(observed)

    engine.net.act = spy  # só conta; a rede devolve a mesma ação
    counts = defaultdict(lambda: [0, 0])  # (fonte, tipo) -> [ações, certas]
    wins = {"rede_na_chave": [0, 0], "tarefas": [0, 0]}
    try:
        for task in tasks:
            world = World(task, rules, 2 * len(solve(task, rules)))
            observed = vocab.encode(world.reset())
            used_net_on_key = False
            while not world.done:
                before = calls["rede"]
                action = decode_action(vocab, engine.act(list(observed)))
                source = "rede" if calls["rede"] > before else "regra"
                if action is None:
                    counts[(source, "malformada")][0] += 1
                    observed += vocab.encode(world.fail_step())
                    continue
                target = task.objects[action[1]] if action[1] < len(task.objects) else None
                key_step = action[0] == "unlock" or (action[0] == "take" and target is not None and target.kind == "key")
                kind = "chave" if key_step else "procedimento"
                distance = remaining(world)
                after = world.copy()
                events = after.step(action)
                good = bool(after.success or (not after.done and distance is not None and remaining(after) == distance - 1))  # episódio encerrado sem sucesso: não aproximou
                counts[(source, kind)][0] += 1
                counts[(source, kind)][1] += good
                used_net_on_key |= key_step and source == "rede"
                observed += vocab.encode(world.step(action))
            wins["tarefas"][0] += 1
            wins["tarefas"][1] += world.success
            if used_net_on_key:
                wins["rede_na_chave"][0] += 1
                wins["rede_na_chave"][1] += world.success
    finally:
        engine.net.act = original
    table = {f"{source}/{kind}": {"acoes": n, "certas": ok, "taxa": ok / n if n else None}
             for (source, kind), (n, ok) in sorted(counts.items())}
    return {"acoes": table,
            "sucesso": wins["tarefas"][1] / wins["tarefas"][0],
            "tarefas": wins["tarefas"][0],
            "tarefas_em_que_a_rede_escolheu_chave": wins["rede_na_chave"][0],
            "sucesso_nessas_tarefas": (wins["rede_na_chave"][1] / wins["rede_na_chave"][0]) if wins["rede_na_chave"][0] else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--experiences", type=int, default=16000)
    parser.add_argument("--tasks", type=int, default=50, help="tarefas externas por família")
    args = parser.parse_args()
    vocab, rules = Vocabulary(0), Rules.default()
    with LiveRun(f"diagnostico-acoplado-instrumentado-s{args.seed}", stages=["Treino", "Avaliação instrumentada"],
                 total=args.experiences, budget_s=5400) as live:
        live.stage(0)
        engine, config = train(args.seed, args.experiences, vocab, live)
        live.stage(1)
        config = replace(config, eval_tasks_per_family=args.tasks)
        keyed = [f for f in FAMILIES["new_pattern"] if any(rules.needs_key(k) for k in f.split(":")[1].split(">"))]
        sets = {
            "pares_novos_com_chave": [t for f in keyed for t in external_tasks(config, "new_pattern", f)],
            "cadeias_de_3": [t for f in FAMILIES["chain3"] for t in external_tasks(config, "chain3", f)],
            "treino": [t for f in FAMILIES["train"] for t in external_tasks(config, "train", f)][:: max(1, args.tasks // 10)],
        }
        result = {"seed": args.seed, "world_version": WORLD_VERSION, "experiences": args.experiences,
                  "code": code_version(), "machine": machine_info(), "conjuntos": {}}
        for name, tasks in sets.items():
            result["conjuntos"][name] = evaluate(engine, vocab, tasks, rules)
            live.log(f"{name}: sucesso {result['conjuntos'][name]['sucesso']:.2f}")
        live.end("ok", sucesso_pares_novos=result["conjuntos"]["pares_novos_com_chave"]["sucesso"])  # sem isto, o cubo mostrava "interrompido"
    directory = ROOT / "experiments" / WORLD_VERSION / "diagnostics"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"acoplado-instrumentado-seed{args.seed}.json"
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    for name, data in result["conjuntos"].items():
        print(f"== {name}: sucesso {data['sucesso']:.2f} em {data['tarefas']} tarefas")
        for key, cell in data["acoes"].items():
            rate = "-" if cell["taxa"] is None else f"{cell['taxa']:.2f}"
            print(f"   {key:24} {cell['acoes']:6} ações, certas {rate}")
    print("Registro:", path)


if __name__ == "__main__":
    main()
