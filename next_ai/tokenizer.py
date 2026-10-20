"""Converte texto UTF-8 em identificadores fixos, sem aprender um vocabulário."""

from collections.abc import Iterable


class ByteTokenizer:
    """Cada byte ocupa um ID; os três primeiros IDs têm funções especiais.

    Um ID é apenas uma identificação: seu valor não mede o significado da letra.
    Este componente não contém pesos e não consulta respostas do escritório.
    """

    version = "utf8-byte-v1"
    pad_id = 0
    bos_id = 1
    eos_id = 2
    byte_offset = 3
    vocab_size = 259

    def encode(self, text: str, *, add_bos: bool = False, add_eos: bool = False) -> list[int]:
        """Texto -> bytes -> IDs. Não remove acentos, espaços ou pontuação."""
        if not isinstance(text, str):
            raise TypeError("O texto precisa ser uma string.")
        ids = [byte + self.byte_offset for byte in text.encode("utf-8")]
        if add_bos:
            ids.insert(0, self.bos_id)
        if add_eos:
            ids.append(self.eos_id)
        return ids

    def decode(self, token_ids: Iterable[int]) -> str:
        """IDs -> bytes -> texto. Ignora PAD/BOS/EOS e exige UTF-8 válido.

        Um token isolado pode representar apenas parte de um caractere acentuado.
        Por isso a reconstrução é feita sobre a sequência inteira.
        """
        values = []
        for token_id in token_ids:
            if isinstance(token_id, bool) or not isinstance(token_id, int):
                raise TypeError("Cada identificador precisa ser um número inteiro.")
            if not 0 <= token_id < self.vocab_size:
                raise ValueError(f"Identificador fora do vocabulário: {token_id}.")
            if token_id >= self.byte_offset:
                values.append(token_id - self.byte_offset)
        return bytes(values).decode("utf-8")
