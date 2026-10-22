"""Diagnóstico e calibração da referência (plano 04, decisão 017).

Usa somente tarefas das origens "train", "validation" e "adaptation"; nunca a
externa. A escolha de configuração considera apenas a validação das famílias de
treino. As medidas de padrões e de mudança de regra explicam o comportamento
e não decidem a configuração.

Como a referência não aprende com as próprias tentativas, o treino daqui pula
as tentativas: o aprendizado resultante é o mesmo do protocolo, com menos tempo.
"""

import argparse
from collections import Counter
from dataclasses import replace
from datetime import datetime, timezone
import json
import time

from next_ai.abstraction.baseline import BaselineConfig, TransformerLearner
from next_ai.abstraction.retrieval_baseline import RetrievalConfig, RetrievalTransformerLearner
from next_ai.abstraction.protocol import (
    ROOT, BudgetExceeded, ProtocolConfig, attempt_with_corrections, code_version, decode_action, demonstration,
    machine_info, peak_ram_bytes, peak_vram_bytes,
)
from next_ai.live import LiveRun
from next_ai.abstraction.world import (
    FAMILIES, RULE_CHANGES, WORLD_VERSION, Rules, Vocabulary, World, counterfactual, sample_tasks, solve,
)


def error_kind(world: World, action) -> str:
    """Classifica uma ação que falhou, olhando o estado verdadeiro antes dela."""
    if action is None:
        return "malformada"
    name, target, *extra = action
    objects = world.task.objects
    if target >= len(objects) or not world.visible(target):
        return "alvo inexistente ou oculto"
    obj = objects[target]
    if name == "take":
        return "pegar algo que não é item ou já segurado"
    if obj.kind in ("key", "gem"):
        return "ação de recipiente em um item"
    if world.opened[target]:
        return "recipiente já aberto"
    expected = world.rules.sequence(obj.kind)[world.progress[target]]
    if name != expected:
        return "ação fora da sequência"
    return "chave errada ou não segurada"


def autonomous(learner, tasks, vocab, rules) -> dict:
    """Acerto com até 2x o plano mínimo e o primeiro erro de cada fracasso."""
    wins, errors, by_family = 0, Counter(), {}
    for task in tasks:
        world = World(task, rules, 2 * len(solve(task, rules)))
        observed = vocab.encode(world.reset())
        first_error = None
        while not world.done:
            action = decode_action(vocab, learner.act(list(observed)))
            before = world.copy()
            events = world.step(action) if action else world.fail_step()
            if first_error is None and ("ev:fail",) in events:
                first_error = error_kind(before, action)
            observed += vocab.encode(events)
        wins += world.success
        by_family.setdefault(task.family, []).append(world.success)
        if not world.success:
            errors[first_error or "sem falha explícita: tempo esgotado"] += 1
    return {"success": wins / len(tasks), "errors": dict(errors.most_common()),
            "by_family": {family: sum(values) / len(values) for family, values in sorted(by_family.items())}}


def teacher_forced(learner, demos, vocab) -> float:
    """Fração de ações das demonstrações previstas exatamente, dado o histórico correto."""
    hits = total = 0
    for demo in demos:
        marks = learner.action_positions(demo)
        index = 0
        while index < len(demo):
            if marks[index] and (index == 0 or not marks[index - 1]):
                end = index
                while end < len(demo) and marks[end]:
                    end += 1
                hits += learner.act(demo[:index]) == demo[index:end]
                total += 1
                index = end
            else:
                index += 1
    return hits / total


def curve_after(experience, learner, tasks_eval, adaptation, vocab, rules, marks) -> dict:
    curve, given = {}, 0
    for mark in marks:
        while given < mark:
            experience(adaptation[given], rules)
            given += 1
        curve[mark] = autonomous(learner, tasks_eval, vocab, rules)["success"]
    return curve


STAGES = ["Treino", "Padrões e contrafactual", "Mudança de regra"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--label", required=True)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--experiences", type=int, default=4000)
    parser.add_argument("--every", type=int, default=500)
    parser.add_argument("--steps-per-experience", type=int, default=2)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--recent-fraction", type=float, default=0.0)
    parser.add_argument("--dagger", action="store_true", help="aprender também com as correções do professor")
    parser.add_argument("--correction-fraction", type=float, default=BaselineConfig().correction_fraction,
                        help="parte do lote vinda das correções, com --dagger")
    parser.add_argument("--time-limit", type=float, default=ProtocolConfig().time_limit_s,
                        help="orçamento em segundos (decisão 016)")
    parser.add_argument("--margin", type=float, default=120.0, help="segundos reservados para gravar o resultado")
    parser.add_argument("--memoria", action="store_true", help="controle com memória consultável (decisão 025)")
    parser.add_argument("--neighbors", type=int, default=RetrievalConfig().neighbors)
    parser.add_argument("--final-tasks", type=int, default=0,
                        help="acerto sozinho final em N tarefas de validação (menos ruído que os pontos de 60)")
    args = parser.parse_args()
    with LiveRun(f"diagnostico-{args.label}-s{args.seed}", total=args.experiences, stages=STAGES,
                 budget_s=args.time_limit) as live:
        diagnose(args, live)


def diagnose(args, live):

    config = replace(BaselineConfig(), steps_per_experience=args.steps_per_experience, lr=args.lr,
                     recent_fraction=args.recent_fraction, use_corrections=args.dagger,
                     correction_fraction=args.correction_fraction)
    vocab = Vocabulary(0)
    rules = Rules.default()
    if args.memoria:  # a perda de validação é medida sem a memória; as medidas de ação a usam
        learner = RetrievalTransformerLearner(vocab, RetrievalConfig(base=config, neighbors=args.neighbors), args.seed)
    else:
        learner = TransformerLearner(vocab, config, args.seed)
    env_steps = 0
    started = time.perf_counter()
    deadline = started + args.time_limit - args.margin

    def check_time():
        """Para antes do orçamento, deixando a margem para gravar o que já foi medido."""
        if time.perf_counter() > deadline:
            raise BudgetExceeded("tempo")

    def experience(task, task_rules):
        """Sem DAgger, a tentativa não muda o aprendizado e é pulada para poupar tempo."""
        nonlocal env_steps
        demo = demonstration(task, vocab, task_rules)
        if args.dagger:
            attempt, corrections = attempt_with_corrections(learner, task, vocab, task_rules)
            env_steps += len(corrections)
            learner.learn(attempt, demo, corrections)
        else:
            learner.learn([], demo)
        check_time()

    validation = sample_tasks("train", 4 * len(FAMILIES["train"]), args.seed, "validation")
    validation_demos = [demonstration(task, vocab, rules) for task in validation]
    record = {"label": args.label, "seed": args.seed, "world_version": WORLD_VERSION, "config": config.to_dict(),
              "learner": learner.name, "neighbors": args.neighbors if args.memoria else None, "code": code_version(),
              "machine": machine_info(), "time_limit_s": args.time_limit, "status": "ok",
              "started_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "checkpoints": {},
              "ui_open": live.ui_open}

    try:
        live.stage(0)
        for index, task in enumerate(sample_tasks("train", args.experiences, args.seed, "train"), 1):
            experience(task, rules)
            live.progress(index, args.experiences)
            if index % args.every == 0:
                point = {"loss": learner.evaluate_loss(validation_demos),
                         "teacher_forced": teacher_forced(learner, validation_demos, vocab),
                         **autonomous(learner, validation, vocab, rules),
                         "elapsed_s": round(time.perf_counter() - started, 1)}
                record["checkpoints"][index] = point
                loss = point["loss"]
                print(f"{index:5}  perda total={loss['all']:.3f} acao={loss['action']:.3f} obs={loss['observation']:.3f}"
                      f"  acao certa (com historico correto)={point['teacher_forced']:.2f}"
                      f"  episodio sozinho={point['success']:.2f}  {point['elapsed_s']:.0f}s", flush=True)
                live.checkpoint(experiencias=index, perda_acao=loss["action"], acerto_com_historico=point["teacher_forced"],
                                acerto_sozinho=point["success"], erro_mais_comum=next(iter(point["errors"]), None))
                check_time()
        if args.final_tasks:  # robustez da referência (parecer do revisor, 22/10/2026): só validação
            final = autonomous(learner, sample_tasks("train", args.final_tasks, args.seed, "validation"), vocab, rules)
            record["final_validation"] = {"tasks": args.final_tasks, "success": final["success"],
                                          "by_family": final["by_family"]}
            live.log(f"acerto sozinho final em {args.final_tasks} tarefas: {final['success']:.3f}")
            check_time()
        trained = learner.snapshot()
        live.stage(1)

        # Explicativo: padrões já vistos em pares novos versus padrões nunca vistos.
        patterns = {}
        for group in ("train", "new_pairing", "new_pattern"):
            families = FAMILIES["new_pairing"]  # mesmas famílias com chave nos três casos
            tasks = sample_tasks(group, 3 * len(families), args.seed, "validation", families)
            patterns[group] = autonomous(learner, tasks, vocab, rules)["success"]
            check_time()
        record["patterns"] = patterns

        # Explicativo: contrafactual em validação; só muda qual chave é compatível.
        pairs = [(task, counterfactual(task)) for task in sample_tasks("train", 6 * len(FAMILIES["train"]), args.seed, "validation")]
        pairs = [(task, twin) for task, twin in pairs if twin is not None]
        both = sum(autonomous(learner, [task], vocab, rules)["success"] and autonomous(learner, [twin], vocab, rules)["success"]
                   for task, twin in pairs)
        record["counterfactual"] = {"pairs": len(pairs), "both": both / len(pairs)}
        live.log(f"contrafactual: {record['counterfactual']['both']:.2f} em {len(pairs)} pares")
        check_time()
        live.stage(2)

        # Explicativo: readaptação à mudança de regra e retenção do que não mudou.
        changed = Rules.default().changed("door-push")
        kinds = set(RULE_CHANGES["door-push"])
        affected = [f for f in FAMILIES["train"] if kinds & set(f.split(":")[1].split(">"))]
        unaffected = [f for f in FAMILIES["train"] if f not in affected]
        learner.restore(trained)
        rule_eval = sample_tasks("train", 3 * len(affected), args.seed, "validation", affected)
        adaptation = sample_tasks("train", 64, args.seed, "adaptation", affected)
        record["rule_change"] = curve_after(experience, learner, rule_eval, adaptation, vocab, changed, (0, 4, 16, 64))
        record["retention"] = autonomous(
            learner, sample_tasks("train", 3 * len(unaffected), args.seed, "validation", unaffected), vocab, changed)["success"]
    except BudgetExceeded as exceeded:
        record["status"] = f"orcamento excedido: {exceeded}"

    if args.memoria:
        record["retrieval"] = learner.summary()
    record.update({"duration_s": round(time.perf_counter() - started, 1), "corrections_received": env_steps,
                   "peak_ram_bytes": peak_ram_bytes(),
                   "peak_vram_bytes": peak_vram_bytes()})
    last = record["checkpoints"][max(record["checkpoints"])] if record["checkpoints"] else {}
    if last:
        print("Erros no ultimo ponto:", last["errors"])
        print("Por familia:", {k: round(v, 2) for k, v in last["by_family"].items()})
    if "final_validation" in record:
        print(f"Acerto sozinho final ({args.final_tasks} tarefas de validacao): {record['final_validation']['success']:.3f}")
    if "patterns" in record:
        print("Padroes (familias com chave):", {k: round(v, 2) for k, v in record["patterns"].items()})
    if "counterfactual" in record:
        print("Contrafactual (acerta tarefa e gemea):", round(record["counterfactual"]["both"], 2),
              "em", record["counterfactual"]["pairs"], "pares")
    if "retention" in record:
        print("Mudanca de regra:", {k: round(v, 2) for k, v in record["rule_change"].items()},
              " retencao:", round(record["retention"], 2))
    directory = ROOT / "experiments" / WORLD_VERSION / "diagnostics"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{args.label}-seed{args.seed}.json"
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Estado: {record['status']}  Duracao: {record['duration_s']:.0f} s  Registro: {path}")
    live.end(record["status"], acerto_sozinho=last.get("success"), contrafactual=record.get("counterfactual", {}).get("both"),
             retencao=record.get("retention"), duracao_s=record["duration_s"])


if __name__ == "__main__":
    main()
