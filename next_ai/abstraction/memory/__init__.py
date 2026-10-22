"""Rede Morfogênica de Memória (plano 08): contratos, grafo de ligações e mecanismos."""

from next_ai.abstraction.memory.contracts import MemoryConfig
from next_ai.abstraction.memory.network import MorphogenicMemory

CONFIGURATIONS = {
    "ligacoes": MemoryConfig(),
    "recuperacao": MemoryConfig(retrieval=True),
    "reorganizacao": MemoryConfig(retrieval=True, consolidation=True),
    "procedimentos": MemoryConfig(retrieval=True, consolidation=True, procedures=True),
}
