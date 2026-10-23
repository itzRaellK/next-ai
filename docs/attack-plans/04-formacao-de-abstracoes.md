# Plano de ataque 04 — Formação de abstrações

Data de criação: 20/10/2026.

Estado: plano ativo e prioritário (decisões 016 e 024). Passos 1 a 4 concluídos; piloto do passo 5 feito (3 sementes, sem validade formal). Próxima entrega: avaliação formal de H1, cujo roteiro e bloqueios estão no fim deste plano.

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
| Metaplasticidade | Parcial: decaimento das evidências; confiança acumulada torna a regra mais estável | Versão simples; a completa exige medir antes |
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

### 22/10/2026 — Retomada da avaliação formal de H1 (decisão 024)

O plano 08 terminou com M1 a M3 refutadas e a configuração B preservada como instrumentação ([diagnóstico das revisões](../plans/diagnostico-revisoes.md)). A prioridade volta a ser H1. Também ficou confirmado que o motor isolado reproduz exatamente, no PC do trabalho, os resultados do piloto feito no PC de casa.

Roteiro, na ordem:

- [x] **Controle com memória consultável** (decisões 017 e 025): implementado em [retrieval_baseline.py](../../next_ai/abstraction/retrieval_baseline.py), com testes; descrição abaixo.
- [x] **Referência calibrada:** C + DAgger 0,9 com 16.000 experiências; robusta na validação nos dois PCs (médias 0,949 e 0,948 em 600 tarefas).
- [x] **Congelar** as configurações do motor, da referência e do controle, sem novos ajustes: tag `h1-congelado` (decisão 028).
- [ ] **Semente externa final** escolhida por um avaliador separado, depois do congelamento (decisão 017). Roteiro pronto em [avaliacao-formal-h1.md](../plans/avaliacao-formal-h1.md).
- [ ] **Avaliação formal:** pelo menos 5 sementes por aprendiz, regra de decisão de `protocol.decide`, todos na mesma máquina.

**Decididos pelo usuário em 22/10/2026 (decisão 025):** orçamento de 90 min e até 16.000 experiências por execução formal; avaliação formal no PC de casa; avaliador separado obrigatório. Os bloqueios abaixo ficam como histórico.

**Bloqueios registrados antes da decisão 025:**

1. **Orçamento:** o limite de 1 hora por execução foi reafirmado em 22/10/2026 (decisão 023). Com 16.000 experiências, a estimativa medida no PC de casa é de 60 a 70 min para o protocolo da referência, acima do limite. Opções: aprovar a emenda de 90 min só para a avaliação formal, valendo igualmente para todos os aprendizes; ou baratear a fase de poucos exemplos, o que muda o protocolo registrado; ou aceitar a referência abaixo de 0,90, o que torna a comparação inválida pela regra. Recomendação do agente: a emenda de 90 min.
2. **Máquina:** pela decisão 021, a comparação formal roda no PC de casa. Rodar no PC do trabalho exige revisar essa decisão, e os tempos da regra de custo passam a ser os desta máquina.
3. **Avaliador separado:** quem escolhe a semente externa final não pode ser o agente que desenvolve.

### 22/10/2026 — Controle com memória consultável

**O que é.** A mesma rede da referência (Transformer de ~810 mil pesos, C + DAgger 0,9) com uma diferença: antes do episódio atual, o contexto recebe as 2 demonstrações mais parecidas que ela já recebeu. A busca compara só o começo observado do episódio (objetivo e objetos vistos, antes da primeira ação), contando que IDs aparecem e medindo a semelhança de cosseno. A rede treina no mesmo formato, com a perda só no episódio atual, para aprender a aproveitar o que a memória traz.

**Para que serve.** O motor de abstrações também consulta experiências: ele testa regras na memória episódica. Se ele vencer a referência simples, a vantagem pode vir só de recuperar experiências, e não de formar regras. Este controle recupera experiências sem formar regras. Se ele empatar com o motor, a explicação "regras reutilizáveis" perde força (decisão 017).

**Regras de informação, verificadas em testes:**

- a memória guarda só demonstrações recebidas em `learn`, com a experiência de origem; avaliar não acrescenta nada;
- os vizinhos de uma demonstração são escolhidos quando ela chega, entre as anteriores;
- ação e treino usam a mesma busca;
- `snapshot`/`restore` devolvem a memória, para cada família reservada partir do mesmo ponto.

**Custos medidos à parte** (`record["retrieval"]`): itens e bytes das chaves (armazenamento); buscas e segundos de busca (recuperação); tokens recuperados lidos por ação e tokens de treino (inferência e treino).

**Limitações:**

- A semelhança por contagem de IDs é simples e pode trazer demonstrações de outra família.
- Sem ID livre no vocabulário, não há separador entre episódios; os eventos de objetivo e de sucesso marcam as fronteiras.
- O contexto maior encarece treino e ação; no protocolo reduzido, a rede leu 1,3 token recuperado para cada token do próprio episódio (~2,3× ao todo por ação).
- O número de vizinhos (2) foi escolhido pelo tamanho do contexto (512 tokens), sem calibração.

**Uso:** `run_baseline --memoria` e `diagnose_baseline --memoria`, com `--neighbors`; `run_baseline` também aceita `--experiences`, `--time-limit` e `--pasta` para a emenda.

**Teste de direção no PC do trabalho (22/10/2026, a pedido do usuário; diagnóstico de desenvolvimento, fora da avaliação formal).** Referência e controle lado a lado, semente 0, C + DAgger 0,9, 4.000 experiências, validação; dois processos em paralelo ([registros](../../experiments/v2/diagnostics/), `dev-trabalho-*-4k`).

| Medida | Referência | Memória consultável |
|---|---|---|
| Acerto sozinho, curva (500 → 2.500 → 4.000) | 0,50 → 0,80 → 0,77 | 0,23 → 0,65 → 0,77 |
| Padrões nunca vistos | 0,44 | 0,59 |
| Pares novos de padrões conhecidos | 0,67 | 0,63 |
| Contrafactual (35 pares) | 0,46 | 0,37 |
| Mudança de regra, acerto com 16 / 64 demonstrações | 0,92 / 0,92 | 0,75 / 0,83 |
| Retenção | 0,70 | 0,70 |
| Tempo · pico de VRAM reservada | 842 s · 322 MB | 1.134 s (1,35×) · 604 MB |
| Correções recebidas | 55 mil | 75 mil |

Custos do controle: 5.235 buscas em 8 s no total (desprezível); 85 tokens recuperados lidos por ação, além de 73 do próprio episódio; memória de chaves de 7,7 MB.

Leitura (interpretação, não conclusão, com 1 semente):

- O controle funciona e alcança a referência ao fim de 4.000 experiências, mas começa mais devagar: precisa aprender a usar o contexto extra.
- Ele generalizou melhor para padrões nunca vistos e se readaptou pior. Isso é coerente com consultar experiências antigas: elas ajudam em casos novos e atrapalham quando a regra mudou.
- Ponto de atenção para o orçamento: a 1,35× o tempo da referência, e com a referência estimada em ~75 min por execução no PC de casa com 16.000 experiências, o controle pode passar dos 90 min. Isso precisa ser medido no PC de casa antes do congelamento.

### 22/10/2026 — Preparação de H1 conforme o parecer do revisor (decisão 026)

**Feito no PC do trabalho, antes do benchmark de casa:**

- [x] Tempo por fase (`treino`, `avaliacao_treino`, `poucos_exemplos`, `mudanca_de_regra`) e por tipo de trabalho (`act_s`, que inclui a recuperação da memória; `learn_s`; `other_s`, que é mundo, professor e protocolo) em `record["timing"]`. Só mede: o aprendiz não muda.
- [x] Supervisão em `record["supervision"]`: demonstrações e seus tokens, correções e seus tokens. Episódios e passos já estavam em `experiences` e `env_steps`; as buscas da memória, em `record["retrieval"]`.
- [x] Truncamento da memória consultável: o pior caso medido é 2 vizinhos × 73 tokens mais a tentativa mais longa (177 tokens), 323 tokens contra um contexto de 512. O episódio atual nunca é cortado; virou teste. As outras verificações da seção 8 já tinham teste: memória sem tarefas de avaliação, vizinhos só do passado, custos registrados, `snapshot`/`restore`.
- [x] `diagnose_baseline --final-tasks N`: acerto sozinho final em N tarefas de validação, para medir a robustez da referência com menos ruído que os pontos de 60 tarefas.
- 80 testes Python.

**Roteiro no PC de casa** (`git pull` na branch `research/morphogenic-memory`, depois `python -m scripts.run_tests`):

1. **Bench rápido** (~10 min): `python -m scripts.run_h1 --maquina casa --rapido --seeds 0` e `python -m scripts.compare_h1 --maquina casa --outra trabalho --rapido`.
2. **Robustez da referência**, só validação, sementes 0 a 4: `python -m scripts.diagnose_baseline --label robustez-16k --seed S --experiences 16000 --every 1000 --dagger --recent-fraction 0.5 --correction-fraction 0.9 --final-tasks 600 --time-limit 14400`. Mede qualidade, não custo, então pode rodar em paralelo, como na calibração; o limite de 4 h impede que a lentidão do paralelo corte a medida final.
3. **Ensaio de 1 semente completo**, um aprendiz por vez: `python -m scripts.run_h1 --maquina casa --seeds 0`, cerca de 4 a 5 h. Dá o tempo real de cada aprendiz com 16.000 experiências e a divisão por fase, sobretudo a da memória consultável contra os 90 min.
4. Com os dois resultados: resolver o orçamento da memória (decisão 026) e confirmar a robustez da referência. Depois, congelar, com o commit do código separado do da documentação, e acionar o avaliador separado.

**Critério de robustez, registrado antes de rodar (22/10/2026; o usuário mandou seguir com os testes):** a referência é considerada robusta se o acerto final em 600 tarefas de validação ficar ≥ 0,90 nas 5 sementes, com média ≥ 0,92. Se não ficar, não há recalibração automática: as opções voltam ao usuário.

### 22–23/10/2026 — Ensaio completo de H1 no PC do trabalho

**Ensaio, não avaliação formal:** conjunto externo de desenvolvimento (semente 0, já conhecido do desenvolvedor), PC do trabalho, configurações não congeladas formalmente e sem avaliador separado. Código `ee5db6a` (os registros marcam "modificado" só por causa dos arquivos de resultado ainda não versionados; o código não mudou). Um aprendiz por vez, cubo aberto. Registros em [experiments/v2/runs/h1-trabalho/](../../experiments/v2/runs/h1-trabalho/); a fila toda levou ~10 h, e não as 18–22 h estimadas.

**Robustez da referência** (validação, 16.000 experiências, 5 sementes em paralelo): acerto final em 600 tarefas de 0,957 · 0,940 · 0,957 · 0,915 · 0,975, média 0,949. **Cumpre o critério registrado** (≥ 0,90 em todas, média ≥ 0,92).

| Aprendiz (5 sementes) | Acerto externo no treino | Retenção | Famílias reservadas dominadas (de 28) | Mudança de regra dominada | Correções (mil) | Tempo (min) |
|---|---|---|---|---|---|---|
| Transformer | 0,90–0,96 (média 0,94) | 0,92–0,96 | 9–16 | 1 de 5 (E90 = 64) | 144–172 | 40–45 |
| Transformer com memória | 0,84–0,93 (**média 0,90**) | 0,86–0,92 | 9–14 | 0 de 5 | 175–233 | 56–64 |
| Motor isolado | 0,87–0,99 (0,96) | 0,89–0,98 | 26–28 | 4 de 5 (E90 4–16) | 81–102 | ~2 |
| Motor acoplado | 0,99 | 0,95–0,98 | **28 em todas** | 5 de 5 (E90 4–16) | 74–75 | ~16 |

**`protocol.decide`, sem alterações:** **confirmada** nos 4 pareamentos (motor isolado e acoplado contra o Transformer e contra a memória consultável). Razão das demonstrações até dominar entre 0,008 e 0,105 em todos os grupos reservados; custo de 0,05× (isolado) e 0,37× (acoplado) o da referência.

Leitura (do ensaio, não de H1):

- Com 16.000 experiências, a referência ficou competente (0,94 no externo; retenção 0,92–0,96) e passou a dominar 9 a 16 famílias novas, mas continua precisando de muito mais demonstrações que o motor, e quase não se readapta à mudança de regra.
- A memória consultável cabe no orçamento (60 min de 90; 1,43× a referência), mas foi pior que a referência sem memória em quase tudo.
- **Riscos para a avaliação formal:** a média da memória consultável ficou em 0,902, colada no mínimo de 0,90, com uma semente em 0,84; num conjunto externo novo, a comparação contra ela pode sair "inválida". A referência sem memória teve uma semente exatamente em 0,90.
- Próximo: o mesmo no PC de casa (bench, robustez e `run_h1 --maquina casa`); depois, congelamento e avaliador separado.

**Parecer do revisor sobre o ensaio** ([documento](../plans/parecer-revisor-2026-10-23.md)). H1 foi confirmada pelo critério **no ensaio**, não na avaliação formal. A vantagem pode vir em parte das primitivas do motor, e a conclusão fica restrita ao ambiente v2. Contrato conferido: o mínimo de 0,90 da referência vale **pela média** das sementes, como registrado; a regra usa intervalo de 95% pareado; a supervisão fica fora da regra (decisão 026). Pendências antes de congelar: corrigir o detector de alterações e observar a memória consultável no PC de casa.

### 22–23/10/2026 — Roteiro no PC de casa: etapas 1 e 2

**Etapa 1, bench rápido** (`run_h1 --maquina casa --rapido --seeds 0`; protocolo reduzido, sem valor para H1). Tempo por execução, casa × trabalho: Transformer 5,3 × 4,5 min (1,16×); memória consultável 7,1 × 5,2 min (1,37×); motor 0,1 × 0,1 min (0,92×); motor acoplado 1,2 × 1,0 min (1,16×). O motor deu resultados idênticos nas duas máquinas; as redes, não (diferenças numéricas entre CUDA e ROCm). O PC de casa é mais lento para as redes; a ação roda na CPU, um token por vez. Ponto de atenção: com 1,37×, a memória consultável pode passar dos 90 min com 16.000 experiências. A etapa 3 mede isso.

**Etapa 2, robustez da referência** (`diagnose_baseline --label robustez-16k`, C + DAgger 0,9, 16.000 experiências, só validação, 5 sementes em paralelo; registros `robustez-16k-casa-seed*.json` em [experiments/v2/diagnostics/](../../experiments/v2/diagnostics/); os `robustez-16k-seed*.json` sem o sufixo são do PC do trabalho).

| Semente | 0 | 1 | 2 | 3 | 4 | Média |
|---|---|---|---|---|---|---|
| Acerto sozinho final em 600 tarefas de validação | 0,925 | 0,938 | 0,973 | 0,932 | 0,970 | 0,948 |
| Últimos 5 pontos da curva (60 tarefas cada) | 0,82 a 0,93 | 0,88 a 0,98 | 0,90 a 0,97 | 0,87 a 0,92 | 0,92 a 0,97 | — |
| Tempo (min, 5 em paralelo) | 62 | 54 | 58 | 61 | 59 | — |

**Pelo critério registrado antes de rodar, a referência é robusta:** ≥ 0,90 nas 5 sementes (mínimo 0,925) e média ≥ 0,92 (0,948). A margem é pequena (0,025 na pior semente), e os pontos de 60 tarefas oscilam o bastante (0,82 a 0,98) para justificar a medida final com 600. Isso diz respeito à validação; o risco de a referência ficar abaixo de 0,90 no conjunto externo continua (decisão 026).

**Etapa 3, ensaio completo de 1 semente** (`run_h1 --maquina casa --seeds 0`; um aprendiz por vez, 16.000 experiências sem parada antecipada, limite de 90 min, conjunto externo de desenvolvimento; [registros](../../experiments/v2/runs/h1-casa/)). Pausada a pedido do usuário depois do motor isolado e retomada em 23/10/2026. Na retomada, a `.venv` precisou ser recriada: a pasta do Python 3.12 (`C:\GameDev\Cursos`) tinha sido apagada. O Python 3.12.10 foi reinstalado a partir do pacote oficial do NuGet em `C:\Python312`, com as mesmas dependências do `requirements.txt`, e a suíte passou antes de retomar.

| Aprendiz | Tempo | Treino · poucos exemplos · mudança de regra (min) | Agir · aprender (min) | Acerto externo no treino | Retenção | Famílias reservadas dominadas (de 28) | Mudança de regra, E90 | Correções do professor |
|---|---|---|---|---|---|---|---|---|
| Transformer | 54,4 min | 36,2 · 15,5 · 1,8 | 40,1 · 12,4 | 0,93 | 0,92 | 11 | não domina | 172 mil |
| Transformer + memória | **84,0 min** | 58,1 · 22,0 · 2,4 | 61,9 · 19,6 | **0,88** | 0,87 | 11 | não domina | 217 mil |
| Motor | 2,7 min | 2,5 · 0,2 · 0,0 | 0,5 · 1,3 | 0,96 | 0,98 | 26 | 8 | 102 mil |
| Motor + Transformer | 15,7 min | 14,4 · 0,8 · 0,4 | 4,3 · 10,5 | 0,99 | 0,99 | 28 | 4 | 73 mil |

- **Orçamento:** todos couberam nos 90 min. A memória consultável ficou com 6 min de folga (84,0 min); cabe, mas sem margem para variação. O tempo dela vai para agir (62 min): o contexto maior torna cada passo da decodificação mais caro.
- **Validade:** a referência ficou em 0,93 no conjunto externo de desenvolvimento, acima do mínimo. A memória consultável ficou em 0,88 nesta semente. A regra de H1 exige o mínimo só da referência, mas um controle abaixo de 0,90 enfraquece a comparação com ele, e isso precisa ser decidido antes do congelamento.
- Com 1 semente, `protocol.decide` declara as comparações inválidas (mínimo de 5 sementes), como esperado: o ensaio mede tempo e viabilidade, não H1.

**Pendências para o usuário antes de congelar:** (1) aceitar a memória consultável com 6 min de folga ou otimizar sem mudar o comportamento (decisão 026); (2) o que fazer se o controle ficar abaixo de 0,90; (3) acionar o avaliador separado.

### 23/10/2026 — Pontos fechados e congelamento (decisão 028)

- Detector de alterações corrigido (só o código conta, com a lista do que difere) e testado.
- Verificação antes de congelar: mundo v2 idêntico ao do ensaio; motor e acoplado reproduzem exatamente os registros do bench do código do ensaio.
- Código congelado na tag `h1-congelado` (`d117206`); este registro é documentação.
- Regras fixadas antes da avaliação: comparação principal motor isolado × Transformer; controle com memória obrigatório para declarar H1 completa; memória consultável com 2 vizinhos e sem repetição se passar de 90 min. Roteiro do avaliador separado em [avaliacao-formal-h1.md](../plans/avaliacao-formal-h1.md).
- **A avaliação formal não foi rodada** (pedido do usuário). Próximo: acionar o avaliador separado quando o usuário autorizar.
