"""Mostra o mundo sintético do plano 04: grupos, soluções e um episódio codificado.

Não há aprendiz nem treino. O planejador usa as regras verdadeiras só para
conferir que as tarefas têm solução e medir o tamanho mínimo dos planos.
"""

from statistics import mean

from next_ai.abstraction.world import FAMILIES, GROUPS, Rules, Vocabulary, rollout, sample_tasks, solve


def summarize(group: str, count: int, seed: int) -> dict:
    vocab = Vocabulary(seed=0)
    lengths, tokens, solved = [], [], 0
    for task in sample_tasks(group, count, seed):
        plan = solve(task)
        if plan is None:
            continue
        events, success = rollout(task, plan)
        solved += success
        lengths.append(len(plan))
        tokens.append(len(vocab.encode(events)))
    return {"families": len(FAMILIES[group]), "tasks": count, "solved": solved,
            "plan_mean": mean(lengths), "plan_max": max(lengths), "tokens_max": max(tokens)}


def main():
    print("Grupos do mundo sintetico (solucao pelo planejador com as regras verdadeiras):")
    for group in GROUPS:
        info = summarize(group, 200, seed=0)
        print(f"  {group:16} familias={info['families']:2}  resolvidas={info['solved']}/{info['tasks']}"
              f"  passos medio={info['plan_mean']:.1f} max={info['plan_max']}  tokens max={info['tokens_max']}")

    task = next(task for task in sample_tasks("train", 40, seed=0) if task.family.startswith("chain:"))
    plan = solve(task)
    events, _ = rollout(task, plan)
    vocab = Vocabulary(seed=0)
    print(f"\nExemplo: familia {task.family}, objetivo {task.goal}")
    print("Papeis (so para avaliacao):", dict(task.roles))
    for event in events:
        print("  ", " ".join(event), "->", vocab.encode([event]))
    print("O aprendiz ve apenas os numeros, em sequencia:", vocab.encode(events)[:24], "...")

    changed = Rules.default().changed("door-push")
    door = next(task for task in sample_tasks("train", 40, seed=0) if task.family == "open:door")
    old_plan = solve(door)
    print("\nMudanca de regra 'door-push':")
    print("  plano antigo:", old_plan, "-> sucesso:", rollout(door, old_plan, changed)[1])
    print("  plano novo:  ", solve(door, changed))
    print("\nNenhum aprendiz foi criado ou treinado.")


if __name__ == "__main__":
    main()
