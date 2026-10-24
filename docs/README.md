# Documentação do NEXT AI

Pesquisa de uma IA de aprendizado contínuo que forma abstrações, construída do zero e medida num computador doméstico. O objetivo e o escopo estão na [visão do projeto](visao-do-projeto.md).

Aqui ficam ideias, decisões, planos, experimentos, resultados e incidentes. Propostas ainda não validadas ficam identificadas como propostas.

## Por onde começar

1. [Visão do projeto](visao-do-projeto.md): objetivo, forma de trabalho, escopo e estado.
2. [Plano 04 — Formação de abstrações](attack-plans/04-formacao-de-abstracoes.md): o trabalho ativo, com o registro de cada experimento e as pendências.
3. [Registro de decisões](decisoes.md): o que foi decidido e o que aguarda decisão.
4. [Contexto de outubro de 2026](context/10-2026.md): histórico recente para retomar o trabalho.

## Pesquisa

- [Avaliação formal de H1 — roteiro do avaliador separado](plans/avaliacao-formal-h1.md): o que está congelado, os comandos e como ler o resultado (decisão 028).
- [Rede associativa plástica](plans/rede-associativa-plastica.md): direção para depois de H1; rede de pesos rápidos que aprende em paralelo ao motor, três formas de ligação entre rede, memória e motor, e o primeiro experimento proposto (decisão 029).
- [Formação de abstrações](plans/formacao-de-abstracoes.md): princípios, unidade de três faces, hipóteses H1 a H5, precedentes, protocolo registrado e referência.
- [Parecer do agente local de 22/10/2026](plans/parecer-2026-10-22.md): estrutura, resultados, testes e perguntas para o revisor, cobrindo o motor, o plano 08, o diagnóstico e o controle com memória.
- [Parecer do revisor de 23/10/2026](plans/parecer-revisor-2026-10-23.md): leitura do ensaio de H1, pontos de cuidado e resposta sobre o contrato de `protocol.decide`.
- [Parecer do revisor de 22/10/2026](plans/parecer-revisor-2026-10-22.md): preparação de H1 (orçamento, validade da referência, avaliador separado); decisão 026.
- [Contexto da revisão de 21/10/2026](plans/contexto-formacao-abstracoes-2026-10-21.md): documento do agente revisor sobre direção, plasticidade, comparação justa e próximos passos; orientação, não decisão.
- [Rede Morfogênica de Memória](plans/memoria-morfogenica.md): proposta de memória auto-organizável (contratos, ligações, hipóteses M1 a M3), com a auditoria das memórias atuais do motor.
- [Direção de pesquisa: novos símbolos, relações e operações](plans/direcao-simbolos-e-relacoes.md): proposta para depois de H1, sobre como o aprendiz pode inventar predicados e operadores, com inspirações biológicas e formulação matemática.
- [Diagnóstico do v3-taxonomia](plans/diagnostico-v3-taxonomia.md): como cada aprendiz lidou com a taxonomia real; o motor isolado decorou, o acoplado deduziu.
- [Diagnóstico das revisões](plans/diagnostico-revisoes.md): por que o motor perde competências na mudança de regra, com exemplos rastreáveis e intervenções (decisão 024).
- [Fundamentos de IA](estudo/fundamentos-de-ia.md): material de estudo, de como um LLM funciona às ideias que levaram à formação de abstrações.

## Planos de ataque

| Plano | Estado |
|---|---|
| [04 — Formação de abstrações](attack-plans/04-formacao-de-abstracoes.md) | **Ativo.** Emenda de 90 min e 16.000 experiências aprovada (decisão 025); referência robusta nos dois PCs; ensaio de H1 feito no PC do trabalho (5 sementes) e no de casa (1 semente), sem validade formal; próxima entrega: congelamento e avaliação formal com avaliador separado |
| [10 — Ponte neural](attack-plans/10-ponte-neural.md) | Encerrado (decisão 029): PN1 inconclusiva (v0); PN2 refutada nas condições testadas (v1) |
| [09 — Mundo fora do padrão](attack-plans/09-mundo-fora-do-padrao.md) | Encerrado por enquanto: v3-taxonomia com dados reais; P2 apoiada; acoplado instrumentado (1 semente) |
| [08 — Rede Morfogênica de Memória](attack-plans/08-memoria-morfogenica.md) | Concluído: camada de ligações funciona sem mudar o motor; M1 a M3 refutadas |
| [05 — Cubo ao vivo](attack-plans/05-cubo-ao-vivo.md) | Concluído: janela que acompanha testes e treinos |
| [06 — Ambiente no PC de casa](attack-plans/06-ambiente-pc-de-casa.md) | Concluído: Radeon RX 7600 com ROCm |
| [07 — Reorganização do repositório](attack-plans/07-reorganizacao-do-repositorio.md) | Concluído: foco na pesquisa e histórico arquivado |

Os planos 01 a 03, da fase do assistente do escritório, estão no [arquivo](arquivo/README.md).

## Ambiente e ferramentas

- [Ambiente local](plans/ambiente-local.md): hardware, pilha ROCm, verificações e como recriar o ambiente.
- [Laboratório desktop: cubo ao vivo](plans/desktop-lab.md): como as execuções publicam progresso e o cubo as acompanha.
- [Guidelines e skills](guidelines/README.md): instruções compartilhadas pelos agentes.

## Organização

| Pasta | Conteúdo |
|---|---|
| `attack-plans/` | Planos objetivos por parte, com entregas, responsabilidades e checks por evidência |
| `plans/` | Protocolos, propostas técnicas e instruções de ambiente |
| `context/` | Histórico mensal de progresso e passagens de trabalho |
| `incidents/` | Falhas investigadas, causas e correções |
| `estudo/` | Material conceitual de estudo |
| `guidelines/` | Skills e convenções dos agentes |
| `arquivo/` | Documentos de fases encerradas |

Visão e decisões ficam na raiz de `docs`. O contexto resume o trabalho e aponta para os documentos de referência, sem substituí-los.
