# Plano de ataque 04 — Formação de abstrações

Data de criação: 20/10/2026.

Estado: plano ativo e prioritário (decisão 016). Passos 1 e 2 concluídos e verificados em 20/10/2026. Próxima entrega: passo 3, a referência com unidades fixas. Nenhum aprendiz real foi criado ou treinado.

A fundamentação, os princípios, as hipóteses e os precedentes estão no [protocolo de formação de abstrações](../plans/formacao-de-abstracoes.md). A direção foi registrada na decisão 015 de [decisoes.md](../decisoes.md).

## Objetivo

Testar a hipótese H1: um aprendiz que cria e reutiliza suas próprias unidades precisa de menos experiências para dominar famílias inéditas de tarefas do que um aprendiz com unidades fixas, sob custo computacional comparável.

O plano também produz uma referência padrão (Transformer pequeno), o que cumpre o objetivo de compreender os componentes de uma LLM convencional, já com a lente das premissas que a arquitetura própria questiona.

## Por que começar assim

- O motor de formação de unidades é o centro da proposta. Crescimento estrutural, aprendizado distribuído, currículo adaptativo e evolução de receitas só fazem sentido se ele demonstrar vantagem.
- Um ambiente sintético pequeno permite controlar a estrutura escondida, reservar famílias de tarefas, mudar regras e permitir intervenções, tudo dentro do hardware disponível.
- Sem a referência com unidades fixas, não há como atribuir ganhos à ideia.

## Como vamos trabalhar

Em trabalho autorizado, o agente planeja, implementa, verifica e avança, explicando cada componente, sua função, a justificativa e seus limites. Checks só são marcados com evidência. Este plano não autoriza treinamentos por si só: cada execução de treino respeita o orçamento definido no passo 2.

## Responsabilidades

| Quem | O quê |
|---|---|
| Agente | Projetar, implementar, testar, medir, documentar e explicar |
| Usuário | Autorizar o início do desenvolvimento; decidir as pendências listadas abaixo; opcionalmente acompanhar pela interface |

### Decisões do usuário

- [x] Relação com o [plano 02](02-first-language-model.md): pausado e preservado para integração futura. O tokenizador dele não será reaproveitado no motor experimental inicial.
- [x] Orçamento: até 60 minutos por execução (rápidos de 2 a 5 min, exploratórios de 10 a 20 min, completos até 60 min). VRAM aprovada até 5 GB condicionada à capacidade real; medidos 6.144 MiB totais e 1.255 MiB ocupados em repouso, o limite adotado é 4,5 GB de pico.

### Exigências do protocolo

- O experimento precisa poder refutar H1. A regra de decisão é definida no passo 2, antes de qualquer treino, combinando desempenho, custo, generalização e eficiência amostral.
- Cada execução registra pico de memória, tempo, experiências processadas, configuração, semente e resultados.
- Várias sementes; um conjunto de avaliação externo que nenhum currículo ou ajuste pode consultar.
- Nenhum componente novo antes de comprovar o benefício do motor de formação de unidades.

## Passo 1 — Ambiente sintético com estrutura escondida

- [x] O ambiente gera episódios reproduzíveis, aceita intervenções e expõe a estrutura de base para avaliação.

**Por quê:** é a fonte de experiência. Precisa ter estrutura em níveis para que existam unidades a descobrir, e permitir ações para que relações causais possam ser testadas, não só observadas.

**Execução prevista:**
- Mundo discreto com objetos, propriedades (por exemplo, aberto/fechado e trancado), relações e ações primitivas. As ações têm consequências determinadas por regras escondidas.
- Regras em níveis: transições primitivas, procedimentos compostos (por exemplo, destrancar e depois abrir) e objetivos que exigem combinar procedimentos.
- Famílias de tarefas para treino e famílias **reservadas** para transferência, com combinações inéditas de procedimentos conhecidos e objetos com mecanismos novos que compartilham uma abstração ("abrir").
- Mudanças de regra programáveis, para medir readaptação.
- Observações como fluxo de eventos com identificadores atômicos, sem rótulos semânticos. Fornecer eventos como primitivas é uma limitação registrada.
- Sementes fixas, gerador determinístico e testes.

**Desenho adotado para a primeira versão** (escolha técnica do agente, reversível):

| Elemento | Primeira versão |
|---|---|
| Recipientes | Porta, gaveta, caixa, cofre e armário no treino; **baú** reservado como mecanismo novo |
| Ações primitivas | Pegar, destrancar (com uma chave segurada), girar, puxar, levantar, empurrar |
| Regra escondida de abertura | Cada tipo exige uma sequência própria (porta: girar → puxar; cofre: destrancar → girar → puxar; baú: destrancar → levantar). Ação errada falha e reinicia o progresso |
| Relação | Uma chave destranca o recipiente com o mesmo **padrão**; padrões 0–11 no treino, 12–15 reservados |
| Observação parcial | O conteúdo de um recipiente só aparece quando ele é aberto |
| Objetivos | Abrir um recipiente; pegar um item guardado; cadeias em que a chave de um recipiente está dentro de outro |
| Famílias reservadas | Combinações inéditas de recipientes em cadeia; cadeias de três etapas; baú; padrões novos |
| Mudanças de regra | Por exemplo, porta passa a exigir girar → empurrar |
| Verdade de base | Regras, estrutura de cada tarefa e um planejador por busca em largura que encontra a solução mais curta |
| Codificação | Cada símbolo recebe um ID inteiro embaralhado por semente; o aprendiz vê apenas IDs |

**Concluído quando:** houver gerador com testes de determinismo, separação entre famílias, validade das intervenções e mudanças de regra, além de documentação das regras e das famílias reservadas.

## Passo 2 — Protocolo de avaliação e orçamento

- [x] Métricas, critérios de domínio e orçamento estão definidos antes de qualquer treino.

**Por quê:** a hipótese é sobre eficiência e transferência; medir só a precisão final não responde a ela.

**Execução prevista:**
- **Critério de domínio** por família, por exemplo uma taxa de acerto mínima em episódios reservados.
- **Métricas:** experiências até o domínio; operações ou tempo de GPU até o domínio; transferência para famílias reservadas; retenção das famílias antigas; readaptação após mudança de regra; tamanho da biblioteca; pico de VRAM e RAM.
- Repetição com várias sementes e registro de variação.
- Orçamento por execução, conforme a pendência do usuário.

**Concluído quando:** o protocolo estiver registrado no documento de formação de abstrações, com o orçamento confirmado.

## Passo 3 — Referência com unidades fixas

- [ ] Um Transformer pequeno com unidades fixas aprende no ambiente e é medido pelo protocolo.

**Por quê:** é o grupo de controle e a principal oportunidade de explicar os componentes de uma LLM padrão (embeddings, atenção, camadas feed-forward, normalização, residual, perda e otimizador), cada um com suas premissas e custos.

**Execução prevista:** implementar a rede, verificar dimensões, causalidade, gradientes e contagem de parâmetros, treinar dentro do orçamento e registrar os resultados de todas as métricas. Explicar cada componente durante a entrega.

**Desenho adotado** (escolha técnica do agente, reversível):

| Elemento | Escolha |
|---|---|
| Unidades | Fixas: cada símbolo do mundo é um token (vocabulário de 48 IDs) |
| Rede | Transformer decodificador no padrão dos modelos abertos atuais: embeddings, blocos com RMSNorm, atenção causal com RoPE e SwiGLU, conexões residuais, saída amarrada aos embeddings |
| Tamanho inicial | 4 blocos, largura 128, 4 cabeças, contexto 512 (cerca de 0,8 milhão de pesos) |
| Objetivo | Prever o próximo token das demonstrações, como um LLM: aprende ações e consequências juntas |
| Aprendizado | Memória de demonstrações; a cada experiência, alguns passos de gradiente com AdamW em lotes que sempre incluem a demonstração mais recente. As tentativas próprias não entram na perda, para não imitar erros |
| Ação | Decodificação gulosa restrita ao formato de ação: um token de ação, depois um ou dois objetos |
| Ajustes | Somente na origem `validation`, registrando cada configuração testada |

**Concluído quando:** houver código testado, configuração, sementes, histórico, pesos recarregáveis e resultados registrados.

## Passo 4 — Unidade de três faces e motor de formação (versão mínima)

- [ ] O aprendiz propõe, testa, integra, revisa e rejeita unidades durante o aprendizado.

**Por quê:** é a ideia central a ser testada.

**Execução prevista:**
- Antes de implementar, ler DreamCoder e Neuro-Symbolic Concepts e registrar o que será reaproveitado ou diferenciado.
- **Face estrutural:** composição de unidades existentes (sequências e condições).
- **Face neural:** vetor da unidade, usado para propor candidatas e guiar a busca.
- **Face experimental:** registro de confirmações, refutações e condições.
- **Propostas:** agrupamento de subsequências recorrentes em trajetórias bem-sucedidas e generalização de casos parecidos, substituindo as partes que variam por variáveis.
- **Aceitação:** ganho de compressão junto com ganho de previsão ou de tarefa em validação; revisão por condições quando houver contradição.
- **Ablações:** sem face experimental; aceitação apenas por compressão.

**Concluído quando:** o motor funcionar com testes em casos controlados, por exemplo recuperando um procedimento composto conhecido, e a biblioteca resultante puder ser inspecionada.

## Passo 5 — Comparação e conclusão

- [ ] H1 foi confirmada, refutada ou declarada inconclusiva com evidências.

**Por quê:** só a comparação em condições equivalentes diz se a ideia ajuda.

**Execução prevista:** executar referência, aprendiz dinâmico e ablações sob o mesmo protocolo e orçamento; registrar resultados, falhas e limitações; indicar se H2 a H5 justificam o próximo plano (currículo adaptativo, crescimento estrutural, primitivas descobertas).

**Concluído quando:** os resultados estiverem no protocolo, com comparação de custo, eficiência, transferência, retenção e readaptação, e uma recomendação de próximo passo distinguida de decisão.

## Critério de conclusão do plano

H1 testada com referência reproduzível e custo comparável. Um resultado negativo também conclui o plano, desde que mostre onde a ideia falhou.

## Registro de execução

### 20/10/2026 — Passo 1: ambiente sintético

- Implementado [next_ai/abstraction/world.py](../../next_ai/abstraction/world.py), sem dependências novas e sem GPU: regras de abertura por tipo, chaves por padrão igual, conteúdo oculto até abrir, distratores, posições embaralhadas, mudanças de regra (`door-push`, `box-turn`), planejador por busca em largura e vocabulário de 48 símbolos com IDs embaralhados por semente.
- Grupos: `train` (15 famílias), `new_combination` (3), `chain3` (6), `new_mechanism` (4, com o baú) e `new_pattern` (as 15 famílias de treino com padrões 12–15).
- Verificação: 14 testes em [tests/test_world.py](../../tests/test_world.py) cobrindo separação de famílias e padrões, determinismo, solução de todas as famílias, ordem das ações, relação de padrão, observação parcial, limites, mudança de regra e codificação. A suíte completa passou com 27 testes.
- [scripts/inspect_world.py](../../scripts/inspect_world.py): 200 tarefas por grupo, todas resolvidas. Plano mínimo médio de 3,9 passos no treino, 6,3 em `new_combination`, 9,3 em `chain3` e 5,2 em `new_mechanism`; o episódio mais longo tem 73 IDs. A execução levou menos de 1 segundo.
- Limitações: eventos são primitivas fornecidas, com tipo de evento explícito; o mundo é pequeno e determinístico; o planejador usa as regras verdadeiras e serve só de verdade de base, nunca de aprendiz.

### 20/10/2026 — Passo 2: protocolo e regra de decisão

- Separadas as origens de tarefas (`train`, `validation`, `adaptation`, `external`) em [world.py](../../next_ai/abstraction/world.py); a origem externa é exclusiva da avaliação. Acrescentado o passo perdido para ações malformadas.
- Implementado [protocol.py](../../next_ai/abstraction/protocol.py): interface comum dos aprendizes, fases de treino, poucos exemplos e mudança de regra, medições obrigatórias, interrupção por orçamento, gravação em `experiments/<versão do mundo>/runs/` e regra de decisão de H1. Detalhes no [protocolo registrado](../plans/formacao-de-abstracoes.md#8-protocolo-registrado-do-primeiro-experimento).
- Problema encontrado pelo teste do aprendiz aleatório: com 40 passos, o acaso resolve 27% das tarefas de treino e "dominaria" famílias de uma ação. Corrigido antes de qualquer resultado: na avaliação, só vale resolver com no máximo 2× os passos do plano mínimo (acaso: ~3% no treino, 0% nos reservados).
- Verificação: 12 testes novos (39 na suíte), incluindo confirmação, refutação, melhoria marginal, custo alto, perda de retenção e comparações inválidas. Protocolo completo com aprendizes de teste: 3,3 s e 8,2 s, 26 MB de RAM.

### 20/10/2026 — Passo 3: referência implementada e primeira execução exploratória

- Implementados [transformer.py](../../next_ai/abstraction/transformer.py) e [baseline.py](../../next_ai/abstraction/baseline.py), com KV cache, treino na GPU e ação numa cópia na CPU. Componentes e descobertas de engenharia na [seção 9 do protocolo](../plans/formacao-de-abstracoes.md#9-referência-com-unidades-fixas).
- **Execução exploratória, semente 0** ([registro](../../experiments/v1/runs/20261020T181436+0000-transformer-fixo-seed0.json)), feita antes das emendas da decisão 017 (20 tarefas externas por família, sem metades de padrões). Não entra na decisão e usou o conjunto externo agora classificado como de desenvolvimento.
  - 1.329 s, 5.558 experiências, 200 MB de VRAM reservada, 1,1 GB de RAM.
  - Validação estacionou entre 0,60 e 0,70, oscilando; acerto externo no treino de **0,57**, abaixo da condição mínima de 0,90.
  - Padrões nunca vistos: dominou 7 de 15 famílias, todas sem chave; famílias com chave começaram perto de 0. Combinações novas, cadeias de 3 e baú: nenhuma família dominada. Mudança de regra: 0,03 com 64 demonstrações. Retenção: 0,55.
  - Interpretações ainda abertas: falha da relação de igualdade ou falta de treino dos embeddings dos padrões 12–15; rigidez de representação ou interferência da memória de demonstrações antigas.
- Emendas da decisão 017 aplicadas: metades de padrões por tipo trancado e diagnóstico `new_pairing`; 50 tarefas externas por família; papel do conjunto externo gravado em cada registro; intervalo pareado por semente; fração de famílias dominadas relatada; opção de peso para demonstrações recentes; perda separada em ação e observação. 49 testes na suíte.
- Calibração em andamento com [scripts/diagnose_baseline.py](../../scripts/diagnose_baseline.py), que usa só as origens de treino, validação e adaptação. Critério de escolha: validação nas famílias de treino e custo. Variantes de uma variável: A (atual), B (8 passos por experiência), C (metade do lote vinda das 64 demonstrações mais recentes).

### 20/10/2026 — Calibração na v1 (histórica) e ambiente v2

- **Calibração na v1, uma semente, validação** ([registros](../../experiments/v1/diagnostics/)): A (atual) 0,71 de acerto autônomo médio nos três últimos pontos, 167 s; B (8 passos) 0,75, 557 s; C (metade do lote recente) 0,75, 171 s. Readaptação após mudança de regra com 64 demonstrações: A 0,00, B 0,08, C 0,50 (12 tarefas). Retenção: 0,85, 0,73 e 0,88. Conclusão exploratória: a distribuição das demonstrações reapresentadas prejudicava a atualização, e corrigi-la não reduziu a retenção. B foi descartado pelo custo. Esses resultados são da v1 e ficam históricos.
- **Problema da v1:** só 15% das escolhas de chave exigiam a igualdade de padrões, e as metades da decisão 017 criaram o atalho "tipo → metade de padrões". Registrada a decisão 018.
- **Ambiente v2** em [world.py](../../next_ai/abstraction/world.py) (`WORLD_VERSION = "v2"`): padrões uniformes entre tipos, salvo dois pares reservados por tipo trancado para `new_pairing`; chave errada da mesma distribuição junto da certa com probabilidade 0,6; chave sobressalente irrelevante com probabilidade 0,3; função `counterfactual` para os gêmeos; versão do mundo gravada nos registros; contrafactual medido no protocolo como diagnóstico.
- **Revalidação** com [scripts/validate_world.py](../../scripts/validate_world.py): 1.200 tarefas de todos os grupos e 185 gêmeos resolvidos pelas demonstrações; igualdade necessária em 64% das escolhas (72% com taxa 0,7); 40% das tarefas sem escolha de chave; chave certa antes da errada em 0,51 e com padrão menor em 0,51; padrão por tipo entre 0,81 e 1,21 da média; nenhum símbolo de papel no vocabulário. 51 testes na suíte.
- **Configuração C na v2, semente 0, validação** ([registro](../../experiments/v2/diagnostics/v2-C-seed0.json)): acerto autônomo entre 0,53 e 0,57 nos últimos pontos; ação certa com histórico correto 0,83; erro mais comum: chave errada (17 de 29). Famílias com chave: pares do treino 0,59, pares novos de padrões conhecidos 0,33, padrões nunca vistos 0,07. **Contrafactual: acerta tarefa e gêmeo em 0,09 dos 35 pares.** Mudança de regra: 0,42 com 16 e 0,25 com 64 demonstrações (12 tarefas). Retenção 0,58. 168 s.
- Leitura: num ambiente que exige a relação, esta referência não a segue de forma confiável. Ainda não está calibrada: falta separar o efeito de treino (DAgger, mais experiências, tamanho) antes de comparar.

### 20/10/2026 — Correções do professor e experimento DAgger

- Checkpoint `71cd4a9`: código, testes, documentação e registros da v1 e da v2, reorganizados em `experiments/<versão>/`. Sem arquivos pesados (92 KB de registros; pesos não são salvos).
- Decisão 019: o protocolo passa a entregar a todo aprendiz as **correções do professor** (a ação do plano mínimo em cada estado visitado na própria tentativa), via `solve_from` em [world.py](../../next_ai/abstraction/world.py) e `attempt_with_corrections` em [protocol.py](../../next_ai/abstraction/protocol.py). A avaliação não recebe correções.
- Referência: opção `use_corrections` em [baseline.py](../../next_ai/abstraction/baseline.py), com metade do lote vinda das correções e perda só nos tokens da ação corrigida. 54 testes na suíte, incluindo a conferência de que cada correção é o primeiro passo do plano a partir do estado visitado.
- Experimento isolado em andamento: configuração C (metade do lote recente) com e sem DAgger, sementes 0, 1 e 2, validação da v2. Critérios observados juntos: acerto autônomo, distância para o acerto com histórico correto, contrafactual e pares novos.

### 20/10/2026 — Resultado do experimento DAgger (v2, validação, 3 sementes)

Configuração C com e sem correções do professor, sementes 0, 1 e 2 ([registros](../../experiments/v2/diagnostics/)). Médias dos três últimos pontos de verificação; em todas as medidas abaixo, cada semente com DAgger ficou acima de cada semente sem DAgger.

| Medida | Sem DAgger | Com DAgger |
|---|---|---|
| Acerto sozinho | 0,55 | 0,69 (0,73 · 0,68 · 0,64) |
| Acerto com histórico do professor | 0,83 | 0,83 |
| Distância entre os dois | 0,27 | 0,15 |
| Contrafactual (tarefa e gêmeo) | 0,09 | 0,36 (0,51 · 0,21 · 0,37) |
| Pares novos de padrões conhecidos | 0,32 | 0,63 |
| Padrões nunca vistos | 0,10 | 0,56 |
| Mudança de regra com 64 demonstrações | 0,42 | 0,64 |
| Retenção | 0,52 | 0,72 |
| Tempo por execução | ~3 min | ~15 min (~4,9×) |

- O DAgger não melhorou a previsão das demonstrações, mas reduziu quase pela metade a distância para a execução autônoma: ensinou a se recuperar dos próprios erros.
- O salto em padrões nunca vistos sugere uma estratégia de comparação que não depende do embedding treinado (mesmo ID, mesmo vetor). **Hipótese, não verificada:** pode ser um mecanismo relacional parcial ou um novo atalho. Mapas de atenção sozinhos não comprovam; são necessários testes causais.
- O contrafactual varia muito entre sementes, com cerca de 35 pares por execução.
- DAgger adotado como candidato da referência. A condição mínima de 90% permanece; o acerto sozinho está em 0,69. A rede não será aumentada antes de entender o efeito da seleção de experiências.

**Pendências do plano 04 para a retomada** (revisão do segundo agente):

- [x] Trava de 60 minutos nos diagnósticos, com margem para salvar resultados. `--time-limit` (padrão 3.600 s) e `--margin` (padrão 120 s) em [diagnose_baseline.py](../../scripts/diagnose_baseline.py); ao estourar, grava o que já mediu com `status` = `orcamento excedido: tempo`. Verificado com limite de 40 s em 20/10/2026.
- [x] Medir a execução completa do protocolo com DAgger e verificar se cabe no orçamento: 36,8 min de 60 no PC de casa (registro abaixo).
- [x] Contabilizar as consultas ao professor (correções) nos registros: `teacher_queries` no protocolo e `corrections_received` nos diagnósticos, com teste. O uso numa futura comparação segue pendente com a regra de decisão.
- [ ] Calibrar primeiro a quantidade e a seleção das experiências do DAgger; só depois o tamanho da rede.
- [ ] Testes causais dos padrões: trocar IDs, posições e embeddings de padrões inéditos mantendo a igualdade.
- [ ] Aumentar os pares contrafactuais e as tarefas de readaptação para reduzir o ruído.
- [x] Desde a decisão 021 (PC de casa, RX 7600): fixar o número de threads da CPU usado para agir. `act_threads = 1` em [baseline.py](../../next_ai/abstraction/baseline.py), aplicado só durante a ação, com teste. Medido no [plano 06](06-ambiente-pc-de-casa.md): 264 ms por experiência com 1 thread, contra 395 ms com 6. Muda o custo; os resultados só podem diferir por arredondamentos de ponto flutuante.
- [ ] Repetir no PC de casa os resultados que forem entrar numa comparação; os anteriores foram medidos no PC do trabalho.
- Hipótese para depois, não conclusão: o motor de abstrações poderia escolher experimentos onde o próprio entendimento falhou.

Ordem decidida pelo usuário: commit, interface do [plano 05](05-cubo-ao-vivo.md) e depois retomada deste plano.

### 20/10/2026 — Retomada no PC de casa: protocolo completo com DAgger

Primeira execução no PC de casa (decisão 021, RX 7600). Configuração C + DAgger (`--dagger --recent-fraction 0.5`), semente 0, conjunto externo de desenvolvimento ([registro](../../experiments/v2/runs/20261021T013548+0000-transformer-fixo-seed0.json)).

- **Mudanças no código antes da execução:** `act_threads = 1`; trava de tempo nos diagnósticos; `teacher_queries` nos registros; máquina no campo `machine`; `run_baseline` aceita `--dagger` e `--recent-fraction`. 58 testes.
- **Defeito encontrado e corrigido:** em `run_protocol`, o resultado de poucos exemplos era guardado pelo nome da família. Como `new_pattern` e `new_pairing` repetem nomes das famílias de treino, `new_pairing` sobrescrevia 9 das 15 famílias de `new_pattern`, e a regra de decisão de H1 veria só 6. A chave passou a ser `grupo/família`, com teste que conta todas as entradas. O teste antigo de "padrões novos" lia, sem perceber, o valor de `new_pairing`. A execução exploratória anterior (v1, PC do trabalho) não foi afetada, porque é anterior ao `new_pairing`. A primeira execução de hoje ([registro](../../experiments/v2/runs/20261021T005858+0000-transformer-fixo-seed0.json)) ficou preservada com uma nota e foi repetida.
- **Reprodutibilidade:** as duas execuções deram resultados idênticos em todas as medidas não afetadas pelo defeito, uma sem e outra com o cubo aberto. O cubo acrescentou cerca de 3% ao tempo (35,7 → 36,8 min).

| Fase | Tempo |
|---|---|
| Treino principal (4.000 experiências) | 12,6 min |
| Acerto externo e contrafactual | ~1 min |
| Poucos exemplos (37 famílias, até 64 demonstrações cada) | 22,2 min |
| Mudança de regra | 2,0 min |
| **Total** | **36,8 min** (orçamento: 60) |

| Medida | Resultado |
|---|---|
| Validação durante o treino | 0,47 → 0,87 (3.500) → 0,77 (4.000), oscilando |
| Acerto externo no treino | **0,77**, abaixo da condição mínima de 0,90 |
| Contrafactual (282 pares) | ambas 0,47; só a original 0,16; só a gêmea 0,16; nenhuma 0,22 |
| Retenção após mudança de regra | 0,77 |
| Mudança de regra | sem domínio em 64 demonstrações (0 → 0,72) |
| `new_combination` / `chain3` / `new_mechanism` | 0 de 3 / 0 de 6 / 0 de 4 famílias dominadas |
| `new_pattern` (padrões nunca vistos) | 6 de 15: dominou as 6 famílias sem chave; nenhuma das 9 com chave (acerto sem demonstração de 0,10 a 0,62) |
| `new_pairing` (diagnóstico) | 2 de 9 (acerto sem demonstração de 0,26 a 0,88) |
| Experiências / consultas ao professor | 5.993 / 99.173 (~16,5 correções por experiência) |
| Pico de VRAM reservada / RAM | 460 MB / 822 MB |

Leitura (interpretação, não conclusão):
- Com chave, padrões nunca vistos rendem bem menos que pares novos de padrões conhecidos (por exemplo, `chain:box>safe` 0,34 contra 0,80). A rede usa parcialmente a identidade aprendida dos padrões, e não só a igualdade.
- As curvas de poucos exemplos quase não sobem nas famílias com chave: a referência não aprende rápido com poucas demonstrações. É o que H1 espera de um aprendiz com unidades fixas, mas ela ainda não cumpre a condição mínima de 0,90 para servir de comparação.
- A validação oscila no fim do treino (0,87 → 0,77). Antes de mexer no tamanho da rede, o próximo passo é calibrar a quantidade e a seleção das experiências (pendência acima), usando os 23 minutos de folga do orçamento.
