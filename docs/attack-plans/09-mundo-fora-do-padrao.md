# Plano de ataque 09 — Mundo fora do padrão

Data de criação: 23/10/2026.

Estado: **em execução.** Branch `research/mundo-v3`, a partir de `94486cf`. A linha de H1 (`research/morphogenic-memory`) não muda: o congelamento e a avaliação formal seguem nela.

## Objetivo

Medir quanto da vantagem do motor de abstrações vem das primitivas que nós fornecemos. No mundo v2, uma chave abre a fechadura de **padrão igual**, e o motor traz pronta a relação de igualdade entre o alvo e um parceiro. O revisor e o usuário apontaram que parte da vantagem pode vir daí. Este plano cria mundos em que a regra escondida **não cabe** nessa linguagem e roda o mesmo ensaio.

## Por que

Se a vantagem desaparecer quando a relação muda, ela vem sobretudo das primitivas. Se persistir, o mecanismo de formar, testar e revisar regras ajuda além delas. As duas respostas orientam o próximo passo da pesquisa: como o aprendiz pode descobrir tipos de relação que ainda não sabe representar.

## Mundos planejados

| Mundo | Regra escondida | Por que sai do padrão | Estado |
|---|---|---|---|
| **v3-mapa** | A chave certa é a que aparece num **mapa** junto do padrão da fechadura: mapa (padrão da fechadura, padrão da chave). Chave e fechadura têm padrões diferentes, e há chaves erradas com mapas que apontam para outras fechaduras. | A relação envolve **três objetos** (fechadura, mapa e chave). O motor só relaciona o alvo com um parceiro, e nenhuma igualdade direta entre chave e fechadura vale. É uma relação "expressável por composição", o primeiro degrau sugerido pelo revisor. | Este plano |
| v3-ordem | Abre a chave cujo número é o seguinte ao da fechadura, com números observáveis (por exemplo, em unário), para a ordem ser descobrível. | Exige uma primitiva que o motor não tem (ordem), não só composição. | Proposta |
| v3-dados-reais | Relações de uma taxonomia real ("é um tipo de"), trazidas de uma fonte aberta da internet, como compatibilidade. | Relação transitiva e hierárquica, de dados não desenhados por nós. Exige definir, com o usuário, a fonte, a licença e o recorte (AGENTS: dados reais precisam de etapa explícita). | Proposta |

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
