"""Monta a taxonomia real usada pelo mundo v3-taxonomia (plano 09) a partir da consulta ao Wikidata.

Lê data/real/wikidata-taxonomia/bruto.json (resultado de consulta.rq) e
aves-em-reptilia.json (consulta-aves.rq), só como JSON, e grava
data/real/taxonomia-animais.json: cada conceito com o nível e o pai.

Fonte: Wikidata (https://www.wikidata.org), dados em domínio público (CC0).
Recorte: 16 espécies conhecidas de mamíferos e aves, com família, ordem e classe
(propriedades P225 nome científico, P171 táxon superior, P105 nível taxonômico).
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "real" / "wikidata-taxonomia"
OUT = ROOT / "data" / "real" / "taxonomia-animais.json"
RANKS = {"Q7432": "especie", "Q35409": "familia", "Q36602": "ordem", "Q37517": "classe"}
DEPTH = {"especie": 0, "familia": 1, "ordem": 2, "classe": 3}


def main():
    rows = json.loads((RAW / "bruto.json").read_text(encoding="utf-8"))["results"]["bindings"]
    nested = json.loads((RAW / "aves-em-reptilia.json").read_text(encoding="utf-8"))["boolean"]
    chains = {}
    for row in rows:
        rank = RANKS[row["rank"]["value"].rsplit("/", 1)[1]]
        chains.setdefault(row["name"]["value"], {}).setdefault(rank, set()).add(row["ancName"]["value"])
    rank_of, parent = {}, {}
    for species, levels in sorted(chains.items()):
        path = []
        for rank in sorted(levels, key=DEPTH.get):
            names = sorted(levels[rank])
            if rank == "classe" and len(names) > 1:
                # Duas classes na cadeia: a mais interna primeiro (Aves dentro de Reptilia, consulta-aves.rq).
                assert set(names) == {"Aves", "Reptilia"} and nested, names
                names = ["Aves", "Reptilia"]
            path += names
        for name in path:
            rank_of.setdefault(name, "classe" if name in ("Aves", "Reptilia", "Mammalia") else
                               next(r for r, ns in levels.items() if name in ns))
        for child, up in zip(path, path[1:]):
            assert parent.get(child, up) == up, (child, parent.get(child), up)
            parent[child] = up
    concepts = sorted(rank_of, key=lambda n: (-DEPTH[rank_of[n]], n))
    data = {
        "fonte": "Wikidata, domínio público (CC0); consultas em data/real/wikidata-taxonomia/",
        "baixado_em": (RAW / "baixado-em.txt").read_text(encoding="utf-8").strip(),
        "conceitos": [{"nome": n, "nivel": rank_of[n], "pai": parent.get(n)} for n in concepts],
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(concepts)} conceitos; raízes: {[n for n in concepts if n not in parent]}")


if __name__ == "__main__":
    main()
