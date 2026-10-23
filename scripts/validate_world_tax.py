"""Verifica o mundo v3-taxonomia (plano 09). Rode com NEXT_AI_WORLD=v3-taxonomia.

Confere que toda tarefa tem solução; que a chave certa é sempre um tipo do
conceito da fechadura e a errada não; que o grupo new_pattern usa só pares
reservados (alcançáveis por transitividade) e os outros grupos só pares de
treino; e que os aprendizes funcionam com o vocabulário de 65 IDs.
"""

from collections import Counter
import sys

from next_ai.abstraction import world
from next_ai.abstraction.world import FAMILIES, MAX_OBJECTS, Rules, Vocabulary, World, counterfactual, sample_tasks, solve


def check(count_per_group: int = 40) -> dict:
    assert world.TAX_WORLD and world.WORLD_VERSION == "v3-taxonomia", "rode com NEXT_AI_WORLD=v3-taxonomia"
    held, train = set(world.TAX_HELD_PAIRS), set(world.TAX_TRAIN_PAIRS)
    assert not held & train and len(held | train) == 84
    for d, a in held:  # cada par reservado decorre de pares diretos do treino
        chain = [d] + list(world.ANCESTORS[d][: world.ANCESTORS[d].index(a) + 1])
        assert all((x, y) in train for x, y in zip(chain, chain[1:]))
    # Todas as tarefas de treino do protocolo (não só a amostra): toda chave tem conceito.
    # Uma amostra pequena deixou passar 7 em 16.000 sem solução (23/10/2026).
    for task in sample_tasks("train", 16000, 0, "train"):
        roles = dict(task.roles)
        assert all(task.objects[roles[f"key{i}"]].pattern is not None for i in range(3) if f"key{i}" in roles), task
    stats = Counter()
    for group in FAMILIES:
        for stream in ("train", "external"):
            for task in sample_tasks(group, count_per_group, 0, stream):
                stats["tarefas"] += 1
                assert len(task.objects) <= MAX_OBJECTS
                assert solve(task) is not None, task
                roles, probe = dict(task.roles), World(task)
                for index in range(3):
                    if f"key{index}" not in roles:
                        continue
                    lock, key = roles[f"c{index}"], roles[f"key{index}"]
                    pair = (task.objects[key].pattern, task.objects[lock].pattern)
                    assert probe.compatible(key, lock)
                    assert pair in (held if group == "new_pattern" else train), (group, pair)
                    stats["fechaduras"] += 1
                    if f"decoy{index}" in roles:
                        assert not probe.compatible(roles[f"decoy{index}"], lock)
                        stats["com chave errada"] += 1
                twin = counterfactual(task)
                if twin is not None:
                    stats["gêmeas"] += 1
                    assert solve(twin) is not None
    return dict(stats)


def learners_act() -> None:
    from next_ai.abstraction.baseline import BaselineConfig, TransformerLearner
    from next_ai.abstraction.engine import AbstractionEngine, EngineConfig
    from next_ai.abstraction.protocol import decode_action, demonstration
    vocab = Vocabulary(0)
    assert vocab.size == 65  # 48 do v2 - 16 padrões + 33 conceitos
    demo = demonstration(sample_tasks("train", 1, 0)[0], vocab, Rules.default())
    for learner in (AbstractionEngine(vocab, EngineConfig(), seed=0), TransformerLearner(vocab, BaselineConfig(device="cpu"), seed=0)):
        assert decode_action(vocab, learner.act(demo[:6])) is not None
        learner.learn(demo, demo, [])


if __name__ == "__main__":
    try:
        result = check(int(sys.argv[1]) if len(sys.argv) > 1 else 40)
        learners_act()
    except AssertionError as error:
        print("FALHOU:", repr(error))
        sys.exit(1)
    print("v3-taxonomia OK:", result)
