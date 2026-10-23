"""Mundo sintético com regras escondidas em níveis (plano 04, passo 1).

É a fonte de experiência para comparar um aprendiz com unidades fixas e um que
forma as próprias unidades. O aprendiz recebe somente IDs inteiros; os nomes
legíveis existem para testes, avaliação e depuração e não devem chegar a ele.

Níveis escondidos:
1. Transições primitivas: cada ação muda ou não o estado de um objeto.
2. Procedimentos: cada tipo de recipiente abre com uma sequência própria.
3. Objetivos: pegar um item pode exigir abrir recipientes em cadeia.
"""

from collections import Counter, deque
from dataclasses import dataclass
import json
import os
from pathlib import Path
import random

# Variante do mundo, escolhida antes de importar (plano 09). Sem a variável, é o v2 de sempre.
#   v3-mapa: a chave certa é a indicada por um mapa (padrão da fechadura, padrão da chave);
#            chave e fechadura têm padrões diferentes. A relação envolve três objetos.
#   v3-taxonomia: o "padrão" é um conceito de uma taxonomia real de animais (Wikidata, CC0);
#            a chave abre se o conceito dela é um tipo do conceito da fechadura.
#   v3-atualidades: países e organizações internacionais reais (Wikidata, CC0);
#            a chave (país) abre a fechadura (organização) se o país é membro dela.
VARIANT = os.environ.get("NEXT_AI_WORLD", "v2")
if VARIANT not in ("v2", "v3-mapa", "v3-taxonomia", "v3-atualidades"):
    raise ValueError(f"Variante de mundo desconhecida: {VARIANT}.")
MAP_WORLD = VARIANT == "v3-mapa"
TAX_WORLD = VARIANT == "v3-taxonomia"
NEWS_WORLD = VARIANT == "v3-atualidades"


ACTIONS = ("take", "unlock", "turn", "pull", "lift", "push")
TRAIN_KINDS = ("door", "drawer", "box", "safe", "cabinet")
NEW_KINDS = ("chest",)  # mecanismo reservado: só aparece na avaliação
CONTAINER_KINDS = TRAIN_KINDS + NEW_KINDS
ITEM_KINDS = ("key", "gem")
OTHER_KINDS = ("map",) if MAP_WORLD else ()  # mapa: não se pega nem se abre; só informa
TRAIN_PATTERNS = tuple(range(12))
RESERVED_PATTERNS = tuple(range(12, 16))

if TAX_WORLD:
    # Conceitos reais: o número do padrão é a posição do conceito no arquivo processado.
    _TAXONOMY = json.loads((Path(__file__).resolve().parents[2] / "data" / "real" / "taxonomia-animais.json")
                           .read_text(encoding="utf-8"))["conceitos"]
    CONCEPTS = tuple(item["nome"] for item in _TAXONOMY)
    _INDEX = {name: index for index, name in enumerate(CONCEPTS)}
    PARENT = tuple(_INDEX.get(item["pai"]) for item in _TAXONOMY)
    ANCESTORS = []
    for _index in range(len(CONCEPTS)):
        _chain, _up = [], PARENT[_index]
        while _up is not None:
            _chain.append(_up)
            _up = PARENT[_up]
        ANCESTORS.append(tuple(_chain))  # do pai à raiz
    DESCENDANTS = tuple(frozenset(d for d in range(len(CONCEPTS)) if a in ANCESTORS[d]) for a in range(len(CONCEPTS)))
    # Pares "d é um tipo de a". Os diretos vão todos para o treino; os de distância >= 2 são
    # sorteados (metade por distância) entre treino e reservados, que só a transitividade alcança.
    _far = {}
    TAX_TRAIN_PAIRS = []
    for _d in range(len(CONCEPTS)):
        for _distance, _a in enumerate(ANCESTORS[_d], 1):
            (TAX_TRAIN_PAIRS.append((_d, _a)) if _distance == 1 else _far.setdefault(_distance, []).append((_d, _a)))
    TAX_HELD_PAIRS = []
    _split = random.Random("v3-taxonomia|pares")
    for _distance in sorted(_far):
        _pairs = sorted(_far[_distance])
        _split.shuffle(_pairs)
        TAX_HELD_PAIRS += _pairs[: len(_pairs) // 2]
        TAX_TRAIN_PAIRS += _pairs[len(_pairs) // 2:]
    TAX_TRAIN_PAIRS, TAX_HELD_PAIRS = tuple(sorted(TAX_TRAIN_PAIRS)), tuple(sorted(TAX_HELD_PAIRS))
    TRAIN_PATTERNS, RESERVED_PATTERNS = tuple(range(len(CONCEPTS))), ()

if NEWS_WORLD:
    # Conceitos: as organizações primeiro, depois os países. Filiações reais, como estão no Wikidata.
    _NEWS = json.loads((Path(__file__).resolve().parents[2] / "data" / "real" / "atualidades.json")
                       .read_text(encoding="utf-8"))
    ORGANIZATIONS = tuple(_NEWS["organizacoes"])
    CONCEPTS = ORGANIZATIONS + tuple(_NEWS["paises"])
    _INDEX = {name: index for index, name in enumerate(CONCEPTS)}
    MEMBERSHIPS = frozenset((_INDEX[country], _INDEX[org]) for country, org in _NEWS["filiacoes"])
    ORGS_OF = {c: frozenset(o for k, o in MEMBERSHIPS if k == c) for c in range(len(ORGANIZATIONS), len(CONCEPTS))}
    # Um quarto das filiações fica reservado, sem tirar de nenhum país a última filiação de
    # treino nem deixar uma organização com menos de 2 membros no treino.
    _split = random.Random("v3-atualidades|filiacoes")
    _pairs = sorted(MEMBERSHIPS)
    _split.shuffle(_pairs)
    _held, _left_country, _left_org = [], Counter(c for c, _ in _pairs), Counter(o for _, o in _pairs)
    for _country, _org in _pairs:
        if len(_held) >= len(_pairs) // 4:
            break
        if _left_country[_country] > 1 and _left_org[_org] > 2:
            _held.append((_country, _org))
            _left_country[_country] -= 1
            _left_org[_org] -= 1
    NEWS_HELD_PAIRS = tuple(sorted(_held))
    NEWS_TRAIN_PAIRS = tuple(sorted(MEMBERSHIPS - set(_held)))
    TRAIN_PATTERNS, RESERVED_PATTERNS = tuple(range(len(CONCEPTS))), ()
MAX_OBJECTS = 10 if MAP_WORLD else 8  # no v3-mapa, os mapas ocupam vagas: mais espaço para chaves erradas
MAX_STEPS = 40

# Regra escondida de abertura. Ação fora da ordem falha e reinicia o progresso.
DEFAULT_OPENING = {
    "door": ("turn", "pull"),
    "drawer": ("pull",),
    "box": ("lift",),
    "safe": ("unlock", "turn", "pull"),
    "cabinet": ("unlock", "pull"),
    "chest": ("unlock", "lift"),  # combina peças de cofre/armário e caixa
}
RULE_CHANGES = {
    "door-push": {"door": ("turn", "push")},
    "box-turn": {"box": ("turn", "lift")},
}
# Cadeias "chave dentro de A abre B" que nunca aparecem no treino.
RESERVED_PAIRS = (("drawer", "safe"), ("box", "cabinet"), ("safe", "cabinet"))
WORLD_VERSION = "v2" if VARIANT == "v2" else VARIANT  # v2: decisão 018; a v1 correlacionava tipo e padrão
# Pares (tipo, padrão) que nunca aparecem como fechadura no treino. Esses
# padrões aparecem em outros tipos e em chaves, então seus embeddings são
# treinados: o diagnóstico "new_pairing" testa padrões conhecidos em pares novos.
RESERVED_LOCK_PAIRS = {"safe": (0, 1), "cabinet": (2, 3)}
# Probabilidade de uma chave errada ficar junto da certa, tornando a igualdade
# de padrões necessária para escolher. Fora disso, há tarefas em que a relação
# não importa, para o aprendiz precisar descobrir quando ela é relevante.
DECOY_RATE = 0.6
SPARE_KEY_RATE = 0.3

EVENT_TYPES = (
    "ev:goal_open", "ev:goal_hold", "ev:see", "ev:ok", "ev:fail",
    "ev:opened", "ev:held", "ev:success", "ev:timeout",
)


def obj_symbol(slot: int) -> str:
    return f"obj:{slot}"


def pattern_symbol(pattern) -> str:
    return "pattern:none" if pattern is None else f"pattern:{pattern}"


SYMBOLS = (
    EVENT_TYPES
    + tuple(f"act:{name}" for name in ACTIONS)
    + tuple(f"kind:{kind}" for kind in CONTAINER_KINDS + ITEM_KINDS + OTHER_KINDS)
    + ("pattern:none",)
    + tuple(pattern_symbol(value) for value in TRAIN_PATTERNS + RESERVED_PATTERNS)
    + tuple(obj_symbol(slot) for slot in range(MAX_OBJECTS))
)


@dataclass(frozen=True)
class Rules:
    """Verdade de base das aberturas; pode ser trocada para medir readaptação."""

    opening: tuple

    @classmethod
    def default(cls) -> "Rules":
        return cls(tuple(sorted(DEFAULT_OPENING.items())))

    def sequence(self, kind: str) -> tuple:
        return dict(self.opening)[kind]

    def needs_key(self, kind: str) -> bool:
        return "unlock" in self.sequence(kind)

    def changed(self, name: str) -> "Rules":
        return Rules(tuple(sorted({**dict(self.opening), **RULE_CHANGES[name]}.items())))


@dataclass(frozen=True)
class Obj:
    kind: str
    pattern: int | None = None  # fechadura do recipiente ou formato da chave
    inside: int | None = None   # posição do recipiente que guarda o item
    pattern2: int | None = None  # só no mapa (v3-mapa): o padrão da chave que abre a fechadura `pattern`


# Origens independentes de tarefas. "external" é exclusiva da avaliação final:
# nenhum currículo, ajuste ou aprendiz pode pedir tarefas dela.
STREAMS = ("train", "validation", "adaptation", "external")


@dataclass(frozen=True)
class Task:
    family: str
    group: str
    seed: int
    objects: tuple
    goal: tuple       # ("open", posição) ou ("hold", posição)
    roles: tuple      # papel -> posição, para avaliação; não é observado
    stream: str = "train"

    @property
    def split(self) -> str:
        return "train" if self.group == "train" else "reserved"


def _families() -> dict[str, list[str]]:
    locked = [kind for kind in TRAIN_KINDS if "unlock" in DEFAULT_OPENING[kind]]
    train = [f"{goal}:{kind}" for kind in TRAIN_KINDS for goal in ("open", "fetch")]
    train += [f"chain:{a}>{b}" for a in TRAIN_KINDS for b in locked if a != b and (a, b) not in RESERVED_PAIRS]
    return {
        "train": train,
        "new_combination": [f"chain:{a}>{b}" for a, b in RESERVED_PAIRS],
        "chain3": [f"chain3:{a}>{b}>{c}" for a in ("door", "drawer", "box") for b in locked for c in locked if b != c],
        "new_mechanism": ["open:chest", "fetch:chest", "chain:door>chest", "chain:chest>safe"],
        "new_pattern": list(train),  # mesmas famílias, com padrões nunca vistos
        # Diagnóstico, fora da regra de decisão: famílias com cofre ou armário.
        "new_pairing": [family for family in train if set(RESERVED_LOCK_PAIRS) & set(family.split(":")[1].split(">"))],
    }


FAMILIES = _families()
GROUPS = tuple(FAMILIES)


def make_task(family: str, seed: int, group: str = "train", stream: str = "train",
              decoy_rate: float = DECOY_RATE) -> Task:
    """Monta uma tarefa determinística: mesmos argumentos, mesmos objetos."""
    if family not in FAMILIES[group]:
        raise ValueError(f"A família {family} não pertence ao grupo {group}.")
    if stream not in STREAMS:
        raise ValueError(f"Origem de tarefas desconhecida: {stream}.")
    if TAX_WORLD:
        return _make_task_taxonomy(family, seed, group, stream, decoy_rate)
    if NEWS_WORLD:
        return _make_task_news(family, seed, group, stream, decoy_rate)
    rng = random.Random(f"{WORLD_VERSION}|{stream}|{family}|{group}|{seed}")
    free = list(RESERVED_PATTERNS if group == "new_pattern" else TRAIN_PATTERNS)
    rng.shuffle(free)

    def lock_pattern(kind):
        """Padrão distinto, com a mesma distribuição para fechaduras e chaves erradas."""
        if group == "new_pairing" and kind in RESERVED_LOCK_PAIRS:
            options = [value for value in RESERVED_LOCK_PAIRS[kind] if value in free]
        elif group == "new_pattern":
            options = [value for value in free if value in RESERVED_PATTERNS]  # no v2, são todos
        else:
            options = [value for value in free if value not in RESERVED_LOCK_PAIRS.get(kind, ())]
        if not options:
            return None
        choice = rng.choice(options)
        free.remove(choice)
        return choice

    def fresh():
        """Padrão ainda não usado na tarefa (v3-mapa): chaves e mapas não seguem o padrão da fechadura."""
        pool = [value for value in free if value in RESERVED_PATTERNS] if group == "new_pattern" else []
        pool = pool or list(free)
        if not pool:
            return None
        choice = rng.choice(pool)
        free.remove(choice)
        return choice

    if MAP_WORLD and group == "new_pattern":
        free.extend(value for value in TRAIN_PATTERNS)  # fechaduras nunca vistas; chaves podem usar os outros
        rng.shuffle(free)

    rules = Rules.default()
    goal_kind, spec = family.split(":")
    chain = spec.split(">")
    specs = {}  # papel -> (tipo, padrão, papel do recipiente que o guarda)

    for index, kind in enumerate(chain):
        specs[f"c{index}"] = (kind, lock_pattern(kind), None)
    for index, kind in enumerate(chain):
        if rules.needs_key(kind):
            # A chave do primeiro recipiente fica no chão; as outras, dentro do anterior.
            holder = None if index == 0 else f"c{index - 1}"
            if MAP_WORLD:
                key_pattern = fresh()
                specs[f"key{index}"] = ("key", key_pattern, holder)
                specs[f"map{index}"] = ("map", (specs[f"c{index}"][1], key_pattern), None)
            else:
                specs[f"key{index}"] = ("key", specs[f"c{index}"][1], holder)
        elif index > 0:
            raise ValueError(f"Na família {family}, o recipiente {kind} precisaria de chave.")
    last = f"c{len(chain) - 1}"
    if goal_kind == "open":
        goal_role = last
    else:
        specs["gem"] = ("gem", None, last)
        goal_role = "gem"

    # Chaves erradas junto da certa: só a igualdade de padrões distingue as duas.
    # No v3-mapa, a chave errada também aparece num mapa, que aponta para outra fechadura:
    # "pegue a chave que está num mapa" não basta; é preciso o mapa da fechadura certa.
    for index, kind in enumerate(chain):
        room = MAX_OBJECTS - (2 if MAP_WORLD else 1)
        if f"key{index}" in specs and len(specs) <= room and rng.random() < decoy_rate:
            pattern = fresh() if MAP_WORLD else lock_pattern(kind)
            other = fresh() if MAP_WORLD else None
            if pattern is not None and (not MAP_WORLD or other is not None):
                specs[f"decoy{index}"] = ("key", pattern, specs[f"key{index}"][2])
                if MAP_WORLD:
                    specs[f"decoymap{index}"] = ("map", (other, pattern), None)
    # Distratores: recipientes extras e, às vezes, uma chave que não abre nada necessário.
    for index in range(rng.randint(0, 2)):
        kind = rng.choice(TRAIN_KINDS)
        pattern = lock_pattern(kind) if len(specs) < MAX_OBJECTS else None
        if pattern is not None:
            specs[f"extra{index}"] = (kind, pattern, None)
    if rng.random() < SPARE_KEY_RATE and len(specs) < MAX_OBJECTS and free:
        holders = [None] + [role for role in specs if role.startswith("extra")]
        specs["spare"] = ("key", free.pop(), rng.choice(holders))

    order = list(specs)
    rng.shuffle(order)  # a posição não revela o papel
    slot = {role: index for index, role in enumerate(order)}
    def build(kind, pattern, holder):
        inside = None if holder is None else slot[holder]
        if kind == "map":
            return Obj(kind, pattern[0], inside, pattern[1])
        return Obj(kind, pattern, inside)

    objects = tuple(build(*specs[role]) for role in order)
    goal = ("open" if goal_kind == "open" else "hold", slot[goal_role])
    return Task(family, group, seed, objects, goal, tuple(sorted(slot.items())), stream)


def _make_task_taxonomy(family: str, seed: int, group: str, stream: str, decoy_rate: float) -> Task:
    """Tarefa do v3-taxonomia: a mesma estrutura do v2, com conceitos reais no lugar dos padrões."""
    rng = random.Random(f"{WORLD_VERSION}|{stream}|{family}|{group}|{seed}")
    allowed = {}  # fechadura -> chaves permitidas neste grupo
    for descendant, ancestor in (TAX_HELD_PAIRS if group == "new_pattern" else TAX_TRAIN_PAIRS):
        allowed.setdefault(ancestor, []).append(descendant)
    used = set()

    def pick(options):
        options = sorted(set(options) - used)
        if not options:
            return None
        choice = rng.choice(options)
        used.add(choice)
        return choice

    def lock_concept():
        return pick(a for a, ds in allowed.items() if set(ds) - used)

    def wrong_concept(lock):
        """Chave errada, de preferência "quase certa": do ramo vizinho, sob o mesmo pai."""
        wrong = [c for c in range(len(CONCEPTS)) if c != lock and c not in DESCENDANTS[lock]]
        up = PARENT[lock]
        near = [c for c in wrong if up is not None and c in DESCENDANTS[up] and c not in used]
        return pick(near) if near else pick(wrong)

    rules = Rules.default()
    goal_kind, spec = family.split(":")
    chain = spec.split(">")
    specs, keys = {}, {}
    for index, kind in enumerate(chain):
        if rules.needs_key(kind):
            # A chave é sorteada logo depois da fechadura: sorteada depois de todas, a fechadura
            # seguinte podia consumir o único conceito que servia, e a tarefa ficava sem solução.
            lock = lock_concept()
            specs[f"c{index}"] = (kind, lock, None)
            keys[index] = pick(allowed[lock])
        else:
            specs[f"c{index}"] = (kind, pick(range(len(CONCEPTS))), None)
    for index, kind in enumerate(chain):
        if rules.needs_key(kind):
            holder = None if index == 0 else f"c{index - 1}"
            specs[f"key{index}"] = ("key", keys[index], holder)
        elif index > 0:
            raise ValueError(f"Na família {family}, o recipiente {kind} precisaria de chave.")
    last = f"c{len(chain) - 1}"
    if goal_kind == "open":
        goal_role = last
    else:
        specs["gem"] = ("gem", None, last)
        goal_role = "gem"
    for index, kind in enumerate(chain):
        if f"key{index}" in specs and len(specs) < MAX_OBJECTS and rng.random() < decoy_rate:
            concept = wrong_concept(specs[f"c{index}"][1])
            if concept is not None:
                specs[f"decoy{index}"] = ("key", concept, specs[f"key{index}"][2])
    for index in range(rng.randint(0, 2)):
        if len(specs) < MAX_OBJECTS:
            concept = pick(range(len(CONCEPTS)))
            if concept is not None:
                specs[f"extra{index}"] = (rng.choice(TRAIN_KINDS), concept, None)
    if rng.random() < SPARE_KEY_RATE and len(specs) < MAX_OBJECTS:
        concept = pick(range(len(CONCEPTS)))
        if concept is not None:
            holders = [None] + [role for role in specs if role.startswith("extra")]
            specs["spare"] = ("key", concept, rng.choice(holders))

    order = list(specs)
    rng.shuffle(order)
    slot = {role: index for index, role in enumerate(order)}
    objects = tuple(Obj(kind, concept, None if holder is None else slot[holder])
                    for kind, concept, holder in (specs[role] for role in order))
    goal = ("open" if goal_kind == "open" else "hold", slot[goal_role])
    return Task(family, group, seed, objects, goal, tuple(sorted(slot.items())), stream)


def _make_task_news(family: str, seed: int, group: str, stream: str, decoy_rate: float) -> Task:
    """Tarefa do v3-atualidades: fechaduras são organizações; chaves, países membros."""
    rng = random.Random(f"{WORLD_VERSION}|{stream}|{family}|{group}|{seed}")
    allowed = {}  # organização -> países permitidos neste grupo
    for country, org in (NEWS_HELD_PAIRS if group == "new_pattern" else NEWS_TRAIN_PAIRS):
        allowed.setdefault(org, []).append(country)
    used = set()

    def pick(options):
        options = sorted(set(options) - used)
        if not options:
            return None
        choice = rng.choice(options)
        used.add(choice)
        return choice

    def wrong_country(org, key):
        """País que não é membro; de preferência "parecido" com a chave certa (outra organização em comum)."""
        wrong = [c for c in ORGS_OF if (c, org) not in MEMBERSHIPS]
        near = [c for c in wrong if key is not None and ORGS_OF[c] & ORGS_OF[key] and c not in used]
        return pick(near) if near else pick(wrong)

    rules = Rules.default()
    goal_kind, spec = family.split(":")
    chain = spec.split(">")
    specs, keys = {}, {}
    for index, kind in enumerate(chain):
        if rules.needs_key(kind):
            org = pick(o for o, cs in allowed.items() if set(cs) - used)
            specs[f"c{index}"] = (kind, org, None)
            keys[index] = pick(allowed[org])  # logo depois da fechadura (lição do v3-taxonomia)
        else:
            specs[f"c{index}"] = (kind, pick(range(len(CONCEPTS))), None)
    for index, kind in enumerate(chain):
        if rules.needs_key(kind):
            specs[f"key{index}"] = ("key", keys[index], None if index == 0 else f"c{index - 1}")
        elif index > 0:
            raise ValueError(f"Na família {family}, o recipiente {kind} precisaria de chave.")
    last = f"c{len(chain) - 1}"
    if goal_kind == "open":
        goal_role = last
    else:
        specs["gem"] = ("gem", None, last)
        goal_role = "gem"
    for index, kind in enumerate(chain):
        if f"key{index}" in specs and len(specs) < MAX_OBJECTS and rng.random() < decoy_rate:
            concept = wrong_country(specs[f"c{index}"][1], keys[index])
            if concept is not None:
                specs[f"decoy{index}"] = ("key", concept, specs[f"key{index}"][2])
    for index in range(rng.randint(0, 2)):
        if len(specs) < MAX_OBJECTS:
            concept = pick(range(len(CONCEPTS)))
            if concept is not None:
                specs[f"extra{index}"] = (rng.choice(TRAIN_KINDS), concept, None)
    if rng.random() < SPARE_KEY_RATE and len(specs) < MAX_OBJECTS:
        concept = pick(ORGS_OF)
        if concept is not None:
            holders = [None] + [role for role in specs if role.startswith("extra")]
            specs["spare"] = ("key", concept, rng.choice(holders))

    order = list(specs)
    rng.shuffle(order)
    slot = {role: index for index, role in enumerate(order)}
    objects = tuple(Obj(kind, concept, None if holder is None else slot[holder])
                    for kind, concept, holder in (specs[role] for role in order))
    goal = ("open" if goal_kind == "open" else "hold", slot[goal_role])
    return Task(family, group, seed, objects, goal, tuple(sorted(slot.items())), stream)


def counterfactual(task: Task) -> Task | None:
    """Gêmeo da tarefa em que só muda qual chave é compatível.

    Objetos, posições e objetivo continuam iguais; os padrões da chave certa e
    da chave errada que está junto dela são trocados. Quem segue a relação
    acerta nas duas versões; quem decorou associações acerta só em uma.
    """
    roles = dict(task.roles)
    swaps = [(f"key{index}", f"decoy{index}") for index in range(3) if f"decoy{index}" in roles]
    if not swaps:
        return None
    objects = list(task.objects)
    for key_role, decoy_role in swaps:
        key, decoy = roles[key_role], roles[decoy_role]
        objects[key], objects[decoy] = (Obj("key", objects[decoy].pattern, objects[key].inside),
                                        Obj("key", objects[key].pattern, objects[decoy].inside))
        roles[key_role], roles[decoy_role] = decoy, key
    return Task(task.family, task.group, task.seed, tuple(objects), task.goal, tuple(sorted(roles.items())), task.stream)


def equality_needed(task: Task) -> list[bool]:
    """Para cada fechadura que o plano precisa abrir: há outra chave junto da certa?"""
    roles = dict(task.roles)
    cases = []
    for index in range(3):
        if f"key{index}" not in roles:
            continue
        key = task.objects[roles[f"key{index}"]]
        others = [obj for slot, obj in enumerate(task.objects)
                  if obj.kind == "key" and slot != roles[f"key{index}"] and obj.inside == key.inside]
        cases.append(bool(others))
    return cases


def sample_tasks(group: str, count: int, seed: int = 0, stream: str = "train", families: list[str] | None = None) -> list[Task]:
    """Percorre as famílias do grupo de forma equilibrada e determinística."""
    families = list(families or FAMILIES[group])
    random.Random(f"order|{stream}|{group}|{seed}").shuffle(families)
    return [make_task(families[index % len(families)], seed * 100_000 + index, group, stream) for index in range(count)]


def action_event(action: tuple) -> tuple:
    name, target, *extra = action
    return (f"act:{name}", obj_symbol(target), *(obj_symbol(value) for value in extra))


class World:
    """Executa uma tarefa. O aprendiz intervém com step(ação) e observa eventos."""

    def __init__(self, task: Task, rules: Rules | None = None, max_steps: int = MAX_STEPS):
        self.task = task
        self.rules = rules or Rules.default()
        self.max_steps = max_steps
        self.reset()

    def reset(self) -> list[tuple]:
        count = len(self.task.objects)
        self.progress = [0] * count
        self.opened = [False] * count
        self.held = set()
        self.steps = 0
        self.done = False
        self.success = False
        goal, target = self.task.goal
        return [(f"ev:goal_{goal}", obj_symbol(target))] + [self._see(slot) for slot in range(count) if self.visible(slot)]

    def visible(self, slot: int) -> bool:
        holder = self.task.objects[slot].inside
        return holder is None or self.opened[holder]

    def _see(self, slot: int) -> tuple:
        obj = self.task.objects[slot]
        if obj.kind == "map":
            return ("ev:see", obj_symbol(slot), "kind:map", pattern_symbol(obj.pattern), pattern_symbol(obj.pattern2))
        return ("ev:see", obj_symbol(slot), f"kind:{obj.kind}", pattern_symbol(obj.pattern))

    def compatible(self, key_slot: int, lock_slot: int) -> bool:
        """A chave abre a fechadura? v2: padrões iguais. v3-mapa: um mapa visível liga os dois. v3-taxonomia: é um tipo de."""
        key, lock = self.task.objects[key_slot], self.task.objects[lock_slot]
        if NEWS_WORLD:  # o país é membro da organização
            return (key.pattern, lock.pattern) in MEMBERSHIPS
        if TAX_WORLD:  # "é um tipo de": o conceito da chave descende do da fechadura
            return key.pattern is not None and lock.pattern is not None and key.pattern in DESCENDANTS[lock.pattern]
        if not MAP_WORLD:
            return key.pattern == lock.pattern
        return any(item.kind == "map" and item.pattern == lock.pattern and item.pattern2 == key.pattern
                   and self.visible(slot) for slot, item in enumerate(self.task.objects))

    def step(self, action: tuple) -> list[tuple]:
        if self.done:
            raise RuntimeError("O episódio terminou; use reset().")
        name, target, *extra = action
        if name not in ACTIONS or any(not isinstance(value, int) or not 0 <= value < MAX_OBJECTS for value in (target, *extra)):
            raise ValueError(f"Ação fora do vocabulário: {action}.")
        self.steps += 1
        events = [action_event(action)] + self._apply(name, target, extra)
        if self._goal_reached():
            self.done = self.success = True
            events.append(("ev:success",))
        elif self.steps >= self.max_steps:
            self.done = True
            events.append(("ev:timeout",))
        return events

    def fail_step(self) -> list[tuple]:
        """Conta uma tentativa malformada do aprendiz como passo perdido."""
        if self.done:
            raise RuntimeError("O episódio terminou; use reset().")
        self.steps += 1
        events = [("ev:fail",)]
        if self.steps >= self.max_steps:
            self.done = True
            events.append(("ev:timeout",))
        return events

    def _apply(self, name: str, target: int, extra: list) -> list[tuple]:
        objects = self.task.objects
        fail = [("ev:fail",)]
        if target >= len(objects) or not self.visible(target):
            return fail
        obj = objects[target]
        if name == "take":
            if extra or obj.kind not in ITEM_KINDS or target in self.held:
                return fail
            self.held.add(target)
            return [("ev:held", obj_symbol(target))]
        if obj.kind not in CONTAINER_KINDS or self.opened[target]:
            return fail
        sequence = self.rules.sequence(obj.kind)
        if name == "unlock":
            # Relação, não par decorado: qualquer chave segurada e compatível serve.
            correct = len(extra) == 1 and extra[0] in self.held and self.compatible(extra[0], target)
        else:
            correct = not extra
        if name != sequence[self.progress[target]] or not correct:
            self.progress[target] = 0
            return fail
        self.progress[target] += 1
        if self.progress[target] < len(sequence):
            return [("ev:ok",)]
        self.opened[target] = True
        revealed = [self._see(slot) for slot, item in enumerate(objects) if item.inside == target]
        return [("ev:opened", obj_symbol(target))] + revealed

    def _goal_reached(self) -> bool:
        goal, target = self.task.goal
        return self.opened[target] if goal == "open" else target in self.held

    def candidate_actions(self) -> list[tuple]:
        """Ações bem formadas sobre o que está visível; não diz quais funcionam."""
        actions = []
        for slot, obj in enumerate(self.task.objects):
            if not self.visible(slot):
                continue
            if obj.kind in ITEM_KINDS:
                if slot not in self.held:
                    actions.append(("take", slot))
            elif obj.kind in CONTAINER_KINDS and not self.opened[slot]:
                actions += [(name, slot) for name in ACTIONS[2:]]
                actions += [("unlock", slot, key) for key in sorted(self.held) if self.task.objects[key].kind == "key"]
        return actions

    def state_key(self) -> tuple:
        return tuple(self.progress), tuple(sorted(self.held)), self.steps >= self.max_steps

    def copy(self) -> "World":
        clone = object.__new__(World)
        clone.__dict__ = {**self.__dict__, "progress": list(self.progress), "opened": list(self.opened), "held": set(self.held)}
        return clone


def solve(task: Task, rules: Rules | None = None) -> list[tuple] | None:
    """Plano mais curto por busca em largura, usando as regras verdadeiras.

    Serve para conferir que toda tarefa tem solução e como referência de
    eficiência. Nenhum aprendiz deve ter acesso a esta função.
    """
    return solve_from(World(task, rules))


def solve_from(start: World) -> list[tuple] | None:
    """Plano mais curto a partir de um estado qualquer, dentro dos passos restantes.

    É o professor das correções (decisão 019). O estado recebido não é alterado.
    """
    if start.success:
        return []
    queue = deque([(start, ())])
    seen = {start.state_key()}
    while queue:
        world, plan = queue.popleft()
        for action in world.candidate_actions():
            following = world.copy()
            following.step(action)
            if following.success:
                return list(plan + (action,))
            key = following.state_key()
            if not following.done and key not in seen:
                seen.add(key)
                queue.append((following, plan + (action,)))
    return None


def rollout(task: Task, actions: list[tuple], rules: Rules | None = None) -> tuple[list[tuple], bool]:
    """Executa uma sequência de ações e devolve os eventos e o sucesso."""
    world = World(task, rules)
    events = world.reset()
    for action in actions:
        if world.done:
            break
        events += world.step(action)
    return events, world.success


class Vocabulary:
    """Troca símbolos legíveis por IDs embaralhados, sem ordem com significado."""

    def __init__(self, seed: int = 0):
        ids = list(range(len(SYMBOLS)))
        random.Random(f"vocab|{seed}").shuffle(ids)
        self.to_id = dict(zip(SYMBOLS, ids))
        self.to_symbol = {value: symbol for symbol, value in self.to_id.items()}

    @property
    def size(self) -> int:
        return len(SYMBOLS)

    def encode(self, events: list[tuple]) -> list[int]:
        return [self.to_id[symbol] for event in events for symbol in event]

    def decode(self, ids: list[int]) -> list[str]:
        return [self.to_symbol[value] for value in ids]
