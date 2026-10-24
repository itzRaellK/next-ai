"""Motor mínimo de formação de abstrações (plano 04, passo 4).

A referência aprende uma política implícita nos pesos. Este aprendiz forma
**unidades explícitas**: regras "nesta situação, faça esta ação neste objeto",
com variáveis no lugar de objetos concretos e condições que podem relacionar
dois objetos (por exemplo, um atributo da chave igual a um atributo da fechadura).

Cada unidade tem três faces:
- estrutural: a ação e as condições sobre o alvo e, se preciso, sobre um parceiro;
- experimental: confirmações e refutações cada vez que se aplica;
- neural (mínima): quando nenhuma unidade confiável se aplica, decide uma rede de
  apoio (o Transformer de referência) ou, na versão isolada, uma exploração.

Ciclo de formação: errou → propõe (generaliza a unidade mais parecida, trocando
constantes por variáveis, ou cria uma específica) → testa a proposta na memória de
episódios → integra se a precisão bastar. Contradição → revisa acrescentando uma
condição que separe os casos certos do errado. Rejeitadas vão para o arquivo.

Informação: o mesmo que a referência (tentativa, demonstração e correções). Premissa
de percepção registrada: o motor sabe quais IDs abrem eventos, quais são ações e
objetos e a aridade das ações, sem saber o que cada um significa.
"""

from dataclasses import asdict, dataclass, field, replace
import random

from next_ai.abstraction.world import ACTIONS, EVENT_TYPES, MAX_OBJECTS, Vocabulary, obj_symbol


@dataclass(frozen=True)
class EngineConfig:
    relations: bool = True      # condições que relacionam alvo e parceiro (ablação: False)
    evidence: bool = True       # face experimental: testar, escolher e revisar por evidência (ablação: False)
    fallback: str = "explore"   # sem unidade confiável: "explore" (isolado) ou "transformer" (acoplado)
    analogy: bool = True        # sem unidade aplicável, usar a que viola menos condições antes de explorar
    confidence: float = 0.6     # confiança mínima de uma unidade para agir no lugar da rede de apoio
    accept: float = 0.85        # precisão que basta, na memória, para aceitar uma proposta
    accept_floor: float = 0.5   # abaixo dela, só se a proposta prevê melhor que a biblioteca atual
    compare_window: int = 600   # casos recentes usados para comparar com a biblioteca
    min_tests: int = 2          # casos da memória em que a proposta precisa se aplicar para ser julgada
    decay: float = 0.97         # peso das evidências antigas a cada novo teste: as recentes contam mais
    memory_size: int = 4000     # memória episódica: cenas e a ação do professor, as mais recentes
    test_window: int = 1500     # casos recentes usados para testar uma proposta
    half_life: float = 300.0    # meia-vida, em casos, do peso de um caso antigo no teste
    support_size: int = 24      # casos certos guardados por unidade, para revisá-la
    prune_below: float = 0.2    # confiança abaixo da qual uma unidade testada vai para o arquivo
    prune_tests: int = 15

    def to_dict(self) -> dict:
        return asdict(self)


class Scene:
    """O que o motor percebe até um ponto do episódio. Só IDs, sem significado."""

    __slots__ = ("attrs", "flags", "last", "parent", "cache")

    def __init__(self):
        self.attrs: dict[int, tuple] = {}     # objeto -> atributos do evento que o apresentou
        self.flags: dict[int, set] = {}       # objeto -> marcas (eventos que só citam esse objeto)
        self.last: dict[int, tuple] = {}      # objeto -> (ação, resultado) da última ação sobre ele
        self.parent: dict[int, int] = {}      # objeto -> objeto cuja abertura o revelou
        self.cache = None

    def copy(self) -> "Scene":
        clone = Scene()
        clone.attrs = dict(self.attrs)
        clone.flags = {slot: set(marks) for slot, marks in self.flags.items()}
        clone.last = dict(self.last)
        clone.parent = dict(self.parent)
        return clone


class Perception:
    """Transforma o fluxo de IDs em cenas de objetos, usando só a estrutura dos eventos."""

    def __init__(self, vocab: Vocabulary):
        self.actions = {vocab.to_id[f"act:{name}"] for name in ACTIONS}
        self.heads = self.actions | {vocab.to_id[event] for event in EVENT_TYPES}
        self.object_ids = [vocab.to_id[obj_symbol(slot)] for slot in range(MAX_OBJECTS)]
        self.slot_of = {value: slot for slot, value in enumerate(self.object_ids)}
        self.unlock = vocab.to_id["act:unlock"]

    def events(self, tokens: list[int]) -> list[tuple[int, list[int]]]:
        """Divide o fluxo em eventos: cada evento começa num ID de abertura."""
        found, start = [], None
        for index, token in enumerate(tokens):
            if token in self.heads:
                if start is not None:
                    found.append((start, tokens[start:index]))
                start = index
        if start is not None:
            found.append((start, tokens[start:]))
        return found

    def walk(self, tokens: list[int], wanted=None):
        """Percorre o episódio. Devolve as cenas antes de cada ação (ou das posições pedidas) e a cena final.

        Cada item é (posição, cena, ação), com ação = (ID da ação, alvo, [chave]) ou None.
        """
        scene, pending, responding, revealer = Scene(), None, False, None
        snapshots = []
        for position, event in self.events(tokens):
            head, args = event[0], event[1:]
            is_action = head in self.actions
            if (wanted is None and is_action) or (wanted is not None and position in wanted):
                action = None
                if is_action and args and all(arg in self.slot_of for arg in args):
                    action = (head, *(self.slot_of[arg] for arg in args))
                snapshots.append((position, scene.copy(), action))
            if is_action:
                pending = (head, self.slot_of.get(args[0])) if args else None
                responding, revealer = True, None
                continue
            if pending is not None:
                if pending[1] is not None:
                    scene.last[pending[1]] = (pending[0], head)  # o resultado é o primeiro evento da resposta
                pending = None
            if not args or args[0] not in self.slot_of:
                continue
            slot = self.slot_of[args[0]]
            if len(args) == 1:
                scene.flags.setdefault(slot, set()).add(head)
                if responding:
                    revealer = slot
            else:
                scene.attrs[slot] = tuple(args[1:])
                if revealer is not None:
                    scene.parent[slot] = revealer
        return snapshots, scene


@dataclass
class Unit:
    """Uma abstração: ação + condições (máscaras de literais) + evidências."""

    uid: int
    action: int
    explicit: bool              # o parceiro é argumento da ação (destrancar com a chave)
    t: int                      # condições sobre o alvo
    p: int | None               # condições sobre o parceiro e relações; None: sem parceiro
    hits: float = 0.0
    misses: float = 0.0
    tests: int = 0
    origin: str = "nova"
    support: list = field(default_factory=list)  # (cena, ação) em que a unidade acertou
    lineage: int | None = None  # identidade estável: passa às versões generalizadas e revisadas (plano 08)

    def __post_init__(self):
        if self.lineage is None:
            self.lineage = self.uid

    def confidence(self) -> float:
        return (self.hits + 1) / (self.hits + self.misses + 2)

    def size(self) -> int:
        return self.t.bit_count() + (self.p.bit_count() if self.p else 0)


class AbstractionEngine:
    """Aprendiz com abstrações explícitas. Cumpre a interface `Learner` do protocolo."""

    def __init__(self, vocab: Vocabulary, config: EngineConfig = EngineConfig(), seed: int = 0, net=None,
                 memory=None, bridge=None, plastic=None):
        self.config = config
        self.perception = Perception(vocab)
        self.rng = random.Random(seed)
        self.net = net  # rede de apoio (face neural) na versão acoplada
        self.units: list[Unit] = []
        self.archive: list[tuple[str, Unit]] = []
        self.memory: list[tuple[Scene, tuple, int]] = []
        self.clock = 0
        self.next_uid = 0
        # Tabela de literais e marcas conhecidas: só crescem, então não entram no snapshot.
        self.literal_bit: dict[tuple, int] = {}
        self.known_flags: set[int] = set()
        self.version = 0
        self.stats = {"proposals": 0, "accepted": 0, "created": 0, "revised": 0, "archived": 0}
        self.mmn = memory  # Rede Morfogênica de Memória (plano 08); None: o motor do plano 04
        self.bridge = bridge  # ponte neural (plano 10): só no acoplado, quando nenhuma regra é confiável
        # Rede associativa plástica (plano 11): vira um predicado candidato; o motor decide se o usa.
        self.plastic = plastic
        self.plastic_every = 50  # experiências entre atualizações da tabela de notas (invalida o cache)
        self._plastic_table: dict[tuple[int, int], float] = {}
        self._plastic_tokens: set[int] = set()
        self.plastic_keys: set[int] = set()   # IDs vistos como chave e como fechadura nos destrancar do professor
        self.plastic_locks: set[int] = set()
        self._plastic_calls = 0
        if memory is not None:
            memory.attach(self)

    @property
    def name(self) -> str:
        parts = ["motor"]
        if self.net is not None:
            parts.append("transformer")
        if not self.config.relations:
            parts.append("sem-relacoes")
        if not self.config.evidence:
            parts.append("sem-evidencia")
        if self.mmn is not None:
            parts += ["mmn", self.mmn.label]
        if self.bridge is not None:
            parts += ["ponte-v1", self.bridge.config.mode] if getattr(self.bridge, "always", False) else ["ponte"]
        if self.plastic is not None:
            parts += ["plastica", self.plastic.config.mode]
        return "-".join(parts)

    # ------------------------------------------------------------------
    # Literais e características de uma cena

    def _bit(self, literal: tuple) -> int:
        if literal not in self.literal_bit:
            self.literal_bit[literal] = len(self.literal_bit)
        return 1 << self.literal_bit[literal]

    def _object_mask(self, role: str, scene: Scene, slot: int) -> int:
        mask = 0
        for index, value in enumerate(scene.attrs[slot]):
            mask |= self._bit((role, "atributo", index, value))
        marks = scene.flags.get(slot, set())
        for mark in self.known_flags:
            mask |= self._bit((role, "marca" if mark in marks else "sem-marca", mark))
        mask |= self._bit((role, "ultima", scene.last.get(slot)))
        mask |= self._bit((role, "revelado", slot in scene.parent))
        return mask

    def _relation_mask(self, scene: Scene, target: int, partner: int) -> int:
        mask = 0
        for i, a in enumerate(scene.attrs[target]):
            for j, b in enumerate(scene.attrs[partner]):
                if a == b:
                    mask |= self._bit(("igual", i, j))
        if scene.parent.get(target) == partner:
            mask |= self._bit(("dentro", "alvo", "parceiro"))
        if scene.parent.get(partner) == target:
            mask |= self._bit(("dentro", "parceiro", "alvo"))
        if self._plastic_table:
            if self._best_associated(scene, partner, target):
                mask |= self._bit(("associa", "parceiro", "alvo"))
            if self._best_associated(scene, target, partner):
                mask |= self._bit(("associa", "alvo", "parceiro"))
        return mask

    def _best_associated(self, scene: Scene, key: int, lock: int) -> bool:
        """A rede plástica associa `key` a `lock` mais que a qualquer outro visível do mesmo tipo de `key`?"""
        key_attrs, lock_attrs = scene.attrs[key], scene.attrs[lock]
        if len(key_attrs) < 2 or len(lock_attrs) < 2:
            return False
        mine = self._plastic_table.get((key_attrs[1], lock_attrs[1]))
        if mine is None or mine <= 0:
            return False
        for other, attrs in scene.attrs.items():
            if other in (key, lock) or len(attrs) < 2 or attrs[0] != key_attrs[0]:
                continue
            if self._plastic_table.get((attrs[1], lock_attrs[1]), float("-inf")) >= mine:
                return False
        return True

    def _plastic_observe(self, examples) -> None:
        """Ensina a rede plástica com os destrancar do professor; atualiza a tabela de tempos em tempos."""
        from next_ai.abstraction.plastic import unlock_example
        for scene, action, _ in examples:
            found = unlock_example(scene, action, self.perception.unlock)
            if found is None:
                continue
            key, lock, others = found
            self.plastic.observe(key, lock, others)
            self._plastic_tokens.update([key, lock, *others])
            self.plastic_keys.update([key, *others])
            self.plastic_locks.add(lock)
        self._plastic_calls += 1
        if self._plastic_calls % self.plastic_every == 0:
            self.refresh_plastic()

    def refresh_plastic(self) -> None:
        """Recalcula as notas da rede plástica; as características em cache deixam de valer."""
        if self.plastic is None or not self._plastic_tokens:
            return
        self._plastic_table = self.plastic.table(sorted(self._plastic_tokens))
        self.version += 1

    def features(self, scene: Scene):
        """(objetos visíveis, máscara de cada alvo, máscara de cada par alvo-parceiro)."""
        if scene.cache is not None and scene.cache[0] == self.version:
            return scene.cache[1]
        visible = sorted(scene.attrs)
        targets = {slot: self._object_mask("alvo", scene, slot) for slot in visible}
        own = {slot: self._object_mask("parceiro", scene, slot) for slot in visible}
        partners = {}
        for target in visible:
            for partner in visible:
                if partner != target:
                    mask = own[partner]
                    if self.config.relations:
                        mask |= self._relation_mask(scene, target, partner)
                    partners[(target, partner)] = mask
        result = (visible, targets, partners)
        scene.cache = (self.version, result)
        return result

    def _note_flags(self, scene: Scene):
        new = set().union(*scene.flags.values()) - self.known_flags if scene.flags else set()
        if new:
            self.known_flags |= new
            self.version += 1  # as máscaras com "sem marca" mudam

    # ------------------------------------------------------------------
    # Aplicar unidades

    @staticmethod
    def _covers(condition: int, mask: int) -> bool:
        return condition & ~mask == 0

    def fire(self, unit: Unit, feats) -> list[tuple]:
        """Ações que a unidade propõe nesta cena (uma por ligação de variáveis)."""
        visible, targets, partners = feats
        actions = []
        for target in visible:
            if not self._covers(unit.t, targets[target]):
                continue
            if unit.explicit:
                actions += [(unit.action, target, partner) for partner in visible
                            if partner != target and self._covers(unit.p, partners[(target, partner)])]
            elif unit.p is None or any(self._covers(unit.p, partners[(target, partner)])
                                       for partner in visible if partner != target):
                actions.append((unit.action, target))
        return actions

    def _rank(self, unit: Unit) -> tuple:
        if self.config.evidence:
            return (unit.confidence(), unit.size(), -unit.uid)
        return (unit.size(), -unit.uid)  # sem face experimental: só a especificidade

    def decide(self, scene: Scene):
        """Melhor unidade aplicável e a ação dela; (None, None) se nenhuma se aplica."""
        feats = self.features(scene)
        best, best_action = None, None
        for unit in self.units:
            actions = self.fire(unit, feats)
            if actions and (best is None or self._rank(unit) > self._rank(best)):
                best, best_action = unit, min(actions)
        return best, best_action

    # ------------------------------------------------------------------
    # Interface do protocolo

    def act(self, observed: list[int]) -> list[int]:
        _, scene = self.perception.walk(observed)
        if self.bridge is not None and getattr(self.bridge, "always", False):
            return self.bridge.act(self, observed, scene)  # ponte sempre ativa: a rede decide com a memória
        found = self.mmn.shortcut(scene) if self.mmn is not None else None
        if found is not None:
            unit, action = found
        else:
            unit, action = self.decide(scene)
            if self.mmn is not None:
                unit, action = self.mmn.consult(observed, scene, unit, action, len(self.units))
        if self.net is not None:
            if unit is None or (self.config.evidence and unit.confidence() < self.config.confidence):
                if self.bridge is not None:
                    return self.bridge.decide(self, observed, scene)
                return self.net.act(observed)
        if action is None and self.config.analogy:
            action = self._analogy(scene)
        if action is None:
            action = self._explore(scene)
        if action is None:  # nada visível: uma ação bem formada qualquer, que o mundo rejeita
            action = (min(self.perception.actions - {self.perception.unlock}), 0)
        head, *slots = action
        return [head] + [self.perception.object_ids[slot] for slot in slots]

    def _analogy(self, scene: Scene):
        """Aplicação por semelhança: a unidade que viola menos condições nesta cena."""
        visible, targets, partners = self.features(scene)
        best = None
        for unit in self.units:
            for target in visible:
                missing_t = (unit.t & ~targets[target]).bit_count()
                if unit.explicit:
                    options = [((unit.p & ~partners[(target, key)]).bit_count(), (unit.action, target, key))
                               for key in visible if key != target]
                elif unit.p is None:
                    options = [(0, (unit.action, target))]
                else:
                    gaps = [(unit.p & ~partners[(target, other)]).bit_count() for other in visible if other != target]
                    options = [(min(gaps), (unit.action, target))] if gaps else []
                for missing_p, action in options:
                    key = (missing_t + missing_p, tuple(-value for value in self._rank(unit)), action)
                    if best is None or key < best:
                        best = key
        return best[2] if best else None

    def perception_ids(self, action: tuple) -> list[int]:
        """Ação (ID da ação, posições) -> IDs, como o mundo espera."""
        head, *slots = action
        return [head] + [self.perception.object_ids[slot] for slot in slots]

    def perception_action(self, ids) -> tuple | None:
        """IDs -> ação (ID da ação, posições); None se não for uma ação bem formada."""
        if not ids or ids[0] not in self.perception.actions or not all(i in self.perception.slot_of for i in ids[1:]):
            return None
        return (ids[0], *(self.perception.slot_of[i] for i in ids[1:]))

    def _explore(self, scene: Scene):
        visible = sorted(scene.attrs)
        options = [(head, target) for head in sorted(self.perception.actions - {self.perception.unlock})
                   for target in visible]
        options += [(self.perception.unlock, target, key) for target in visible for key in visible if key != target]
        return self.rng.choice(options) if options else None

    def learn(self, attempt: list[int], demonstration: list[int], corrections: list = ()) -> None:
        """Aprende com as ações do professor na demonstração e nos estados da própria tentativa."""
        always = self.bridge is not None and getattr(self.bridge, "always", False)
        if self.bridge is not None and not always:
            self.bridge.learn(self, corrections)
        if self.net is not None:
            self.net.learn(attempt, demonstration, corrections)
        if always:
            self.bridge.learn(self, attempt, corrections)  # passo com gradiente pela rede e pela memória
        if self.mmn is not None:
            self.mmn.on_learn()
        examples = [(scene, action, "demonstracao")
                    for _, scene, action in self.perception.walk(demonstration)[0] if action]
        if corrections:
            wanted = {position: ids for position, ids in corrections}
            for position, scene, _ in self.perception.walk(attempt, set(wanted))[0]:
                ids = wanted[position]
                if ids and ids[0] in self.perception.actions and all(i in self.perception.slot_of for i in ids[1:]):
                    examples.append((scene, (ids[0], *(self.perception.slot_of[i] for i in ids[1:])), "correcao"))
        if self.plastic is not None:
            self._plastic_observe(examples)
        for scene, action, origin in examples:
            self._learn_example(scene, action, origin)

    def snapshot(self) -> object:
        return {
            "units": [replace(unit, support=list(unit.support)) for unit in self.units],
            "archive": list(self.archive),
            "memory": list(self.memory),
            "clock": self.clock,
            "next_uid": self.next_uid,
            "rng": self.rng.getstate(),
            "stats": dict(self.stats),
            "net": self.net.snapshot() if self.net is not None else None,
            "mmn": self.mmn.snapshot() if self.mmn is not None else None,
            "bridge": self.bridge.snapshot() if self.bridge is not None else None,
            "plastic": (self.plastic.snapshot(), dict(self._plastic_table), set(self._plastic_tokens),
                        self._plastic_calls, set(self.plastic_keys), set(self.plastic_locks)) if self.plastic is not None else None,
        }

    def restore(self, state: object) -> None:
        self.units = [replace(unit, support=list(unit.support)) for unit in state["units"]]  # cenas não mudam
        self.archive = list(state["archive"])
        self.memory = list(state["memory"])
        self.clock = state["clock"]
        self.next_uid = state["next_uid"]
        self.rng.setstate(state["rng"])
        self.stats = dict(state["stats"])
        if self.net is not None:
            self.net.restore(state["net"])
        if self.mmn is not None:
            self.mmn.restore(state["mmn"])
        if self.bridge is not None:
            self.bridge.restore(state["bridge"])
        if self.plastic is not None:
            network, table, tokens, calls, keys, locks = state["plastic"]
            self.plastic.restore(network)
            self._plastic_table, self._plastic_tokens, self._plastic_calls = dict(table), set(tokens), calls
            self.plastic_keys, self.plastic_locks = set(keys), set(locks)
            self.version += 1  # as notas podem ter mudado: as características em cache deixam de valer

    # ------------------------------------------------------------------
    # Formação: testar, propor, revisar

    def _learn_example(self, scene: Scene, action: tuple, origin: str = "demonstracao") -> None:
        if action[1] not in scene.attrs or (len(action) == 3 and action[2] not in scene.attrs):
            return  # o professor só age sobre o que está visível
        self._note_flags(scene)
        self.clock += 1
        feats = self.features(scene)
        firing = [(unit, self.fire(unit, feats)) for unit in self.units]
        firing = [(unit, actions) for unit, actions in firing if actions]
        if self.config.evidence:
            for unit, actions in firing:  # face experimental: toda unidade aplicável é testada
                unit.hits *= self.config.decay
                unit.misses *= self.config.decay
                unit.tests += 1
                if action in actions:
                    unit.hits += 1
                else:
                    unit.misses += 1
        predicted, chosen = None, None
        for unit, actions in firing:
            if predicted is None or self._rank(unit) > self._rank(predicted):
                predicted, chosen = unit, min(actions)
        if self.mmn is not None:
            self.mmn.on_example(scene, action, origin, feats, firing, predicted, chosen)
        covering = [unit for unit, actions in firing if action in actions]
        if covering:
            self._add_support(max(covering, key=self._rank), scene, action)
        if chosen != action:
            if predicted is not None and self.config.evidence:
                self._revise(predicted, scene, chosen)
            if not covering:
                self._propose(scene, action)
        self.memory.append((scene, action, self.clock))
        if len(self.memory) > self.config.memory_size:
            del self.memory[: len(self.memory) - self.config.memory_size]
            if self.mmn is not None:
                self.mmn.on_evict(self.memory[0][2])
        self._prune()

    def _add_support(self, unit: Unit, scene: Scene, action: tuple) -> None:
        unit.support.append((scene, action))
        if len(unit.support) > self.config.support_size:
            del unit.support[0]

    def _bottom(self, scene: Scene, action: tuple) -> Unit:
        """A unidade mais específica que descreve o caso: todas as condições verdadeiras nele."""
        visible, targets, partners = self.features(scene)
        explicit = len(action) == 3
        partner = partners[(action[1], action[2])] if explicit else None
        unit = Unit(self.next_uid, action[0], explicit, targets[action[1]], partner, origin="nova")
        self.next_uid += 1
        return unit

    @staticmethod
    def _subsumes(general: Unit, specific: Unit) -> bool:
        """A unidade geral vale em todo caso em que a específica vale (mesma ação, menos condições)."""
        if general.action != specific.action or general.explicit != specific.explicit:
            return False
        if general.t & ~specific.t:
            return False
        if general.p is None:
            return True
        return specific.p is not None and not general.p & ~specific.p

    def _beats_library(self, proposal: Unit) -> bool:
        """Ganho de previsão: onde a proposta se aplica, ela acerta pelo menos tanto quanto o resto da biblioteca?

        As unidades que ela absorveria (casos particulares dela) ficam de fora: a proposta as substitui.
        """
        others = [unit for unit in self.units if not self._subsumes(proposal, unit)]
        mine = theirs = 0.0
        for scene, action, time in self.memory[-self.config.compare_window:]:
            feats = self.features(scene)
            actions = self.fire(proposal, feats)
            if not actions:
                continue
            weight = 0.5 ** ((self.clock - time) / self.config.half_life)
            mine += weight * (min(actions) == action)
            best, chosen = None, None
            for unit in others:
                fired = self.fire(unit, feats)
                if fired and (best is None or self._rank(unit) > self._rank(best)):
                    best, chosen = unit, min(fired)
            theirs += weight * (chosen == action)
        return mine >= theirs and mine > 0

    def _precision(self, unit: Unit) -> tuple[float, float]:
        """Precisão da unidade nos casos recentes da memória, com peso maior para os mais novos."""
        agree = fired = 0.0
        for scene, action, time in self.memory[-self.config.test_window:]:
            actions = self.fire(unit, self.features(scene))
            if not actions:
                continue
            weight = 0.5 ** ((self.clock - time) / self.config.half_life)
            fired += weight
            if action in actions:
                agree += weight
        return (agree / fired if fired else 0.0), fired

    def _propose(self, scene: Scene, action: tuple) -> None:
        """Generaliza a unidade mais parecida (constantes viram variáveis) ou cria uma nova."""
        bottom = self._bottom(scene, action)
        candidates = []
        for unit in self.units:
            if unit.action != bottom.action or unit.explicit != bottom.explicit:
                continue
            t = unit.t & bottom.t
            if not t:
                continue
            if unit.explicit:
                p = unit.p & bottom.p
            elif unit.p is None:
                p = None
            else:  # parceiro implícito: o mais parecido com as condições da unidade
                _, _, partners = self.features(scene)
                options = [unit.p & mask for (target, _), mask in partners.items() if target == action[1]]
                p = max(options, key=int.bit_count) if options else 0
            candidates.append((t.bit_count() + (p.bit_count() if p else 0), unit, t, p))
        candidates.sort(key=lambda item: -item[0])
        for _, unit, t, p in candidates[:3]:
            self.stats["proposals"] += 1
            proposal = Unit(self.next_uid, unit.action, unit.explicit, t, p, origin="generalizada",
                            lineage=unit.lineage)
            if self.config.evidence:
                precision, fired = self._precision(proposal)
                if fired < self.config.min_tests or precision < self.config.accept_floor:
                    continue
                if precision < self.config.accept and not self._beats_library(proposal):
                    continue
                proposal.hits, proposal.tests = precision * fired, int(fired)
                proposal.misses = fired - proposal.hits
            self.next_uid += 1
            proposal.support = unit.support[-self.config.support_size + 1:] + [(scene, action)]
            self.units[self.units.index(unit)] = proposal
            self.archive.append(("generalizada", unit))
            # Compressão: os casos particulares da nova unidade deixam de ser necessários.
            absorbed = [other for other in self.units if other is not proposal and self._subsumes(proposal, other)]
            for other in absorbed:
                self.units.remove(other)
                self.archive.append(("absorvida", other))
            self.stats["accepted"] += 1
            self.stats["absorbed"] = self.stats.get("absorbed", 0) + len(absorbed)
            if self.mmn is not None:
                self.mmn.on_generalize(unit, proposal, absorbed)
            return
        bottom.support = [(scene, action)]
        self.units.append(bottom)
        self.stats["created"] += 1
        if self.mmn is not None:
            self.mmn.on_create(bottom)

    def _revise(self, unit: Unit, scene: Scene, wrong: tuple) -> None:
        """Revisão por condições: acrescenta uma condição que valha nos acertos e não no erro."""
        if not unit.support:
            return
        # Na configuração D, a revisão também respeita uma amostra de toda a história da regra.
        cases = unit.support + (self.mmn.history(unit) if self.mmn is not None else [])
        feats = self.features(scene)
        _, targets, partners = feats
        # Condição sobre o alvo.
        common = ~0
        for case, action in cases:
            common &= self.features(case)[1][action[1]]
        options = [common & ~targets[wrong[1]] & ~unit.t]
        # Condição sobre o parceiro (existencial ou o argumento da ação).
        if self.config.relations or unit.explicit:
            reachable = ~0
            for case, action in cases:
                case_partners = self.features(case)[2]
                if unit.explicit:
                    reachable &= case_partners[(action[1], action[2])]
                else:
                    union = 0
                    for (target, _), mask in case_partners.items():
                        if target == action[1] and (unit.p is None or self._covers(unit.p, mask)):
                            union |= mask
                    reachable &= union
            if unit.explicit:
                blocked = partners.get((wrong[1], wrong[2]), 0)
            else:
                blocked = 0
                for (target, _), mask in partners.items():
                    if target == wrong[1] and (unit.p is None or self._covers(unit.p, mask)):
                        blocked |= mask
            options.append(("parceiro", reachable & ~blocked & ~(unit.p or 0)))
        for option in options:
            on_partner = isinstance(option, tuple)
            bits = option[1] if on_partner else option
            for bit in self._bits_by_preference(bits):
                t, p = (unit.t, (unit.p or 0) | bit) if on_partner else (unit.t | bit, unit.p)
                revised = Unit(self.next_uid, unit.action, unit.explicit, t, p, origin="revisada",
                               lineage=unit.lineage)
                if not all(self._fires_action(revised, case, action) for case, action in cases):
                    continue
                if self._fires_action(revised, scene, wrong):
                    continue
                precision, fired = self._precision(revised)
                if fired and precision < unit.confidence():
                    continue
                self.next_uid += 1
                revised.hits, revised.tests = precision * fired, int(fired)
                revised.misses = fired - revised.hits
                revised.support = list(unit.support)
                self.units[self.units.index(unit)] = revised
                self.archive.append(("revisada", unit))
                self.stats["revised"] += 1
                if self.mmn is not None:
                    self.mmn.on_revise(unit, revised)
                return

    def _fires_action(self, unit: Unit, scene: Scene, action: tuple) -> bool:
        return action in self.fire(unit, self.features(scene))

    def _bits_by_preference(self, mask: int) -> list[int]:
        """Condições estruturais antes de constantes: relações, marcas e histórico, depois atributos."""
        order = {"igual": 0, "dentro": 0, "associa": 0, "ultima": 1, "marca": 1, "sem-marca": 1, "revelado": 2, "atributo": 3}
        found = []
        for literal, index in self.literal_bit.items():
            if mask >> index & 1:
                kind = literal[0] if literal[0] in order else literal[1]
                found.append((order.get(kind, 4), index))
        return [1 << index for _, index in sorted(found)]

    def _prune(self) -> None:
        if not self.config.evidence:
            return
        kept = []
        for unit in self.units:
            if unit.tests >= self.config.prune_tests and unit.confidence() < self.config.prune_below:
                self.archive.append(("refutada", unit))
                self.stats["archived"] += 1
                if self.mmn is not None:
                    self.mmn.on_archive(unit, "refutada")
            else:
                kept.append(unit)
        self.units = kept

    # ------------------------------------------------------------------
    # Inspeção (só para depuração: traduz IDs em símbolos)

    def describe(self, vocab: Vocabulary, limit: int | None = None) -> list[str]:
        names = {index: literal for literal, index in self.literal_bit.items()}

        def token(value) -> str:
            return vocab.to_symbol.get(value, str(value))

        def text(literal: tuple) -> str:
            if literal[0] == "igual":
                return f"atributo {literal[1]} do alvo = atributo {literal[2]} do parceiro"
            if literal[0] == "associa":
                return f"a rede plástica associa o {literal[1]} (chave) ao {literal[2]} (fechadura) mais que qualquer outro do mesmo tipo"
            if literal[0] == "dentro":
                return f"{literal[1]} estava dentro do {literal[2]}"
            role, kind, *rest = literal
            if kind == "atributo":
                return f"{role}.atributo{rest[0]} = {token(rest[1])}"
            if kind in ("marca", "sem-marca"):
                return f"{role} {kind} {token(rest[0])}"
            if kind == "ultima":
                last = rest[0]
                return f"{role} sem ação anterior" if last is None else f"{role} última = {token(last[0])} -> {token(last[1])}"
            return f"{role} {'foi' if rest[0] else 'não foi'} revelado"

        def conditions(mask) -> list[str]:
            return [text(names[index]) for index in range(mask.bit_length()) if mask >> index & 1]

        lines = []
        for unit in sorted(self.units, key=self._rank, reverse=True)[:limit]:
            parts = conditions(unit.t) + ([f"existe parceiro: {c}" for c in conditions(unit.p)] if unit.p else [])
            arity = "alvo, parceiro" if unit.explicit else "alvo"
            lines.append(f"{token(unit.action)}({arity}) se " + "; ".join(parts)
                         + f"  [confiança {unit.confidence():.2f}, testes {unit.tests}, {unit.origin}]")
        return lines
