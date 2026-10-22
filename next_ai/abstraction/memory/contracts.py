"""Contratos da Rede Morfogênica de Memória (plano 08, etapa 1).

Descrevem funções da memória, não armazenamentos separados. O motor continua
guardando o que já guardava; estes formatos dão identidade estável e proveniência
ao que ele faz, para que as ligações do grafo possam apontar para algo.
"""

from dataclasses import asdict, dataclass, field


@dataclass(frozen=True)
class MemoryConfig:
    retrieval: bool = False       # C: recuperar versões arquivadas pelas ligações na hora de agir
    consolidation: bool = False   # D: revisar preservando uma amostra de toda a história da regra
    procedures: bool = False      # E: atalho procedural pela regra seguinte da cadeia
    evidence_cap: int = 64        # episódios recentes guardados por regra e tipo de ligação; os demais viram contagem
    reservoir: int = 32           # casos confirmados por linhagem, amostrados de toda a história (D)
    retrieve_limit: int = 16      # itens recuperados avaliados por decisão (memória de trabalho)
    min_support: int = 10         # testes factuais mínimos para uma versão arquivada ser recuperada
    hops: int = 2                 # passos máximos pelas ligações entre regras
    procedure_confidence: float = 0.9  # confiança para seguir a cadeia sem consultar a biblioteca toda
    seed: int = 0                 # sorteios próprios: nunca usa o gerador do motor

    def to_dict(self) -> dict:
        return asdict(self)

    @property
    def label(self) -> str:
        if self.procedures:
            return "procedimentos"
        if self.consolidation:
            return "reorganizacao"
        if self.retrieval:
            return "recuperacao"
        return "ligacoes"


# Contrato B — episódio. Identificado pelo relógio do motor (um por caso aprendido).
@dataclass(frozen=True)
class Episode:
    eid: int
    experience: int          # experiência (tentativa + demonstração) em que o caso apareceu
    origin: str              # "demonstracao" ou "correcao"
    scene: object            # a cena percebida, a mesma da memória episódica do motor
    action: tuple            # ação do professor
    predicted: int | None    # regra (uid) que o motor teria usado; None se nenhuma se aplicava
    chosen: tuple | None     # ação que essa regra propunha
    correct: bool            # a previsão coincidiu com o professor


# Contrato C — abstração, com linhagem estável e histórico de versões.
@dataclass
class AbstractionRecord:
    uid: int
    lineage: int             # sobrevive a generalizações e revisões
    version: int             # 0 na criação; cresce a cada revisão ou generalização
    unit: object             # cópia estrutural da unidade (ação e condições), para reaplicá-la
    origin: str
    created_at: int          # relógio do motor
    state: str = "ativa"     # "ativa" ou "arquivada"
    reason: str | None = None
    successor: int | None = None


# Contrato D — procedimento derivado de regras encadeadas pela última ação.
@dataclass(frozen=True)
class Procedure:
    steps: tuple             # linhagens, na ordem
    actions: tuple           # ação de cada passo
    expected: int            # ação do último passo: o resultado esperado
    support: float           # menor suporte factual entre os passos
    failures: int            # contradições somadas dos passos


# Contrato E — ligação. Força associativa e suporte factual são números distintos.
LINK_KINDS = ("origina", "confirma", "contradiz", "generaliza", "revisa", "absorve", "reativa", "depende-de")
# "confirma" e "contradiz" ficam na evidência do grafo; "depende-de" é derivada das condições
# (procedural.dependencies); as demais são ligações guardadas.


@dataclass
class Link:
    src: tuple               # ("ep", eid), ("regra", uid) ou ("linhagem", id)
    kind: str
    dst: tuple
    support: float = 1.0     # quanto a evidência sustenta a relação
    strength: float = 0.0    # quanto a relação é usada para recuperar; usar muito não a torna verdadeira
    created: int = 0
    state: str = "ativa"


# Contrato A — memória de trabalho, refeita a cada decisão.
@dataclass
class WorkingMemory:
    goal: tuple | None                               # primeiro evento do episódio (premissa de percepção)
    recent: list = field(default_factory=list)      # últimas ações e resultados sobre objetos visíveis
    hypotheses: list = field(default_factory=list)  # (uid, confiança) das regras aplicáveis
    retrieved: list = field(default_factory=list)   # (uid, suporte factual) recuperados pelas ligações
    capacity: int = 16
    chosen: int | None = None
