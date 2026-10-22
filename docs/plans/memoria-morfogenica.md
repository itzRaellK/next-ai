# Rede Morfogênica de Memória (MMN)

Registro: 22/10/2026. Estado: **implementada e comparada** na branch `research/morphogenic-memory` (decisão 023). Na comparação de 22/10/2026, M1, M2 e M3 foram refutadas; a camada de ligações (B) funciona e reproduz o motor exatamente. Resultados no [plano 08](../attack-plans/08-memoria-morfogenica.md#22102026--etapa-6-comparação).

Origem: proposta trazida pelo usuário, revisada pelo agente local contra o código atual. As adaptações do agente estão na seção 6.

## 1. Princípio

> Não criar memórias adicionais apenas para reproduzir categorias do cérebro humano. Identificar as funções que o sistema já executa, estabelecer contratos entre elas e permitir que suas relações sejam criadas, verificadas e reorganizadas pelo próprio processo de aprendizagem.

A MMN não substitui as memórias atuais nem o motor de abstrações. Ela acrescenta duas coisas: **contratos** (um formato comum para descrever episódios, regras e procedimentos, com identificadores estáveis) e **ligações** entre eles, que nascem, se fortalecem, se diferenciam e são arquivadas conforme o aprendiz ganha experiência. "Morfogênica" quer dizer que a forma da organização muda como consequência do aprendizado.

## 2. Três mecanismos

| Mecanismo | Papel | Estado |
|---|---|---|
| Transformer | Representação neural, intuição, generalização implícita | Implementado ([transformer.py](../../next_ai/abstraction/transformer.py)) |
| Motor de abstrações | Descobre, generaliza, revisa e verifica regras | Implementado ([engine.py](../../next_ai/abstraction/engine.py)) |
| MMN | Relaciona memórias, recupera, consolida, reorganiza | Proposta |

## 3. O que já existe e para onde vai

Auditoria do agente local no código de 22/10/2026 (commit `13aab0c`):

| Hoje, no código | Onde está | Função na MMN | Lacuna encontrada |
|---|---|---|---|
| Cena atual (atributos, marcas, última ação, quem revelou quem; o objetivo chega como marca `ev:goal_*`) | `Scene`, `Perception.walk` | Memória de trabalho | Não há seleção do que está "ativo": todas as regras são testadas em toda cena |
| Até 4.000 pares (cena, ação do professor, relógio) | `AbstractionEngine.memory` | Memória episódica | Não guarda resultado, regra que decidiu, origem (demonstração ou correção) nem episódio; os mais antigos são descartados sem deixar rastro |
| Acertos e erros com decaimento 0,97 | `Unit.hits`, `misses`, `tests` | Proveniência e validação (face experimental) | São contagens: não dizem **quais** casos confirmaram ou contradisseram |
| Biblioteca de regras | `AbstractionEngine.units` | Memória semântica | **Sem identificador estável:** generalizar ou revisar cria outra `uid` e arquiva a anterior sem apontar para a sucessora |
| Até 24 casos certos por regra | `Unit.support` | Evidência para revisão | Só acertos; contradições não ficam guardadas |
| Arquivo com motivo | `AbstractionEngine.archive` | Histórico | Lista plana; não liga a regra arquivada à que a substituiu |
| Pesos do Transformer e 100.000 correções | `TransformerLearner`, `baseline.py` | Representação neural implícita | Fora do escopo desta branch |
| Encadeamento por "última ação" | literal `ultima` nas condições | Embrião da memória procedural | Implícito; nenhum objeto representa "abrir cofre" |

## 4. Contratos

Os contratos descrevem **funções**, não armazenamentos físicos separados. Implementados como `dataclass` Python, sem banco de dados.

- **A — Trabalho:** objetivo ativo, observações recentes, hipóteses em consideração, regras e procedimentos recuperados; capacidade limitada e prioridade. Temporária, refeita a cada decisão.
- **B — Episódio:** observação, ação, resultado, origem (demonstração ou correção), regra que decidiu, identificador do episódio e da experiência. Mantém compatível o formato atual `(cena, ação, relógio)`.
- **C — Abstração:** a unidade de três faces atual (neural, estrutural, experimental) com **linhagem estável**: um identificador que sobrevive às revisões e uma lista de versões.
- **D — Procedimento:** sequência de regras com condições de início, etapas, falhas conhecidas e resultado esperado. No começo, só derivado das regras e do encadeamento por `ultima`.
- **E — Ligação:** origem, tipo, destino, condições, estado (ativa, arquivada) e **dois números distintos**: força associativa (quanto é usada para recuperar) e suporte factual (quanto a evidência a sustenta). Usar muito não torna verdadeiro: a confiança para agir só lê o suporte.

Tipos iniciais de ligação: `confirma`, `contradiz` (episódio → regra), `generaliza`, `revisa`, `absorve` (regra → regra, que dão a linhagem), `depende-de` (procedimento ou regra → regra, pelo literal `ultima`), `associado-a` (episódio → episódio).

## 5. Ciclo de desenvolvimento da rede

Nova experiência → identificar regras e episódios relacionados → propor ligações → verificar pela evidência → integrar (criar ou fortalecer) ou revisar (diferenciar ou arquivar).

Limites desde a primeira versão: evidência mínima para uma ligação deixar de ser provisória, teto de ligações por nó e no total, custo medido em toda execução. A consolidação nunca altera tudo de uma vez: cada mudança é reversível e preserva as evidências.

## 6. Adaptações do agente local

1. **Teto de desempenho no mundo atual.** No piloto, o motor já domina cadeias de 3 (6 de 6) e combinações novas com 0 a 4 demonstrações. A memória procedural não tem espaço para mostrar ganho de acerto nessas tarefas. Os gargalos **medidos** do motor são outros: instabilidade (validação oscilando de 0,87 a 0,97; retenção de 0,70 numa semente) e readaptação após mudança de regra (E90 = 8). As hipóteses da MMN miram esses dois; a procedural mede custo (regras consultadas por decisão) até existir uma tarefa em que ela possa fazer diferença.
2. **A configuração B tem de reproduzir A exatamente.** Com a mesma semente, o grafo só registra: mesmas ações, mesmos números. Qualquer diferença é defeito, não resultado.
3. **O grafo entra no `snapshot`/`restore`.** O protocolo restaura o aprendiz antes de cada família de poucos exemplos; sem isso, uma família vazaria para a seguinte.
4. **Episódios descartados.** A memória episódica perde os mais antigos; as ligações deles viram um resumo (contagem por regra) em vez de apontar para nada.
5. **Volume.** Cada exemplo testa todas as regras aplicáveis; ligações `confirma`/`contradiz` crescem com experiências × regras. A configuração B mede esse custo antes de qualquer outra coisa.
6. **Informação igual.** A MMN só usa o que o motor já recebe (tentativa, demonstração, correções). O controle com memória consultável do plano 04 continua obrigatório antes de atribuir ganho à formação de abstrações ou à MMN.
7. **Testes no formato do repositório:** `tests/test_memory_*.py`, porque a descoberta do `unittest` em `tests/` não entra em subpastas sem pacote.

## 7. Hipóteses e configurações

| Hipótese | Pergunta | Medida principal |
|---|---|---|
| M1 — Recuperação | Recuperar versões arquivadas bem sustentadas, pelas ligações, quando nenhuma regra confiável se aplica, reduz a perda de conhecimento? | Retenção, C contra A |
| M2 — Reorganização | Revisar respeitando uma amostra de toda a história da regra, e reativar versões que a evidência nova confirma, preserva o conhecimento além da recuperação, sem atrasar a readaptação? | Retenção, D contra C; readaptação como não inferioridade |
| M3 — Procedimentos | Seguir a cadeia em andamento reduz o custo de decidir sem perder acerto? | Regras avaliadas por decisão, E contra D |

**Mudança antes de qualquer resultado (22/10/2026):** no rascunho, a medida principal da M2 era a readaptação (E90 da mudança de regra). O mecanismo implementado na etapa 4 atua sobre o que a revisão apaga, ou seja, sobre a retenção; a readaptação passou a condição de não inferioridade. A troca foi feita antes de rodar a comparação.

| Configuração | Usa | Nome no registro |
|---|---|---|
| A — Atual | Motor existente | `motor` |
| B — Ligações | A + grafo que só registra (resultados idênticos a A) | `motor-mmn-ligacoes` |
| C — Recuperação | B + recuperação associativa na memória de trabalho | `motor-mmn-recuperacao` |
| D — Reorganização | C + revisão com a história toda e reativação | `motor-mmn-reorganizacao` |
| E — Procedimentos | D + atalho pela cadeia em andamento | `motor-mmn-procedimentos` |

**Regra de decisão registrada** em [decision.py](../../next_ai/abstraction/memory/decision.py) antes da comparação, sem alteração depois dos resultados:

- **Validade:** sementes 0 a 4 nas 5 configurações, todas completas, mesma máquina e mesmo protocolo (4.000 experiências, 60 min por execução). Se B diferir de A em qualquer medida, a comparação é inválida (defeito da camada de registro).
- **M1 e M2:** *apoiada* se a variante supera a comparada na retenção em pelo menos 4 de 5 sementes, com ganho médio ≥ 0,02, sem perder mais de 1 família reservada dominada em nenhuma semente e com tempo médio até 2× o de A; na M2, também a média geométrica de (E90 da mudança de regra + 1) até 1,5× a de C. *Refutada* se o ganho médio for ≤ 0, ou se faltarem famílias além da tolerância em 2 ou mais sementes. *Inconclusiva* no resto. A oscilação da validação é relatada como medida secundária, sem entrar na decisão.
- **M3:** *apoiada* se E avalia até 70% das regras de D por decisão em pelo menos 4 sementes, com perda média de acerto e de retenção ≤ 0,02 e sem perder mais de 1 família dominada por semente. *Refutada* se a razão média for ≥ 1 ou a perda média passar de 0,05. *Inconclusiva* no resto.
- **Limites:** conjunto externo de desenvolvimento (semente 0), PC do trabalho e motor isolado. Mesmo apoiadas, as hipóteses ficam como resultado exploratório até a repetição no PC de casa e no conjunto externo final.

Estes experimentos **não** substituem a validação formal de H1 (plano 04). A MMN é uma hipótese arquitetural própria.

## 8. Fora do escopo

Plasticidade seletiva dos pesos, crescimento físico do Transformer, várias instâncias, fusão de conhecimentos, controlador neural de aprendizagem, banco de dados de grafos e consolidação automática que altere todo o conhecimento de uma vez.

## 9. Máquina

A branch pode ser desenvolvida e testada no PC do trabalho. Comparações entre A, B, C e D rodam todas na mesma máquina; resultados daqui não se misturam às avaliações formais do PC de casa sem revisar a decisão 021.
