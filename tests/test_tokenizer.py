"""Verifica a representação numérica e os limites da reconstrução UTF-8."""

import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from next_ai.tokenizer import ByteTokenizer
from scripts.inspect_tokens import inspect_training_texts


class ByteTokenizerTests(unittest.TestCase):
    def setUp(self):
        self.tokenizer = ByteTokenizer()

    def test_ascii_has_fixed_ids_without_fitting(self):
        self.assertEqual(self.tokenizer.encode("Ana"), [68, 113, 100])
        self.assertEqual(self.tokenizer.vocab_size, 259)

    def test_unicode_whitespace_and_empty_text_round_trip(self):
        for text in ("", "ligações", "ação 🚀", " A\tB\n", "e\u0301", "é", "文", "\x00"):
            with self.subTest(text=text):
                self.assertEqual(self.tokenizer.decode(self.tokenizer.encode(text)), text)
        self.assertNotEqual(self.tokenizer.encode("e\u0301"), self.tokenizer.encode("é"))

    def test_special_ids_are_separate_from_text_ids(self):
        text = "".join(chr(value) for value in range(256))
        self.assertTrue(all(3 <= value < 259 for value in self.tokenizer.encode(text)))
        ids = self.tokenizer.encode("Ana", add_bos=True, add_eos=True)
        self.assertEqual(ids, [1, 68, 113, 100, 2])
        self.assertEqual(self.tokenizer.decode([0, *ids, 0]), "Ana")

    def test_utf8_ranges_round_trip(self):
        # Exercita caracteres que ocupam de um a quatro bytes, até U+10FFFF.
        texts = [chr(value) for value in range(256)] + ["\u0800", "\uffff", "\U00010000", "\U0010ffff"]
        for text in texts:
            self.assertEqual(self.tokenizer.decode(self.tokenizer.encode(text)), text)

    def test_invalid_ids_types_and_incomplete_utf8_are_rejected(self):
        for ids in ([-1], [259]):
            with self.assertRaises(ValueError):
                self.tokenizer.decode(ids)
        for ids in ([True], [4.0], ["4"]):
            with self.assertRaises(TypeError):
                self.tokenizer.decode(ids)
        with self.assertRaises(TypeError):
            self.tokenizer.encode(123)
        with self.assertRaises(UnicodeDecodeError):
            self.tokenizer.decode([0xC3 + 3])

    def test_inspection_reads_only_training_and_preserves_files(self):
        with tempfile.TemporaryDirectory(prefix="next-ai-tokenizer-") as directory:
            root = Path(directory)
            source = root / "seed.json"
            source.write_bytes(b'{"fictional":true}')
            manifest = {"source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(), "counts": {"train": 1}}
            (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            train = root / "train.jsonl"
            train.write_text(json.dumps({"question": "Ação?", "answer": "Sim!"}) + "\n", encoding="utf-8")
            before = {file.name: file.read_bytes() for file in root.iterdir()}
            report = inspect_training_texts(root, source)
            self.assertEqual((report["records"], report["texts"]), (1, 2))
            self.assertEqual(before, {file.name: file.read_bytes() for file in root.iterdir()})
            source.write_bytes(b'{}')
            with self.assertRaisesRegex(ValueError, "base mudou"):
                inspect_training_texts(root, source)


if __name__ == "__main__":
    unittest.main()
