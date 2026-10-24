# Plano de ataque 10 — Ponte neural (v0) e mundo de atualidades

Data de criação: 23/10/2026.

Estado: **encerrado em 23/10/2026** (decisão 029): v0 com PN1 inconclusiva; v1 com PN2 refutada nas condições testadas. Sem ponte v2 agora. Continuação proposta em [rede-associativa-plastica.md](../plans/rede-associativa-plastica.md), para depois de H1. Histórico: v0 concluída em 23/10/2026; a ponte sempre ativa (v1) seguiu como experimento novo neste plano. Branch `research/ponte-neural` a partir de `4408bb2`. A avaliação formal de H1 continua na `research/morphogenic-memory`, intacta (desde a decisão 027, as branches de pesquisa foram consolidadas nesta, e H1 segue aqui). Origem: proposta da [ponte neural–memória](../plans/direcao-simbolos-e-relacoes.md#continuação-ponte-neuralmemória-e-plasticidade-guiada-por-conceitos), que o usuário pediu para experimentar agora, com dados reais de atualidades e registros que expliquem cada decisão. Teste de no máximo 2 h.

## Objetivo

Testar se uma ponte aprendível entre o estado interno do Transformer e as regras explícitas do motor melhora as decisões em que nenhuma regra confiável se aplica. No v3-taxonomia, nesse caso, a rede escolhia a chave com 51% de acerto.

## Mundo v3-atualidades (dados reais)

- **Fonte:** Wikidata, domínio público (CC0). Países soberanos e as organizações internacionais de que são membros **hoje** (filiações com data de término são excluídas; por exemplo, o Reino Unido não está na UE).
- **Regra escondida:** a chave (país) abre a fechadura (organização) se o país é membro dela. É uma relação de muitos para muitos, diferente da igualdade (v2) e da hierarquia (v3-taxonomia).
- **Pares novos:** parte das filiações fica fora do treino. Não há dedução lógica possível; só regularidades reais, como "quem está na UE costuma estar na OTAN". Mede se o aprendiz aproveita semelhanças entre países.
- **Mesma estrutura de tarefas e protocolo;** o motor não muda a linguagem.

## Ponte v0

| Parte | O que é |
|---|---|
| Quando age | Só no motor acoplado, nas decisões em que nenhuma regra com confiança ≥ 0,6 se aplica (hoje, a rede decide sozinha) |
| Candidatas | As 3 ações mais prováveis da rede e as ações de regras que **quase** se aplicam (uma condição a menos) |
| Pontuação | Combinação aprendida de: probabilidade da rede; confiança das regras que propõem a ação; relevância dessas regras, $s = (W_q z)^\top k_u / \sqrt d$, onde $z$ é o estado interno do Transformer e $k_u$ um vetor aprendido por regra (linhagem) |
| Aprendizado | Com as correções do professor nos estados em que a ponte agiu (entropia cruzada sobre as candidatas) |
| Registro | Cada decisão da avaliação grava quem decidiu, candidatas, notas, regras recuperadas (traduzidas só para leitura) e se aproximou da solução |
| Controle | A mesma ponte com os vetores $k_u$ embaralhados entre as regras |

Não há plasticidade guiada nos pesos nesta versão; ela é o passo seguinte da proposta.

## Hipótese e regra (registradas antes de rodar)

**PN1 — a ponte melhora as decisões sem regra confiável.** Teste: 1 semente, **10.000 experiências por braço**, avaliação **sem demonstração** nas famílias com chave dos pares novos (30 tarefas externas por família).

**Mudanças antes de qualquer resultado (23/10/2026):**
- A quantidade passou de 16.000 para 10.000 experiências por braço, igual em A e P, para caber nas 2 h pedidas. Medido: nas primeiras 1.000 experiências, A levou 199 s e P 431 s (a ponte custa ~2,2× no treino).
- No primeiro registro de decisões (teste mínimo de funcionamento), a ponte propôs "destrancar uma chave com outra chave": a analogia violava o **tipo** do objeto. Agora a condição que pode faltar nunca é o tipo do objeto.

Braços:
- A: acoplado atual;
- P: acoplado + ponte;
- C: a ponte com os vetores embaralhados.

Medida principal: sucesso nas tarefas de pares novos com chave.

- **Apoiada** se P − A ≥ 0,05 e P − C ≥ 0,03, ou seja, o ganho depende de ligar as regras certas.
- **Refutada** se P − A ≤ 0.
- **Inconclusiva** no resto.

Com 1 semente, é sinal de direção.

## Etapas

- [ ] 1. Dados do Wikidata, processados e versionados, com fonte e data.
- [ ] 2. Mundo `v3-atualidades`, verificado (todas as tarefas com solução, pares reservados nunca no treino); v2 e v3-taxonomia idênticos.
- [ ] 3. Ponte v0, com testes (só age sem regra confiável; o comportamento sem ponte não muda; aprende; controle embaralhado).
- [ ] 4. Script do teste com registro das decisões.
- [ ] 5. Teste de até 2 h e registro do resultado contra a regra.

## 23/10/2026 — Resultado da v0

Commit `54af619`, PC do trabalho, mundo v3-atualidades, semente 0, 10.000 experiências por braço, 30 tarefas externas por família, sem demonstração. Registros em [experiments/v3-atualidades/diagnostics/ponte/](../../experiments/v3-atualidades/diagnostics/ponte/): resumo, todas as decisões de cada braço e explicações legíveis.

| Braço | Pares novos com chave | Cadeias de 3 | Treino | Tempo de treino | Correções no treino |
|---|---|---|---|---|---|
| A: acoplado sem ponte | 0,81 | 0,81 | 0,91 | 18,4 min | 72 mil |
| P: com ponte | **0,93** | 0,84 | 0,98 | 31,4 min | 60 mil |
| C: P com vetores embaralhados só na avaliação | **0,92** | 0,84 | 0,98 | (mesmo P) | — |

**PN1 inconclusiva** pela regra registrada: P − A = +0,13 (≥ 0,05), mas P − C = +0,01 (< 0,03).

Leitura (interpretação, não conclusão):

- Nos pares novos, a ponte manteve a escolha da rede em 500 das 543 escolhas de chave em que agiu. Mesmo assim, essas escolhas acertaram 0,56, contra 0,43 da rede no A. **A rede do P é diferente:** durante o treino, a ponte às vezes escolheu ações de regras, o que mudou os estados visitados e as correções recebidas (60 mil contra 72 mil).
- Hipótese **não testada**: o ganho vem do efeito da ponte no treino, e não da relevância das regras na hora de decidir. O controle C embaralha os vetores só na avaliação, então não testa o efeito no treino. Testar isso exige embaralhar desde o treino.
- Custo: 1,7× o tempo de treino do A.
- A v0 fica preservada como experimento concluído e não vai ser transformada na v1.

## Ponte sempre ativa (v1) — desenho registrado antes de implementar (23/10/2026)

Pedido do usuário: a ponte deve ser o padrão, conectando memórias e pesos em todas as decisões, e não um recurso para quando há dúvida. Orientação do revisor: não transformar a v0 nela; experimento novo, com três controles.

| | v0 | v1 |
|---|---|---|
| Quando age | Só sem regra confiável | Em **todas** as decisões |
| O que faz | Escolhe entre regra e rede | Injeta a memória no **estado interno** da rede; a ação sai desse estado |
| Aprendizado | Indireto, pelas ações | **Gradientes** atualizam os pesos do Transformer e os vetores da memória |
| Regras | Candidatas | Conteúdo da memória; continuam formadas e verificadas pelo motor, sem gradiente |

**Conta, a cada decisão:**

$$\alpha = \operatorname{softmax}\!\left(\frac{(W_q h_t) K^\top}{\sqrt d}\right), \qquad m_t = \alpha V, \qquad h'_t = h_t + g_t \, W_m m_t, \qquad g_t = \sigma(w_g^\top h_t + b_g)$$

Aqui $h_t$ é o estado interno do Transformer no ponto da decisão. A ação (tipo e objetos) é lida de $h'_t$ pela mesma cabeça de saída da rede.

**Entradas da memória**, refeitas a cada decisão: as regras que se aplicam ou quase se aplicam (no máximo 1 condição a menos, nunca o tipo do objeto), até 16, mais uma entrada nula. Cada entrada combina:
- o vetor aprendido da regra ($k_u$ na chave, $v_u$ no valor, por linhagem);
- a **embedding da própria rede** para a ação e os objetos que a regra propõe (pesos compartilhados);
- a confiança e as condições que faltam.

**Aprendizado:** a cada experiência, nos estados corrigidos pelo professor, uma passagem com gradiente pela rede inteira e pela memória, com a perda nas ações do professor lidas de $h'$. É somada ao treino normal da rede.

**Decisão:** no braço com ponte, toda ação vem da rede com memória. As regras não decidem mais diretamente; viram informação.

**Registros:**
- cada decisão da avaliação: entradas, pesos de atenção, abertura $g_t$, a ação escolhida e a que a rede escolheria **sem** a memória (a memória mudou a decisão?);
- no treino, a cada atualização: que vetores de regra o gradiente mudou, quanto, e se a perda no mesmo lote caiu ou subiu depois da mudança.

**Braços:**

| Braço | O que é |
|---|---|
| A | Acoplado atual (regras decidem quando confiáveis) |
| M | Ponte sempre ativa, completa |
| S | Mesma arquitetura, com a correspondência regra → vetor **embaralhada desde o treino** |
| Z | Mesma arquitetura e parâmetros, **sem conteúdo**: as entradas não carregam regra, ação nem confiança |

**PN2 — a memória integrada contribui para a representação da rede.** Medida principal: sucesso sem demonstração nos pares novos com chave.

- **Apoiada** se M − A ≥ 0,05, M − S ≥ 0,03 e M − Z ≥ 0,03.
- **Refutada** se M ≤ A, ou se M ≤ max(S, Z).
- **Inconclusiva** no resto.
- Secundária: cadeias de 3, para ver se tirar das regras a decisão direta prejudica os procedimentos (M ≥ A − 0,05).

**Quantidade fixada antes de rodar: 6.000 experiências por braço**, igual nos 4. Num teste mínimo de funcionamento (300 experiências, sem valor de resultado), o treino levou 61 s no A, 230 s no M, 180 s no S e 135 s no Z: a ponte custa ~3,8× no começo, quando a rede ainda decide tudo e as tentativas são longas. Com 6.000 por braço, a estimativa é ~1h50 no total. Fora desta versão: a matriz de plasticidade guiada.

**Implementado** ([bridge_v1.py](../../next_ai/abstraction/bridge_v1.py), [teste](../../scripts/run_bridge_v1_test.py), 5 testes em [test_bridge_v1.py](../../tests/test_bridge_v1.py)). O teste mínimo mostrou o registro funcionando. Exemplo: sem a memória, a rede tentaria "pegar o cofre União Europeia", uma ação impossível; com a memória, pegou a chave Letônia, que aproximou da solução, com abertura g = 0,86. Também corrigido, nos três scripts de teste, um defeito na conferência "aproximou da solução": ela chamava o planejador num episódio já encerrado. Não afeta resultados anteriores, em que esse caso não ocorreu.


## 23/10/2026 — Resultado da ponte sempre ativa (v1)

Código `0449ed1` (o mesmo do congelamento de H1; a ponte não muda os aprendizes de H1), PC de casa (RX 7600), mundo v3-atualidades, semente 0, 6.000 experiências por braço, 30 tarefas externas por família, sem demonstração, exatamente como registrado. Registros em [experiments/v3-atualidades/diagnostics/ponte-v1/](../../experiments/v3-atualidades/diagnostics/ponte-v1/). O usuário usou o PC (jogo) durante parte do teste: os **tempos** dos braços S e Z estão inflados e não se comparam; os acertos não são afetados.

| Braço | Pares novos com chave | Cadeias de 3 | Treino | Escolhas de chave: acerto | Procedimentos: acerto | A memória mudou a decisão | Abertura média g |
|---|---|---|---|---|---|---|---|
| A: acoplado atual | **0,84** | **0,68** | 0,96 | rede 0,39 · regras 0,63 | rede 0,55 · regras **0,89** | — | — |
| M: ponte completa | 0,74 | 0,22 | 0,86 | 0,44 | 0,71 | 26% das chaves · 18% dos procedimentos | 0,72 |
| S: vetores embaralhados desde o treino | 0,81 | 0,28 | 0,91 | 0,48 | 0,73 | 28% · 16% | 0,68 |
| Z: sem conteúdo | 0,73 | 0,21 | 0,88 | 0,41 | 0,68 | 8% · 9% | 0,27 |

**PN2 refutada** pela regra registrada: M ≤ A (0,74 contra 0,84) e M ≤ máx(S, Z) (0,74 contra 0,81). A secundária também falhou: nas cadeias de 3, M ficou em 0,22, contra 0,68 do A (o limite era A − 0,05).

Leitura (interpretação, não conclusão):

- **A memória é usada, mas o conteúdo certo não ajuda.** A rede abriu a ponte (g ≈ 0,7) e mudou um quarto das escolhas de chave. Com os vetores embaralhados (S), mudou o mesmo tanto e acertou um pouco mais. Sem conteúdo (Z), a rede quase fechou a ponte (g = 0,27). Ela aprende que há informação ali, mas não aproveita *qual* regra é qual.
- **Tirar das regras a decisão direta custa caro.** No A, as regras executam os procedimentos com 0,89 de acerto. Na ponte, a mesma informação passa pela rede e cai para 0,71, e as cadeias de 3 desabam (0,68 → 0,22). As regras são mais confiáveis como **executoras** do que como **informação** para a rede.
- Combinado com a v0 (PN1 inconclusiva, ganho atribuível ao efeito no treino), a direção "integrar a memória de regras dentro da representação neural", nesta forma, não se sustentou. A divisão de trabalho do acoplado (regras executam, rede cobre o resto) continua a melhor configuração medida.
- 1 semente: sinal de direção, como registrado.

## 23/10/2026 — Encerramento (decisão 029)

- Plano encerrado por enquanto; nenhuma ponte v2. Resultados negativos, controles e registros de decisões ficam preservados.
- **Alcance das conclusões:** a PN2 vale só para a configuração e a semente avaliadas. Os experimentos mostram que as pontes v0 e v1, nas configurações testadas, não produziram a vantagem pretendida; **não** mostram que uma ligação entre rede e memória nunca possa passar pelo caminho de decisão, nem refutam a aprendizagem bidirecional entre rede e motor.
- A ponte sem conteúdo (0,73) indica que parte da perda vem da própria integração (arquitetura e fluxo de decisão), não só dos vetores.
- Próximo: avaliação formal de H1 com o código congelado. Depois, a direção registrada em [rede-associativa-plastica.md](../plans/rede-associativa-plastica.md).
