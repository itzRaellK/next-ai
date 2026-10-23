"""Monta os dados reais do mundo v3-atualidades (plano 10) a partir da consulta ao Wikidata.

Lê data/real/wikidata-atualidades/bruto.json (resultado de consulta.rq: países soberanos
e as organizações de que são membros, sem filiações encerradas) só como JSON e grava
data/real/atualidades.json com 9 organizações e os países que pertencem a pelo menos 2.

Fonte: Wikidata (https://www.wikidata.org), domínio público (CC0). Os dados ficam como
estão no Wikidata, com as suas lacunas: por exemplo, a UE aparece com 25 membros.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "real" / "wikidata-atualidades"
OUT = ROOT / "data" / "real" / "atualidades.json"
ORGS = ("European Union", "NATO", "BRICS", "G20", "G7", "Arab League", "Shanghai Cooperation Organisation",
        "Schengen Area", "Commonwealth of Nations")
MIN_MEMBERSHIPS = 2


def main():
    rows = json.loads((RAW / "bruto.json").read_text(encoding="utf-8"))["results"]["bindings"]
    members = {org: set() for org in ORGS}
    for row in rows:
        org = row["orgNome"]["value"]
        if org in members:
            members[org].add(row["paisNome"]["value"])
    countries = sorted(c for c in set().union(*members.values())
                       if sum(c in members[o] for o in ORGS) >= MIN_MEMBERSHIPS)
    data = {
        "fonte": "Wikidata, domínio público (CC0); consulta em data/real/wikidata-atualidades/consulta.rq",
        "baixado_em": (RAW / "baixado-em.txt").read_text(encoding="utf-8").strip(),
        "organizacoes": list(ORGS),
        "paises": countries,
        "filiacoes": sorted([country, org] for org in ORGS for country in members[org] if country in countries),
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(ORGS)} organizações, {len(countries)} países, {len(data['filiacoes'])} filiações")
    for org in ORGS:
        print(f"  {org:36} {sum(1 for c, o in data['filiacoes'] if o == org)}")


if __name__ == "__main__":
    main()
