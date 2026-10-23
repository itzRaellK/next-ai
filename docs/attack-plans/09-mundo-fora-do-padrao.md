# Plano de ataque 09 — Mundo fora do padrão

Data de criação: 23/10/2026.

Estado: **encerrado por enquanto em 23/10/2026** (orientação do revisor): v3-taxonomia ensaiado, diagnosticado e instrumentado; P2 apoiada. Sem primitiva de taxonomia nova; mais sementes, o v3-mapa e o diagnóstico de retenção ficam para depois de H1. Branch `research/mundo-v3`, a partir de `94486cf`. A linha de H1 (`research/morphogenic-memory`) não muda: o congelamento e a avaliação formal seguem nela. Desde a decisão 027, essas branches foram consolidadas na `research/ponte-neural`.

## Objetivo

Medir quanto da vantagem do motor de abstrações vem das primitivas que nós fornecemos. No mundo v2, uma chave abre a fechadura de **padrão igual**, e o motor traz pronta a relação de igualdade entre o alvo e um parceiro. O revisor e o usuário apontaram que parte da vantagem pode vir daí. Este plano cria mundos em que a regra escondida **não cabe** nessa linguagem e roda o mesmo ensaio.

## Por que

Se a vantagem desaparecer quando a relação muda, ela vem sobretudo das primitivas. Se persistir, o mecanismo de formar, testar e revisar regras ajuda além delas. As duas respostas orientam o próximo passo da pesquisa: como o aprendiz pode descobrir tipos de relação que ainda não sabe representar.

## Mundos planejados

| Mundo | Regra escondida | Por que sai do padrão | Estado |
|---|---|---|---|
| **v3-mapa** | A chave certa é a que aparece num **mapa** junto do padrão da fechadura: mapa (padrão da fechadura, padrão da chave). Chave e fechadura têm padrões diferentes, e há chaves erradas com mapas que apontam para outras fechaduras. | A relação envolve **três objetos** (fechadura, mapa e chave). O motor só relaciona o alvo com um parceiro, e nenhuma igualdade direta entre chave e fechadura vale. É uma relação "expressável por composição", o primeiro degrau sugerido pelo revisor. | Este plano |
| v3-ordem | Abre a chave cujo número é o seguinte ao da fechadura, com números observáveis (por exemplo, em unário), para a ordem ser descobrível. | Exige uma primitiva que o motor não tem (ordem), não só composição. | Proposta |
| **v3-taxonomia** | A chave abre a fechadura se o conceito da chave **é um tipo de** conceito da fechadura, numa taxonomia real de animais (Wikidata). | Relação hierárquica e transitiva, de dados que não desenhamos, que não aparece na cena e precisa ser aprendida com a experiência. | Aprovado pelo usuário em 23/10/2026; seção abaixo |

O mesmo vocabulário de eventos, ações e objetos é mantido, com um tipo novo (`kind:map`). Todos os aprendizes, o protocolo e a regra de decisão ficam como estão; o motor **não** é alterado (a linguagem fica congelada, decisão 026).

## Hipótese e regra de decisão (registradas antes de rodar)

**P1 — a vantagem do motor depende da sua primitiva de igualdade.** Previsão: no v3-mapa, o motor isolado perde a vantagem que tinha no v2.

Ensaio: 1 semente (0), os 4 aprendizes, 16.000 experiências, 90 min por execução, um por vez, PC do trabalho (~2 h). Medida principal: famílias reservadas dominadas (de 28), como no ensaio de H1.

- **P1 apoiada** se o motor isolado dominar no máximo tantas famílias reservadas quanto o Transformer sem memória.
- **P1 refutada** se o motor isolado dominar pelo menos o dobro de famílias do Transformer, e pelo menos 14.
- **Inconclusiva** no resto.
- O motor acoplado é relatado à parte: a rede pode compensar o que a linguagem do motor não expressa, e esse é um resultado de interesse por si.
- Com 1 semente, é um sinal de direção, não uma conclusão.

## Etapas

- [ ] **1.** Variante `v3-mapa` em [world.py](../../next_ai/abstraction/world.py), escolhida por `NEXT_AI_WORLD=v3-mapa`. Sem a variável, o mundo é o v2 de sempre, com resultados idênticos. Registros em `experiments/v3-mapa/`.
- [ ] **2.** Verificação: todas as tarefas têm solução; a chave de padrão igual nunca abre; só o par indicado pelo mapa abre; a tarefa gêmea (contrafactual) continua valendo; o v2 não mudou (testes e reprodução exata do motor).
- [ ] **3.** Ensaio rápido dos 4 aprendizes (protocolo reduzido) para conferir o funcionamento.
- [ ] **4.** Ensaio de 1 semente e registro do resultado contra a regra acima.

## Responsabilidades

| Quem | O quê |
|---|---|
| Agente | Implementar, verificar, rodar, registrar e explicar |
| Usuário | Escolher os próximos mundos e, para dados reais, a fonte e o recorte |

## v3-taxonomia: dados reais (aprovado pelo usuário em 23/10/2026)

Desenvolvido num worktree separado enquanto o ensaio do v3-mapa rodava; depois juntado na branch `research/mundo-v3` e o worktree removido.

- **Fonte:** Wikidata, domínio público (CC0). Consulta SPARQL em [consulta.rq](../../data/real/wikidata-taxonomia/consulta.rq), baixada em 23/10/2026: 16 espécies conhecidas de mamíferos e aves, com família, ordem e classe reais. Uma segunda consulta confirmou que, no Wikidata, Aves está dentro de Reptilia (classificação filogenética); a árvore respeita isso. Arquivo processado: [taxonomia-animais.json](../../data/real/taxonomia-animais.json), gerado por [build_taxonomy.py](../../scripts/build_taxonomy.py).
- **Árvore:** 33 conceitos (16 espécies, 8 famílias, 6 ordens, 3 classes) e 84 pares "X é um tipo de Y".
- **Regra escondida:** uma chave abre a fechadura se o conceito da chave descende do conceito da fechadura. Fechaduras usam conceitos com descendentes; as chaves erradas são, de preferência, "quase certas" (do ramo vizinho, como um canídeo numa fechadura de felídeo).
- **Divisão dos pares:** os 31 pares diretos (filho → pai) ficam todos no treino. Os 53 de distância ≥ 2 são sorteados, metade para o treino e metade **reservada**. O grupo `new_pattern` usa só os pares reservados: cada um decorre, por transitividade, de pares diretos vistos no treino, mas nunca apareceu. Os outros grupos (combinações, cadeias de 3, baú) usam os pares de treino e medem a transferência de procedimentos. `new_pairing` não tem significado aqui e é só relatado.
- **O que fica igual:** eventos, ações, objetos, protocolo, regra de decisão e o motor, cuja linguagem continua congelada. O vocabulário troca os 16 padrões pelos 33 conceitos (65 IDs).

**P2 — registrada antes de rodar.** A primitiva de igualdade não serve (chave e fechadura nunca têm o mesmo conceito), e o motor não tem como representar ancestralidade. A previsão é que ele só memorize pares e não infira os reservados.

- Medida principal: famílias dominadas no grupo `new_pattern` (pares por transitividade, de 15).
- **P2 apoiada** (a vantagem do motor depende das primitivas) se o motor isolado dominar no máximo tantas famílias de `new_pattern` quanto o Transformer sem memória.
- **P2 refutada** se dominar pelo menos o dobro, e pelo menos 8.
- **Inconclusiva** no resto.
- Também relatadas: as 28 famílias reservadas, os outros grupos e o motor acoplado. Ensaio de 1 semente, ~2 h, depois do v3-mapa; sinal de direção, não conclusão.

## 23/10/2026 — Ensaios

**v3-mapa:** interrompido a pedido do usuário, que priorizou o mundo com dados reais. Nenhum aprendiz tinha terminado; o motor ficou visivelmente mais lento (metade do treino em 16 min, contra 2 min para a execução inteira no v2).

**v3-taxonomia:** a primeira tentativa falhou no início, nos 4 aprendizes: 7 de 16.000 tarefas de treino não tinham solução, porque a chave de uma fechadura era sorteada depois da fechadura seguinte. Corrigido em `f439a57`; a verificação passou a conferir as 16.000 tarefas de treino. Na segunda tentativa, os 4 aprendizes terminaram dentro do orçamento (semente 0, 16.000 experiências, PC do trabalho, um por vez; [registros](../../experiments/v3-taxonomia/runs/h1-trabalho/)).

| Aprendiz | Acerto no treino | Retenção | Pares novos (de 15) | Cadeias de 3 | Combinações novas | Baú | Readaptação | Tempo |
|---|---|---|---|---|---|---|---|---|
| Transformer | 0,90 | 0,91 | 12 | 0/6 | 2/3 | 1/4 | não | 63 min |
| Transformer com memória | 0,87 | 0,86 | 11 | 0/6 | 1/3 | 0/4 | não | 89 min |
| Motor isolado | 0,97 | 0,79 | 10 | 6/6 | 3/3 | 1/4 | não | 17 min |
| Motor acoplado | 0,97 | 0,92 | 14 | 5/6 | 3/3 | 3/4 | sim (E90 = 4) | 38 min |

**P2 apoiada** pela regra registrada: o motor isolado dominou 10 famílias de pares novos, menos que as 12 do Transformer. Sem a primitiva de igualdade, ele perde a vantagem justamente onde a relação importa.

[Diagnóstico](../plans/diagnostico-v3-taxonomia.md):

- 6 das 15 famílias não usam chave.
- Nas 9 com chave, o motor isolado **não deduziu nenhum par**: decorou 4 com 64 demonstrações. As regras dele viraram 702 pares decorados, presos ao tipo de recipiente.
- O acoplado dominou 8 das 9, 6 sem nenhuma demonstração.
- A vantagem do motor em procedimentos (cadeias de 3, combinações novas) sobreviveu.

**Instrumentação do acoplado** ([achado 4b](../plans/diagnostico-v3-taxonomia.md#achado-4b--medição-quem-decide-cada-ação-no-acoplado-23102026)): nos pares novos, a rede decidiu 76% das escolhas de chave, com 0,51 de acerto, e as regras conduziram 82% dos procedimentos, com 0,89. Isso sustenta a divisão de trabalho, mas a rede não deduz com precisão no primeiro gesto. A contribuição causal exige ablação. **Plano encerrado por enquanto; prioridade volta à avaliação formal de H1.**

**Continuação proposta (depois de H1):** [direção de pesquisa sobre novos símbolos, relações e operações](../plans/direcao-simbolos-e-relacoes.md), que usa estes mundos como ambiente.
