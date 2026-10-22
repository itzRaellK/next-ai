# Plano de ataque 08 — Rede Morfogênica de Memória

Data de criação: 22/10/2026.

Estado: **planejado, implementação não iniciada.** Branch `research/morphogenic-memory`, a partir de `13aab0c` (decisão 023). Arquitetura, contratos e hipóteses em [memoria-morfogenica.md](../plans/memoria-morfogenica.md).

## Objetivo

Investigar se ligações explícitas e reorganizáveis entre episódios, regras, evidências e procedimentos tornam o motor de abstrações mais estável e mais rápido para se readaptar, sem alterar o protocolo oficial do plano 04 e sem perder a reprodução do motor atual.

## Por que

O motor já guarda episódios, evidências, regras, casos de suporte e um arquivo, mas como peças soltas: uma regra sabe quantas vezes acertou, não **quais** experiências a sustentam; ao ser revisada, ganha outra identidade e perde o vínculo com o próprio histórico. Os gargalos medidos no piloto são a instabilidade do motor isolado e a readaptação após mudança de regra. Ligar essas peças é a forma mais barata de testar se a organização da memória ajuda nesses dois pontos.

## Responsabilidades

| Quem | O quê |
|---|---|
| Agente | Implementar, testar, medir, registrar e explicar cada componente |
| Usuário | Aprovar a branch (feito, decisão 023); decidir a exceção da etapa 3 em diante (abaixo); congelar a regra de decisão antes da etapa 6 |

## Decisão pendente do usuário

O [AGENTS.md](../../AGENTS.md) manda não expandir a arquitetura antes de comprovar o benefício do mecanismo central, e H1 ainda não tem avaliação formal. As etapas 1 e 2 só **registram** (a configuração B reproduz A exatamente) e não expandem o que o aprendiz decide. Da etapa 3 em diante, a MMN muda decisões. Opções:

1. **Recomendada:** etapas 1 e 2 já; etapa 3 em diante como exceção registrada, sempre comparada com A.
2. Etapas 1 e 2 já; etapa 3 em diante só depois da avaliação formal de H1.

## Etapas

- [ ] **1. Contratos e linhagem.** `next_ai/abstraction/memory/contracts.py` e `adapters.py`: contratos A a E; identificador de linhagem estável nas regras; episódios com origem, resultado e regra que decidiu. O formato atual continua acessível. *Concluída quando:* todos os testes atuais passam sem mudança e o protocolo `--quick` dá números idênticos aos de antes, nas sementes 0 a 2.
- [ ] **2. Grafo de ligações (configuração B).** `graph.py`: nós e ligações `confirma`, `contradiz`, `generaliza`, `revisa`, `absorve`, `depende-de`; força associativa separada do suporte factual; resumo dos episódios descartados; grafo dentro do `snapshot`. *Concluída quando:* B dá resultados idênticos a A no protocolo `--quick` em 3 sementes; testes de integridade (toda ligação aponta para nó existente ou resumo), de proveniência e de `restore`; custo de tempo e memória medido.
- [ ] **Marco 1** (fecha com a etapa 2): ao criar uma regra, o motor registra que episódios a sustentam e contradizem, de que regras depende e que regras dependem dela; diante de uma contradição, localiza as ligações afetadas e a revisão vira nova versão da mesma linhagem, sem apagar a anterior. Teste com a regra "chave com o padrão da fechadura" e uma mudança de regra do mundo.
- [ ] **3. Recuperação associativa (configuração C).** `working.py`, `retrieval.py`: a memória de trabalho recebe, com limite de itens e de custo, as regras e episódios ligados à cena; a confiança para agir lê só o suporte factual. Depende da decisão pendente.
- [ ] **4. Consolidação e reorganização (configuração D).** `consolidation.py`: generalizar, diferenciar, revisar e arquivar ligações usando a verificação do motor; toda mudança reversível. Testes de retenção.
- [ ] **5. Procedimentos mínimos.** `procedural.py`: cadeias de regras ligadas por `depende-de` viram procedimentos inspecionáveis; mede regras consultadas por decisão (M3). Sem rede neural nova.
- [ ] **6. Comparação.** A, B, C e D com 5 sementes na mesma máquina, regra de decisão congelada antes; resultados por semente, custo, transferência, readaptação, retenção, tamanho da memória e ablações.

## Critérios gerais

- Nenhuma etapa altera o protocolo, o mundo ou o Transformer.
- `python -m scripts.run_engine` sem opções novas continua sendo o motor atual (configuração A).
- Cada configuração tem um nome próprio no registro (`learner`), como as variantes de hoje.
- Resultados do PC do trabalho valem só dentro desta comparação (decisão 021).

## Fora do escopo

Ver a [seção 8 da arquitetura](../plans/memoria-morfogenica.md#8-fora-do-escopo). Também não entra a avaliação formal de H1, que segue no [plano 04](04-formacao-de-abstracoes.md).
