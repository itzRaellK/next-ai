"""Verifica o mundo v3-mapa (plano 09). Rode com NEXT_AI_WORLD=v3-mapa.

Confere que a regra escondida saiu do padrão do v2: nenhuma chave tem o padrão
da sua fechadura, só o par indicado pelo mapa abre, e chaves erradas também
aparecem em mapas. Também confere que toda tarefa tem solução e que os
aprendizes funcionam com o vocabulário maior.
"""

from collections import Counter
import sys

from next_ai.abstraction import world
from next_ai.abstraction.world import (
    FAMILIES, MAX_OBJECTS, RESERVED_PATTERNS, Rules, Vocabulary, World, counterfactual, sample_tasks, solve,
)


def check(count_per_group: int = 40) -> dict:
    assert world.MAP_WORLD and world.WORLD_VERSION == "v3-mapa", "rode com NEXT_AI_WORLD=v3-mapa"
    stats = Counter()
    for group in FAMILIES:
        for stream in ("train", "external"):
            for task in sample_tasks(group, count_per_group, 0, stream):
                stats["tarefas"] += 1
                objects = task.objects
                assert len(objects) <= MAX_OBJECTS
                plan = solve(task)
                assert plan is not None, task
                roles = dict(task.roles)
                for index in range(3):
                    if f"key{index}" not in roles:
                        continue
                    lock, key = roles[f"c{index}"], roles[f"key{index}"]
                    assert objects[key].pattern != objects[lock].pattern  # a igualdade não serve mais
                    probe = World(task)
                    assert probe.compatible(key, lock)
                    if f"decoy{index}" in roles:
                        stats["com chave errada mapeada"] += 1
                        decoy = roles[f"decoy{index}"]
                        assert not probe.compatible(decoy, lock)
                        assert any(o.kind == "map" and o.pattern2 == objects[decoy].pattern for o in objects)
                    stats["fechaduras"] += 1
                if group == "new_pattern":
                    for index in range(3):
                        if f"c{index}" in roles:
                            assert objects[roles[f"c{index}"]].pattern in RESERVED_PATTERNS
                twin = counterfactual(task)
                if twin is not None:
                    stats["gêmeas"] += 1
                    assert solve(twin) is not None
                    assert solve(twin) != plan or not any(a[0] == "unlock" for a in plan)
    return dict(stats)


def learners_act() -> None:
    from next_ai.abstraction.baseline import BaselineConfig, TransformerLearner
    from next_ai.abstraction.engine import AbstractionEngine, EngineConfig
    from next_ai.abstraction.protocol import decode_action, demonstration
    vocab = Vocabulary(0)
    assert vocab.size == 51  # 48 do v2 + kind:map + obj:8 e obj:9
    task = sample_tasks("train", 1, 0)[0]
    demo = demonstration(task, vocab, Rules.default())
    engine = AbstractionEngine(vocab, EngineConfig(), seed=0)
    net = TransformerLearner(vocab, BaselineConfig(device="cpu"), seed=0)
    for learner in (engine, net):
        assert decode_action(vocab, learner.act(demo[:6])) is not None
        learner.learn(demo, demo, [])


if __name__ == "__main__":
    try:
        result = check(int(sys.argv[1]) if len(sys.argv) > 1 else 40)
        learners_act()
    except AssertionError as error:
        print("FALHOU:", error)
        sys.exit(1)
    print("v3-mapa OK:", result)
