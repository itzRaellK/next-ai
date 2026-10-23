# Explicações: decisões de chave em que a memória mudou a escolha (braço M, amostra)

Para cada decisão: o que a rede faria sem a memória, o que fez com ela, e as regras que a memória trouxe, com a atenção que cada uma recebeu. Nomes traduzidos só para leitura.

## Tarefa 4 (open:safe), passo 4
- Sem a memória, a rede faria: **pull(safe G7, key United States)**
- Com a memória, fez: **unlock(safe G7, key United States)**; aproximou da solução: sim
- Abertura da memória (g): 0.963; atenção na entrada nula: 0.007

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.96, testes 71, generalizada] | unlock(safe G7, key United States) | 0.957 | 0 | 0.527 |
| act:pull(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:drawer; alvo.atributo1 = Romania  [confiança 0.49, testes 22, nova] | pull(drawer Romania) | 0.486 | 0 | 0.028 |
| act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:drawer; alvo sem-marca ev:opened  [confiança 0.97, testes 1703, generalizada] | pull(drawer Romania) | 0.972 | 1 | 0.033 |
| act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:drawer; alvo sem-marca ev:opened  [confiança 0.97, testes 1703, generalizada] | pull(drawer United Arab Emirates) | 0.972 | 1 | 0.058 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe G7) | 0.972 | 1 | 0.009 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo.atributo1 = G7; alvo última = act:unlock -> ev:ok  [confiança 0.97, testes 85, nova] | turn(safe G7) | 0.97 | 1 | 0.109 |

## Tarefa 12 (open:safe), passo 1
- Sem a memória, a rede faria: **unlock(key Saudi Arabia)**
- Com a memória, fez: **take(key Russia)**; aproximou da solução: não
- Abertura da memória (g): 0.92; atenção na entrada nula: 0.007

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.80, testes 683, generalizada] | unlock(safe Arab League, key Portugal) | 0.795 | 0 | 0.032 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Russia  [confiança 0.45, testes 109, nova] | take(key Russia) | 0.452 | 0 | 0.187 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe Japan) | 0.972 | 1 | 0.008 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe Arab League) | 0.972 | 1 | 0.01 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Russia; existe parceiro: parceiro última = act:lift -> ev:fail  [confiança 0.96, testes 21, revisada] | take(key Russia) | 0.957 | 1 | 0.131 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.96, testes 71, generalizada] | unlock(safe Arab League, key Portugal) | 0.957 | 1 | 0.078 |

## Tarefa 13 (open:safe), passo 0
- Sem a memória, a rede faria: **take(key Brazil)**
- Com a memória, fez: **take(key France)**; aproximou da solução: sim
- Abertura da memória (g): 0.136; atenção na entrada nula: 0.017

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Brazil; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro.atributo1 = G20  [confiança 0.42, testes 14, revisada] | take(key Brazil) | 0.423 | 0 | 0.043 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = France; existe parceiro: parceiro.atributo0 = kind:safe  [confiança 0.22, testes 50, revisada] | take(key France) | 0.22 | 0 | 0.099 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = France  [confiança 0.21, testes 49, nova] | take(key France) | 0.209 | 0 | 0.073 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe G20) | 0.972 | 1 | 0.023 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Spain  [confiança 0.88, testes 7, nova] | take(key France) | 0.881 | 1 | 0.059 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Spain  [confiança 0.88, testes 7, nova] | take(key Brazil) | 0.881 | 1 | 0.053 |

## Tarefa 13 (open:safe), passo 1
- Sem a memória, a rede faria: **unlock(safe G20, key Brazil)**
- Com a memória, fez: **unlock(safe G20, key France)**; aproximou da solução: sim
- Abertura da memória (g): 0.869; atenção na entrada nula: 0.023

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.80, testes 683, generalizada] | unlock(safe G20, key France) | 0.795 | 0 | 0.044 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Brazil; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro.atributo1 = G20  [confiança 0.42, testes 14, revisada] | take(key Brazil) | 0.423 | 0 | 0.076 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe G20) | 0.972 | 1 | 0.022 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.96, testes 71, generalizada] | unlock(safe G20, key France) | 0.957 | 1 | 0.085 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Spain  [confiança 0.88, testes 7, nova] | take(key Brazil) | 0.881 | 1 | 0.072 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Greece; existe parceiro: parceiro marca ev:goal_open  [confiança 0.85, testes 4, revisada] | take(key Brazil) | 0.849 | 1 | 0.122 |

## Tarefa 16 (open:safe), passo 1
- Sem a memória, a rede faria: **unlock(key Poland)**
- Com a memória, fez: **take(key Poland)**; aproximou da solução: não
- Abertura da memória (g): 0.882; atenção na entrada nula: 0.02

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.80, testes 683, generalizada] | unlock(safe G7, key United States) | 0.795 | 0 | 0.069 |
| act:pull(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:drawer; alvo.atributo1 = Bulgaria  [confiança 0.65, testes 7, nova] | pull(drawer Bulgaria) | 0.646 | 0 | 0.025 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Lithuania; alvo sem-marca ev:opened  [confiança 0.56, testes 9, nova] | take(key Lithuania) | 0.561 | 0 | 0.05 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Lithuania; existe parceiro: atributo 0 do alvo = atributo 0 do parceiro  [confiança 0.54, testes 17, revisada] | take(key Lithuania) | 0.544 | 0 | 0.077 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Poland  [confiança 0.43, testes 47, nova] | take(key Poland) | 0.426 | 0 | 0.079 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Poland; existe parceiro: parceiro.atributo0 = kind:safe  [confiança 0.28, testes 35, revisada] | take(key Poland) | 0.282 | 0 | 0.074 |

## Tarefa 16 (open:safe), passo 3
- Sem a memória, a rede faria: **unlock(key United States)**
- Com a memória, fez: **take(key Lithuania)**; aproximou da solução: não
- Abertura da memória (g): 0.768; atenção na entrada nula: 0.009

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.84, testes 177, generalizada] | unlock(safe G7, key Poland) | 0.84 | 0 | 0.002 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.84, testes 177, generalizada] | unlock(safe G7, key United States) | 0.84 | 0 | 0.002 |
| act:pull(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:drawer; alvo.atributo1 = Bulgaria  [confiança 0.65, testes 7, nova] | pull(drawer Bulgaria) | 0.646 | 0 | 0.008 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Lithuania; alvo sem-marca ev:opened  [confiança 0.56, testes 9, nova] | take(key Lithuania) | 0.561 | 0 | 0.097 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Lithuania; existe parceiro: atributo 0 do alvo = atributo 0 do parceiro  [confiança 0.54, testes 17, revisada] | take(key Lithuania) | 0.544 | 0 | 0.185 |
| act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:drawer; alvo sem-marca ev:opened  [confiança 0.97, testes 1703, generalizada] | pull(drawer Bulgaria) | 0.972 | 1 | 0.007 |

## Tarefa 21 (open:safe), passo 1
- Sem a memória, a rede faria: **unlock(key Egypt)**
- Com a memória, fez: **take(key Egypt)**; aproximou da solução: sim
- Abertura da memória (g): 0.829; atenção na entrada nula: 0.02

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:take(alvo) se alvo.atributo0 = kind:key; alvo.atributo1 = Egypt; existe parceiro: parceiro.atributo1 = BRICS  [confiança 0.90, testes 237, generalizada] | take(key Egypt) | 0.897 | 0 | 0.076 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.80, testes 683, generalizada] | unlock(safe BRICS, key United Kingdom) | 0.795 | 0 | 0.038 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro.atributo1 = BRICS  [confiança 0.47, testes 537, generalizada] | take(key India) | 0.475 | 0 | 0.07 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro.atributo1 = BRICS  [confiança 0.47, testes 537, generalizada] | take(key Egypt) | 0.475 | 0 | 0.08 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = India  [confiança 0.45, testes 526, nova] | take(key India) | 0.449 | 0 | 0.097 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe BRICS) | 0.972 | 1 | 0.018 |

## Tarefa 21 (open:safe), passo 2
- Sem a memória, a rede faria: **unlock(safe BRICS, key India)**
- Com a memória, fez: **unlock(safe BRICS, key Egypt)**; aproximou da solução: sim
- Abertura da memória (g): 0.838; atenção na entrada nula: 0.014

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.80, testes 683, generalizada] | unlock(safe BRICS, key United Kingdom) | 0.795 | 0 | 0.029 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.80, testes 683, generalizada] | unlock(safe BRICS, key Egypt) | 0.795 | 0 | 0.031 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro.atributo1 = BRICS  [confiança 0.47, testes 537, generalizada] | take(key India) | 0.475 | 0 | 0.078 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = India  [confiança 0.45, testes 526, nova] | take(key India) | 0.449 | 0 | 0.109 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe BRICS) | 0.972 | 1 | 0.014 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.96, testes 71, generalizada] | unlock(safe BRICS, key United Kingdom) | 0.957 | 1 | 0.085 |

## Tarefa 23 (open:safe), passo 1
- Sem a memória, a rede faria: **unlock(key Brazil)**
- Com a memória, fez: **take(key Brazil)**; aproximou da solução: sim
- Abertura da memória (g): 0.899; atenção na entrada nula: 0.018

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.80, testes 683, generalizada] | unlock(safe G20, key United Arab Emirates) | 0.795 | 0 | 0.041 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Brazil; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro.atributo1 = G20  [confiança 0.42, testes 14, revisada] | take(key Brazil) | 0.423 | 0 | 0.097 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe G20) | 0.972 | 1 | 0.017 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.96, testes 71, generalizada] | unlock(safe G20, key United Arab Emirates) | 0.957 | 1 | 0.085 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Spain  [confiança 0.88, testes 7, nova] | take(key Brazil) | 0.881 | 1 | 0.09 |
| act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:cabinet; alvo sem-marca ev:opened  [confiança 0.86, testes 2086, generalizada] | pull(cabinet Romania) | 0.864 | 1 | 0.012 |

## Tarefa 29 (open:safe), passo 2
- Sem a memória, a rede faria: **unlock(key Malta)**
- Com a memória, fez: **take(key Malta)**; aproximou da solução: sim
- Abertura da memória (g): 0.971; atenção na entrada nula: 0.011

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.84, testes 177, generalizada] | unlock(safe European Union, key Kingdom of Denmark) | 0.84 | 0 | 0.019 |
| act:turn(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:door; alvo.atributo1 = Bulgaria  [confiança 0.83, testes 4, nova] | turn(door Bulgaria) | 0.828 | 0 | 0.014 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Malta  [confiança 0.48, testes 9, nova] | take(key Malta) | 0.483 | 0 | 0.159 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe European Union) | 0.972 | 1 | 0.009 |
| act:turn(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:door  [confiança 0.97, testes 92, revisada] | turn(door Bulgaria) | 0.97 | 1 | 0.013 |
| act:unlock(alvo, parceiro) se alvo não foi revelado; alvo.atributo1 = European Union; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = France  [confiança 0.97, testes 54, revisada] | unlock(safe European Union, key Kingdom of Denmark) | 0.968 | 1 | 0.028 |

## Tarefa 35 (fetch:safe), passo 0
- Sem a memória, a rede faria: **take(key Austria)**
- Com a memória, fez: **take(key France)**; aproximou da solução: sim
- Abertura da memória (g): 0.323; atenção na entrada nula: 0.015

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = France; existe parceiro: parceiro.atributo0 = kind:safe  [confiança 0.22, testes 50, revisada] | take(key France) | 0.22 | 0 | 0.118 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = France  [confiança 0.21, testes 49, nova] | take(key France) | 0.209 | 0 | 0.092 |
| act:pull(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:drawer; alvo.atributo1 = Australia  [confiança 0.14, testes 12, nova] | pull(drawer Australia) | 0.141 | 0 | 0.077 |
| act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:drawer; alvo sem-marca ev:opened  [confiança 0.97, testes 1703, generalizada] | pull(drawer Australia) | 0.972 | 1 | 0.054 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe G7) | 0.972 | 1 | 0.018 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = United Kingdom; existe parceiro: parceiro.atributo1 = G7  [confiança 0.96, testes 48, revisada] | take(key France) | 0.964 | 1 | 0.082 |

## Tarefa 38 (fetch:safe), passo 1
- Sem a memória, a rede faria: **lift(key India)**
- Com a memória, fez: **take(key India)**; aproximou da solução: sim
- Abertura da memória (g): 0.91; atenção na entrada nula: 0.001

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro.atributo1 = BRICS  [confiança 0.47, testes 537, generalizada] | take(key Turkey) | 0.475 | 0 | 0.031 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro.atributo1 = BRICS  [confiança 0.47, testes 537, generalizada] | take(key India) | 0.475 | 0 | 0.05 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = India  [confiança 0.45, testes 526, nova] | take(key India) | 0.449 | 0 | 0.233 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe BRICS) | 0.972 | 1 | 0.001 |
| act:take(alvo) se alvo.atributo0 = kind:key; alvo.atributo1 = Egypt; existe parceiro: parceiro.atributo1 = BRICS  [confiança 0.90, testes 237, generalizada] | take(key Turkey) | 0.897 | 1 | 0.031 |
| act:take(alvo) se alvo.atributo0 = kind:key; alvo.atributo1 = Egypt; existe parceiro: parceiro.atributo1 = BRICS  [confiança 0.90, testes 237, generalizada] | take(key India) | 0.897 | 1 | 0.051 |

## Tarefa 40 (fetch:safe), passo 1
- Sem a memória, a rede faria: **unlock(key United States)**
- Com a memória, fez: **take(key United States)**; aproximou da solução: não
- Abertura da memória (g): 0.875; atenção na entrada nula: 0.022

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = United States  [confiança 0.80, testes 3, nova] | take(key United States) | 0.796 | 0 | 0.147 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = Schengen Area; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.38, testes 87, generalizada] | unlock(safe Schengen Area, key Lithuania) | 0.385 | 0 | 0.056 |
| act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:drawer; alvo sem-marca ev:opened  [confiança 0.97, testes 1703, generalizada] | pull(drawer Portugal) | 0.972 | 1 | 0.032 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe Schengen Area) | 0.972 | 1 | 0.026 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = Schengen Area; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = Poland  [confiança 0.97, testes 49, revisada] | unlock(safe Schengen Area, key Lithuania) | 0.967 | 1 | 0.069 |
| act:pull(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:drawer; alvo.atributo1 = Poland; existe parceiro: parceiro.atributo1 = Lithuania  [confiança 0.97, testes 27, revisada] | pull(drawer Portugal) | 0.966 | 1 | 0.025 |

## Tarefa 40 (fetch:safe), passo 5
- Sem a memória, a rede faria: **unlock(safe Schengen Area, key Lithuania)**
- Com a memória, fez: **unlock(safe Schengen Area, key United States)**; aproximou da solução: não
- Abertura da memória (g): 0.936; atenção na entrada nula: 0.167

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:drawer; alvo sem-marca ev:opened  [confiança 0.97, testes 1703, generalizada] | pull(drawer Portugal) | 0.972 | 1 | 0.053 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe Schengen Area) | 0.972 | 1 | 0.145 |
| act:pull(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:drawer; alvo.atributo1 = Poland; existe parceiro: parceiro.atributo1 = Lithuania  [confiança 0.97, testes 27, revisada] | pull(drawer Portugal) | 0.966 | 1 | 0.114 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = G7; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = United States  [confiança 0.96, testes 34, revisada] | unlock(safe Schengen Area, key United States) | 0.958 | 1 | 0.026 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = Schengen Area; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = Luxembourg  [confiança 0.96, testes 32, nova] | unlock(safe Schengen Area, key Lithuania) | 0.956 | 1 | 0.026 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = Schengen Area; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = Luxembourg  [confiança 0.96, testes 32, nova] | unlock(safe Schengen Area, key United States) | 0.956 | 1 | 0.026 |

## Tarefa 43 (fetch:safe), passo 2
- Sem a memória, a rede faria: **unlock(key Canada)**
- Com a memória, fez: **take(key Canada)**; aproximou da solução: sim
- Abertura da memória (g): 0.937; atenção na entrada nula: 0.039

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Canada  [confiança 0.52, testes 23, nova] | take(key Canada) | 0.518 | 0 | 0.137 |
| act:pull(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:drawer; alvo.atributo1 = Russia  [confiança 0.27, testes 30, nova] | pull(drawer Russia) | 0.27 | 0 | 0.066 |
| act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:drawer; alvo sem-marca ev:opened  [confiança 0.97, testes 1703, generalizada] | pull(drawer Russia) | 0.972 | 1 | 0.069 |
| act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:drawer; alvo sem-marca ev:opened  [confiança 0.97, testes 1703, generalizada] | pull(drawer Belgium) | 0.972 | 1 | 0.051 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe NATO) | 0.972 | 1 | 0.052 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = NATO; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.95, testes 29, generalizada] | unlock(safe NATO, key Pakistan) | 0.954 | 1 | 0.036 |

## Tarefa 46 (fetch:safe), passo 0
- Sem a memória, a rede faria: **take(key Germany)**
- Com a memória, fez: **take(key Russia)**; aproximou da solução: sim
- Abertura da memória (g): 0.156; atenção na entrada nula: 0.019

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Germany; alvo sem-marca ev:opened  [confiança 0.47, testes 118, nova] | take(key Germany) | 0.473 | 0 | 0.079 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Russia  [confiança 0.45, testes 109, nova] | take(key Russia) | 0.452 | 0 | 0.088 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Germany; existe parceiro: parceiro.atributo0 = kind:safe  [confiança 0.45, testes 225, generalizada] | take(key Germany) | 0.451 | 0 | 0.109 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe Shanghai Cooperation Organisation) | 0.972 | 1 | 0.021 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Pakistan; existe parceiro: parceiro.atributo1 = Shanghai Cooperation Organisation  [confiança 0.97, testes 122, revisada] | take(key Russia) | 0.971 | 1 | 0.057 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Pakistan; existe parceiro: parceiro.atributo1 = Shanghai Cooperation Organisation  [confiança 0.97, testes 122, revisada] | take(key Germany) | 0.971 | 1 | 0.07 |

## Tarefa 46 (fetch:safe), passo 1
- Sem a memória, a rede faria: **unlock(key Germany)**
- Com a memória, fez: **take(key Germany)**; aproximou da solução: não
- Abertura da memória (g): 0.844; atenção na entrada nula: 0.024

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Germany; alvo sem-marca ev:opened  [confiança 0.47, testes 118, nova] | take(key Germany) | 0.473 | 0 | 0.074 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Germany; existe parceiro: parceiro.atributo0 = kind:safe  [confiança 0.45, testes 225, generalizada] | take(key Germany) | 0.451 | 0 | 0.089 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe Shanghai Cooperation Organisation) | 0.972 | 1 | 0.026 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Pakistan; existe parceiro: parceiro.atributo1 = Shanghai Cooperation Organisation  [confiança 0.97, testes 122, revisada] | take(key Germany) | 0.971 | 1 | 0.086 |
| act:take(alvo) se alvo não foi revelado; alvo.atributo0 = kind:key; alvo.atributo1 = Germany; alvo última = act:turn -> ev:fail  [confiança 0.97, testes 58, nova] | take(key Germany) | 0.966 | 1 | 0.088 |
| act:take(alvo) se alvo.atributo0 = kind:key; alvo.atributo1 = People's Republic of China; existe parceiro: parceiro.atributo1 = Shanghai Cooperation Organisation  [confiança 0.96, testes 141, generalizada] | take(key Germany) | 0.964 | 1 | 0.083 |

## Tarefa 47 (fetch:safe), passo 1
- Sem a memória, a rede faria: **unlock(key Malta)**
- Com a memória, fez: **take(key Portugal)**; aproximou da solução: não
- Abertura da memória (g): 0.863; atenção na entrada nula: 0.02

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Portugal  [confiança 0.83, testes 4, nova] | take(key Portugal) | 0.828 | 0 | 0.086 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Malta  [confiança 0.48, testes 9, nova] | take(key Malta) | 0.483 | 0 | 0.111 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = Commonwealth of Nations  [confiança 0.46, testes 1507, generalizada] | take(key Portugal) | 0.463 | 0 | 0.096 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = Commonwealth of Nations  [confiança 0.46, testes 1507, generalizada] | take(key Malta) | 0.463 | 0 | 0.111 |
| act:lift(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:box; alvo.atributo1 = Finland  [confiança 0.40, testes 3, nova] | lift(box Finland) | 0.395 | 0 | 0.024 |
| act:lift(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:box; alvo.atributo1 = India  [confiança 0.28, testes 17, nova] | lift(box India) | 0.276 | 0 | 0.048 |

## Tarefa 47 (fetch:safe), passo 2
- Sem a memória, a rede faria: **unlock(safe Commonwealth of Nations, key Portugal)**
- Com a memória, fez: **unlock(safe Commonwealth of Nations, key France)**; aproximou da solução: não
- Abertura da memória (g): 0.93; atenção na entrada nula: 0.013

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Malta  [confiança 0.48, testes 9, nova] | take(key Malta) | 0.483 | 0 | 0.136 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = Commonwealth of Nations  [confiança 0.46, testes 1507, generalizada] | take(key Malta) | 0.463 | 0 | 0.147 |
| act:lift(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:box; alvo.atributo1 = Finland  [confiança 0.40, testes 3, nova] | lift(box Finland) | 0.395 | 0 | 0.027 |
| act:lift(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:box; alvo.atributo1 = India  [confiança 0.28, testes 17, nova] | lift(box India) | 0.276 | 0 | 0.053 |
| act:lift(alvo) se alvo não foi revelado; alvo.atributo0 = kind:box  [confiança 0.97, testes 1580, generalizada] | lift(box Finland) | 0.972 | 1 | 0.035 |
| act:lift(alvo) se alvo não foi revelado; alvo.atributo0 = kind:box  [confiança 0.97, testes 1580, generalizada] | lift(box India) | 0.972 | 1 | 0.062 |

## Tarefa 47 (fetch:safe), passo 3
- Sem a memória, a rede faria: **unlock(key Malta)**
- Com a memória, fez: **take(key Malta)**; aproximou da solução: sim
- Abertura da memória (g): 0.689; atenção na entrada nula: 0.014

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Malta  [confiança 0.48, testes 9, nova] | take(key Malta) | 0.483 | 0 | 0.286 |
| act:lift(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:box; alvo.atributo1 = Finland  [confiança 0.40, testes 3, nova] | lift(box Finland) | 0.395 | 0 | 0.018 |
| act:lift(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:box; alvo.atributo1 = India  [confiança 0.28, testes 17, nova] | lift(box India) | 0.276 | 0 | 0.078 |
| act:lift(alvo) se alvo não foi revelado; alvo.atributo0 = kind:box  [confiança 0.97, testes 1580, generalizada] | lift(box Finland) | 0.972 | 1 | 0.031 |
| act:lift(alvo) se alvo não foi revelado; alvo.atributo0 = kind:box  [confiança 0.97, testes 1580, generalizada] | lift(box India) | 0.972 | 1 | 0.135 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe Commonwealth of Nations) | 0.972 | 1 | 0.016 |

## Tarefa 48 (fetch:safe), passo 3
- Sem a memória, a rede faria: **unlock(safe G20, key Brazil)**
- Com a memória, fez: **unlock(safe G20, key Egypt)**; aproximou da solução: não
- Abertura da memória (g): 0.946; atenção na entrada nula: 0.02

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = G20; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.85, testes 13, generalizada] | unlock(safe G20, key Egypt) | 0.847 | 0 | 0.059 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = G20; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.85, testes 13, generalizada] | unlock(safe G20, key Brazil) | 0.847 | 0 | 0.096 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe G20) | 0.972 | 1 | 0.022 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = Arab League; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = Egypt  [confiança 0.96, testes 34, nova] | unlock(safe G20, key Egypt) | 0.957 | 1 | 0.078 |
| act:unlock(alvo, parceiro) se alvo sem ação anterior; alvo.atributo1 = BRICS; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = Egypt  [confiança 0.94, testes 17, generalizada] | unlock(cabinet Turkey, key Egypt) | 0.937 | 1 | 0.086 |
| act:unlock(alvo, parceiro) se alvo não foi revelado; alvo.atributo0 = kind:cabinet; alvo.atributo1 = BRICS; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = Brazil  [confiança 0.92, testes 42, generalizada] | unlock(cabinet Turkey, key Brazil) | 0.922 | 1 | 0.084 |

## Tarefa 52 (fetch:safe), passo 3
- Sem a memória, a rede faria: **unlock(safe Greece, key Malta)**
- Com a memória, fez: **unlock(safe European Union, key Malta)**; aproximou da solução: sim
- Abertura da memória (g): 0.934; atenção na entrada nula: 0.018

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:pull(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:drawer; alvo.atributo1 = Luxembourg  [confiança 0.67, testes 1, nova] | pull(drawer Luxembourg) | 0.667 | 0 | 0.047 |
| act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:drawer; alvo sem-marca ev:opened  [confiança 0.97, testes 1703, generalizada] | pull(drawer Luxembourg) | 0.972 | 1 | 0.047 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe European Union) | 0.972 | 1 | 0.023 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe Greece) | 0.972 | 1 | 0.019 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = European Union; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = Hungary  [confiança 0.96, testes 31, nova] | unlock(safe European Union, key Pakistan) | 0.955 | 1 | 0.084 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = European Union; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = Hungary  [confiança 0.96, testes 31, nova] | unlock(safe European Union, key Malta) | 0.955 | 1 | 0.097 |

## Tarefa 54 (fetch:safe), passo 0
- Sem a memória, a rede faria: **take(key Canada)**
- Com a memória, fez: **take(key India)**; aproximou da solução: sim
- Abertura da memória (g): 0.141; atenção na entrada nula: 0.006

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:turn(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:door; alvo.atributo1 = Pakistan; existe parceiro: parceiro.atributo0 = kind:safe  [confiança 0.85, testes 5, revisada] | turn(door Pakistan) | 0.851 | 0 | 0.077 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Canada  [confiança 0.52, testes 23, nova] | take(key Canada) | 0.518 | 0 | 0.053 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro.atributo1 = BRICS  [confiança 0.47, testes 537, generalizada] | take(key India) | 0.475 | 0 | 0.028 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; existe parceiro: parceiro.atributo0 = kind:safe; existe parceiro: parceiro.atributo1 = BRICS  [confiança 0.47, testes 537, generalizada] | take(key Canada) | 0.475 | 0 | 0.043 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = India  [confiança 0.45, testes 526, nova] | take(key India) | 0.449 | 0 | 0.043 |
| act:turn(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:door; alvo.atributo1 = Pakistan  [confiança 0.45, testes 16, nova] | turn(door Pakistan) | 0.448 | 0 | 0.053 |

## Tarefa 56 (fetch:safe), passo 1
- Sem a memória, a rede faria: **unlock(cabinet Saudi Arabia, key Canada)**
- Com a memória, fez: **unlock(safe NATO, key Canada)**; aproximou da solução: sim
- Abertura da memória (g): 0.866; atenção na entrada nula: 0.027

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = NATO; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.82, testes 359, generalizada] | unlock(safe NATO, key Canada) | 0.823 | 0 | 0.08 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Malta  [confiança 0.48, testes 9, nova] | take(key Malta) | 0.483 | 0 | 0.125 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe NATO) | 0.972 | 1 | 0.026 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe Spain) | 0.972 | 1 | 0.027 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = NATO; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.95, testes 29, generalizada] | unlock(safe NATO, key Canada) | 0.954 | 1 | 0.09 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = NATO; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = Greece  [confiança 0.94, testes 74, generalizada] | unlock(safe NATO, key Canada) | 0.941 | 1 | 0.082 |

## Tarefa 56 (fetch:safe), passo 4
- Sem a memória, a rede faria: **unlock(cabinet Saudi Arabia, key Canada)**
- Com a memória, fez: **unlock(safe NATO, key Canada)**; aproximou da solução: sim
- Abertura da memória (g): 0.938; atenção na entrada nula: 0.016

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Malta  [confiança 0.48, testes 9, nova] | take(key Malta) | 0.483 | 0 | 0.139 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe NATO) | 0.972 | 1 | 0.013 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe Spain) | 0.972 | 1 | 0.006 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = NATO; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.95, testes 29, generalizada] | unlock(safe NATO, key Canada) | 0.954 | 1 | 0.071 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = NATO; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = France  [confiança 0.95, testes 24, nova] | unlock(safe NATO, key Canada) | 0.948 | 1 | 0.06 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = NATO; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = Greece  [confiança 0.94, testes 74, generalizada] | unlock(safe NATO, key Canada) | 0.941 | 1 | 0.077 |

## Tarefa 56 (fetch:safe), passo 6
- Sem a memória, a rede faria: **unlock(cabinet Saudi Arabia, key Canada)**
- Com a memória, fez: **unlock(safe NATO, key Canada)**; aproximou da solução: não
- Abertura da memória (g): 0.966; atenção na entrada nula: 0.012

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe NATO) | 0.972 | 0 | 0.011 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Malta  [confiança 0.48, testes 9, nova] | take(key Malta) | 0.483 | 0 | 0.23 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe Spain) | 0.972 | 1 | 0.005 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.96, testes 71, generalizada] | unlock(safe Spain, key Canada) | 0.957 | 1 | 0.095 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = NATO; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.95, testes 29, generalizada] | unlock(safe NATO, key Canada) | 0.954 | 1 | 0.081 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = NATO; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.95, testes 29, generalizada] | unlock(safe Spain, key Canada) | 0.954 | 1 | 0.04 |

## Tarefa 56 (fetch:safe), passo 7
- Sem a memória, a rede faria: **unlock(cabinet Saudi Arabia, key Canada)**
- Com a memória, fez: **unlock(safe NATO, key Canada)**; aproximou da solução: não
- Abertura da memória (g): 0.965; atenção na entrada nula: 0.01

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Malta  [confiança 0.48, testes 9, nova] | take(key Malta) | 0.483 | 0 | 0.223 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe NATO) | 0.972 | 1 | 0.009 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe Spain) | 0.972 | 1 | 0.005 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.96, testes 71, generalizada] | unlock(safe Spain, key Canada) | 0.957 | 1 | 0.08 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = NATO; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.95, testes 29, generalizada] | unlock(safe NATO, key Canada) | 0.954 | 1 | 0.066 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = NATO; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro sem-marca ev:opened  [confiança 0.95, testes 29, generalizada] | unlock(safe Spain, key Canada) | 0.954 | 1 | 0.033 |

## Tarefa 57 (fetch:safe), passo 3
- Sem a memória, a rede faria: **unlock(cabinet G7, key India)**
- Com a memória, fez: **unlock(safe BRICS, key India)**; aproximou da solução: sim
- Abertura da memória (g): 0.775; atenção na entrada nula: 0.084

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = BRICS; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = India  [confiança 0.85, testes 5, nova] | unlock(safe BRICS, key India) | 0.851 | 0 | 0.01 |
| act:lift(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:box; alvo.atributo1 = Luxembourg  [confiança 0.26, testes 107, nova] | lift(box Luxembourg) | 0.265 | 0 | 0.275 |
| act:lift(alvo) se alvo não foi revelado; alvo.atributo0 = kind:box  [confiança 0.97, testes 1580, generalizada] | lift(box Luxembourg) | 0.972 | 1 | 0.115 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe BRICS) | 0.972 | 1 | 0.056 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = BRICS; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = South Africa  [confiança 0.96, testes 41, nova] | unlock(safe BRICS, key India) | 0.961 | 1 | 0.014 |
| act:unlock(alvo, parceiro) se alvo.atributo0 = kind:safe; alvo.atributo1 = BRICS; existe parceiro: parceiro.atributo0 = kind:key; existe parceiro: parceiro.atributo1 = Russia  [confiança 0.96, testes 33, nova] | unlock(safe BRICS, key India) | 0.957 | 1 | 0.01 |

## Tarefa 58 (fetch:safe), passo 1
- Sem a memória, a rede faria: **unlock(key Sweden)**
- Com a memória, fez: **take(key France)**; aproximou da solução: sim
- Abertura da memória (g): 0.877; atenção na entrada nula: 0.007

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Sweden  [confiança 0.39, testes 32, nova] | take(key Sweden) | 0.387 | 0 | 0.05 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = France; existe parceiro: parceiro.atributo0 = kind:safe  [confiança 0.22, testes 50, revisada] | take(key France) | 0.22 | 0 | 0.156 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = France  [confiança 0.21, testes 49, nova] | take(key France) | 0.209 | 0 | 0.109 |
| act:turn(alvo) se alvo.atributo0 = kind:safe; alvo sem-marca ev:opened  [confiança 0.97, testes 5443, generalizada] | turn(safe G7) | 0.972 | 1 | 0.009 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = United Kingdom; existe parceiro: parceiro.atributo1 = G7  [confiança 0.96, testes 48, revisada] | take(key Sweden) | 0.964 | 1 | 0.05 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = United Kingdom; existe parceiro: parceiro.atributo1 = G7  [confiança 0.96, testes 48, revisada] | take(key France) | 0.964 | 1 | 0.086 |

## Tarefa 61 (open:cabinet), passo 0
- Sem a memória, a rede faria: **take(key Iceland)**
- Com a memória, fez: **take(key Pakistan)**; aproximou da solução: não
- Abertura da memória (g): 0.287; atenção na entrada nula: 0.004

| Regra na memória | Propõe | Confiança | Condições a menos | Atenção |
|---|---|---|---|---|
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Pakistan; existe parceiro: parceiro.atributo1 = Shanghai Cooperation Organisation  [confiança 0.97, testes 122, revisada] | take(key Pakistan) | 0.971 | 1 | 0.05 |
| act:take(alvo) se alvo não foi revelado; alvo.atributo0 = kind:key; alvo.atributo1 = Pakistan; alvo última = act:lift -> ev:fail  [confiança 0.96, testes 34, nova] | take(key Pakistan) | 0.957 | 1 | 0.218 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Spain  [confiança 0.88, testes 7, nova] | take(key Pakistan) | 0.881 | 1 | 0.041 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Spain  [confiança 0.88, testes 7, nova] | take(key Iceland) | 0.881 | 1 | 0.048 |
| act:pull(alvo) se alvo não foi revelado; alvo.atributo0 = kind:cabinet; alvo sem-marca ev:opened  [confiança 0.86, testes 2086, generalizada] | pull(cabinet NATO) | 0.864 | 1 | 0.008 |
| act:take(alvo) se alvo sem ação anterior; alvo.atributo0 = kind:key; alvo.atributo1 = Greece; existe parceiro: parceiro marca ev:goal_open  [confiança 0.85, testes 4, revisada] | take(key Pakistan) | 0.849 | 1 | 0.101 |

