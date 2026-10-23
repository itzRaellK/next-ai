# Diagnóstico do ensaio no mundo com dados reais (v3-taxonomia)

Data: 23/10/2026. Estado: diagnóstico exploratório, com 1 semente; nada foi alterado nos aprendizes. Ensaio e regra no [plano 09](../attack-plans/09-mundo-fora-do-padrao.md). Registros em [experiments/v3-taxonomia/runs/h1-trabalho/](../../experiments/v3-taxonomia/runs/h1-trabalho/).

## Pergunta

No v3-taxonomia, a chave abre a fechadura se o conceito da chave **é um tipo** do conceito da fechadura, numa taxonomia real de animais (Wikidata). O grupo `new_pattern` usa 26 pares que nunca aparecem no treino e só decorrem dele por transitividade. A pergunta é **como** cada aprendiz dominou essas famílias: deduzindo, decorando os pares nas demonstrações da fase de poucos exemplos, ou por atalho.

## Achado 1 — 6 das 15 famílias do grupo não usam a relação

Seis famílias de `new_pattern` (abrir ou pegar algo de porta, gaveta e caixa) **não têm chave**, e todos os aprendizes as dominam sem demonstração. Só as outras 9 testam a relação. O mesmo acontecia no v2: lá, a referência dominava as 6 famílias sem chave e falhava nas com chave (plano 04, 20/10/2026). A regra registrada (P2) conta as 15 e não muda; a leitura abaixo separa as 9 com chave.

## Achado 2 — o motor isolado não deduziu nenhum par novo

Famílias com chave do grupo de pares novos (9):

| Aprendiz | Dominadas | Sem nenhuma demonstração (E90 = 0) | Acerto antes de qualquer demonstração |
|---|---|---|---|
| Transformer | 6 | 2 | 0,58–0,96 |
| Transformer com memória | 5 | 3 | 0,68–0,94 |
| Motor isolado | 4, **todas só com 64 demonstrações** | **0** | 0,38–0,70 |
| **Motor acoplado** | **8** | **6** | 0,74–0,98 |

O motor isolado só dominou pares novos depois de vê-los dezenas de vezes na fase de poucos exemplos: decorou, não deduziu. O acerto dele antes das demonstrações (0,38 a 0,70) é compatível com escolher a chave quase ao acaso nas tarefas com chave errada, que são cerca de 57%.

## Achado 3 — por quê: as regras do motor viraram pares decorados

| | v2 (igualdade) | v3-taxonomia |
|---|---|---|
| Regras na biblioteca ao fim | 79 | **702** |
| Regras de destrancar entre as 40 mais confiáveis | 2 | 22 |
| Forma da regra de destrancar | uma geral: "atributo 1 do alvo = atributo 1 do parceiro" | uma por par e por tipo de recipiente |
| Tempo da execução | ~2 min | ~17 min |

Exemplos reais, traduzidos só para leitura:

- *destrancar(alvo, parceiro) se o alvo é um **armário** com fechadura **Mammalia** e existe uma chave **Carnivora*** (confiança 0,98);
- *destrancar(alvo, parceiro) se o alvo é um **cofre** com fechadura **Rodentia** e existe uma chave **Muridae*** (0,97).

A linguagem do motor só tem igualdade e constantes. Sem igualdade útil, ele guarda cada par como constantes e, ainda por cima, **preso ao tipo de recipiente**. Daí:

- **sem dedução:** um par novo não casa com nenhuma regra;
- **sem transferência entre recipientes:** o que vale para o armário não vale para o cofre;
- **fracasso no baú** (1 de 4, contra 4 de 4 no v2): nenhuma regra cita o tipo "baú";
- **lentidão:** 9× mais regras para testar a cada decisão.

## Achado 4 — o motor acoplado deduziu, e a complementaridade aparece

O acoplado dominou 8 das 9 famílias com chave, 6 delas sem nenhuma demonstração, melhor que o Transformer sozinho (2 sem demonstração). No acoplado, o Transformer decide quando nenhuma regra confiável se aplica (confiança < 0,6), e é exatamente o caso dos pares novos. Também dominou as famílias de procedimento que o Transformer não domina: cadeias de 3 (5 de 6, contra 0 de 6) e combinações novas (3 de 3, contra 2 de 3).

**Hipótese (não medida):** as regras do motor cuidam do procedimento (que recipiente abrir, em que ordem, onde está a chave), e a rede cuida da relação que a linguagem do motor não expressa (qual chave serve). Confirmá-la exige registrar, nas tarefas de pares novos, **quem decidiu cada ação** (regra ou rede). Isso pede uma execução instrumentada do acoplado, de ~40 min.

## Achado 4b — medição: quem decide cada ação no acoplado (23/10/2026)

Execução instrumentada ([diagnose_coupled.py](../../scripts/diagnose_coupled.py), [registro](../../experiments/v3-taxonomia/diagnostics/acoplado-instrumentado-seed0.json)), autorizada pelo usuário e pelo revisor. O acoplado foi treinado de novo pelo caminho do protocolo (16.000 experiências, semente 0) e avaliado **sem nenhuma demonstração** das famílias reservadas (50 tarefas externas por família). A chamada à rede é interceptada por fora, sem mudar o comportamento. Uma ação é "certa" se aproxima o mundo da solução, segundo o planejador.

| Conjunto | Sucesso | Escolhas de chave decididas pela rede | Acerto dessas escolhas (rede · regras) | Procedimentos decididos pelas regras | Acerto dos procedimentos (regras · rede) |
|---|---|---|---|---|---|
| Pares novos com chave (450 tarefas) | 0,88 | **76%** | **0,51** · 0,71 | **82%** | **0,89** · 0,49 |
| Cadeias de 3 (300) | 0,83 | 54% | 0,26 · 0,85 | 76% | 0,92 · 0,54 |
| Treino (150) | 0,98 | 32% | 0,62 · 0,96 | 82% | 0,93 · 0,65 |

Leitura (sustenta, não prova; a contribuição causal exige ablação):

- **A divisão de trabalho aparece.** Nos pares novos, onde nenhuma regra decorada se aplica, a rede assumiu 3 de cada 4 escolhas de chave. As regras conduziram 82% dos procedimentos, com 89% de acerto.
- **A rede não deduz com precisão no primeiro gesto.** Só 51% das escolhas de chave dela aproximaram da solução. O sucesso de 0,88 vem em parte de tentar de novo: a avaliação permite até 2× os passos mínimos, e uma chave errada só gasta um passo antes de a seguinte ser tentada. A complementaridade, portanto, é "regras para o procedimento, rede para cobrir o que as regras não alcançam", e não "rede que deduz a hierarquia".
- **Nas cadeias de 3, a rede atrapalha quando escolhe a chave** (0,26). As regras acertam 0,85 das escolhas de chave que fazem, com os pares de treino que decoraram, e o conjunto ainda chega a 0,83 de sucesso.
- Limitações: 1 semente; o treino não é idêntico ao do ensaio (a GPU não é determinística); "certa" mede progresso, não separa a primeira tentativa das seguintes.

## Achado 5 — o Transformer deduz parte da hierarquia, mas não aprende procedimentos novos

O Transformer acertou 0,58 a 0,96 dos pares novos antes de qualquer demonstração, e dominou 2 sem demonstração. Aprendeu algo da hierarquia real só com a experiência. Mas continua sem dominar cadeias de 3 (0 de 6, acerto de 0,26 a 0,66) e o baú (acerto ≤ 0,16), como no v2.

## Outras observações

- **Retenção do motor isolado:** 0,79, contra 0,98 no v2 na mesma semente. Hipótese a verificar com o [diagnóstico de revisões](diagnostico-revisoes.md): a refutação por competição pesa mais quando há centenas de regras específicas. Não medido.
- **Memória consultável:** pior que o Transformer sem memória em quase tudo, e levou 89 de 90 min. Num ensaio com mais sementes, pode estourar o orçamento.
- **Supervisão** (correções do professor): Transformer 159 mil, memória 212 mil, motor 133 mil, acoplado 112 mil.

## Conclusões

1. **P2 apoiada** pela regra registrada: sem a primitiva de igualdade, o motor isolado não tem vantagem nos pares novos. O diagnóstico reforça isso: ele não deduziu nenhum par; só decorou.
2. **A vantagem do motor em procedimentos sobrevive** neste mundo (cadeias e combinações novas), porque não depende da relação entre chave e fechadura.
3. **O resultado mais interessante é o acoplado:** regras explícitas e rede se complementaram. A medição (achado 4b) mostra a divisão de trabalho: regras no procedimento, rede nas escolhas que as regras não alcançam, mas com acerto modesto no primeiro gesto.
4. **Implicação para a pesquisa:** o limite está na linguagem do motor. A regra que ele precisaria ("chave cujo conceito descende do da fechadura") exige uma relação que ele não sabe representar nem descobrir. É a pergunta que o usuário e o revisor colocaram para depois de H1: como descobrir novos tipos de relação.
5. **Implicação para H1:** o grupo `new_pattern` mistura 6 famílias sem chave. O relatório formal de H1 deve mostrar, além da regra registrada, que não muda, a leitura separada das famílias com chave.

## Limitações

1 semente; uma única taxonomia, com 33 conceitos; fechaduras e chaves sorteadas, com 57% de chaves erradas "quase certas"; PC do trabalho; conjunto externo de desenvolvimento.

## Próximas medições possíveis (decisão do usuário)

1. ~~Execução instrumentada do motor acoplado~~: feita (achado 4b).
2. Mais sementes no v3-taxonomia (~2,7 h cada), para saber se o padrão se mantém.
3. Diagnóstico de revisões no v3-taxonomia (~20 min): por que a retenção do motor caiu.
