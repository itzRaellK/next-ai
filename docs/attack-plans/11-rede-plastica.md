# Plano de ataque 11 — Rede associativa plástica

Data de criação: 24/10/2026.

Estado: **desenho e hipóteses registrados antes de implementar e de rodar.** Branch `research/rede-plastica`, a partir do checkpoint `checkpoint-2026-10-24` da `research/ponte-neural`. Experimental: o código congelado de H1 (tag `h1-congelado`) não é usado como referência de mudança, e H1 não roda aqui. Se o resultado for bom, a qualidade é levada para a linha principal, ou H1 roda nesta branch, por decisão do usuário. Ensaio de **no máximo 2 h**, pedido do usuário. Fundamentação em [rede-associativa-plastica.md](../plans/rede-associativa-plastica.md) (decisão 029).

## Objetivo

Construir a peça que falta na arquitetura, uma rede de **pesos rápidos com estado próprio**, e testar duas coisas: se ela aprende relações entre conceitos que o motor não consegue expressar, prevendo pares nunca vistos; e se o motor, recebendo essa rede como um predicado novo, passa a resolver esses pares sem perder a execução que já faz bem.

## Por que este recorte

- A linguagem do motor só tem igualdade. Nos mundos com relações reais, ele decora pares: 702 regras no v3-taxonomia. É a falha medida mais clara.
- A rede **não escolhe ações**: prevê relações (decisões 029 e o parecer do revisor). Na integração, entra como **predicado candidato**, e o motor só o usa se as regras com ele sobreviverem à verificação. A execução continua com o motor. É a forma 2 ("rede propõe, motor verifica") com a peça nova da arquitetura.

## Desenho (escolha técnica do agente, reversível)

**Rede associativa plástica** (`next_ai/abstraction/plastic.py`, CPU, NumPy, dimensão 128):

| Parte | O que é |
|---|---|
| Códigos | Cada ID de atributo recebe um vetor aleatório fixo de dimensão 128 (a rede não sabe o que o ID significa) |
| Pesos lentos $W$ | Bilinear, aprendido por gradiente (regressão logística, taxa baixa) com positivos e negativos |
| Pesos rápidos $F$ | Escrita associativa por correção de erro, com decaimento: $F \leftarrow (1-\lambda)F + \eta\,(v-Fk)\,k^\top/(\lVert k\rVert^2+\varepsilon)$, nos dois sentidos (chave → fechadura e fechadura → chave) |
| Pesos efetivos | $W_{\text{ef}} = W + \alpha F$ |
| Dinâmica recorrente | $h_1 = W_{\text{ef}}\,c_{\text{chave}}$, $h_{t+1} = W_{\text{ef}}\,h_t/\lVert\cdot\rVert$, por 3 passos; ativação acumulada $a=\sum_t \gamma^{t-1}h_t$; nota $= c_{\text{fechadura}}^\top a$. Encadear associações permite alcançar pares que nunca apareceram juntos |
| Sinal de aprendizado | Só o que todo aprendiz recebe: em cada "destrancar" do professor (demonstrações e correções), o par (padrão da chave, padrão da fechadura) é positivo; as outras chaves visíveis do mesmo tipo são negativos para o $W$ |

**Integração no motor (experimento 2):** com a rede ligada, o motor ganha um literal relacional novo, **"o parceiro (ou o alvo) é a chave que a rede mais associa a esta fechadura, entre os objetos visíveis do mesmo tipo"**, nos dois sentidos (pegar e destrancar). O motor não muda mais nada: forma, testa, revisa e arquiva regras como antes, e só usa o literal se ele prever. A tabela de notas da rede é recalculada a cada 50 experiências, quando as características em cache do motor são invalidadas. Sem a rede, o motor é exatamente o atual.

## Experimento 1 — previsão (PP1), sem agir

Mundos v3-taxonomia e v3-atualidades, semente 0. Fluxo de aprendizado: as demonstrações de 6.000 tarefas de treino (as mesmas que qualquer aprendiz recebe). Avaliação: nas tarefas externas do grupo de **pares novos** (`new_pattern`, 30 por família com chave), em cada fechadura com 2 ou mais chaves candidatas na tarefa, a rede escolhe a de maior nota. **Acerto de primeira escolha** = a escolhida é compatível. Curva também com 250 e 1.000 tarefas.

| Braço | O que é |
|---|---|
| P — plástica | $W$ e $F$, dinâmica recorrente |
| L — só pesos lentos | A mesma rede, com $F$ desligado (sem memória rápida) |
| E — embaralhada | P, com a fechadura trocada por uma permutação fixa desde o início (associações erradas, mesmo número de escritas) |
| Acaso | Escolha uniforme entre as candidatas (calculado) |

**PP1 — a rede plástica prevê relações inéditas.** Apoiada se, **nos dois mundos**, P − L ≥ 0,05, P − E ≥ 0,05 e P ≥ acaso + 0,10. Refutada se, nos dois mundos, P ≤ L ou P ≤ E. Inconclusiva no resto.

## Experimento 2 — integração no motor (PP2)

Mesmos mundos, semente 0, **6.000 experiências por braço**, treino pelo caminho do protocolo (DAgger 0,9), avaliação **sem demonstração** como no plano 10: pares novos com chave, cadeias de 3 e amostra do treino.

| Braço | O que é |
|---|---|
| A | Motor acoplado atual |
| P | Acoplado + predicado da rede plástica |
| E | Acoplado + predicado da rede embaralhada |

**PP2 — o predicado da rede plástica melhora o motor nos pares novos.** Medida principal: sucesso nos pares novos com chave. Apoiada se, **nos dois mundos**, P − A ≥ 0,05 e P − E ≥ 0,03, com cadeias de 3 P ≥ A − 0,05. Refutada se P ≤ A nos dois mundos. Inconclusiva no resto. Registrado também: quantas regras da biblioteca usam o literal novo, e quais.

## Orçamento e condições

- Ensaio total de no máximo 2 h: o experimento 1 leva minutos; o 2 roda os dois mundos em paralelo (dois processos), cada um com A, P e E em sequência. Se a estimativa medida passar de 2 h, o número de experiências é reduzido **antes** de ver qualquer resultado, igual em todos os braços, e registrado aqui.
- 1 semente: sinal de direção, não confirmação. Tempos medidos com processos em paralelo não valem como custo.

## Etapas

- [x] 1. Rede plástica com testes (associação em uma escrita, encadeamento de dois passos, braços L e E, snapshot).
- [x] 2. Literal do motor, opcional, com testes (sem a rede, nada muda; o motor continua sem ler nomes de símbolos).
- [x] 3. Script dos dois experimentos, com registros ([run_plastic_test.py](../../scripts/run_plastic_test.py)).
- [ ] 4. Experimento 1 e veredito de PP1.
- [ ] 5. Experimento 2 e veredito de PP2.

## Fora do escopo

Consolidação dos pesos rápidos nos lentos, plasticidade nos pesos do Transformer, novos tipos de memória como módulos neurais e qualquer mudança em H1.
