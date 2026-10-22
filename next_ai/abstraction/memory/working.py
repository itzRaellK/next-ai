"""Memória de trabalho (contrato A): o que está ativo na decisão atual.

Temporária e pequena. Não guarda conhecimento; seleciona o que o aprendiz usa agora.
"""

from next_ai.abstraction.memory.contracts import WorkingMemory


def build(memory, observed: list[int], scene, unit) -> WorkingMemory:
    """Monta a memória de trabalho de uma decisão.

    Premissa de percepção, como a do motor: o objetivo é o primeiro evento do
    episódio (o mundo o apresenta antes de tudo), sem saber o que ele significa.
    """
    events = memory.engine.perception.events(observed)
    goal = None
    if events:
        head, args = events[0][1][0], events[0][1][1:]
        goal = (head, memory.engine.perception.slot_of.get(args[0])) if args else (head, None)
    recent = sorted((slot, last) for slot, last in scene.last.items() if last)[-memory.config.retrieve_limit:]
    hypotheses = [(unit.uid, unit.confidence())] if unit is not None else []
    return WorkingMemory(goal, recent, hypotheses, [], memory.config.retrieve_limit)
