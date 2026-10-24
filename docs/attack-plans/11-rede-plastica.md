# Plano de ataque 11 — Rede associativa plástica

Data de criação: 24/10/2026.

Estado: **ensaio concluído em 24/10/2026**: PP1 e PP2 inconclusivas pela regra registrada, com sinais fortes a favor (ver resultados). Desenho e hipóteses foram registrados antes de implementar e de rodar. Branch `research/rede-plastica`, a partir do checkpoint `checkpoint-2026-10-24` da `research/ponte-neural`. Experimental: o código congelado de H1 (tag `h1-congelado`) não é usado como referência de mudança, e H1 não roda aqui. Se o resultado for bom, a qualidade é levada para a linha principal, ou H1 roda nesta branch, por decisão do usuário. Ensaio de **no máximo 2 h**, pedido do usuário. Fundamentação em [rede-associativa-plastica.md](../plans/rede-associativa-plastica.md) (decisão 029).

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
- [x] 4. Experimento 1 e veredito de PP1: inconclusiva.
- [x] 5. Experimento 2 e veredito de PP2: inconclusiva (cumprida na taxonomia; +0,040 nas atualidades).

## Fora do escopo

Consolidação dos pesos rápidos nos lentos, plasticidade nos pesos do Transformer, novos tipos de memória como módulos neurais e qualquer mudança em H1.

## 24/10/2026 — Resultado do experimento 1 (PP1)

Código `4569b1a`, PC de casa, semente 0, as demonstrações de 6.000 tarefas de treino, 30 tarefas externas por família com chave do grupo de pares novos. Registros em `experiments/<mundo>/diagnostics/rede-plastica/previsao.json`. Cada mundo levou poucos minutos.

| Acerto de primeira escolha nos pares novos | Demonstrações | P — plástica | L — só lentos | E — embaralhada | Acaso |
|---|---|---|---|---|---|
| v3-taxonomia (245 decisões) | 250 | 0,837 | 0,792 | 0,461 | 0,481 |
| | 1.000 | 0,939 | 0,939 | 0,551 | 0,481 |
| | **6.000** | **0,963** | **0,947** | **0,673** | **0,481** |
| v3-atualidades (251 decisões) | 250 | 0,697 | 0,606 | 0,454 | 0,500 |
| | 1.000 | 0,713 | 0,669 | 0,542 | 0,500 |
| | **6.000** | **0,869** | **0,769** | **0,598** | **0,500** |

**PP1 inconclusiva** pela regra registrada (medida em 6.000). Nos dois mundos, P superou E (+0,29 e +0,27) e o acaso (+0,48 e +0,37). Contra L, superou nas atualidades (+0,10), mas não na taxonomia (+0,016, abaixo dos 0,05 exigidos).

Leitura (interpretação, não conclusão):

- **A arquitetura prevê relações que o motor não expressa.** Nos pares que nunca apareceram juntos, a rede acerta 0,96 na taxonomia (transitividade) e 0,87 nas atualidades, contra 0,48 e 0,50 do acaso. No mesmo mundo de taxonomia, o motor isolado decorou 702 regras sem deduzir nenhum par.
- **Boa parte disso vem da dinâmica recorrente, não só dos pesos rápidos:** a rede só com pesos lentos, com a mesma dinâmica, chega perto na taxonomia. Os pesos rápidos acrescentam ganho nas atualidades e **mais cedo** nos dois mundos (com 250 demonstrações: +0,05 e +0,09). Essa vantagem precoce não era a medida registrada; fica como observação para um teste próprio.
- **O controle embaralhado ficou acima do acaso** (0,67 e 0,60). A permutação troca os rótulos das fechaduras, mas mantém a estrutura do grafo: duas chaves que abrem a mesma fechadura continuam associadas entre si. Parte do sinal é semelhança entre chaves, não a relação certa com a fechadura.

## 24/10/2026 — Resultado do experimento 2 (PP2)

Código `4569b1a`, PC de casa, semente 0, 6.000 experiências por braço, os dois mundos em paralelo (tempos indicativos), avaliação sem demonstração. Registros em `experiments/<mundo>/diagnostics/rede-plastica/` (`ensaio.json` e as decisões de cada braço). Ensaio total, com o experimento 1: cerca de 1 h.

| | A — acoplado | P — + rede plástica | E — + rede embaralhada |
|---|---|---|---|
| **v3-taxonomia:** pares novos com chave | 0,807 | **0,881** | 0,815 |
| cadeias de 3 | 0,672 | **0,867** | 0,717 |
| treino | 0,933 | 0,933 | 0,944 |
| escolhas de chave das regras: quantas · acerto | 291 · 0,62 | **534 · 0,85** | 215 · 0,59 |
| regras na biblioteca · com o predicado | 662 · 0 | **409 · 158** | 792 · 281 |
| **v3-atualidades:** pares novos com chave | 0,841 | **0,881** | 0,833 |
| cadeias de 3 | 0,678 | **0,872** | 0,750 |
| treino | 0,956 | 0,967 | 0,922 |
| escolhas de chave das regras: quantas · acerto | 497 · 0,63 | 452 · **0,73** | 315 · 0,57 |
| regras na biblioteca · com o predicado | 721 · 0 | **492 · 141** | 887 · 355 |

**PP2 inconclusiva** pela regra registrada. Na taxonomia, todos os critérios foram cumpridos: P − A = +0,074, P − E = +0,066, e as cadeias de 3 não caíram. Nas atualidades, P − E = +0,048 e as cadeias não caíram, mas P − A = +0,040, abaixo dos 0,05 exigidos nos dois mundos.

Leitura (interpretação, não conclusão):

- **A divisão de trabalho funcionou como desenhada:** a rede plástica não escolhe ações; o motor adotou o predicado dela em regras, que verificou e executou. As escolhas de chave conduzidas por regras subiram de 0,62 para 0,85 na taxonomia, e a biblioteca encolheu (de 662 para 409 regras): menos pares decorados.
- **O resultado mais forte não era a medida principal:** as cadeias de 3 subiram de ~0,67 para ~0,87 nos dois mundos. A medida secundária só exigia não cair; o aumento fica como observação, e uma hipótese para ele é que as cadeias combinam escolhas de chave que o motor antes decorava par a par.
- **O controle embaralhado mostra que o conteúdo importa:** com associações erradas, o motor também usou o predicado (281 e 355 regras), mas sem ganho nos pares novos. A verificação do motor não impediu essas regras de existirem; elas só não ajudaram.
- Ao contrário das pontes v0 e v1, a execução procedural não piorou: as regras de procedimento ficaram em 0,89.
- 1 semente: sinal de direção. Próximo passo natural, se o usuário quiser: mais sementes, para separar o ganho real do ruído, sobretudo nas atualidades.

## Fase 2 — Núcleo de decisão conjunta (registrado antes de implementar, 24/10/2026)

**Pedido do usuário:** as peças não podem funcionar como cérebros separados, em que uma responde e a outra só entra quando a primeira desiste. Todas devem mandar informação para um núcleo central, que forma **uma única resposta**. E o núcleo deve **registrar** quem enviou o quê, com que grau e com que peso, para medir a contribuição de cada uma.

**Como é hoje (escada):** regra confiável → responde sozinha; senão, o Transformer responde sozinho.

**Desenho** (`next_ai/abstraction/core.py`, escolha técnica do agente, reversível):

- **Candidatas:** todas as ações bem formadas sobre os objetos visíveis.
- **Evidências de cada fonte, para cada candidata $a$:**
  - **Transformer (pesos lentos):** $\log p_{\text{rede}}(a)$, a probabilidade da sequência de tokens da ação. Detalhada para os 3 tipos de ação mais prováveis e os 3 alvos de destrancar mais prováveis, por ramos do KV cache. As demais recebem um piso.
  - **Motor (regras):** $\log(\varepsilon + \max_u \text{conf}(u))$ entre as regras que propõem $a$, mais um indicador de "alguma regra propõe".
  - **Rede plástica (pesos rápidos):** **grau entre 0 e 1**, consultado **ao vivo** (a rede se atualiza a cada destrancar observado). Para destrancar a fechadura $L$ com a chave $K$: $p(K\mid L)$, o softmax das notas entre as chaves visíveis do mesmo tipo. Para pegar uma chave: o maior $p(K\mid L)$ entre as fechaduras visíveis. Neutro nas outras ações.
- **Combinação:** $\text{nota}(a) = \sum_j w_j f_j(a)$, e a ação é a de maior nota. Os pesos $w$ são aprendidos a cada experiência (regressão logística multinomial sobre as candidatas), usando as correções do professor nos estados que o próprio núcleo visitou.
- **Comunicação entre as peças:** a rede plástica também continua como condição nas regras do motor (fase 1, tabela a cada 50 experiências); o motor aprende com as mesmas experiências; o Transformer treina como sempre. Todas aprendem com cada experiência, cada uma na sua velocidade.
- **Registro de cada decisão (auditoria):** a contribuição $w_j f_j$ de cada fonte para a ação escolhida; a ação que cada fonte escolheria sozinha; e a **fonte decisiva**, a de maior diferença de contribuição entre a escolhida e a segunda colocada. Agregados por tipo de decisão (chave ou procedimento), com o acerto de cada fonte quando concordam e quando discordam.

**Braços** (mesmos mundos, semente 0, 6.000 experiências, avaliação sem demonstração):

| Braço | O que é |
|---|---|
| U | Núcleo completo: regras + rede plástica + Transformer |
| U−p | Núcleo sem a rede plástica (regras + Transformer combinados, sem escada) |
| Referências | A (escada) e P (escada + predicado) da fase 1, já medidos com o mesmo código para esses aprendizes |

**PU — a decisão conjunta supera a escada.** Medida principal: pares novos com chave. **Apoiada** se, nos dois mundos, U − P ≥ 0,03 e U − (U−p) ≥ 0,03, com cadeias de 3 U ≥ P − 0,05. **Refutada** se U ≤ P nos dois mundos. **Inconclusiva** no resto.

Orçamento: os dois mundos em paralelo, dentro de 2 h. Se a medida do primeiro braço indicar que não cabe, as experiências são reduzidas antes de ver resultados, igualmente nos braços novos, e isso é registrado aqui.

## 24/10/2026 — Resultado da fase 2 (PU)

Código `c1f07b7`, PC de casa, semente 0, 6.000 experiências por braço, os dois mundos em paralelo, avaliação sem demonstração. Registros: `nucleo.json` e `nucleo-decisoes-<braço>.jsonl.gz` em `experiments/<mundo>/diagnostics/rede-plastica/`. Cerca de 50 min.

| | A (fase 1) | P (fase 1) | **U — núcleo completo** | U−p — núcleo sem a rede plástica |
|---|---|---|---|---|
| **v3-taxonomia:** pares novos com chave | 0,807 | 0,881 | **0,970** | 0,807 |
| cadeias de 3 | 0,672 | 0,867 | **0,898** | 0,439 |
| treino | 0,933 | 0,933 | **0,989** | 0,911 |
| pesos aprendidos (rede · regra · regra existe · plástica) | — | — | 0,47 · 0,76 · −0,06 · **4,38** | 0,67 · **0,07** · 0,53 · — |
| **v3-atualidades:** pares novos com chave | 0,841 | **0,881** | 0,837 | 0,870 |
| cadeias de 3 | 0,678 | **0,872** | 0,850 | 0,756 |
| treino | 0,956 | 0,967 | 0,967 | 0,944 |
| pesos aprendidos | — | — | 0,62 · 0,81 · 0,60 · **4,54** | 0,62 · 0,72 · 1,45 · — |

**PU inconclusiva** pela regra registrada. Na taxonomia, todos os critérios foram cumpridos: U − P = +0,089, U − (U−p) = +0,163, e as cadeias não caíram. Nas atualidades, U ficou **abaixo** de P (−0,044) e de U−p.

**Contabilidade das decisões, nos pares novos** (registrada pelo núcleo):

| | Taxonomia, U | Atualidades, U |
|---|---|---|
| Parcela da contribuição nas escolhas de chave (rede · regras · plástica) | 16% · 50% · 34% | 14% · 68% · 18% |
| Escolhas de chave decididas por cada fonte: quantas · acerto | regras 307 · **0,90**; plástica 127 · 0,84; rede 250 · 0,75 | regras 286 · 0,65; plástica 195 · **0,52**; rede 474 · 0,46 |
| Procedimentos decididos por cada fonte: quantos · acerto | regras 478 · 0,90; rede 427 · 0,85 | regras 417 · 0,88; rede 417 · 0,81 |

(A escolha "sozinha" da rede plástica não tem sentido próprio: ela só informa relações entre chave e fechadura, não sabe executar procedimentos. O registro confirma isso: sozinha, nunca acertaria.)

Leitura (interpretação, não conclusão):

- **A combinação funciona quando a evidência relacional é clara.** Na taxonomia, o núcleo aprendeu a confiar muito na rede plástica (peso 4,4) e acertou 97% dos pares novos e 90% das cadeias: a melhor marca do projeto nesses grupos. As regras continuaram decidindo a maior parte e com o maior acerto.
- **Nas atualidades, a rede plástica decidiu chaves mal no lugar** (0,52), embora sozinha preveja 0,87 (experimento 1). Causa provável: para *pegar* uma chave, o grau usa a fechadura mais compatível entre **todas** as visíveis, e um país costuma pertencer a várias organizações. A chave certa para uma fechadura de distração leva ao passo errado. Falta ligar o grau à fechadura que importa para o objetivo, o mesmo problema da fase 1, agora amplificado pelo peso alto.
- **Pesos globais são um defeito do desenho:** um único conjunto de pesos para todas as situações. Sem a rede plástica, na taxonomia, as regras erravam muito nas chaves; o núcleo baixou o peso delas quase a zero (0,07) e passou a confiar no Transformer **também nos procedimentos**, que despencaram (cadeias de 0,67 para 0,44). É a lição da ponte v1 aparecendo de novo. A promessa era aprender em quem confiar **em cada tipo de situação**; a implementação aprendeu um peso só.
- O registro de contribuições cumpriu o papel: foi ele que permitiu localizar os dois problemas acima.

**Melhorias indicadas pelos dados, para a próxima rodada:** (1) pesos por contexto: no mínimo, separados por tipo de ação, para a confiança nas regras de chave não arrastar a dos procedimentos; (2) grau da rede plástica ligado ao objetivo: ao pegar uma chave, usar a fechadura que bloqueia o caminho até o objetivo, e não a mais compatível de todas; (3) calibrar a escala do grau (temperatura), para o peso não precisar ficar tão alto. 1 semente: sinal de direção.
