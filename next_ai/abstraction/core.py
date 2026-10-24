"""Núcleo de decisão conjunta (plano 11, fase 2).

Em vez de uma escada (a regra responde; se não houver regra confiável, o Transformer
responde), o núcleo pede a cada peça a sua evidência sobre **todas** as ações candidatas
e forma uma única resposta:

    nota(a) = Σ_j w_j · f_j(a)

- f_rede: log da probabilidade da ação segundo o Transformer (pesos lentos);
- f_regra, f_regra_existe: o suporte das regras do motor que propõem a ação;
- f_plastica: o grau, entre 0 e 1, com que a rede plástica (pesos rápidos) associa a
  chave à fechadura, consultado ao vivo e centrado no acaso (0 quando não informa).

Os pesos w são aprendidos a cada experiência com as correções do professor nos estados
que o próprio núcleo visitou. Cada decisão pode ser registrada: a contribuição de cada
fonte, o que cada fonte escolheria sozinha e qual fonte decidiu.
"""

from dataclasses import asdict, dataclass
import math

import numpy as np
import torch

SOURCES = ("rede", "regras", "plastica")
FEATURES = ("rede", "regra", "regra_existe", "plastica")
SOURCE_OF = {"rede": "rede", "regra": "regras", "regra_existe": "regras", "plastica": "plastica"}


@dataclass(frozen=True)
class CoreConfig:
    sources: tuple = SOURCES   # ablação: tirar uma fonte da combinação
    top_actions: int = 3       # tipos de ação que a rede detalha
    top_targets: int = 3       # alvos de destrancar que a rede detalha
    floor: float = -12.0       # log-probabilidade da rede para candidatas não detalhadas
    lr: float = 0.05           # aprendizado dos pesos da combinação
    tau: float = 1.0           # temperatura do grau da rede plástica
    init: tuple = (1.0, 1.0, 2.0, 1.0)

    def to_dict(self) -> dict:
        return asdict(self)


class UnifiedCore:
    """Aprendiz que decide combinando motor, Transformer e rede plástica. Interface `Learner`."""

    def __init__(self, engine, config: CoreConfig = CoreConfig()):
        if engine.net is None:
            raise ValueError("O núcleo precisa do Transformer no motor (acoplado).")
        self.engine = engine
        self.config = config
        self.w = np.array(config.init, dtype=float)
        self.mask = np.array([1.0 if SOURCE_OF[f] in config.sources else 0.0 for f in FEATURES])
        self.w *= self.mask
        self._pending: dict[int, tuple] = {}
        self.key_heads: set[int] = set()  # ações que o professor faz sobre objetos que funcionam como chave
        self._activation: dict[int, np.ndarray] = {}
        self._activation_version = None
        self.recording = False
        self.trace: list[dict] = []
        self.stats = {"decisoes": 0, "atualizacoes": 0, "fora_das_candidatas": 0}

    @property
    def name(self) -> str:
        missing = [s for s in SOURCES if s not in self.config.sources]
        return "nucleo" + "".join(f"-sem-{s}" for s in missing)

    # ------------------------------------------------------------------
    # Evidências

    def candidates(self, scene) -> list[tuple]:
        perception = self.engine.perception
        visible = sorted(scene.attrs)
        heads = sorted(perception.actions - {perception.unlock})
        found = [(head, target) for head in heads for target in visible]
        found += [(perception.unlock, target, key) for target in visible for key in visible if key != target]
        return found

    def _net_logp(self, observed: list[int]) -> dict:
        net = self.engine.net
        context = net.config.model.context_length
        observed = observed[-(context - 3):]
        threads = net.config.act_threads if net.act_device.type == "cpu" else None
        previous = torch.get_num_threads()
        if threads:
            torch.set_num_threads(threads)
        try:
            with torch.no_grad():
                if net._stale:
                    net.act_model.load_state_dict(net.model.state_dict())
                    net._stale = False
                net.act_model.eval()
                logits = net._next_logits(observed)
                base = net._kv
                acts, objs = net.action_ids, net.object_ids
                la = torch.log_softmax(logits[acts], 0)
                act_lp = {int(acts[i]): float(la[i]) for i in range(len(acts))}
                result = {}
                unlock = self.engine.perception.unlock
                for head in sorted(act_lp, key=act_lp.get, reverse=True)[: self.config.top_actions]:
                    out, kv = net.act_model.extend(torch.tensor([[head]], device=net.act_device), base)
                    lo = torch.log_softmax(out[0, -1][objs], 0)
                    obj_lp = [float(v) for v in lo]
                    if head != unlock:
                        for slot, lp in enumerate(obj_lp):
                            result[(head, slot)] = act_lp[head] + lp
                        continue
                    for target in sorted(range(len(obj_lp)), key=obj_lp.__getitem__, reverse=True)[: self.config.top_targets]:
                        out2, _ = net.act_model.extend(objs[target].view(1, 1), kv)
                        lk = torch.log_softmax(out2[0, -1][objs], 0)
                        for key, lp in enumerate(lk):
                            result[(head, target, key)] = act_lp[head] + obj_lp[target] + float(lp)
                return result
        finally:
            if threads:
                torch.set_num_threads(previous)

    def _rule_support(self, scene) -> dict:
        engine = self.engine
        feats = engine.features(scene)
        support = {}
        for unit in engine.units:
            confidence = unit.confidence() if engine.config.evidence else 1.0
            for action in engine.fire(unit, feats):
                if confidence > support.get(action, 0.0):
                    support[action] = confidence
        return support

    def _act_vector(self, token: int) -> np.ndarray:
        plastic = self.engine.plastic
        version = plastic.stats["positivos"]
        if version != self._activation_version:
            self._activation, self._activation_version = {}, version
        if token not in self._activation:
            self._activation[token] = plastic.activation(token)
        return self._activation[token]

    def _degree(self, scene, key: int, lock: int) -> float | None:
        """p(chave | fechadura) entre as chaves visíveis do mesmo tipo, centrado no acaso (log p - log 1/n)."""
        engine = self.engine
        attrs = scene.attrs
        if len(attrs[key]) < 2 or len(attrs[lock]) < 2:
            return None
        if attrs[key][1] not in engine.plastic_keys or attrs[lock][1] not in engine.plastic_locks:
            return None
        rivals = [slot for slot, a in attrs.items()
                  if len(a) >= 2 and a[0] == attrs[key][0] and a[1] in engine.plastic_keys]
        code = engine.plastic.code(attrs[lock][1])
        scores = np.array([code @ self._act_vector(attrs[slot][1]) for slot in rivals]) / self.config.tau
        scores = np.exp(scores - scores.max())
        p = scores[rivals.index(key)] / scores.sum()
        return math.log(p + 1e-3) - math.log(1.0 / len(rivals))

    def _plastic_feature(self, scene, action: tuple) -> float:
        engine = self.engine
        if engine.plastic is None or "plastica" not in self.config.sources:
            return 0.0
        unlock = engine.perception.unlock
        if action[0] == unlock and len(action) == 3:
            value = self._degree(scene, action[2], action[1])
            return value if value is not None else 0.0
        if len(action) == 2 and action[0] in self.key_heads:
            key, best = action[1], None
            for lock, attrs in scene.attrs.items():
                if lock == key or len(attrs) < 2 or len(scene.attrs[key]) < 2 or attrs[0] == scene.attrs[key][0]:
                    continue
                value = self._degree(scene, key, lock)
                if value is not None and (best is None or value > best):
                    best = value
            return best if best is not None else 0.0
        return 0.0

    def evidence(self, observed: list[int], scene) -> tuple[list[tuple], np.ndarray]:
        candidates = self.candidates(scene)
        net = self._net_logp(observed) if "rede" in self.config.sources else {}
        rules = self._rule_support(scene) if "regras" in self.config.sources else {}
        rows = []
        for action in candidates:
            support = rules.get(action, 0.0)
            rows.append([net.get(action, self.config.floor), math.log(1e-3 + support), 1.0 if support > 0 else 0.0,
                         self._plastic_feature(scene, action)])
        return candidates, np.array(rows) * self.mask

    # ------------------------------------------------------------------
    # Interface do protocolo

    def act(self, observed: list[int]) -> list[int]:
        _, scene = self.engine.perception.walk(observed)
        self.engine._note_flags(scene)
        candidates, features = self.evidence(observed, scene)
        if not candidates:
            return [min(self.engine.perception.actions - {self.engine.perception.unlock}), self.engine.perception.object_ids[0]]
        scores = features @ self.w
        choice = int(np.argmax(scores))
        self._pending[len(observed)] = (candidates, features, scene)
        self.stats["decisoes"] += 1
        if self.recording:
            self.trace.append(self._explain(candidates, features, scores, choice))
        return self.engine.perception_ids(candidates[choice])

    def _explain(self, candidates, features, scores, choice) -> dict:
        contributions = features * self.w
        order = np.argsort(-scores)
        runner = int(order[1]) if len(order) > 1 else choice
        by_source = {s: 0.0 for s in SOURCES}
        delta = {s: 0.0 for s in SOURCES}
        for j, f in enumerate(FEATURES):
            by_source[SOURCE_OF[f]] += float(contributions[choice, j])
            delta[SOURCE_OF[f]] += float(contributions[choice, j] - contributions[runner, j])
        solo = {}
        for source in SOURCES:
            if source not in self.config.sources:
                continue
            columns = [j for j, f in enumerate(FEATURES) if SOURCE_OF[f] == source]
            values = features[:, columns].sum(axis=1)
            solo[source] = int(np.argmax(values)) if np.ptp(values) > 0 else None
        decisive = max(delta, key=lambda s: delta[s]) if any(v > 0 for v in delta.values()) else None
        return {"escolhida": candidates[choice], "contribuicao": by_source, "diferenca_para_a_segunda": delta,
                "decisiva": decisive, "margem": float(scores[choice] - scores[runner]),
                "sozinha": {s: (candidates[i] if i is not None else None) for s, i in solo.items()},
                "concorda": {s: (i == choice) if i is not None else None for s, i in solo.items()}}

    def learn(self, attempt: list[int], demonstration: list[int], corrections: list = ()) -> None:
        self.engine.learn(attempt, demonstration, corrections)
        perception = self.engine.perception
        for position, ids in corrections:
            pending = self._pending.get(position)
            if pending is None or not ids or ids[0] not in perception.actions:
                continue
            if not all(i in perception.slot_of for i in ids[1:]):
                continue
            label = (ids[0], *(perception.slot_of[i] for i in ids[1:]))
            candidates, features, scene = pending
            if len(label) == 2 and label[1] in scene.attrs and len(scene.attrs[label[1]]) >= 2                     and scene.attrs[label[1]][1] in self.engine.plastic_keys:
                self.key_heads.add(label[0])
            if label not in candidates:
                self.stats["fora_das_candidatas"] += 1
                continue
            scores = features @ self.w
            p = np.exp(scores - scores.max())
            p /= p.sum()
            gradient = features[candidates.index(label)] - p @ features
            self.w += self.config.lr * gradient * self.mask
            self.stats["atualizacoes"] += 1
        self._pending = {}

    def weights(self) -> dict:
        return {f: round(float(v), 4) for f, v in zip(FEATURES, self.w)}

    def snapshot(self) -> object:
        return {"engine": self.engine.snapshot(), "w": self.w.copy(), "key_heads": set(self.key_heads)}

    def restore(self, state: object) -> None:
        self.engine.restore(state["engine"])
        self.w = state["w"].copy()
        self.key_heads = set(state["key_heads"])
        self._pending, self._activation, self._activation_version = {}, {}, None
