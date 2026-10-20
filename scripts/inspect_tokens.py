"""Demonstra a entrada numérica do futuro modelo, sem treino ou uso de GPU."""

import hashlib
import json
from pathlib import Path

from next_ai.tokenizer import ByteTokenizer


ROOT = Path(__file__).resolve().parents[1]


def inspect_training_texts(prepared: Path, source: Path) -> dict:
    """Verifica somente a divisão de treino e não modifica nenhum arquivo."""
    manifest = json.loads((prepared / "manifest.json").read_text(encoding="utf-8"))
    if hashlib.sha256(source.read_bytes()).hexdigest() != manifest["source_sha256"]:
        raise ValueError("A base mudou. Use Preparar dados antes de inspecionar os textos.")
    rows = [json.loads(line) for line in (prepared / "train.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    if not rows or len(rows) != manifest["counts"]["train"]:
        raise ValueError("A divisão de treino está vazia ou não corresponde ao manifesto.")
    tokenizer = ByteTokenizer()
    lengths = []
    for row in rows:
        for field in ("question", "answer"):
            text = row[field]
            if not isinstance(text, str) or not text.strip():
                raise ValueError("Há uma pergunta ou resposta de treino vazia ou inválida.")
            ids = tokenizer.encode(text, add_bos=True, add_eos=True)
            if tokenizer.decode(ids) != text:
                raise ValueError("A conversão não preservou o texto original.")
            lengths.append(len(ids))
    return {"records": len(rows), "texts": len(lengths), "longest_text": max(lengths)}


def main():
    tokenizer = ByteTokenizer()
    report = inspect_training_texts(ROOT / "data/office/prepared", ROOT / "data/office/seed.json")
    text = "Ana"
    ids = tokenizer.encode(text)
    print("Texto de exemplo:", text)
    print("IDs do exemplo:", json.dumps(ids))
    print("Texto reconstruido:", tokenizer.decode(ids))
    print("Identificadores disponiveis:", tokenizer.vocab_size)
    print("Cada numero e uma identificacao, nao um peso aprendido.")
    print("\nCom acentos:")
    accented = "ligações"
    accented_ids = tokenizer.encode(accented)
    print(accented, "->", accented_ids, "->", tokenizer.decode(accented_ids))
    print("Uma letra acentuada pode precisar de mais de um token.")
    print("\nMarcadores especiais:", "PAD=0 (preenchimento), BOS=1 (inicio), EOS=2 (fim)")
    print("Ana com inicio e fim:", tokenizer.encode(text, add_bos=True, add_eos=True))
    print(f"\nVerificados: {report['records']} registros e {report['texts']} textos de treino.")
    print(f"Maior texto isolado: {report['longest_text']} tokens, incluindo inicio e fim.")
    print("Isso ainda nao define o limite de contexto da rede.")
    print("Conversao de ida e volta: OK")
    print("Nenhum peso foi criado ou treinado. Nenhum arquivo de dados foi alterado.")


if __name__ == "__main__":
    main()
