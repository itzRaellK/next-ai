# Diagnóstico das revisões que antecedem perdas de competência

Data: 22/10/2026. Estado: **concluído** (decisão 024). Diagnóstico exploratório, sem correção proposta nem implementada.

Ferramenta: [diagnose_revisions.py](../../scripts/diagnose_revisions.py), com a configuração B da [MMN](memoria-morfogenica.md) (só registro). Registros em [experiments/v2/diagnostics/revisoes/](../../experiments/v2/diagnostics/revisoes/). PC do trabalho, commit `550f84d` mais o script, sementes 0 a 4, protocolo registrado (4.000 experiências, mudança de regra `door-push`).

## Pergunta e método

A retenção do motor variou de 0,51 a 0,95 entre sementes na [comparação do plano 08](../attack-plans/08-memoria-morfogenica.md#22102026--etapa-6-comparação). A retenção é medida assim: depois do treino, a porta passa a abrir com girar → empurrar (antes, girar → puxar); o motor recebe demonstrações de portas até dominá-las, e então mede-se o acerto nas famílias **sem porta**, que não mudaram.

Para cada semente, o script:

1. refaz o treino e a fase de mudança de regra pelo mesmo caminho do protocolo. A retenção refeita bate com a do registro nas 5 sementes, o que confere a fidelidade;
2. mede a retenção **antes** da fase, no ponto salvo depois do treino;
3. lista as linhagens de regras que mudaram na fase e classifica, pela proveniência de B, em que objetos cada regra acertava antes e em que objetos foi contradita durante a fase;
4. **intervém:** a partir do estado final, desfaz a mudança de uma única linhagem (volta à versão de antes da fase, ou remove a regra criada nela) e mede de novo a retenção e o acerto nas portas. Uma diferença grande aponta causa, não só coincidência no tempo.

O script traduz IDs em nomes só para o relatório; o motor continua sem acesso a eles.

## Resultado geral

| Semente | Retenção antes da fase | Depois | Efeito da fase | Linhagens alteradas | Desfazer a fase inteira |
|---|---|---|---|---|---|
| 0 | 0,82 | 0,89 | +0,07 | 4 | retenção 0,82, portas 0,00 |
| 1 | 0,82 | **0,70** | **−0,12** | 7 | 0,82 · 0,00 |
| 2 | 0,85 | 0,95 | +0,10 | 7 | 0,85 · 0,00 |
| 3 | 0,90 | 0,90 | 0,00 | 5 | 0,90 · 0,00 |
| 4 | 1,00 | **0,51** | **−0,49** | 14 | 1,00 · 0,00 |

**A variação de retenção tem duas origens diferentes.**

- **O ponto de partida já varia** (0,82 a 1,00): o treino termina com competência diferente nas famílias sem porta. Isso é a instabilidade do treino, não esquecimento.
- **A fase causa perda só em 2 de 5 sementes** (1 e 4). Nas sementes 0 e 2, a fase até **melhorou** a retenção: algumas revisões feitas durante ela beneficiaram outras famílias. Por exemplo, na semente 2, desfazer a nova versão da regra de destrancar (linhagem 22) tira 0,27 da retenção.

## Mecanismo 1 — refutação por competição (a causa das duas perdas grandes)

**Exemplo rastreável, semente 4, linhagem 3379:**

- Antes da fase: *levantar(alvo) se o alvo é uma caixa, não foi revelado e não está aberto nem seguro*. Confiança 0,52 depois de 215 testes. Os 64 acertos guardados eram todos com caixas.
- Na fase: 37 contradições, das quais 32 em cenas em que o professor agiu sobre uma **porta**. A regra se aplicava a uma caixa de distração presente na cena, o professor fazia outra coisa, e o motor contou isso como erro da regra.
- Resultado: a confiança caiu abaixo de 0,2 e a regra foi **refutada**, vindo para o arquivo. Como a fase só tem tarefas de porta, ela não teve nenhuma chance de ser confirmada.
- **Intervenção:** devolver só essa regra recupera **+0,27** de retenção, com efeito de −0,01 nas portas.

Mesmo padrão nas outras perdas:

| Semente | Linhagem | Regra antes da fase | Confiança antes | Acertos antes | Contradições na fase | Desfazer: retenção · portas |
|---|---|---|---|---|---|---|
| 1 | 3088 | levantar caixa | 0,46 | 56 com caixas | 27 de 31 em cenas de porta | **+0,25** · 0,00 |
| 4 | 3379 | levantar caixa | 0,52 | 64 com caixas | 32 de 37 em cenas de porta | **+0,27** · −0,01 |
| 4 | 3350 | puxar gaveta | 0,34 | 19 com gavetas | 18 de 24 em cenas de porta | **+0,13** · 0,00 |

**Leitura:**

- A face experimental não distingue "a regra está errada" de "outra ação tinha prioridade nesta cena". Quem paga são as regras sem condição que diga quando é a vez delas.
- A confiança baixa antes da fase (0,34 a 0,52, para regras que acertam seu objeto) mostra que a ambiguidade já existia no treino. Ali, os casos das próprias famílias compensavam os erros. Uma fase concentrada em um tipo de tarefa remove essa compensação, e o decaimento das evidências antigas acelera a queda.
- Na semente 2, uma regra parecida (linhagem 1004, levantar caixa) também foi refutada sem efeito na retenção, porque outra regra cobria o caso. A refutação só vira esquecimento quando a regra refutada não tem substituta.

## Mecanismo 2 — refutação em vez de restrição (mudança real do mundo)

**Exemplo rastreável, semente 4, linhagem 20:**

- Antes da fase: *puxar(alvo) se a última ação sobre ele foi girar com sucesso*, sem dizer o tipo do objeto. Confiança 0,94; acertava com cofres (10) e com portas (8).
- Na fase, a porta muda de verdade: 63 contradições, todas em portas. A regra foi refutada inteira, e o conhecimento sobre cofres saiu junto.
- **Intervenção:** devolvê-la recupera +0,08 de retenção, mas derruba o acerto nas portas de 1,00 para 0,14. Aqui existe um conflito real entre estabilidade e plasticidade. O resultado desejável seria **restringir** a regra aos cofres, e o motor não conseguiu.
- Causa provável no código, sem intervenção específica que a confirme: a revisão exige que a nova versão continue valendo nos últimos acertos da regra. Esses acertos incluem portas, que agora estão erradas, então nenhuma condição separa os casos, e sobra só a refutação.

## As três perguntas da decisão 024

1. **Quando o motor esquece, o que muda?** Nas duas perdas grandes, não foi uma revisão que retirou condições: foi a **refutação** de regras específicas (caixa, gaveta) por contradições vindas de cenas de outro objeto. As linhagens, as evidências por objeto e a intervenção identificam a regra exata em cada caso.
2. **Uma generalização apagou conhecimento?** Nestas 5 sementes, nenhuma absorção durante a fase teve efeito mensurável quando desfeita (por exemplo, a linhagem 3206 na semente 4: 0,00). As regras refutadas eram, em geral, de origem "generalizada", mas o dano veio da refutação, não da absorção. Não há caso rastreável de generalização nociva aqui.
3. **O motor distingue contradição real de mudança do ambiente?** **Não.** Contradições de competição (caixa de distração numa cena de porta) e contradições reais (a porta passou a exigir empurrar) recebem o mesmo tratamento. No segundo caso, ele também não consegue restringir a regra à parte que continua válida (mecanismo 2).

## Limitações

- 5 sementes, uma mudança de regra (`door-push`), conjunto externo de desenvolvimento, PC do trabalho.
- As intervenções desfazem uma linhagem por vez; efeitos que só aparecem em combinação não foram medidos, e somar os efeitos individuais não dá o efeito total.
- A classificação por objeto usa os 64 episódios mais recentes por regra que ainda estavam na memória episódica; os mais antigos só existem como contagem.
- A origem da variação **antes** da fase (0,82 a 1,00) não foi diagnosticada. É plausível que o mecanismo 1 também atue no treino, mas isso não foi testado.
- Nenhuma correção foi desenvolvida (decisão 024). Os mecanismos indicam o que uma futura proposta precisaria resolver: separar prioridade de erro na evidência e permitir restringir uma regra em vez de refutá-la. Isso é registro, não plano.
