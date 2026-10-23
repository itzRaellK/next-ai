# Explicações de decisões da ponte (amostra)

Escolhas de chave em que a ponte decidiu, no braço P. Nomes traduzidos só para leitura.

## Tarefa 2 (open:safe), passo 1
Escolheu **take(key Canada)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key Canada) | — (escolha da rede) | -0.707 | 0.0 | 2.0 | -0.508 |
| take(key Australia) | act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro marca ev:goal_open  [confiança 0.35, testes 3476, generalizada] | -1.035 | 0.353 | 0.0 | -1.522 |
| pull(safe G7) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -11.285 | 0.972 | 1.0 | -9.763 |
| turn(safe G7) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -10.32 | 0.972 | 1.0 | -10.442 |

## Tarefa 3 (open:safe), passo 0
Escolheu **take(key Russia)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key Russia) | — (escolha da rede) | -0.494 | 0.0 | 2.0 | -0.43 |
| take(key Saudi Arabia) | act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro marca ev:goal_open  [confiança 0.35, testes 3476, generalizada] | -0.954 | 0.353 | 0.0 | -1.514 |
| lift(box Norway) | act:lift(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:box; alvo.atributo1 = Norway  [confiança 0.43, testes 40, nova] | -8.959 | 0.426 | 0.0 | -2.549 |
| pull(safe Shanghai Cooperation Organisation) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -9.224 | 0.972 | 1.0 | -10.447 |
| pull(safe Kingdom of Denmark) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -15.457 | 0.972 | 1.0 | -12.71 |
| turn(safe Shanghai Cooperation Organisation) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -16.35 | 0.972 | 1.0 | -14.076 |
| turn(safe Kingdom of Denmark) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -17.049 | 0.972 | 1.0 | -14.33 |

## Tarefa 4 (open:safe), passo 0
Escolheu **take(key United States)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key United States) | — (escolha da rede) | -0.374 | 0.0 | 2.0 | -0.387 |
| pull(drawer United Arab Emirates) | act:pull(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:drawer; alvo.atributo1 = United Arab Emirates  [confiança 0.37, testes 18, nova] | -7.699 | 0.368 | 0.0 | -2.586 |
| pull(drawer Romania) | act:pull(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:drawer; alvo.atributo1 = Romania  [confiança 0.36, testes 138, nova] | -9.565 | 0.361 | 0.0 | -4.237 |
| pull(safe G7) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -4.431 | 0.972 | 1.0 | -7.992 |
| turn(safe G7) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -7.161 | 0.972 | 1.0 | -9.407 |

## Tarefa 6 (open:safe), passo 1
Escolheu **take(key Italy)** (ponte→rede); aproximou da solução: não.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key Italy) | — (escolha da rede) | -0.081 | 0.0 | 2.0 | -0.28 |
| take(key Saudi Arabia) | act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro marca ev:goal_open  [confiança 0.35, testes 3476, generalizada] | -2.995 | 0.353 | 0.0 | -1.983 |
| pull(drawer Japan) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:drawer; alvo sem-marca ev:goal_hold  [confiança 0.97, testes 1371, revisada] | -17.683 | 0.972 | 1.0 | -7.857 |
| pull(safe Arab League) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -10.409 | 0.972 | 1.0 | -10.149 |
| turn(safe Arab League) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -9.535 | 0.972 | 1.0 | -10.887 |
| pull(cabinet Indonesia) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:cabinet; alvo sem-marca ev:opened  [confiança 0.96, testes 6206, generalizada] | -21.185 | 0.961 | 1.0 | -14.718 |

## Tarefa 6 (open:safe), passo 3
Escolheu **take(key Saudi Arabia)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key Saudi Arabia) | — (escolha da rede) | -0.286 | 0.0 | 2.0 | -0.355 |
| unlock(cabinet Indonesia, key Italy) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -4.945 | 0.921 | 1.0 | -4.062 |
| unlock(safe Arab League, key Italy) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -6.57 | 0.921 | 1.0 | -4.652 |
| unlock(key Saudi Arabia, key Italy) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -9.069 | 0.921 | 1.0 | -5.56 |
| pull(drawer Japan) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:drawer; alvo sem-marca ev:goal_hold  [confiança 0.97, testes 1371, revisada] | -12.871 | 0.972 | 1.0 | -5.723 |
| pull(safe Arab League) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -10.715 | 0.972 | 1.0 | -9.681 |
| turn(safe Arab League) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -10.233 | 0.972 | 1.0 | -10.248 |
| pull(cabinet Indonesia) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:cabinet; alvo sem-marca ev:opened  [confiança 0.96, testes 6206, generalizada] | -19.567 | 0.961 | 1.0 | -13.822 |

## Tarefa 6 (open:safe), passo 4
Escolheu **unlock(safe Arab League, key Saudi Arabia)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| unlock(safe Arab League, key Saudi Arabia) | — (escolha da rede) | -0.72 | 0.0 | 2.0 | -0.513 |
| unlock(safe Arab League, key Italy) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -1.523 | 0.921 | 1.0 | -3.691 |
| unlock(cabinet Indonesia, key Italy) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -1.896 | 0.921 | 1.0 | -3.826 |
| unlock(cabinet Indonesia, key Saudi Arabia) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -3.05 | 0.921 | 1.0 | -4.245 |
| pull(drawer Japan) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:drawer; alvo sem-marca ev:goal_hold  [confiança 0.97, testes 1371, revisada] | -10.854 | 0.972 | 1.0 | -5.188 |
| pull(safe Arab League) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -8.985 | 0.972 | 1.0 | -10.006 |
| turn(safe Arab League) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -8.611 | 0.972 | 1.0 | -10.89 |
| pull(cabinet Indonesia) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:cabinet; alvo sem-marca ev:opened  [confiança 0.96, testes 6206, generalizada] | -15.792 | 0.961 | 1.0 | -12.967 |

## Tarefa 7 (open:safe), passo 0
Escolheu **take(key Russia)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key Russia) | — (escolha da rede) | -0.078 | 0.0 | 2.0 | -0.279 |
| pull(safe Shanghai Cooperation Organisation) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -8.909 | 0.972 | 1.0 | -11.006 |
| turn(safe Shanghai Cooperation Organisation) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -6.513 | 0.972 | 1.0 | -11.187 |
| pull(safe People's Republic of China) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -17.283 | 0.972 | 1.0 | -14.046 |
| turn(safe People's Republic of China) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -14.782 | 0.972 | 1.0 | -14.19 |

## Tarefa 8 (open:safe), passo 3
Escolheu **unlock(safe G7, key Pakistan)** (ponte→rede); aproximou da solução: não.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| unlock(safe G7, key Pakistan) | — (escolha da rede) | -0.131 | 0.0 | 2.0 | -0.298 |
| take(key Canada) | act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro marca ev:goal_open  [confiança 0.35, testes 3476, generalizada] | -2.205 | 0.353 | 0.0 | -1.478 |
| pull(drawer Latvia) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:drawer; alvo sem-marca ev:goal_hold  [confiança 0.97, testes 1371, revisada] | -9.04 | 0.972 | 1.0 | -4.577 |
| unlock(drawer Latvia, key Pakistan) | act:unlock(alvo, parceiro) se alvo sem ação anterior; alvo.atributo1 = Shanghai Cooperation Organisation; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = Pakistan  [confiança 0.96, testes 329, generalizada] | -11.673 | 0.958 | 1.0 | -8.424 |
| unlock(key Canada, key Pakistan) | act:unlock(alvo, parceiro) se alvo sem ação anterior; alvo.atributo1 = Shanghai Cooperation Organisation; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = Pakistan  [confiança 0.96, testes 329, generalizada] | -13.973 | 0.958 | 1.0 | -9.259 |
| turn(safe G7) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -7.677 | 0.972 | 1.0 | -11.215 |
| pull(safe G7) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -17.025 | 0.972 | 1.0 | -13.459 |

## Tarefa 8 (open:safe), passo 4
Escolheu **take(key Canada)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key Canada) | — (escolha da rede) | -0.168 | 0.0 | 2.0 | -0.312 |
| unlock(safe G7, key Pakistan) | act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = G7; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = United Kingdom  [confiança 0.96, testes 46, generalizada] | -3.885 | 0.963 | 1.0 | -3.365 |
| pull(drawer Latvia) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:drawer; alvo sem-marca ev:goal_hold  [confiança 0.97, testes 1371, revisada] | -10.47 | 0.972 | 1.0 | -4.929 |
| unlock(drawer Latvia, key Pakistan) | act:unlock(alvo, parceiro) se alvo sem ação anterior; alvo.atributo1 = Shanghai Cooperation Organisation; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = Pakistan  [confiança 0.96, testes 329, generalizada] | -14.216 | 0.958 | 1.0 | -8.291 |
| unlock(key Canada, key Pakistan) | act:unlock(alvo, parceiro) se alvo sem ação anterior; alvo.atributo1 = Shanghai Cooperation Organisation; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = Pakistan  [confiança 0.96, testes 329, generalizada] | -17.533 | 0.958 | 1.0 | -9.495 |
| turn(safe G7) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -11.401 | 0.972 | 1.0 | -11.242 |
| pull(safe G7) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -21.196 | 0.972 | 1.0 | -13.963 |

## Tarefa 8 (open:safe), passo 5
Escolheu **unlock(safe G7, key Canada)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| unlock(safe G7, key Canada) | — (escolha da rede) | -0.012 | 0.0 | 2.0 | -0.255 |
| pull(drawer Latvia) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:drawer; alvo sem-marca ev:goal_hold  [confiança 0.97, testes 1371, revisada] | -8.346 | 0.972 | 1.0 | -4.283 |
| unlock(safe G7, key Pakistan) | act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = G7; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = United Kingdom  [confiança 0.96, testes 46, generalizada] | -10.839 | 0.963 | 1.0 | -6.171 |
| unlock(drawer Latvia, key Canada) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -10.892 | 0.921 | 1.0 | -7.396 |
| unlock(drawer Latvia, key Pakistan) | act:unlock(alvo, parceiro) se alvo sem ação anterior; alvo.atributo1 = Shanghai Cooperation Organisation; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = Pakistan  [confiança 0.96, testes 329, generalizada] | -19.155 | 0.958 | 1.0 | -11.088 |
| turn(safe G7) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -7.941 | 0.972 | 1.0 | -11.151 |
| pull(safe G7) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -18.642 | 0.972 | 1.0 | -14.021 |

## Tarefa 9 (open:safe), passo 0
Escolheu **take(key Portugal)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key Portugal) | — (escolha da rede) | -0.17 | 0.0 | 2.0 | -0.313 |
| pull(safe Schengen Area) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -8.069 | 0.972 | 1.0 | -10.025 |
| turn(safe Schengen Area) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -6.182 | 0.972 | 1.0 | -10.118 |
| pull(cabinet Shanghai Cooperation Organisation) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:cabinet; alvo sem-marca ev:opened  [confiança 0.96, testes 6206, generalizada] | -11.688 | 0.961 | 1.0 | -11.943 |

## Tarefa 10 (open:safe), passo 2
Escolheu **take(key India)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key India) | — (escolha da rede) | -0.09 | 0.0 | 2.0 | -0.284 |
| unlock(safe BRICS, key Italy) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -6.106 | 0.921 | 1.0 | -3.936 |
| pull(safe BRICS) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -10.058 | 0.972 | 1.0 | -8.111 |
| unlock(key India, key Italy) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -17.644 | 0.921 | 1.0 | -8.126 |
| turn(safe BRICS) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -11.5 | 0.972 | 1.0 | -9.153 |

## Tarefa 10 (open:safe), passo 3
Escolheu **unlock(safe BRICS, key India)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| unlock(safe BRICS, key India) | — (escolha da rede) | -0.054 | 0.0 | 2.0 | -0.271 |
| take(key India) | act:take(alvo) se alvo não foi revelado; alvo.atributo0 = kind:key; alvo.atributo1 = India; existe parceiro: atributo 0 do alvo = atributo 0 do parceiro  [confiança 0.53, testes 652, generalizada] | -9.269 | 0.526 | 1.0 | -3.622 |
| unlock(safe BRICS, key Italy) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -8.485 | 0.921 | 1.0 | -6.58 |
| pull(safe BRICS) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -9.485 | 0.972 | 1.0 | -10.683 |
| turn(safe BRICS) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -8.939 | 0.972 | 1.0 | -11.539 |

## Tarefa 11 (open:safe), passo 0
Escolheu **take(key France)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key France) | — (escolha da rede) | -0.012 | 0.0 | 2.0 | -0.255 |
| pull(safe G7) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -7.969 | 0.972 | 1.0 | -10.437 |
| turn(safe G7) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -5.78 | 0.972 | 1.0 | -10.541 |

## Tarefa 12 (open:safe), passo 0
Escolheu **take(key Saudi Arabia)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key Saudi Arabia) | — (escolha da rede) | -0.626 | 0.0 | 2.0 | -0.478 |
| take(key Portugal) | act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro marca ev:goal_open  [confiança 0.35, testes 3476, generalizada] | -1.125 | 0.353 | 0.0 | -1.701 |
| take(key Russia) | act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro marca ev:goal_open  [confiança 0.35, testes 3476, generalizada] | -2.033 | 0.353 | 0.0 | -2.031 |
| pull(safe Arab League) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -10.535 | 0.972 | 1.0 | -10.218 |
| pull(cabinet Poland) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:cabinet; alvo sem-marca ev:opened  [confiança 0.96, testes 6206, generalizada] | -11.733 | 0.961 | 1.0 | -11.422 |
| turn(safe Japan) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -13.137 | 0.972 | 1.0 | -11.977 |
| pull(safe Japan) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -16.111 | 0.972 | 1.0 | -12.242 |
| turn(safe Arab League) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -16.482 | 0.972 | 1.0 | -13.191 |

## Tarefa 13 (open:safe), passo 0
Escolheu **take(key Brazil)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key Brazil) | — (escolha da rede) | -0.467 | 0.0 | 2.0 | -0.421 |
| take(key France) | act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro marca ev:goal_open  [confiança 0.35, testes 3476, generalizada] | -1.028 | 0.353 | 0.0 | -1.593 |
| pull(safe G20) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -8.785 | 0.972 | 1.0 | -10.296 |
| turn(safe G20) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -6.603 | 0.972 | 1.0 | -10.333 |

## Tarefa 14 (open:safe), passo 0
Escolheu **take(key Portugal)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key Portugal) | — (escolha da rede) | -0.339 | 0.0 | 2.0 | -0.374 |
| take(key Canada) | act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro.atributo1 = Schengen Area  [confiança 0.53, testes 131, revisada] | -1.264 | 0.529 | 0.0 | -0.489 |
| pull(safe Schengen Area) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -8.416 | 0.972 | 1.0 | -10.124 |
| turn(safe Schengen Area) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -7.538 | 0.972 | 1.0 | -10.678 |

## Tarefa 15 (open:safe), passo 2
Escolheu **take(key United Kingdom)** (ponte→regra); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key United Kingdom) | act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = United Kingdom; existe parceiro: parceiro.atributo1 = G20  [confiança 0.47, testes 17, revisada] | -1.264 | 0.466 | 0.0 | 0.1 |
| take(key Romania) | — (escolha da rede) | -0.34 | 0.0 | 2.0 | -0.375 |
| pull(safe G20) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -9.398 | 0.972 | 1.0 | -9.093 |
| turn(safe G20) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -12.298 | 0.972 | 1.0 | -11.05 |
| pull(safe Slovenia) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -18.853 | 0.972 | 1.0 | -12.525 |
| turn(safe Slovenia) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -17.343 | 0.972 | 1.0 | -12.882 |

## Tarefa 16 (open:safe), passo 2
Escolheu **take(key Poland)** (ponte→rede); aproximou da solução: não.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key Poland) | — (escolha da rede) | -0.159 | 0.0 | 2.0 | -0.309 |
| take(key United States) | act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro marca ev:goal_open  [confiança 0.35, testes 3476, generalizada] | -1.954 | 0.353 | 0.0 | -1.181 |
| unlock(safe G7, key Lithuania) | act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = G7; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = United Kingdom  [confiança 0.96, testes 46, generalizada] | -7.603 | 0.963 | 1.0 | -4.388 |
| pull(drawer Bulgaria) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:drawer; alvo sem-marca ev:goal_hold  [confiança 0.97, testes 1371, revisada] | -10.318 | 0.972 | 1.0 | -4.694 |
| unlock(drawer Bulgaria, key Lithuania) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -12.744 | 0.921 | 1.0 | -6.155 |
| unlock(key Poland, key Lithuania) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -19.438 | 0.921 | 1.0 | -8.586 |
| turn(safe G7) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -14.297 | 0.972 | 1.0 | -9.622 |
| pull(safe G7) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -18.537 | 0.972 | 1.0 | -10.625 |

## Tarefa 16 (open:safe), passo 3
Escolheu **unlock(safe G7, key Poland)** (ponte→rede); aproximou da solução: não.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| unlock(safe G7, key Poland) | — (escolha da rede) | -0.156 | 0.0 | 2.0 | -0.308 |
| take(key United States) | act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro marca ev:goal_open  [confiança 0.35, testes 3476, generalizada] | -2.125 | 0.353 | 0.0 | -1.435 |
| unlock(safe G7, key Lithuania) | act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = G7; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = United Kingdom  [confiança 0.96, testes 46, generalizada] | -3.782 | 0.963 | 1.0 | -3.608 |
| pull(drawer Bulgaria) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:drawer; alvo sem-marca ev:goal_hold  [confiança 0.97, testes 1371, revisada] | -7.817 | 0.972 | 1.0 | -4.207 |
| unlock(drawer Bulgaria, key Poland) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -6.698 | 0.921 | 1.0 | -5.896 |
| unlock(drawer Bulgaria, key Lithuania) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -12.627 | 0.921 | 1.0 | -8.049 |
| turn(safe G7) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -10.645 | 0.972 | 1.0 | -12.388 |
| pull(safe G7) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -16.49 | 0.972 | 1.0 | -13.418 |

## Tarefa 16 (open:safe), passo 4
Escolheu **take(key United States)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key United States) | — (escolha da rede) | -0.512 | 0.0 | 2.0 | -0.437 |
| unlock(safe G7, key Lithuania) | act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = G7; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = United Kingdom  [confiança 0.96, testes 46, generalizada] | -1.006 | 0.963 | 1.0 | -2.744 |
| pull(drawer Bulgaria) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:drawer; alvo sem-marca ev:goal_hold  [confiança 0.97, testes 1371, revisada] | -7.389 | 0.972 | 1.0 | -3.514 |
| unlock(safe G7, key Poland) | act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = G7; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = United Kingdom  [confiança 0.96, testes 46, generalizada] | -3.454 | 0.963 | 1.0 | -3.633 |
| unlock(drawer Bulgaria, key Poland) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -8.974 | 0.921 | 1.0 | -6.051 |
| unlock(drawer Bulgaria, key Lithuania) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -9.098 | 0.921 | 1.0 | -6.096 |
| turn(safe G7) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -12.33 | 0.972 | 1.0 | -11.693 |
| pull(safe G7) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -16.304 | 0.972 | 1.0 | -12.541 |

## Tarefa 16 (open:safe), passo 5
Escolheu **unlock(safe G7, key Lithuania)** (ponte→rede); aproximou da solução: não.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| unlock(safe G7, key Lithuania) | — (escolha da rede) | -0.567 | 0.0 | 2.0 | -0.457 |
| unlock(safe G7, key United States) | act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = G7; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = United Kingdom  [confiança 0.96, testes 46, generalizada] | -1.104 | 0.963 | 1.0 | -2.512 |
| unlock(safe G7, key Poland) | act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = G7; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = United Kingdom  [confiança 0.96, testes 46, generalizada] | -2.425 | 0.963 | 1.0 | -2.992 |
| pull(drawer Bulgaria) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:drawer; alvo sem-marca ev:goal_hold  [confiança 0.97, testes 1371, revisada] | -9.125 | 0.972 | 1.0 | -4.309 |
| unlock(drawer Bulgaria, key Lithuania) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -10.656 | 0.921 | 1.0 | -6.845 |
| unlock(drawer Bulgaria, key Poland) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -10.957 | 0.921 | 1.0 | -6.954 |
| turn(safe G7) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -16.976 | 0.972 | 1.0 | -13.095 |
| pull(safe G7) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -20.006 | 0.972 | 1.0 | -13.381 |

## Tarefa 16 (open:safe), passo 6
Escolheu **unlock(safe G7, key Poland)** (ponte→rede); aproximou da solução: não.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| unlock(safe G7, key Poland) | — (escolha da rede) | -0.796 | 0.0 | 2.0 | -0.54 |
| unlock(safe G7, key Lithuania) | act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = G7; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = United Kingdom  [confiança 0.96, testes 46, generalizada] | -1.205 | 0.963 | 1.0 | -2.683 |
| unlock(safe G7, key United States) | act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = G7; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = United Kingdom  [confiança 0.96, testes 46, generalizada] | -1.402 | 0.963 | 1.0 | -2.754 |
| pull(drawer Bulgaria) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:drawer; alvo sem-marca ev:goal_hold  [confiança 0.97, testes 1371, revisada] | -11.526 | 0.972 | 1.0 | -4.605 |
| unlock(drawer Bulgaria, key Poland) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -9.7 | 0.921 | 1.0 | -6.257 |
| unlock(drawer Bulgaria, key Lithuania) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -10.797 | 0.921 | 1.0 | -6.655 |
| turn(safe G7) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -17.635 | 0.972 | 1.0 | -11.61 |
| pull(safe G7) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -22.686 | 0.972 | 1.0 | -13.274 |

## Tarefa 16 (open:safe), passo 7
Escolheu **unlock(safe G7, key Lithuania)** (ponte→rede); aproximou da solução: não.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| unlock(safe G7, key Lithuania) | — (escolha da rede) | -0.055 | 0.0 | 2.0 | -0.271 |
| unlock(safe G7, key United States) | act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = G7; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = United Kingdom  [confiança 0.96, testes 46, generalizada] | -3.077 | 0.963 | 1.0 | -3.027 |
| pull(drawer Bulgaria) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:drawer; alvo sem-marca ev:goal_hold  [confiança 0.97, testes 1371, revisada] | -9.427 | 0.972 | 1.0 | -3.566 |
| unlock(safe G7, key Poland) | act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = G7; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = United Kingdom  [confiança 0.96, testes 46, generalizada] | -5.193 | 0.963 | 1.0 | -3.795 |
| unlock(drawer Bulgaria, key Lithuania) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -10.84 | 0.921 | 1.0 | -6.105 |
| unlock(drawer Bulgaria, key Poland) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -12.852 | 0.921 | 1.0 | -6.835 |
| turn(safe G7) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -18.933 | 0.972 | 1.0 | -9.912 |
| pull(safe G7) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -21.281 | 0.972 | 1.0 | -11.032 |

## Tarefa 17 (open:safe), passo 0
Escolheu **take(key Slovenia)** (ponte→rede); aproximou da solução: não.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key Slovenia) | — (escolha da rede) | -0.6 | 0.0 | 2.0 | -0.469 |
| take(key Brazil) | act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro marca ev:goal_open  [confiança 0.35, testes 3476, generalizada] | -0.812 | 0.353 | 0.0 | -1.396 |
| turn(door Belgium) | act:turn(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:door; alvo.atributo1 = Belgium  [confiança 0.57, testes 17, nova] | -9.577 | 0.57 | 0.0 | -2.837 |
| turn(safe G20) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -5.42 | 0.972 | 1.0 | -10.016 |
| pull(safe G20) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -8.268 | 0.972 | 1.0 | -10.32 |
| pull(door Belgium) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:door  [confiança 0.90, testes 4924, generalizada] | -17.527 | 0.896 | 1.0 | -14.272 |

## Tarefa 17 (open:safe), passo 2
Escolheu **take(key Brazil)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key Brazil) | — (escolha da rede) | -0.015 | 0.0 | 2.0 | -0.256 |
| turn(door Belgium) | act:turn(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:door; alvo.atributo1 = Belgium  [confiança 0.57, testes 17, nova] | -9.317 | 0.57 | 0.0 | -2.76 |
| unlock(safe G20, key Slovenia) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -5.592 | 0.921 | 1.0 | -3.385 |
| unlock(door Belgium, key Slovenia) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -15.044 | 0.921 | 1.0 | -6.816 |
| pull(safe G20) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -10.741 | 0.972 | 1.0 | -7.541 |
| unlock(key Brazil, key Slovenia) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -17.92 | 0.921 | 1.0 | -7.861 |
| turn(safe G20) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -16.983 | 0.972 | 1.0 | -10.278 |
| pull(door Belgium) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:door  [confiança 0.90, testes 4924, generalizada] | -20.421 | 0.896 | 1.0 | -12.181 |

## Tarefa 17 (open:safe), passo 3
Escolheu **unlock(safe G20, key Brazil)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| unlock(safe G20, key Brazil) | — (escolha da rede) | -0.087 | 0.0 | 2.0 | -0.283 |
| turn(door Belgium) | act:turn(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:door; alvo.atributo1 = Belgium  [confiança 0.57, testes 17, nova] | -7.193 | 0.57 | 0.0 | -1.966 |
| unlock(safe G20, key Slovenia) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -3.341 | 0.921 | 1.0 | -5.059 |
| unlock(door Belgium, key Brazil) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -11.045 | 0.921 | 1.0 | -7.857 |
| unlock(door Belgium, key Slovenia) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -16.607 | 0.921 | 1.0 | -9.876 |
| pull(safe G20) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -9.883 | 0.972 | 1.0 | -11.559 |
| pull(door Belgium) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:door  [confiança 0.90, testes 4924, generalizada] | -15.287 | 0.896 | 1.0 | -14.463 |
| turn(safe G20) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -15.41 | 0.972 | 1.0 | -14.746 |

## Tarefa 18 (open:safe), passo 0
Escolheu **take(key Romania)** (ponte→rede); aproximou da solução: não.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key Romania) | — (escolha da rede) | -0.206 | 0.0 | 2.0 | -0.326 |
| take(key Saudi Arabia) | act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro marca ev:goal_open  [confiança 0.35, testes 3476, generalizada] | -1.839 | 0.353 | 0.0 | -1.763 |
| take(key People's Republic of China) | act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro marca ev:goal_open  [confiança 0.35, testes 3476, generalizada] | -3.767 | 0.353 | 0.0 | -2.463 |
| pull(safe Arab League) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -8.976 | 0.972 | 1.0 | -9.954 |
| turn(safe Arab League) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -17.837 | 0.972 | 1.0 | -13.898 |

## Tarefa 18 (open:safe), passo 2
Escolheu **take(key Saudi Arabia)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key Saudi Arabia) | — (escolha da rede) | -0.341 | 0.0 | 2.0 | -0.375 |
| take(key People's Republic of China) | act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro marca ev:goal_open  [confiança 0.35, testes 3476, generalizada] | -1.251 | 0.353 | 0.0 | -1.227 |
| unlock(safe Arab League, key Romania) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -6.644 | 0.921 | 1.0 | -4.091 |
| unlock(key People's Republic of China, key Romania) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -10.645 | 0.921 | 1.0 | -5.544 |
| pull(safe Arab League) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -11.196 | 0.972 | 1.0 | -8.372 |
| unlock(key Saudi Arabia, key Romania) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -18.564 | 0.921 | 1.0 | -8.419 |
| turn(safe Arab League) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -11.415 | 0.972 | 1.0 | -8.981 |

## Tarefa 18 (open:safe), passo 3
Escolheu **unlock(safe Arab League, key Saudi Arabia)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| unlock(safe Arab League, key Saudi Arabia) | — (escolha da rede) | -0.213 | 0.0 | 2.0 | -0.328 |
| take(key People's Republic of China) | act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro marca ev:goal_open  [confiança 0.35, testes 3476, generalizada] | -1.844 | 0.353 | 0.0 | -1.398 |
| unlock(key People's Republic of China, key Saudi Arabia) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -3.652 | 0.921 | 1.0 | -4.717 |
| unlock(safe Arab League, key Romania) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -5.869 | 0.921 | 1.0 | -5.522 |
| unlock(key People's Republic of China, key Romania) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -11.008 | 0.921 | 1.0 | -7.388 |
| pull(safe Arab League) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -8.11 | 0.972 | 1.0 | -10.266 |
| turn(safe Arab League) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -8.42 | 0.972 | 1.0 | -11.425 |

## Tarefa 19 (open:safe), passo 1
Escolheu **take(key Saudi Arabia)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key Saudi Arabia) | — (escolha da rede) | -0.03 | 0.0 | 2.0 | -0.262 |
| pull(safe Arab League) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -10.684 | 0.972 | 1.0 | -9.399 |
| turn(safe Arab League) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -9.87 | 0.972 | 1.0 | -10.074 |
| turn(safe United States) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -17.717 | 0.972 | 1.0 | -12.923 |
| pull(safe United States) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -22.694 | 0.972 | 1.0 | -13.76 |

## Tarefa 20 (open:safe), passo 0
Escolheu **take(key Germany)** (ponte→rede); aproximou da solução: não.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key Germany) | — (escolha da rede) | -0.052 | 0.0 | 2.0 | -0.27 |
| take(key Saudi Arabia) | act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro marca ev:goal_open  [confiança 0.35, testes 3476, generalizada] | -3.472 | 0.353 | 0.0 | -2.354 |
| pull(drawer Czech Republic) | act:pull(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:drawer; alvo.atributo1 = Czech Republic; existe parceiro: parceiro.atributo0 = kind:key  [confiança 0.07, testes 14, revisada] | -9.918 | 0.074 | 0.0 | -4.727 |
| turn(safe Arab League) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -8.773 | 0.972 | 1.0 | -10.646 |
| pull(safe Arab League) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -11.579 | 0.972 | 1.0 | -10.879 |
| pull(safe Canada) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -19.056 | 0.972 | 1.0 | -13.594 |
| turn(safe Canada) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -19.502 | 0.972 | 1.0 | -14.541 |

## Tarefa 20 (open:safe), passo 2
Escolheu **take(key Saudi Arabia)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key Saudi Arabia) | — (escolha da rede) | -0.109 | 0.0 | 2.0 | -0.291 |
| pull(drawer Czech Republic) | act:pull(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:drawer; alvo.atributo1 = Czech Republic; existe parceiro: parceiro.atributo0 = kind:key  [confiança 0.07, testes 14, revisada] | -10.708 | 0.074 | 0.0 | -4.736 |
| unlock(drawer Czech Republic, key Germany) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -13.771 | 0.921 | 1.0 | -7.328 |
| unlock(key Saudi Arabia, key Germany) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -14.378 | 0.921 | 1.0 | -7.548 |
| turn(safe Arab League) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -10.223 | 0.972 | 1.0 | -10.256 |
| pull(safe Arab League) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -13.353 | 0.972 | 1.0 | -10.619 |
| pull(safe Canada) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -21.334 | 0.972 | 1.0 | -13.516 |
| turn(safe Canada) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -21.969 | 0.972 | 1.0 | -14.521 |

## Tarefa 20 (open:safe), passo 3
Escolheu **unlock(safe Arab League, key Saudi Arabia)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| unlock(safe Arab League, key Saudi Arabia) | — (escolha da rede) | -0.226 | 0.0 | 2.0 | -0.333 |
| pull(drawer Czech Republic) | act:pull(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:drawer; alvo.atributo1 = Czech Republic; existe parceiro: parceiro.atributo0 = kind:key  [confiança 0.07, testes 14, revisada] | -10.444 | 0.074 | 0.0 | -4.843 |
| unlock(safe Arab League, key Germany) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -4.94 | 0.921 | 1.0 | -5.08 |
| unlock(drawer Czech Republic, key Saudi Arabia) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -8.343 | 0.921 | 1.0 | -6.316 |
| unlock(drawer Czech Republic, key Germany) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -13.77 | 0.921 | 1.0 | -8.286 |
| pull(safe Arab League) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -10.828 | 0.972 | 1.0 | -10.793 |
| turn(safe Arab League) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -9.817 | 0.972 | 1.0 | -11.372 |
| pull(safe Canada) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -20.543 | 0.972 | 1.0 | -14.321 |
| turn(safe Canada) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -21.73 | 0.972 | 1.0 | -15.697 |

## Tarefa 22 (open:safe), passo 2
Escolheu **take(key Luxembourg)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key Luxembourg) | — (escolha da rede) | -0.075 | 0.0 | 2.0 | -0.278 |
| pull(cabinet France) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:cabinet; alvo sem-marca ev:opened  [confiança 0.96, testes 6206, generalizada] | -9.185 | 0.961 | 1.0 | -9.288 |
| pull(safe NATO) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -10.474 | 0.972 | 1.0 | -9.49 |
| turn(safe NATO) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -16.04 | 0.972 | 1.0 | -12.485 |

## Tarefa 23 (open:safe), passo 0
Escolheu **take(key United Arab Emirates)** (ponte→rede); aproximou da solução: não.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key United Arab Emirates) | — (escolha da rede) | -0.015 | 0.0 | 2.0 | -0.256 |
| take(key Brazil) | act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro marca ev:goal_open  [confiança 0.35, testes 3476, generalizada] | -5.056 | 0.353 | 0.0 | -3.026 |
| pull(safe G20) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -8.832 | 0.972 | 1.0 | -9.92 |
| turn(safe G20) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -8.597 | 0.972 | 1.0 | -10.613 |
| pull(cabinet Romania) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:cabinet; alvo sem-marca ev:opened  [confiança 0.96, testes 6206, generalizada] | -22.369 | 0.961 | 1.0 | -15.439 |

## Tarefa 23 (open:safe), passo 2
Escolheu **take(key Brazil)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key Brazil) | — (escolha da rede) | -0.244 | 0.0 | 2.0 | -0.339 |
| unlock(safe G20, key United Arab Emirates) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -4.374 | 0.921 | 1.0 | -3.942 |
| unlock(key Brazil, key United Arab Emirates) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -12.995 | 0.921 | 1.0 | -7.072 |
| unlock(cabinet Romania, key United Arab Emirates) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -16.969 | 0.921 | 1.0 | -8.515 |
| pull(safe G20) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -11.71 | 0.972 | 1.0 | -9.789 |
| turn(safe G20) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -11.519 | 0.972 | 1.0 | -10.582 |
| pull(cabinet Romania) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:cabinet; alvo sem-marca ev:opened  [confiança 0.96, testes 6206, generalizada] | -24.431 | 0.961 | 1.0 | -15.218 |

## Tarefa 23 (open:safe), passo 3
Escolheu **unlock(safe G20, key Brazil)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| unlock(safe G20, key Brazil) | — (escolha da rede) | -0.279 | 0.0 | 2.0 | -0.352 |
| unlock(safe G20, key United Arab Emirates) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -7.584 | 0.921 | 1.0 | -5.951 |
| unlock(cabinet Romania, key Brazil) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -13.208 | 0.921 | 1.0 | -7.993 |
| pull(safe G20) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -8.705 | 0.972 | 1.0 | -10.107 |
| turn(safe G20) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -8.543 | 0.972 | 1.0 | -11.098 |
| unlock(cabinet Romania, key United Arab Emirates) | act:unlock(alvo, parceiro) se alvo sem ação anterior; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.92, testes 2747, generalizada] | -22.793 | 0.921 | 1.0 | -11.473 |
| pull(cabinet Romania) | act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:cabinet; alvo sem-marca ev:opened  [confiança 0.96, testes 6206, generalizada] | -22.558 | 0.961 | 1.0 | -15.687 |

## Tarefa 24 (open:safe), passo 0
Escolheu **take(key Brazil)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key Brazil) | — (escolha da rede) | -0.033 | 0.0 | 2.0 | -0.263 |
| turn(safe G20) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -3.844 | 0.972 | 1.0 | -10.387 |
| pull(safe G20) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -7.292 | 0.972 | 1.0 | -10.716 |

## Tarefa 25 (open:safe), passo 0
Escolheu **take(key South Africa)** (ponte→rede); aproximou da solução: sim.

| Candidata | Regra que a propõe | log-prob da rede | Confiança da regra | Condições a menos | Nota |
|---|---|---|---|---|---|
| take(key South Africa) | — (escolha da rede) | -0.244 | 0.0 | 2.0 | -0.339 |
| take(key Malta) | act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro marca ev:goal_open  [confiança 0.35, testes 3476, generalizada] | -1.674 | 0.353 | 0.0 | -1.775 |
| pull(safe Commonwealth of Nations) | act:pull(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5172, revisada] | -9.079 | 0.972 | 1.0 | -10.633 |
| turn(safe Commonwealth of Nations) | act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 6496, generalizada] | -6.798 | 0.972 | 1.0 | -10.765 |

