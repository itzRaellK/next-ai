# Plano de ataque 08 — Rede Morfogênica de Memória

Data de criação: 22/10/2026.

Estado: **concluído em 22/10/2026.** Etapas 1 a 6 executadas; M1, M2 e M3 refutadas pela regra registrada; a camada de registro (B) funciona sem mudar o motor. Branch `research/morphogenic-memory`, a partir de `13aab0c` (decisão 023). Arquitetura, contratos, hipóteses e regra de decisão em [memoria-morfogenica.md](../plans/memoria-morfogenica.md).

## Objetivo

Investigar se ligações explícitas e reorganizáveis entre episódios, regras, evidências e procedimentos tornam o motor de abstrações mais estável e mais rápido para se readaptar, sem alterar o protocolo oficial do plano 04 e sem perder a reprodução do motor atual.

## Por que

O motor já guarda episódios, evidências, regras, casos de suporte e um arquivo, mas como peças soltas: uma regra sabe quantas vezes acertou, não **quais** experiências a sustentam; ao ser revisada, ganha outra identidade e perde o vínculo com o próprio histórico. Os gargalos medidos no piloto são a instabilidade do motor isolado e a readaptação após mudança de regra. Ligar essas peças é a forma mais barata de testar se a organização da memória ajuda nesses dois pontos.

## Responsabilidades

| Quem | O quê |
|---|---|
| Agente | Implementar, testar, medir, registrar e explicar cada componente |
| Usuário | Aprovar a branch e a execução completa, com as etapas 3 em diante como exceção (feito em 22/10/2026, decisão 023) |

## Como cada peça funciona

- **Ganchos no motor** ([engine.py](../../next_ai/abstraction/engine.py)): o motor recebe um parâmetro opcional `memory` e avisa a rede quando aprende um caso, cria, generaliza, absorve, revisa ou arquiva uma regra, e quando descarta episódios antigos. Sem `memory`, nada muda: é o motor do plano 04.
- **Linhagem**: cada regra tem agora um `lineage`, uma identidade que passa para as versões generalizadas e revisadas. Antes, revisar criava uma regra "nova" sem vínculo com a anterior.
- **Grafo** ([graph.py](../../next_ai/abstraction/memory/graph.py)): guarda todas as versões de cada linhagem, as ligações entre regras (generaliza, revisa, absorve, reativa) e a evidência episódio → regra. Os 64 episódios mais recentes por regra ficam como ligações; o resto vira contagem, para o volume não crescer sem limite. Custo: memória proporcional ao número de regras, não ao de experiências.
- **Memória de trabalho** ([working.py](../../next_ai/abstraction/memory/working.py)): montada a cada decisão difícil, com o objetivo (primeiro evento do episódio), as ações recentes, a regra candidata e o que foi recuperado; no máximo 16 itens.
- **Recuperação, C** ([retrieval.py](../../next_ai/abstraction/memory/retrieval.py)): quando nenhuma regra com confiança ≥ 0,6 se aplica, procura pelas ligações versões arquivadas com pelo menos 10 testes e suporte factual maior; elas continuam sendo testadas e saem de uso se a evidência nova as contradisser.
- **Consolidação, D** ([consolidation.py](../../next_ai/abstraction/memory/consolidation.py)): cada linhagem guarda 32 acertos sorteados de **toda** a sua história (amostragem de reservatório), e a revisão precisa respeitá-los, além dos 24 recentes; versões recuperadas que voltam a acertar 85% em 10 testes são reativadas como regras novas.
- **Procedimentos, E** ([procedural.py](../../next_ai/abstraction/memory/procedural.py)): cadeias derivadas das condições "última ação sobre o objeto"; na decisão, olha primeiro as regras que continuam a cadeia em andamento.

## Etapas

- [x] **1. Contratos e linhagem.** [contracts.py](../../next_ai/abstraction/memory/contracts.py) e [adapters.py](../../next_ai/abstraction/memory/adapters.py). Evidência: os 53 testes anteriores passam sem mudança; o formato antigo da memória continua legível (teste).
- [x] **2. Grafo de ligações (configuração B).** Evidência: no protocolo reduzido, semente 0, B deu resultados idênticos a A em todas as medidas, e o gerador aleatório do motor termina no mesmo estado (teste); integridade do grafo e `restore` testados.
- [x] **Marco 1.** Teste com a porta: a regra "puxar depois de girar" lista os episódios que a sustentam, depende da regra de girar e aparece no procedimento girar → puxar. Depois da mudança `door-push`, as contradições aparecem ligadas à regra, nenhuma versão some, a evidência antiga continua contada, o grafo segue coerente e o motor volta a resolver as portas.
- [x] **3. Recuperação associativa (C).** Evidência: só versões arquivadas com suporte mínimo são recuperadas; memória de trabalho dentro do limite; ações sempre bem formadas (testes).
- [x] **4. Consolidação e reorganização (D).** Evidência: o reservatório amostra a história inteira, a rede nunca usa o gerador aleatório do motor, e a reativação cria uma regra nova ligada à arquivada (testes).
- [x] **5. Procedimentos mínimos (E).** Evidência: o procedimento da porta é derivado e o atalho é usado nas portas, com acerto 1,0 (teste).
- [x] Regra de decisão registrada em código antes da comparação ([decision.py](../../next_ai/abstraction/memory/decision.py), commit `d03cf86`), com testes.
- [x] **6. Comparação.** A, B, C, D e E, sementes 0 a 4, PC do trabalho; resultado abaixo.
- [x] Teste da configuração A: no PC do trabalho, A reproduz **exatamente** os registros do piloto do PC de casa nas sementes 0, 1 e 2, em todas as medidas de qualidade. Os ganchos novos não mudaram o motor, e o motor isolado é reprodutível entre as duas máquinas.

## 22/10/2026 — Etapa 6: comparação

Protocolo registrado do plano 04 (4.000 experiências, conjunto externo de desenvolvimento, limite de 60 min por execução), commit `d03cf86`, PC do trabalho. Cinco processos em paralelo, um por semente, cada um rodando A → B → C → D → E; cubo fechado. A execução mais longa levou 112 s, e a sessão inteira, uns 8 min. Registros em [experiments/v2/runs/mmn/](../../experiments/v2/runs/mmn/); tabela e veredito por `python -m scripts.compare_mmn`.

| Medida (s0 · s1 · s2 · s3 · s4) | A — motor | B — ligações | C — recuperação | D — reorganização | E — procedimentos |
|---|---|---|---|---|---|
| Acerto externo no treino | 0,89 · 0,94 · 0,97 · 0,93 · 0,99 | idêntico a A | 0,96 · 0,97 · 0,87 · 0,86 · 0,95 | 0,89 · 1,00 · 0,97 · 0,93 · 0,97 | 0,89 · 1,00 · 0,97 · 0,91 · 0,96 |
| Retenção | 0,89 · 0,70 · 0,95 · 0,90 · 0,51 (média 0,79) | idêntico a A | 0,99 · 0,85 · 0,60 · 0,76 · 0,82 (0,80) | 0,71 · 0,89 · 0,67 · 0,91 · 0,69 (0,77) | 0,71 · 0,89 · 0,97 · 0,76 · 0,94 (0,85) |
| Famílias reservadas dominadas (de 28) | 26 · 26 · 28 · 28 · 28 | idêntico a A | 26 · 27 · 26 · 26 · 28 | 26 · 28 · 28 · 28 · 27 | 26 · 28 · 28 · 28 · 28 |
| Mudança de regra, E90 | 8 · 8 · 8 · 4 · 16 | idêntico a A | 8 · 16 · 32 · 16 · 16 | 16 · 8 · 8 · 4 · 16 | 16 · 8 · 4 · 8 · 8 |
| Regras avaliadas por decisão | — | 16 a 64 | 19 a 41 | 21 a 40 | 20 a 43 |
| Tempo médio (s) | 74 | 84 | 100 | 82 | 78 |

**Veredito pela regra registrada:**

- **Validade:** B idêntico a A nas 5 sementes; comparação válida.
- **M1 (C contra A): refutada.** Ganho médio de retenção de +0,015, só em 3 de 5 sementes, e C perdeu 2 famílias dominadas nas sementes 2 e 3 (o limite era 1). Recuperar versões arquivadas também deixou a readaptação mais lenta (1,9× o E90 de A).
- **M2 (D contra C): refutada.** Retenção média 0,03 **menor** que a de C (3 de 5 sementes a favor). A readaptação melhorou (0,6× o E90 de C) e nenhuma família foi perdida, mas a medida principal era a retenção.
- **M3 (E contra D): refutada.** E avaliou **mais** regras por decisão, não menos (1,19×): quando o atalho não encontra continuação confiável, a decisão normal roda do mesmo jeito.
- **Custo da camada de registro (B):** ~13% a mais de tempo e grafo de algumas centenas de versões por execução.

Leitura (interpretação, não conclusão):

- A instabilidade do motor é grande e sem padrão: a retenção de A vai de 0,51 a 0,95 entre sementes. Com essa variação, 5 sementes só detectariam efeitos grandes; nenhum dos mecanismos produziu um.
- E teve a maior retenção média (0,85) e venceu A em 3 sementes. Essa comparação não estava registrada, e o mecanismo de E foi pensado para custo, não para retenção. Fica como observação para uma hipótese nova, não como resultado.
- A camada de registro (B) funciona e é barata: dá identidade, proveniência e histórico às regras sem mudar nada. É o que esta branch entrega de sólido.
- O ganho de readaptação de D sobre C só compensou o atraso causado pela recuperação; D ficou parecido com A.

**Encerramento (decisão 024):** B fica como instrumentação; C, D e E ficam disponíveis para reprodução, desativados por padrão. O diagnóstico das revisões foi concluído no [relatório](../plans/diagnostico-revisoes.md). Ele encontrou dois mecanismos de perda, ambos confirmados por intervenção: refutação por competição (regras de caixa e gaveta contraditas em cenas de porta) e refutação em vez de restrição. Mostrou também que parte da variação de retenção já existe antes da mudança de regra. A prioridade volta à avaliação formal de H1 no [plano 04](04-formacao-de-abstracoes.md).

Suíte: 74 testes Python.

## Critérios gerais

- Nenhuma etapa altera o protocolo, o mundo ou o Transformer.
- `python -m scripts.run_engine` sem opções novas continua sendo o motor atual (configuração A); `--mmn <configuração>` acrescenta a rede, e `--pasta mmn` guarda os registros separados.
- Resultados do PC do trabalho valem só dentro desta comparação (decisão 021).

## Fora do escopo

Ver a [seção 8 da arquitetura](../plans/memoria-morfogenica.md#8-fora-do-escopo). Também não entram a avaliação formal de H1, que segue no [plano 04](04-formacao-de-abstracoes.md), nem a MMN acoplada ao Transformer, que custaria de 9 a 15 min por execução e fica para depois desta comparação.
