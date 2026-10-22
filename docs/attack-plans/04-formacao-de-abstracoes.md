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

- [x] Relação com o [plano 02](../arquivo/02-first-language-model.md): pausado e preservado para integração futura. O tokenizador dele não será reaproveitado no motor experimental inicial.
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

- [x] O aprendiz propõe, testa, integra, revisa e rejeita unidades durante o aprendizado. Implementado em [engine.py](../../next_ai/abstraction/engine.py), com testes em [test_engine.py](../../tests/test_engine.py) (21/10/2026; registro abaixo).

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

### Desenho adotado em 21/10/2026 (escolha técnica do agente, reversível)

Autorização do usuário: desenvolver o motor, acoplá-lo à estrutura existente e, ao final do bloco, rodar os testes para ver se ele ajuda.

**Ideia:** a referência aprende uma política implícita nos pesos. O motor aprende **unidades explícitas**: regras do tipo "nesta situação, faça esta ação neste objeto", com variáveis no lugar de objetos concretos e condições que podem relacionar dois objetos (por exemplo, "o atributo 2 da chave é igual ao atributo 2 da fechadura"). Uma regra que vale para qualquer padrão, e não para o padrão 5 especificamente, é uma abstração reutilizável.

| Parte | Como funciona |
|---|---|
| Percepção | Transforma o fluxo de IDs em uma cena de objetos: atributos de cada objeto, marcas recebidas (eventos com um objeto), última ação sobre ele e o resultado dela, e quem o revelou ao ser aberto. Não sabe o que cada ID significa |
| Face estrutural | A regra: ação, condições sobre o alvo e, se preciso, sobre um parceiro (para destrancar, a chave usada; para as outras ações, "existe um objeto tal que..."), incluindo igualdade entre atributos |
| Face experimental | Confirmações e refutações de cada regra, medidas toda vez que ela se aplica e o professor faz outra coisa ou a mesma coisa; com decaimento, para as evidências recentes pesarem mais |
| Formação | Erro → propõe: generaliza a regra mais parecida (mantém só as condições comuns aos casos, ou seja, troca constantes por variáveis) ou cria uma regra específica. Testa a proposta contra a memória de episódios; aceita se a precisão passar do limite. Contradição → revisa a regra acrescentando uma condição que separe os casos certos do errado |
| Escolha da ação | Entre as regras aplicáveis, a de maior confiança (evidência) e, no empate, a mais específica |
| Face neural (mínima) | Quando nenhuma regra confiável se aplica: na versão **acoplada**, decide o Transformer de referência, treinado com as mesmas experiências; na versão **isolada**, uma exploração aleatória entre ações bem formadas. Vetores por unidade ficam para depois |
| Biblioteca | Inspecionável: cada regra traduzida em símbolos legíveis só para depuração |

**Informação e premissas (registradas para a comparação justa):**
- Recebe exatamente o que a referência recebe: tentativa, demonstração e correções do professor. Não acessa o planejador nem os nomes dos símbolos.
- **Premissa de percepção, que a referência não tem explícita:** o motor sabe quais IDs iniciam eventos (os tipos de evento e as ações, sem saber qual é qual), quais são objetos e a aridade das ações. Corresponde à limitação já registrada de que "eventos são primitivas fornecidas, com tipo de evento explícito".
- **Premissa de linguagem:** as condições possíveis são sobre objetos e relações de igualdade entre atributos. É o viés indutivo da arquitetura; a ablação sem relações mede o quanto ele pesa.

**Variantes do piloto:** motor isolado; motor acoplado ao Transformer; ablação sem relações; ablação sem face experimental (aceita generalizações sem testar e escolhe só pela especificidade, ou seja, aceitação apenas por compressão). Referência: Transformer com DAgger 0,9.

**Precedentes, do conhecimento do agente e não conferidos nesta sessão:** DreamCoder (bibliotecas de programas que crescem por compressão, com um modelo neural que guia a busca) inspira o ciclo propor-testar-integrar e a face neural, mas trabalha com programas inteiros e uma linguagem fixa de primitivas. A programação lógica indutiva (cláusula mais específica e generalização mínima de Plotkin, como no Progol) é a base da formação por generalização. O aprendizado por reforço relacional (Džeroski e colegas) aprende políticas com regras sobre objetos. A diferença aqui é a face experimental com revisão por condições, combinada com uma rede de apoio.

### Conceitos do documento do revisor que viram algoritmo

| Conceito | No motor agora | Por quê |
|---|---|---|
| Memória episódica (registro rápido com contexto) | Sim: cada cena e a ação do professor, com limite e amostragem | Base para testar propostas sem reprocessar tudo |
| Memória de evidências (confirmações, refutações, condições) | Sim: é a face experimental | Separa regra útil de coincidência e permite revisar |
| Velocidades de integração | Sim: registrar sempre; criar ou generalizar regra só em erro; revisar só com evidência suficiente | Evita reagir a ruído e mantém o custo baixo |
| Arquivar não é apagar | Sim: regras rejeitadas ou substituídas vão para um arquivo com o motivo | Permite inspecionar e, no futuro, reviver |
| Revisão por condições diante de contradição | Sim: especialização | Mudança de regra e exceções sem descartar o conceito |
| Metaplasticidade | Não: o que existe é ponderação por recência das evidências (decaimento), que não é metaplasticidade no sentido forte (correção de 22/10/2026) | Aprender a regular os próprios mecanismos fica para depois |
| Plasticidade regulada dos pesos (máscara m(t)) | Não | Ainda não há rede no motor isolado; avaliar depois, com a rede acoplada |
| Controlador de plasticidade | Não, além das heurísticas acima | O revisor pediu para não antecipar |
| Crescimento estrutural, várias instâncias, fusão | Não | Fora do escopo (decisão 022 e documento do revisor) |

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

- **Calibração na v1, uma semente, validação** ([registros](../../experiments/v1/diagnostics)): A (atual) 0,71 de acerto autônomo médio nos três últimos pontos, 167 s; B (8 passos) 0,75, 557 s; C (metade do lote recente) 0,75, 171 s. Readaptação após mudança de regra com 64 demonstrações: A 0,00, B 0,08, C 0,50 (12 tarefas). Retenção: 0,85, 0,73 e 0,88. Conclusão exploratória: a distribuição das demonstrações reapresentadas prejudicava a atualização, e corrigi-la não reduziu a retenção. B foi descartado pelo custo. Esses resultados são da v1 e ficam históricos.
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

Configuração C com e sem correções do professor, sementes 0, 1 e 2 ([registros](../../experiments/v2/diagnostics)). Médias dos três últimos pontos de verificação; em todas as medidas abaixo, cada semente com DAgger ficou acima de cada semente sem DAgger.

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

### 21/10/2026 — Plano da calibração do DAgger

Autorização do usuário: uma sessão de testes de até 4 horas, com o computador ligado. É uma exceção para calibração; o orçamento de 60 minutos do protocolo (decisão 016) continua valendo para as execuções comparadas.

Só diagnósticos, decididos pela validação (decisão 017); a origem externa não é usada. Configuração base: C + DAgger, como na execução acima.

- **Experimento 1, quantidade:** sementes 0, 1 e 2 em paralelo, 16.000 experiências, validação a cada 1.000. Com taxa de aprendizado constante, a curva de uma execução longa equivale às execuções curtas de 4, 8, 12 e 16 mil. Em paralelo, os tempos servem só de referência, não de custo formal. A memória de correções guarda as 100.000 mais recentes (~6.000 experiências).
  - Critério: menor quantidade em que a média das 3 sementes fica em pelo menos 0,90 de acerto sozinho em dois pontos seguidos. Se nenhuma chegar lá, registrar o platô e não aumentar a quantidade às cegas.
  - Consequência para o protocolo: hoje o treino principal leva 12,6 min para 4.000 experiências e a fase de poucos exemplos, 22 min. Mais de ~7.000 experiências estoura 60 min. Mudar `train_experiences` ou o orçamento é decisão do usuário, e a mudança vale para todos os aprendizes.
- **Experimento 2, seleção:** na quantidade escolhida, variar só a proporção de correções no lote (`correction_fraction` 0,25 e 0,75, contra 0,5). Planejado depois do resultado do experimento 1.

### 21/10/2026 — Calibração, experimento 1: quantidade de experiências

C + DAgger, sementes 0, 1 e 2 em paralelo, 16.000 experiências, validação da v2 ([registros](../../experiments/v2/diagnostics), `v2-C-dagger-16k`). Cerca de 42 min por semente, rodando as três juntas.

| Experiências | 1k | 2k | 3k | 4k | 6k | 8k | 9k | 10k | 12k | 13k | 14k | 15k | 16k |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Acerto sozinho (média) | 0,57 | 0,63 | 0,75 | 0,72 | 0,76 | 0,81 | 0,87 | 0,83 | 0,85 | 0,89 | **0,91** | **0,90** | 0,88 |
| Acerto com histórico do professor | 0,77 | 0,80 | 0,85 | 0,84 | 0,86 | 0,88 | 0,90 | 0,90 | 0,92 | 0,91 | 0,93 | 0,94 | 0,92 |

Medidas ao final das 16.000 (sementes 0 · 1 · 2):

| Medida | Resultado | Antes, 4.000 experiências (PC do trabalho, mesma validação) |
|---|---|---|
| Contrafactual (tarefa e gêmeo) | 0,77 · 0,82 · 0,74 (~35 pares cada) | 0,36 |
| Pares novos de padrões conhecidos | 0,89 · 0,81 · 0,81 | 0,63 |
| Padrões nunca vistos | 0,19 · 0,67 · 0,30 | 0,56 |
| Mudança de regra, 64 demonstrações | 0,58 · 0,67 · 0,83 | 0,64 |
| Retenção | 0,79 · 0,88 · 0,97 | 0,72 |
| Correções recebidas | ~150.000 a 162.000 | — |
| Pico de VRAM reservada | ~510 MB por processo | — |

- **Critério atingido em 14.000 experiências**, mas sem folga: a média oscila entre 0,85 e 0,91 a partir de 9.000, e voltou a 0,88 em 16.000. A validação tem 60 tarefas por semente, então cada ponto oscila uns ±0,05.
- Treinar mais melhorou muito a relação de igualdade nos padrões conhecidos (contrafactual de 0,36 para ~0,78), mas **não** a generalização para padrões nunca vistos, que ficou instável entre sementes. A interpretação é que a rede aprendeu a comparar padrões que conhece, sem uma regra que valha para identificadores novos. É uma hipótese que os testes causais podem verificar.
- **Consequência para o protocolo (decisão do usuário):** chegar a 0,90 exige ~14.000 experiências. Pelas medições de ontem, o treino principal sozinho levaria uns 30 a 40 min, e a fase de poucos exemplos, outros 22. Isso passa de 60 min. Opções: ampliar o orçamento por execução, reduzir o custo da fase de poucos exemplos ou aceitar a referência abaixo do mínimo, o que contraria a regra registrada.

### 21/10/2026 — Calibração, experimento 2: proporção de correções no lote

Mesma base do experimento 1, variando só `correction_fraction` (`--correction-fraction`, opção nova do diagnóstico). Sementes 0, 1 e 2; 0,25 e 0,75 rodaram em 6 processos paralelos (~60 min cada); 0,5 é o experimento 1.

| Correções no lote | Acerto sozinho, média da curva (s0 · s1 · s2) | Média dos 3 últimos pontos | Média em 4k | Primeiro par de pontos ≥ 0,90 |
|---|---|---|---|---|
| 0,25 | 0,76 · 0,72 · 0,74 | 0,86 · 0,82 · 0,87 | 0,66 | não atingido |
| 0,50 | 0,80 · 0,80 · 0,79 | 0,90 · 0,88 · 0,91 | 0,72 | 14k–15k |
| **0,75** | **0,84 · 0,82 · 0,85** | **0,92 · 0,89 · 0,95** | **0,80** | 14k–15k (0,92 já em 12k) |

| Medida ao final (s0 · s1 · s2) | 0,25 | 0,50 | 0,75 |
|---|---|---|---|
| Contrafactual | 0,77 · 0,61 · 0,61 | 0,77 · 0,82 · 0,74 | 0,80 · 0,76 · 0,87 |
| Pares novos de padrões conhecidos | 0,78 · 0,81 · 0,78 | 0,89 · 0,81 · 0,81 | 0,63 · 0,81 · 0,93 |
| Padrões nunca vistos | 0,70 · 0,30 · 0,52 | 0,19 · 0,67 · 0,30 | 0,37 · 0,41 · 0,37 |
| Mudança de regra, 64 demonstrações | 1,00 · 0,83 · 0,42 | 0,58 · 0,67 · 0,83 | 0,58 · 0,33 · 0,75 |
| Retenção | 0,88 · 0,79 · 0,91 | 0,79 · 0,88 · 0,97 | 0,94 · 0,85 · 0,97 |
| Correções recebidas (mil) | 169 · 166 · 178 | 162 · 149 · 152 | 142 · 144 · 129 |

- Efeito de dose no acerto sozinho: em cada semente, 0,25 < 0,50 < 0,75 na média da curva. Com 0,75, a rede aprende mais cedo e erra menos, então as tentativas ficam mais curtas e recebem menos correções.
- As medidas explicativas (padrões, mudança de regra) variam muito entre sementes, com 12 a 35 tarefas por medida, e não mostram efeito claro. A mudança de regra com 0,75 ficou abaixo da média de 0,50 (0,55 contra 0,69); é ruído possível, não conclusão.
- Como a tendência continua, a proporção 0,9 foi testada em seguida.

### 21/10/2026 — Parecer da calibração e orientação do revisor

**Parecer do agente local** (com os experimentos concluídos até aqui, sem o 0,9):

- O ambiente de casa é confiável: execuções reproduzíveis e ~500 MB de VRAM por processo.
- A referência atinge a condição mínima de 0,90 com ~14.000 experiências, cerca de 3,5× o protocolo atual. Mais correções no lote (0,75) ajudam em todas as sementes, mas o acerto oscila ±0,05 entre pontos.
- Aprendeu a relação de igualdade nos padrões conhecidos (contrafactual ~0,78), mas não generaliza para padrões nunca vistos (0,19 a 0,70). Hipótese: compara padrões que conhece, sem uma regra de igualdade geral; os testes causais podem verificar.
- No protocolo com o treino curto, não dominou nenhuma família nova com até 64 demonstrações; falta repetir com a configuração calibrada.
- Com ~14.000 experiências, o protocolo passa de 60 min. Opções apresentadas: A, orçamento de ~90 min; B, fase de poucos exemplos mais barata; C, aceitar a referência abaixo de 0,90. Recomendação: A.

**Orientação do agente revisor** (trazida pelo usuário):

- Leitura: a referência tem capacidade para aprender o ambiente; o contrafactual indica aprendizado relacional no domínio conhecido; a generalização para padrões novos é inconsistente; a margem de VRAM não implica margem de tempo. O ponto central é a diferença entre **dominar o ambiente** e **aprender rapidamente algo novo**: H1 pergunta se abstrações deixam os desafios seguintes mais baratos, não se o modelo chega lá com 14 mil experiências.
- Também recomenda a **opção A**, com condições:
  1. o limite de 90 min vale igualmente para os dois aprendizes;
  2. a mudança de 4.000 para ~14.000 experiências é registrada como **emenda formal ao protocolo**;
  3. orçamento de tempo e orçamento de aprendizagem são coisas diferentes: um aprendiz que domina com 5.000 experiências não deve ser obrigado a consumir 14.000. Registrar as curvas e comparar também o **custo até atingir a competência**;
  4. não escolher entre 0,75 e 0,90 de correções antes do resultado do 0,9;
  5. 3 sementes na calibração e **pelo menos 5** na comparação formal.
- Ordem de prioridade proposta: concluir a calibração e preservar os resultados → testes causais dos padrões → controle com memória consultável (decisão 017) → motor mínimo de abstrações. Não ampliar o escopo com controladores complexos, múltiplas instâncias ou mecanismos estruturais sem evidência.
- Estado das hipóteses: nenhuma de H1 a H5 foi confirmada ou refutada; a formação dinâmica de abstrações ainda não foi comparada.

**Pendente com o usuário:** confirmar a emenda (orçamento de 90 min e quantidade de experiências) antes de rodar o protocolo calibrado. Conceitos da discussão arquitetural na [seção 10 do protocolo](../plans/formacao-de-abstracoes.md#10-orientações-da-revisão-de-21102026); documento completo do revisor em [contexto-formacao-abstracoes-2026-10-21.md](../plans/contexto-formacao-abstracoes-2026-10-21.md).

**Resposta do agente local a um ponto do revisor:** os ~500 MB são o pico do alocador do PyTorch (`max_memory_reserved`), sem o contexto da GPU (o runtime do ROCm, normalmente algumas centenas de MB). O consumo total do processo ainda não foi medido.

### 21/10/2026 — Calibração, experimento 2b: proporção 0,9 e fechamento

`correction_fraction = 0,9`, sementes 0, 1 e 2 em paralelo, 16.000 experiências (~48 a 52 min cada). A primeira tentativa foi interrompida por uma suspensão do Windows ([incidente](../incidents/2026-10-21-suspensao-durante-calibracao.md)); os registros parciais ficaram em `experiments/v2/diagnostics/interrompidos/` e não entram aqui.

| Medida (s0 · s1 · s2) | 0,50 | 0,75 | 0,90 |
|---|---|---|---|
| Acerto sozinho, média da curva | 0,80 · 0,80 · 0,79 | 0,84 · 0,82 · 0,85 | 0,82 · 0,82 · 0,85 |
| Média dos 3 últimos pontos | 0,90 · 0,88 · 0,91 | 0,92 · 0,89 · 0,95 | 0,90 · 0,93 · 0,95 |
| Média das sementes ≥ 0,90 | 14k–15k; 0,88 em 16k | 12k; 0,89 em 13k; 14k–16k | **13k a 16k sem queda** (0,91 · 0,92 · 0,93 · 0,93) |
| Contrafactual | 0,77 · 0,82 · 0,74 | 0,80 · 0,76 · 0,87 | 0,83 · 0,88 · 0,87 |
| Pares novos de padrões conhecidos | 0,89 · 0,81 · 0,81 | 0,63 · 0,81 · 0,93 | 0,96 · 0,81 · 0,96 |
| Padrões nunca vistos | 0,19 · 0,67 · 0,30 | 0,37 · 0,41 · 0,37 | 0,74 · 0,56 · 0,37 |
| Mudança de regra, 64 demonstrações | 0,58 · 0,67 · 0,83 | 0,58 · 0,33 · 0,75 | 0,42 · 0,58 · 1,00 |
| Retenção | 0,79 · 0,88 · 0,97 | 0,94 · 0,85 · 0,97 | 0,91 · 0,97 · 0,94 |
| Correções recebidas (mil) | 162 · 149 · 152 | 142 · 143 · 129 | 150 · 139 · 128 |

**Fechamento (escolha técnica do agente pela validação, decisão 017):**

- No critério principal, 0,75 e 0,9 empatam: a mesma média da curva e diferenças de até 0,04 entre sementes. Ambos superam 0,5 e 0,25.
- Desempate pela estabilidade: com 0,9, a média das sementes chega a 0,90 em 13.000 experiências e não volta a cair até 16.000; com 0,75 e 0,5, ela oscila em torno do limiar.
- As medidas explicativas também favorecem 0,9 (contrafactual e pares novos), mas não decidem a escolha (decisão 017), e as de padrões nunca vistos e de mudança de regra seguem muito variáveis entre sementes.
- **Configuração candidata:** C + DAgger com `correction_fraction = 0,9`.
- **Quantidade proposta:** 16.000 experiências, em vez das ~14.000 da proposta anterior. Em 14.000, a semente 0 ainda estava abaixo de 0,90 (0,88); 16.000 dá margem dentro dos dados medidos. Proposta, não decisão: depende da emenda e do tempo real no piloto. Estimativa não medida: com um processo só, o treino principal levaria ~35 a 45 min, e com a fase de poucos exemplos (22 min com a referência antiga) o total ficaria em ~60 a 70 min, dentro dos 90 propostos.
- Limitações: 3 sementes; validação de 60 tarefas por semente (±0,05 por ponto); tempos medidos com processos em paralelo, que não valem como custo formal.

### 21/10/2026 — Passo 4: motor de formação de abstrações implementado

[engine.py](../../next_ai/abstraction/engine.py) segue o desenho adotado acima, sem dependências novas e sem GPU na versão isolada. Condições guardadas como máscaras de bits: testar se uma unidade se aplica é uma operação.

**Ajustes feitos durante a implementação, cada um motivado por um diagnóstico** (sondagens rápidas com 1.000 experiências, semente 0, validação e grupos reservados da origem `validation`; não são resultados do protocolo):

| Versão | Validação | Combinações novas | Cadeias de 3 | Padrões nunca vistos | Pares novos | Problema encontrado |
|---|---|---|---|---|---|---|
| 1. Aceitação por precisão ≥ 0,85 | 0,97 | 1,00 | 0,94 | 0,76 | 1,00 | Com padrão novo, nenhuma unidade se aplicava: "abra a porta" é ambíguo quando há portas de distração (precisão ~0,7), foi rejeitada e sobraram unidades presas a padrões |
| 2. + aplicação por analogia (unidade com menos condições violadas) | 0,98 | 1,00 | 0,94 | 0,73 | 1,00 | A analogia escolhia o objeto errado, porque as unidades certas continuavam específicas demais |
| 3. + aceitação por ganho de previsão (aceita abaixo de 0,85 se acerta pelo menos tanto quanto a biblioteca nos mesmos casos) | 0,98 | 1,00 | 1,00 | 0,82 | 1,00 | Unidades que decoram casos venciam a comparação na própria memória |
| 4. + compressão (a unidade geral absorve os seus casos particulares e eles saem da comparação) | 0,88 | 1,00 | 1,00 | 0,93 | 1,00 | Oscila no meio do treino; com 2.000 experiências: validação 0,97, padrões nunca vistos 0,98, 62 unidades |

Ablações na versão 4 (1.000 experiências): **sem relações**, padrões nunca vistos 0,49 e pares novos 0,30, com o restante parecido; **sem face experimental**, o motor junta tudo em poucas unidades genéricas demais e a validação cai a 0,10.

Exemplo de unidade formada (traduzida só para leitura): *pegar(alvo) se o alvo é do tipo chave, não está seguro, e existe um parceiro com o atributo 1 igual ao atributo 1 do alvo*, ou seja, "pegue a chave que combina com alguma fechadura", sem nenhum padrão decorado.

Protocolo reduzido (`--quick`, 300 experiências, 5 tarefas externas por família): 6 s; acerto externo no treino 1,00; combinações novas e cadeias de 3 com E90 = 0; baú com E90 = 4; padrões nunca vistos com 13 de 15 famílias em E90 = 0; mudança de regra com E90 = 16; retenção 1,00.

Testes: percepção (cenas, marcas, histórico e revelação), motor que **nunca lê nomes de símbolos** (vocabulário vendado), recuperação do procedimento da porta, transferência da igualdade para padrões nunca vistos (e queda sem relações), ações sempre bem formadas, snapshot e absorção. 53 testes na suíte.

Limitações: a premissa de percepção e a linguagem de condições foram desenhadas com este tipo de mundo em mente (relacional, com objetos e atributos); a face neural é mínima (analogia por contagem de condições, ou a rede acoplada); as unidades são de um passo, e os procedimentos aparecem como cadeias de unidades ligadas pela "última ação", não como macros.

### 21–22/10/2026 — Piloto do passo 5: motor contra a referência

Protocolo registrado (4.000 experiências, 60 min, conjunto externo **de desenvolvimento**), sementes 0, 1 e 2, PC de casa. Registros em [experiments/v2/runs/](../../experiments/v2/runs/) (`20261022T0*`). As variantes do motor rodaram uma de cada vez; o Transformer e o motor acoplado, em lotes de 3 em paralelo, então os tempos deles valem como indicação, não como custo formal.

| Medida (s0 · s1 · s2) | Transformer (DAgger 0,9) | Motor isolado | Motor + Transformer | Sem relações | Sem face experimental |
|---|---|---|---|---|---|
| Acerto externo no treino | 0,80 · 0,80 · 0,86 | 0,89 · 0,94 · 0,97 | 0,97 · 0,95 · 0,97 | 0,87 · 0,96 · 0,45 | 0,11 · 0,07 · 0,04 |
| Contrafactual (ambas) | 0,51 · 0,51 · 0,61 | 0,94 · 1,00 · 0,98 | 0,98 · 0,90 · 0,95 | 0,90 · 0,98 · 0,31 | 0 |
| Retenção | 0,76 · 0,80 · 0,84 | 0,89 · 0,70 · 0,95 | 0,96 · 0,97 · 0,95 | 0,35 · 0,89 · 0,00 | 0,15 · 0,09 · 0,06 |
| Mudança de regra, E90 | não domina com 64 | 8 · 8 · 8 | 8 · 8 · 4 | 8 · 4 · 16 | não domina |
| Combinações novas, dominadas | 0/3 em todas | 3/3 em todas | 3/3 em todas | 3/3 em todas | 0/3 |
| Cadeias de 3, dominadas | 0/6 em todas | 6/6 em todas | 6 · 5 · 6 de 6 | 6/6 em todas | 0/6 |
| Baú, dominadas | 0/4 em todas | 4/4 (E90 2 a 4) | 4/4 (E90 2 a 4) | 4 · 3 · 2 de 4 | 0/4 |
| Padrões nunca vistos, dominadas | 8 · 8 · 11 de 15 | 13 · 13 · 15 de 15 | 15/15 em todas | 15/15 em todas | 1 · 1 · 0 |
| Acerto sem demonstração, padrões nunca vistos | 0,69 · 0,63 · 0,70 | 0,87 · 0,93 · 0,91 | 0,95 · 0,90 · 0,97 | 0,50 · 0,64 · 0,29 | ~0,07 |
| Tempo (min) | 48 · 48 · 43 | 1,0 · 0,7 · 0,8 | 8,5 · 14,5 · 8,9 | 1,9 · 1,8 · 2,5 | 3,6 · 3,6 · 3,9 |

A regra de decisão aplicada ao motor isolado contra o Transformer, **relaxada** para 3 sementes e sem a exigência de referência competente, daria vantagem nos 4 grupos reservados (razão das demonstrações até dominar de 0,009 a 0,11; custo 0,02×). **Isso não é uma confirmação de H1.** Os motivos:

1. A referência ficou abaixo da condição mínima de 0,90 (emenda de 16.000 experiências ainda pendente).
2. A regra exige pelo menos 5 sementes e o conjunto externo final, escolhido por um avaliador separado depois de congelar as configurações (decisão 017).
3. **Assimetria de desenvolvimento:** o motor foi ajustado (analogia, aceitação por ganho de previsão, compressão) olhando o acerto nos grupos reservados da origem `validation`; a referência foi calibrada só com as famílias de treino. Nenhum dos dois viu a origem `external`, mas o motor teve mais chances de se ajustar à transferência.
4. **Premissas do motor:** a percepção de eventos e a linguagem de condições (objetos, atributos, igualdade) foram desenhadas conhecendo este mundo. As ablações mostram que a relação de igualdade responde pelos padrões novos, e a face experimental por quase todo o resto. Falta o controle com memória consultável (decisão 017).
5. Os tempos do Transformer e do motor acoplado foram medidos em paralelo.

Leitura (interpretação, não conclusão):
- Neste mundo, unidades explícitas com relações e evidência aprendem tarefas inéditas com pouquíssimas demonstrações, ou nenhuma, onde o Transformer não aprende com 64.
- O motor isolado oscila: a validação varia entre 0,87 e 0,97 durante o treino, e a retenção caiu a 0,70 numa semente. As regras continuam sendo trocadas depois de aprendidas.
- O **acoplamento** resolve a instabilidade: a rede decide quando nenhuma unidade é confiável, e o resultado foi o melhor em quase tudo, com retenção de 0,95 a 0,97. As duas formas de aprender se complementam.
- Sem relações, o motor ainda domina as famílias, mas precisa de mais demonstrações e fica instável (retenção 0,00 numa semente). Sem face experimental, não aprende.

**Próximos passos propostos (decisão do usuário):** confirmar a emenda e rodar a referência calibrada (16.000 experiências); implementar o controle com memória consultável; congelar as configurações; avaliação formal com ≥ 5 sementes e a semente externa escolhida por um avaliador separado; e testar o motor num mundo com relações que ele não conhece (por exemplo, "maior que" em vez de "igual"), para medir o peso das premissas de linguagem.

### 22/10/2026 — Registro prévio: teste de relação nova, nível 2 (decisão 024)

Registrado **antes** de qualquer execução. O motor fica congelado na tag `motor-piloto-1`; a referência usa a configuração calibrada (C + DAgger 0,9). Protocolo com a emenda da decisão 023.

**Pergunta:** o motor forma uma abstração que a sua linguagem consegue expressar, mas que ele nunca usou, a partir de poucas demonstrações?

**Mundo v3:** igual à v2, mais um objeto novo, a **etiqueta** (`kind:label`), e um grupo novo de famílias, `new_relation`, que nunca aparece no treino:

| Família | Tarefa |
|---|---|
| `label:box`, `label:drawer`, `label:door` | Pegar a gema. Há 2 ou 3 recipientes **do mesmo tipo**, com padrões diferentes, e a gema está dentro de um deles. No chão, uma etiqueta com o **mesmo padrão** do recipiente certo. Pode haver um recipiente extra de outro tipo |

- O tipo e a posição não revelam o recipiente certo; só a igualdade entre o padrão da etiqueta e o do recipiente.
- **Expressável com as primitivas atuais:** "abra X se existe um parceiro do tipo etiqueta com o atributo 1 igual ao de X". **Nunca usada:** no treino, a igualdade só serviu para escolher chaves.
- **Informação suficiente:** as demonstrações mostram o professor abrindo sempre o recipiente que combina com a etiqueta. Ninguém recebe a regra pronta.
- **Avaliação estrita nesse grupo:** a tarefa só conta como resolvida com o número mínimo de passos (fator 1, não 2). Com fator 2, abrir os recipientes ao acaso, um depois do outro, cabe no limite e passaria. Acerto esperado ao acaso: 1/2 a 1/3.
- O grupo entra como diagnóstico, fora da regra de decisão de H1. As outras fases do protocolo continuam iguais.

**Critérios, definidos antes de rodar (3 sementes, piloto):**
- **Formou a abstração:** domina (E90) pelo menos 2 das 3 famílias com até 16 demonstrações em pelo menos 2 das 3 sementes, **e** a biblioteca contém uma unidade que relaciona o recipiente à etiqueta pela igualdade de atributos.
- **Não formou:** não domina nenhuma família com 64 demonstrações em nenhuma semente.
- Entre os dois: formação parcial, descrita com as curvas.
- Os mesmos números são registrados para o Transformer e para o motor acoplado, sem critério de vitória: o objetivo é saber se o motor generaliza além do que foi desenhado, não comparar.

**O que não vale:** mudar o motor, os limites de aceitação ou a percepção depois de ver os resultados. Se isso acontecer, a rodada vira exploratória e precisa de um teste novo.

### 22/10/2026 — Resultado do teste de nível 2: motor congelado

Motor na tag `motor-piloto-1`, sem alteração (conferido com `git diff`). Mundo v3 no commit seguinte ao registro prévio; protocolo com a emenda da decisão 023. Registros em [experiments/v3/runs/](../../experiments/v3/runs/).

| Semente | Experiências até dominar o treino | Acerto externo no treino | E90 `label:box` · `label:drawer` · `label:door` | Famílias com E90 ≤ 16 |
|---|---|---|---|---|
| 0 | 1.194 (parou ao dominar) | 0,96 | 16 · 16 · 8 | 3 |
| 1 | 1.133 | 0,98 | 16 · 64 · 16 | 2 |
| 2 | 2.219 | 0,99 | não domina · não domina · 16 | 1 |

**Inspeção da biblioteca**, reproduzindo o protocolo de cada semente com o motor congelado: antes das demonstrações de etiqueta, **nenhuma** unidade de abrir recipiente tinha condição de igualdade. Depois de 16 demonstrações de cada família, em todas as sementes, a unidade de abrir daquele tipo foi **revisada** e ganhou a condição *existe um parceiro com o atributo 1 igual ao do alvo*. Exemplo (semente 0): *lift(alvo) se o alvo é uma caixa, sem ação anterior, ainda fechada, e existe um parceiro com o atributo 1 igual ao do alvo*. Na semente 2, as unidades de caixa e gaveta ficaram com um padrão constante junto da relação (`pattern:10`, `pattern:1`), o que explica por que não dominou essas famílias.

**Veredito pelos critérios registrados: formou a abstração.** Duas das três sementes dominaram pelo menos 2 famílias com até 16 demonstrações, e a biblioteca contém a unidade que relaciona o recipiente à etiqueta pela igualdade.

Ressalvas:
- A unidade não cita o tipo "etiqueta": a condição é "algum parceiro com o mesmo padrão". Neste mundo, só a etiqueta compartilha o padrão do recipiente, então as duas regras são equivalentes aqui, mas não necessariamente num mundo com mais coincidências.
- A relação foi formada por revisão, reaproveitando a igualdade que o motor já sabia usar. É o nível 2 por definição; não diz nada sobre o nível 3 (relações que a linguagem não expressa).
- 3 sementes, piloto; uma semente ficou presa a padrões decorados.

**Motor acoplado ao Transformer** (mesmo motor congelado; a rede decide quando nenhuma unidade é confiável). A primeira tentativa quebrou ao ver a etiqueta: a rede tinha o vocabulário fixo em 48 símbolos, e a v3 tem 49. Defeito corrigido (o tamanho agora vem do mundo, com checagem e teste), sem mexer no motor; os logs das tentativas falhas foram guardados.

| Semente | E90 `label:box` · `label:drawer` · `label:door` | Famílias com E90 ≤ 16 | Acerto externo no treino | Tempo |
|---|---|---|---|---|
| 0 | 16 · 16 · 32 | 2 | 0,97 | 4,0 min |
| 1 | 4 · 8 · 8 | 3 | 0,94 | 4,8 min |
| 2 | 16 · 64 · 16 | 2 | 0,98 | 6,0 min |

O acoplado domina as 3 famílias em todas as sementes, inclusive na semente 2, em que o motor isolado ficou preso a padrões decorados: a rede cobre os casos em que as unidades ainda não são confiáveis.

**Transformer sozinho** (C + DAgger 0,9, protocolo emendado). As sementes 1 e 2 rodaram duas vezes ao mesmo tempo, por engano, depois que a sessão do agente caiu. As cópias deram resultados idênticos e estão em `experiments/v3/runs/duplicadas/`; os tempos dessas sementes foram medidos com dois processos em paralelo.

| Semente | Experiências até dominar o treino | Acerto externo no treino | `new_relation`: dominadas · acerto sem demonstração · melhor acerto até 64 | Tempo |
|---|---|---|---|---|
| 0 | 8.000 | 0,88 | 0 de 3 · 0,40 · 0,38 · 0,42 · até 0,54 | 43 min |
| 1 | 12.000 | 0,93 | 0 de 3 · 0,38 · 0,40 · 0,52 · até 0,54 | 60 min |
| 2 | 8.500 | 0,91 | 0 de 3 · 0,38 · 0,46 · 0,28 · até 0,52 | 52 min |

- Com 64 demonstrações, o Transformer não passou de 0,54 em nenhuma família de etiqueta. Com 2 ou 3 recipientes, escolher ao acaso acerta 1/3 a 1/2, então esse acerto é compatível com chute.
- Nos outros grupos, com a referência calibrada e o protocolo emendado: combinações novas 0 · 1 · 0 de 3; cadeias de 3 nenhuma; baú 0 · 0 · 1 de 4; padrões nunca vistos 8 · 13 · 13 de 15; mudança de regra sem domínio com 64; retenção 0,87 a 0,91. Os 90 minutos bastaram para todas as sementes.

### 22/10/2026 — Fechamento do teste de nível 2

| | Famílias de etiqueta dominadas (s0 · s1 · s2) | Sementes que cumprem o critério | Unidade relacional na biblioteca |
|---|---|---|---|
| Motor isolado | 3 · 3 · 1 | 2 de 3 | Sim, nas 3 sementes, formada por revisão |
| Motor + Transformer | 3 · 3 · 3 | 3 de 3 | (mesmo motor) |
| Transformer | 0 · 0 · 0 | — | — |

- **Pelo critério registrado antes da execução, o motor formou a abstração nova.** A igualdade, antes usada só para escolher chaves, foi reaproveitada para escolher qual recipiente abrir, a partir de 16 demonstrações ou menos, sem nenhuma mudança no motor.
- O Transformer, com 64 demonstrações, ficou no nível do acaso.
- Isso vale para o **nível 2**: o motor recombinou uma relação que a sua linguagem já expressava. Não mostra que ele invente relações novas (nível 3), e uma das unidades formadas não especifica o tipo do parceiro.
- Ainda é piloto: 3 sementes, conjunto externo de desenvolvimento, e o controle com memória consultável não foi feito.

**Pendências para quando o trabalho for retomado** (sem execução agora, por pedido do usuário):
- Nível 3: uma relação que a linguagem atual não expressa, com informação suficiente para descobri-la, e um mecanismo que permita ao motor criar uma forma nova de condição.
- Controle com memória consultável (decisão 017).
- Ablações mais finas da face experimental: aceitação, histórico de evidências, revisão e compressão separadamente.
- Comparação formal: configurações congeladas, ≥ 5 sementes e semente externa escolhida por um avaliador separado.
- Estabilidade do motor isolado (oscilação da validação e uma retenção de 0,65 no v3, semente 0).
