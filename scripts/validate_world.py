"""Revalida o mundo sintético antes de treinar (decisão 018).

Confere solução, demonstrações, distribuição das escolhas de chave, gêmeos
contrafactuais e possíveis vazamentos da resposta nas observações. Não usa
nenhum aprendiz e não lê a origem externa.
"""

from collections import Counter

from next_ai.abstraction.world import (
    FAMILIES, GROUPS, RESERVED_LOCK_PAIRS, SYMBOLS, TRAIN_PATTERNS, WORLD_VERSION,
    counterfactual, equality_needed, make_task, rollout, sample_tasks, solve,
)


def key_choice_stats(decoy_rate: float, count: int = 3000) -> dict:
    families = FAMILIES["train"]
    tasks = [make_task(families[i % len(families)], i, "train", "train", decoy_rate) for i in range(count)]
    cases = [case for task in tasks for case in equality_needed(task)]
    return {"escolhas": len(cases), "igualdade_necessaria": sum(cases) / len(cases),
            "tarefas_sem_escolha_de_chave": sum(not equality_needed(t) for t in tasks) / len(tasks)}


def leak_checks(count: int = 3000) -> dict:
    """Nada além da igualdade de padrões deve indicar a chave certa."""
    earlier = lower = total = 0
    for task in sample_tasks("train", count, 0, "train"):
        roles = dict(task.roles)
        for index in range(3):
            if f"decoy{index}" in roles:
                key, decoy = roles[f"key{index}"], roles[f"decoy{index}"]
                total += 1
                earlier += key < decoy  # posição e ordem de aparição nos eventos
                lower += task.objects[key].pattern < task.objects[decoy].pattern
    return {"pares_chave_certa_e_errada": total, "certa_aparece_antes": earlier / total,
            "certa_tem_padrao_menor": lower / total,
            "simbolos_de_papel_no_vocabulario": [s for s in SYMBOLS if s.startswith(("role", "key", "decoy"))]}


def kind_pattern_spread(count: int = 3000) -> dict:
    """Frequência relativa de cada padrão por tipo trancado (uniforme = 1,0)."""
    counts = {kind: Counter() for kind in RESERVED_LOCK_PAIRS}
    for task in sample_tasks("train", count, 0, "train"):
        for obj in task.objects:
            if obj.kind in counts:
                counts[obj.kind][obj.pattern] += 1
    spread = {}
    for kind, counter in counts.items():
        allowed = [p for p in TRAIN_PATTERNS if p not in RESERVED_LOCK_PAIRS[kind]]
        mean = sum(counter.values()) / len(allowed)
        spread[kind] = (round(min(counter[p] for p in allowed) / mean, 2), round(max(counter[p] for p in allowed) / mean, 2))
    return spread


def main():
    print("Versao do mundo:", WORLD_VERSION)
    for group in GROUPS:
        tasks = sample_tasks(group, 200, 0, "validation")
        solved = sum(rollout(task, solve(task))[1] for task in tasks)
        print(f"  {group:16} resolvidas pelas demonstracoes: {solved}/{len(tasks)}")
    for rate in (0.6, 0.7):
        print(f"Chaves erradas junto da certa com taxa {rate}:", key_choice_stats(rate))
    print("Vazamentos:", leak_checks())
    print("Uniformidade padrao x tipo (min, max relativo):", kind_pattern_spread())
    twins = [counterfactual(task) for task in sample_tasks("train", 500, 0, "validation")]
    twins = [twin for twin in twins if twin is not None]
    print(f"Gemeos contrafactuais em 500 tarefas de validacao: {len(twins)},"
          f" resolvidos: {sum(rollout(t, solve(t))[1] for t in twins)}")


if __name__ == "__main__":
    main()
