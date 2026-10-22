"""Grafo de ligações entre episódios e regras (plano 08, etapa 2).

Estruturas Python simples, com índices por nó. Guarda:
- registros de todas as versões de regras, ativas e arquivadas, agrupadas por linhagem;
- ligações entre regras (generaliza, revisa, absorve, reativa), com força e suporte;
- evidência episódio → regra (confirma, contradiz): os episódios mais recentes
  por regra como ligações, o resto como contagem, para o volume não crescer sem limite;
- os episódios que ainda estão na memória episódica do motor.
"""

from dataclasses import replace

from next_ai.abstraction.memory.contracts import AbstractionRecord, Episode, Link


class MemoryGraph:
    def __init__(self, evidence_cap: int = 64):
        self.cap = evidence_cap
        self.records: dict[int, AbstractionRecord] = {}
        self.lineages: dict[int, list[int]] = {}       # linhagem -> uids, da mais antiga à atual
        self.links: dict[tuple, Link] = {}             # (origem, tipo, destino) -> ligação entre regras
        self.by_node: dict[tuple, set] = {}            # nó -> chaves das ligações em que aparece
        self.episodes: dict[int, Episode] = {}
        self.oldest = 0                                # eid < oldest: episódio já descartado da memória
        self.evidence: dict[int, dict] = {}            # uid -> {"confirma": [eids], "contradiz": [eids], "n": {...}}
        self.version = 0                               # muda sempre que a biblioteca muda

    # ------------------------------------------------------------------
    # Escrita

    def add_record(self, unit, origin: str, clock: int, version: int = 0) -> AbstractionRecord:
        record = AbstractionRecord(unit.uid, unit.lineage, version, replace(unit, support=[]), origin, clock)
        self.records[unit.uid] = record
        self.lineages.setdefault(unit.lineage, []).append(unit.uid)
        self.evidence.setdefault(unit.uid, {"confirma": [], "contradiz": [], "n": {"confirma": 0, "contradiz": 0}})
        self.version += 1
        return record

    def archive(self, uid: int, reason: str, successor: int | None = None) -> None:
        record = self.records[uid]
        record.state, record.reason, record.successor = "arquivada", reason, successor
        self.version += 1

    def reactivate(self, uid: int) -> None:
        self.records[uid].state = "ativa"
        self.version += 1

    def link(self, src: tuple, kind: str, dst: tuple, clock: int, support: float = 1.0) -> Link:
        key = (src, kind, dst)
        if key in self.links:
            self.links[key].support += support
        else:
            self.links[key] = Link(src, kind, dst, support=support, created=clock)
            self.by_node.setdefault(src, set()).add(key)
            self.by_node.setdefault(dst, set()).add(key)
        return self.links[key]

    def add_episode(self, episode: Episode) -> None:
        self.episodes[episode.eid] = episode

    def evict(self, oldest_live: int) -> None:
        """A memória episódica descartou tudo antes de `oldest_live`; as ligações viram contagem."""
        for eid in [eid for eid in self.episodes if eid < oldest_live]:
            del self.episodes[eid]
        self.oldest = max(self.oldest, oldest_live)

    def add_evidence(self, uid: int, eid: int, hit: bool) -> None:
        kind = "confirma" if hit else "contradiz"
        entry = self.evidence[uid]
        entry["n"][kind] += 1
        entry[kind].append(eid)
        if len(entry[kind]) > self.cap:
            del entry[kind][0]

    # ------------------------------------------------------------------
    # Consultas

    def factual(self, uid: int) -> tuple[int, int]:
        n = self.evidence[uid]["n"]
        return n["confirma"], n["contradiz"]

    def factual_confidence(self, uid: int) -> float:
        hits, misses = self.factual(uid)
        return (hits + 1) / (hits + misses + 2)

    def evidence_of(self, uid: int, kind: str) -> dict:
        """Episódios ainda disponíveis com essa relação e quantos só restam como contagem."""
        entry = self.evidence[uid]
        live = [self.episodes[eid] for eid in entry[kind] if eid in self.episodes]
        return {"episodes": live, "summarized": entry["n"][kind] - len(live)}

    def versions(self, lineage: int) -> list[AbstractionRecord]:
        return [self.records[uid] for uid in self.lineages.get(lineage, [])]

    def neighbors(self, node: tuple, kinds: tuple | None = None) -> list[tuple[Link, tuple]]:
        found = []
        for key in self.by_node.get(node, ()):
            link = self.links[key]
            if kinds is None or link.kind in kinds:
                found.append((link, link.dst if link.src == node else link.src))
        return sorted(found, key=lambda item: (item[0].created, item[1]))

    def active(self) -> list[AbstractionRecord]:
        return [record for record in self.records.values() if record.state == "ativa"]

    def check_integrity(self, engine=None) -> list[str]:
        """Problemas encontrados; lista vazia quando o grafo está coerente (com o motor, se dado)."""
        problems = []
        for (src, kind, dst), link in self.links.items():
            for node in (src, dst):
                if node[0] == "regra" and node[1] not in self.records:
                    problems.append(f"{kind}: nó inexistente {node}")
        for uid, entry in self.evidence.items():
            for kind in ("confirma", "contradiz"):
                for eid in entry[kind]:
                    if eid not in self.episodes and eid >= self.oldest:
                        problems.append(f"regra {uid}: episódio {eid} sumiu sem virar contagem")
        for lineage, uids in self.lineages.items():
            if any(self.records[uid].lineage != lineage for uid in uids):
                problems.append(f"linhagem {lineage} com versões de outra linhagem")
            if sum(self.records[uid].state == "ativa" for uid in uids) > 1:
                problems.append(f"linhagem {lineage} com mais de uma versão ativa")
        if engine is not None:
            library = {unit.uid for unit in engine.units}
            active = {record.uid for record in self.active()}
            if library != active:
                problems.append(f"biblioteca e grafo divergem: {sorted(library ^ active)[:10]}")
            if set(self.episodes) != {clock for _, _, clock in engine.memory}:
                problems.append("episódios do grafo diferem da memória episódica do motor")
        return problems

    # ------------------------------------------------------------------
    # Estado

    def snapshot(self) -> dict:
        return {
            "records": {uid: replace(record) for uid, record in self.records.items()},
            "lineages": {lineage: list(uids) for lineage, uids in self.lineages.items()},
            "links": {key: replace(link) for key, link in self.links.items()},
            "by_node": {node: set(keys) for node, keys in self.by_node.items()},
            "episodes": dict(self.episodes),
            "oldest": self.oldest,
            "evidence": {uid: {"confirma": list(e["confirma"]), "contradiz": list(e["contradiz"]), "n": dict(e["n"])}
                         for uid, e in self.evidence.items()},
            "version": self.version,
        }

    def restore(self, state: dict) -> None:
        fresh = MemoryGraph(self.cap)
        fresh.__dict__.update(state)
        copy = fresh.snapshot()  # o ponto salvo não pode ser alterado pelo uso seguinte
        self.__dict__.update(copy)
        self.cap = fresh.cap

    def size(self) -> dict:
        return {
            "records": len(self.records), "active": len(self.active()), "lineages": len(self.lineages),
            "rule_links": len(self.links), "episodes": len(self.episodes),
            "evidence_links": sum(len(e["confirma"]) + len(e["contradiz"]) for e in self.evidence.values()),
            "evidence_total": sum(e["n"]["confirma"] + e["n"]["contradiz"] for e in self.evidence.values()),
        }
