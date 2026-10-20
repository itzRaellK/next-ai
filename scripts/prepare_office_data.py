"""Gera perguntas e respostas ficticias, reservando formulacoes por divisao."""

import argparse
from collections import Counter
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import unicodedata


ROOT = Path(__file__).resolve().parents[1]
SPLITS = ("train", "validation", "test")
TEMPLATES = {
    "sector": {
        "train": ["Qual é o setor de {name}?", "{name} trabalha em qual setor?", "Informe o setor de {name}."],
        "validation": ["A qual setor pertence {name}?"],
        "test": ["Em que setor {name} atua?"],
    },
    "tasks": {
        "train": ["Quais são as tarefas de {name}?", "Quais atividades {name} realiza?", "Liste as tarefas de {name}."],
        "validation": ["Quais responsabilidades {name} possui?"],
        "test": ["O que {name} faz no escritório?"],
    },
    "owners": {
        "train": ["Quem é responsável por {task}?", "Quem realiza a tarefa {task}?", "Liste os responsáveis por {task}."],
        "validation": ["A quem cabe a tarefa {task}?"],
        "test": ["Quais pessoas têm a atribuição de {task}?"],
    },
    "owners_by_unit": {
        "train": ["Quem é responsável por {task} na unidade {unit}?", "Na unidade {unit}, quem realiza a tarefa {task}?", "Liste os responsáveis por {task} na unidade {unit}."],
        "validation": ["A quem cabe a tarefa {task} na unidade {unit}?"],
        "test": ["Quais pessoas têm a atribuição de {task} na unidade {unit}?"],
    },
}


def normalize(value):
    return " ".join(unicodedata.normalize("NFC", value).casefold().split())


def validate_seed(seed):
    if seed.get("schema_version") != 1 or seed.get("fictional") is not True:
        raise ValueError("A base deve usar schema_version 1 e fictional true.")
    people = seed.get("people")
    if not isinstance(people, list) or not people:
        raise ValueError("A base precisa conter pessoas.")
    ids, names = set(), set()
    for person in people:
        for field in ("id", "name"):
            if not isinstance(person.get(field), str) or not person[field].strip():
                raise ValueError(f"Campo {field} ausente ou invalido.")
        if person["id"] in ids or normalize(person["name"]) in names:
            raise ValueError("IDs e nomes completos devem ser unicos neste experimento.")
        ids.add(person["id"])
        names.add(normalize(person["name"]))
        for field in ("sector", "unit"):
            value = person.get(field)
            if field not in person or value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"Campo {field} invalido para {person['id']}.")
        tasks = person.get("tasks")
        if "tasks" not in person or tasks is not None and not isinstance(tasks, list):
            raise ValueError(f"Tarefas invalidas para {person['id']}.")
        seen = set()
        for task in tasks or []:
            if not isinstance(task, str) or not task.strip() or normalize(task) in seen:
                raise ValueError(f"Tarefa vazia ou duplicada para {person['id']}.")
            seen.add(normalize(task))


def build_dataset(seed):
    validate_seed(seed)
    people = sorted(seed["people"], key=lambda person: person["id"])
    first_names = Counter(normalize(person["name"].split()[0]) for person in people)
    data = {split: [] for split in SPLITS}

    def add(kind, group_id, answer, expected, answerable, **fields):
        for split in SPLITS:
            for index, template in enumerate(TEMPLATES[kind][split]):
                data[split].append({
                    "id": f"{split}-{len(data[split]) + 1:04d}",
                    "kind": kind,
                    "group_id": group_id,
                    "template_id": f"{kind}.{split}.{index}",
                    "question": template.format(**fields),
                    "answer": answer,
                    "answerable": answerable,
                    "expected": deepcopy(expected),
                })

    for person in people:
        name = person["name"]
        forms = [name]
        first = name.split()[0]
        if first != name and first_names[normalize(first)] == 1:
            forms.append(first)
        sector = person["sector"]
        sector_answer = f"{name} trabalha no setor {sector}." if sector is not None else f"O setor de {name} não foi informado."
        tasks = person["tasks"]
        if tasks is None:
            tasks_answer = f"As tarefas de {name} não foram informadas."
        elif not tasks:
            tasks_answer = f"Não há tarefas cadastradas para {name}."
        else:
            tasks_answer = f"Tarefas de {name}: {'; '.join(tasks)}."
        for form in forms:
            add("sector", f"sector:{person['id']}", sector_answer,
                {"person_id": person["id"], "sector": sector}, sector is not None, name=form)
            add("tasks", f"tasks:{person['id']}", tasks_answer,
                {"person_id": person["id"], "tasks": tasks}, tasks is not None, name=form)

    tasks_by_key = {}
    for person in people:
        for task in person["tasks"] or []:
            tasks_by_key.setdefault(normalize(task), task)
    units = sorted({person["unit"] for person in people if person["unit"] is not None})
    for task_key, task in sorted(tasks_by_key.items()):
        all_owners = [person for person in people if any(normalize(item) == task_key for item in person["tasks"] or [])]
        for unit in [None, *units]:
            owners = [person for person in all_owners if unit is None or person["unit"] == unit]
            kind = "owners" if unit is None else "owners_by_unit"
            if owners:
                labels = [f"{person['name']} ({person['unit'] or 'unidade não informada'})" for person in owners]
                answer = f"Responsáveis por {task}: {'; '.join(labels)}."
            else:
                answer = f"Não há responsável informado por {task} na unidade {unit}."
            expected = {
                "task": task, "unit_filter": unit,
                "owners": [{"person_id": person["id"], "name": person["name"], "unit": person["unit"]} for person in owners],
            }
            add(kind, f"{kind}:{task_key}:{unit or '*'}", answer, expected,
                bool(owners), task=task, unit=unit)

    seen_questions = set()
    for records in data.values():
        for record in records:
            question = normalize(record["question"])
            if question in seen_questions:
                raise ValueError(f"Pergunta repetida entre exemplos: {record['question']}")
            seen_questions.add(question)
    return data


def build_preview(data):
    groups = {}
    for record in data["train"]:
        groups.setdefault(record["group_id"], record)
    records = list(groups.values())
    selected = [record for record in records if record["kind"] in ("sector", "tasks")]
    selected += [record for record in records if record["kind"] == "owners" and len(record["expected"]["owners"]) > 1]
    for answerable in (True, False):
        selected += next(([record] for record in records if record["kind"] == "owners_by_unit" and record["answerable"] is answerable), [])
    lines = ["# Prévia dos exemplos de treinamento", "", "Arquivo gerado por `scripts/prepare_office_data.py`. Edite a base `seed.json` e gere novamente para alterar os fatos.", "", "Esta prévia contém exemplos de treino. As formulações de validação e teste ficam reservadas em arquivos separados.", ""]
    for index, record in enumerate(selected, 1):
        lines += [f"## Exemplo {index}", "", f"**Pergunta:** {record['question']}", "", f"**Resposta:** {record['answer']}", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=Path, default=ROOT / "data/office/seed.json")
    parser.add_argument("--output", type=Path, default=ROOT / "data/office/prepared")
    args = parser.parse_args()
    seed_bytes = args.seed.read_bytes()
    seed = json.loads(seed_bytes.decode("utf-8"))
    data = build_dataset(seed)
    manifest = {
        "schema_version": 1,
        "source_sha256": hashlib.sha256(seed_bytes).hexdigest(),
        "fictional": True,
        "reference_date": seed["reference_date"],
        "people": len(seed["people"]),
        "task_assignments": sum(len(person["tasks"] or []) for person in seed["people"]),
        "unique_tasks": len({normalize(task) for person in seed["people"] for task in person["tasks"] or []}),
        "units": sorted({person["unit"] for person in seed["people"] if person["unit"]}),
        "counts": {split: len(records) for split, records in data.items()},
        "answerable_counts": {split: sum(record["answerable"] for record in records) for split, records in data.items()},
        "strategy": "Disjoint question templates; the same source facts occur in all splits.",
        "ownership_policy": "List all known owners with units; filter when a unit is explicit.",
        "name_policy": "Full names and first names only when the first name is unique in the seed.",
        "templates": TEMPLATES,
    }
    args.output.mkdir(parents=True, exist_ok=True)
    for split, records in data.items():
        content = "\n".join(json.dumps(record, ensure_ascii=False) for record in records) + "\n"
        (args.output / f"{split}.jsonl").write_text(content, encoding="utf-8", newline="\n")
    (args.output / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (args.output / "preview.md").write_text(build_preview(data), encoding="utf-8", newline="\n")
    print("Exemplos gerados:", ", ".join(f"{split}={len(records)}" for split, records in data.items()))
    print("Previa:", args.output / "preview.md")
    print("Nenhum modelo foi treinado.")


if __name__ == "__main__":
    main()
