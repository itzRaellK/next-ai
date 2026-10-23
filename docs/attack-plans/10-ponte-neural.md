# Plano de ataque 10 — Ponte neural (v0) e mundo de atualidades

Data de criação: 23/10/2026.

Estado: **v0 concluída em 23/10/2026** (PN1 inconclusiva); a ponte sempre ativa (v1) segue como experimento novo neste plano. Branch `research/ponte-neural` a partir de `4408bb2`. A avaliação formal de H1 continua na `research/morphogenic-memory`, intacta. Origem: proposta da [ponte neural–memória](../plans/direcao-simbolos-e-relacoes.md#continuação-ponte-neuralmemória-e-plasticidade-guiada-por-conceitos), que o usuário pediu para experimentar agora, com dados reais de atualidades e registros que expliquem cada decisão. Teste de no máximo 2 h.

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

