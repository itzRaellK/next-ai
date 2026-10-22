# Arquitetura própria — formação de abstrações

Registro de 20/10/2026. Direção confirmada pelo usuário para desenvolvimento (decisões 015 a 017). Estado de cada parte:

| Parte | Estado |
|---|---|
| Ambiente sintético (seção 7) | Versão 2 implementada e revalidada (decisão 018); a v1 está registrada no plano 04 |
| Protocolo e regra de decisão (seção 8) | Implementados e verificados, com as emendas da decisão 017 |
| Referência com unidades fixas (seção 9) | Implementada; primeira execução exploratória medida; em calibração |
| Motor de formação de abstrações (seção 3) | **Proposta**: não implementado, não autorizado nesta etapa |
| Hipóteses H1–H5 | Nenhuma testada |

Este documento consolida a discussão sobre uma nova forma de IA, que começou como um desvio do assistente do escritório e virou o objetivo do projeto (decisão 022). Contribuições de outros agentes trazidas pelo usuário foram incorporadas. O plano de execução fica no [plano de ataque 04](../attack-plans/04-formacao-de-abstracoes.md).

## Pergunta central

Como as unidades fundamentais de uma inteligência podem **surgir** da experiência, em vez de serem fixadas antes do treino? E uma máquina que cria e reutiliza suas próprias abstrações se torna um aprendiz progressivamente mais eficiente?

A meta não é reproduzir um cérebro acelerado nem construir um LLM maior. É investigar outra maneira de uma inteligência se formar, aproveitando vantagens que só máquinas têm.

## 1. Ponto de partida: como um LLM funciona por dentro

O fluxo aparente "conhecimento → acesso → raciocínio → resposta" não existe separado num LLM. O fluxo real é: texto → tokens → vetores → N camadas estruturalmente iguais (atenção entre tokens + transformação de cada token) → probabilidade do próximo token → repetição.

| Etapa aparente | O que ocorre num LLM |
|---|---|
| Conhecimento | Diluído nos mesmos pesos que fazem gramática e estilo |
| Acesso | Não há busca; todos os pesos participam de cada token |
| Raciocínio | Profundidade fixa por token; pensar mais exige escrever mais |
| Resposta | Token a token, sem revisão |

Correções registradas durante a discussão: LLMs têm sinais internos de incerteza, porém mal calibrados e pouco usados; e não está estabelecido que separar linguagem e raciocínio seja necessário.

### Premissas dos LLMs atuais que podem ser questionadas

| Pergunta de projeto | Resposta atual | Alternativas |
|---|---|---|
| Unidade do pensamento | Tokens fixos, definidos antes do treino | Unidades criadas durante o aprendizado, em vários níveis |
| Onde mora o conhecimento | Diluído nos pesos | Unidades inspecionáveis, com origem e evidências |
| Acesso | Tudo, sempre | Só o necessário |
| Raciocínio | Profundidade fixa | Busca e composição com esforço variável |
| Aprendizado | Gradiente em massa, depois congela | Contínuo, cumulativo e verificado |
| Objetivo | Prever o próximo token | Prever consequências em cada nível; transferir |
| Avaliação | Testes fixos | Eficiência para aprender tarefas inéditas, vindas de fora |

## 2. Princípios consolidados

### 2.1 Definições independentes de cérebro

| Capacidade | Definição de trabalho |
|---|---|
| Entender | Ter uma descrição curta que gera muitas observações e responde "e se...?" |
| Pensar | Buscar e combinar descrições até resolver o problema |
| Aprender | Trocar descrições longas por curtas e reutilizáveis |
| Reproduzir | Executar a descrição ou transmiti-la a outro sistema |

Hipótese base: **entender é comprimir**. Ampliação: aprendizado robusto é comprimir **preservando evidências e procedimentos suficientes para revisar** as descrições quando surgirem observações novas.

### 2.2 Vantagens de máquina, não de cérebro

Cópia perfeita, fusão entre instâncias, salvar e restaurar o próprio estado, autoinspeção, cálculo exato, experimentos paralelos e simulados, e reescrita dos próprios mecanismos. A arquitetura deve extrair princípios do aprendizado, não copiar a forma biológica ("aviões não batem asas").

### 2.3 Como a vida aprende

- **Receita, não conhecimento.** O genoma (~750 MB) não descreve as ~100 trilhões de conexões do cérebro; codifica regras de construção e de aprendizado (gargalo genômico, Zador, 2019).
- **Três escalas de tempo:** evolução da receita, desenvolvimento do sistema, ajuste pela experiência.
- **Começar pequeno, crescer onde trava, podar o que não serve e estabilizar a base.**
- **Regras locais coordenadas por poucos sinais globais** (surpresa, valor, novidade), permitindo módulos encaixáveis sem treinar tudo de novo.
- **Currículo logo acima do nível atual, brincadeira como experimento e repetição que vira automatismo.**

### 2.4 Memória que preserva capacidades

- Guardar o que não pode ser reconstruído e o suficiente para descobrir que se estava errado.
- Surpresa, valor explicativo e **valor de revisão** são propriedades distintas. Uma confirmação num limite raro pode valer mais que um evento aleatório imprevisível.
- Comprimir demais produz dogmatismo: as provas contra as regras atuais desaparecem.
- Distinguir compressão operacional (consultar menos) de compressão estrutural (armazenar menos) e considerar o custo de reconstruir o que foi descartado.
- Esquecer é uma modificação do sistema e deve passar pela mesma verificação que aprender.

### 2.5 Avaliação: mais inteligente ou só melhor nos próprios testes?

- A medida principal é a **eficiência de aquisição de competências**: quantas experiências e quanto processamento são necessários para dominar tarefas inéditas (na linha de Chollet, 2019).
- Separar velocidade de execução, eficiência de aprendizagem e transferência.
- A inteligência que aprende, o mecanismo que propõe mudanças e o avaliador que as aceita devem ser separados. As tarefas de avaliação vêm de um processo externo que o sistema não inspeciona.
- Medir o custo computacional total, não só o tempo de relógio.

## 3. Ideia central: formar unidades de pensamento

Tokenizar e abstrair podem ser o mesmo tipo de processo. O BPE dos LLMs agrupa pedaços frequentes uma única vez, antes do treino, e congela. Na vida, o mesmo movimento se repete continuamente: sons viram palavras, palavras viram expressões, ações viram procedimentos ("arrancar o carro").

Dois processos devem ser separados:

- **Agrupamento:** transformar padrões recorrentes em unidades compactas.
- **Abstração:** descobrir propriedades e relações que continuam válidas quando os detalhes superficiais mudam. "Abrir" vale para porta, gaveta e arquivo, com estruturas diferentes.

Agrupar ajuda a abstrair, mas não basta. Repetição não significa compreensão, e um conceito fundamental pode aparecer poucas vezes. Uma unidade nova não é aceita só pela compressão; também deve melhorar previsão, execução de tarefas e transferência.

### 3.1 A unidade de três faces

| Face | Função |
|---|---|
| **Neural** | Vetor que reconhece situações semelhantes e orienta a busca (intuição) |
| **Estrutural** | Composição a partir de outras unidades, relações e condições; permite composição exata e inspeção |
| **Experimental** | Evidências: onde foi confirmada, refutada ou ainda não testada, e em que condições |

Operações sobre cada unidade: prever, executar, verificar e revisar. Diante de uma contradição, investigam-se as condições de aplicação em vez de descartar o conceito inteiro. As revisões candidatas (hipótese errada, experimento mal construído, ambiente mudou, exceção) são comparadas pela capacidade de explicar todas as evidências com a descrição mais curta.

### 3.2 O motor de formação de abstrações

```
observa experiências
   ↓
propõe unidade nova (agrupamento ou generalização de casos parecidos)
   ↓
testa: compressão · previsão · composição · transferência
   ↓
útil → integra à biblioteca     insuficiente → revisa ou rejeita
```

A inovação proposta não está na tokenização isolada, nos vetores ou nas regras simbólicas. Está no mecanismo que decide **quando uma experiência merece virar unidade, o que ela significa e quando pode ser reutilizada**.

### 3.3 Arquitetura conceitual completa (longo prazo)

```
RECEITA: regras de aprendizado · módulos iniciais · critérios de crescimento
   ↓
APRENDIZ: intuição neural + biblioteca de unidades + memória com evidências
   ↓  currículo (desafios úteis) · laboratórios (experimentos paralelos)
   ↓  consolidação (extrai unidades) · validação (testa mudanças e retenção)
DESENVOLVIMENTO CUMULATIVO: unidades transferíveis · crescimento estrutural
   ↓
AVALIAÇÃO EXTERNA: tarefas inéditas · adaptação · retenção · custo
```

Níveis de desenvolvimento: (1) conhecimento, (2) como aprender, (3) como modificar a própria estrutura. A investigação começa pela passagem do nível 1 para o 2. Crescer uma rede não significa necessariamente melhorar; pode só aumentar o custo.

### 3.4 Substrato

Não é necessária uma matemática nova. Vetores (pontos num espaço onde distância indica semelhança) e matrizes (transformações) continuam como substrato, executados em PyTorch e GPU. A novidade está na organização, nos sinais de aprendizado e no ambiente.

## 4. Hipóteses

| ID | Hipótese | Como refutar |
|---|---|---|
| H1 | Um aprendiz com abstrações **explícitas** (unidades criadas, compostas, verificadas e reutilizadas) precisa de menos experiências para dominar famílias inéditas de tarefas do que aprendizes com abstrações **implícitas** nos pesos, incluindo um com memória consultável, sob custo e informação comparáveis | Eficiência igual ou pior em tarefas reservadas, ou ganho só com custo muito maior ou com mais informação (redação revisada pela decisão 017) |
| H2 | A eficiência de aprendizagem melhora à medida que a biblioteca cresce (aprender a aprender, nível 1 → 2) | Experiências necessárias por família nova não diminuem ao longo do currículo |
| H3 | Unidades aceitas por previsão e transferência generalizam melhor que unidades aceitas só por compressão | Nenhuma diferença na transferência entre os critérios |
| H4 | A face experimental acelera a readaptação quando as regras do ambiente mudam | Readaptação igual com e sem evidências registradas |
| H5 | Unidades estruturais preservam competências antigas melhor que pesos ajustados continuamente | Retenção igual ou pior após novos aprendizados |

## 5. Questões em aberto

- **Quem define as unidades primitivas?** Começar com letras, pixels ou objetos já impõe uma segmentação da realidade. A longo prazo, investigar como a máquina descobre quais distinções vale a pena fazer (objeto, evento, relação, causa) a partir de um fluxo contínuo. O primeiro experimento usará primitivas fornecidas e registrará isso como limitação.
- **Ponte entre face neural e estrutural:** como a intuição aprende a propor composições, e como unidades estruturais ganham vetores úteis.
- **Explicações equivalentes:** descobrir uma estrutura que explica os dados não prova que é a verdadeira. Os experimentos precisam permitir **intervenções**.
- **Explosão da busca** ao combinar muitas unidades.
- **Aprendizado local** ainda perde para o gradiente; usar regras locais para coordenar módulos inteiros é pouco explorado.
- **Avaliador falível:** nenhum conjunto finito de testes garante preservar competências futuras.
- **Curiosidade viciada** em ruído imprevisível.
- **Segurança:** um sistema que escolhe o que estudar e se modifica precisa de limites e validação independente desde o início.

## 6. Precedentes

Cada peça tem precedentes parciais; a integração como processo aberto e contínuo não foi demonstrada.

| Trabalho | Relação | Verificação pelo agente |
|---|---|---|
| DreamCoder (Ellis e colegas, 2021) | Biblioteca de abstrações que cresce, com rede neural guiando a busca e ciclos de resolver e reorganizar | Conhecido |
| Byte Latent Transformer (Meta, 2024–2025) | Agrupamento dinâmico de bytes em um nível | Conhecido |
| DreamerV3 (Hafner e colegas, *Nature*, 2025) | Imaginação por modelo do mundo | Conhecido |
| Population Based Training (DeepMind, 2017) | Populações que exploram configurações | Conhecido |
| Voyager (2023) | Agente que transforma experiências em habilidades executáveis sem atualizar o LLM | Conhecido |
| Chollet, "On the Measure of Intelligence" (2019) | Inteligência como eficiência de aquisição de competências | Conhecido |
| Zador, "A critique of pure learning" (2019) | Gargalo genômico | Conhecido |
| Fedorenko e colegas (*Nature*, 2024) | Linguagem e pensamento dissociáveis em humanos | Conhecido |
| Nested Learning / Hope (Google Research, 2025) | Frequências de atualização diferentes e memória | Citado na discussão; não conferido |
| Neuro-Symbolic Concepts (Mao, Tenenbaum e Wu, 2025) | Conceitos com face simbólica e neural, componíveis | Citado na discussão; não conferido |
| ATLAS (AAAI, 2026) | Geração conjunta de tarefas e ambientes desafiadores e solucionáveis | Citado na discussão; não conferido |
| Human-Inspired Memory Architecture (Microsoft Research, 2026) | Consolidação semelhante ao sono e esquecimento por interferência | Citado na discussão; não conferido |

Antes de implementar cada componente, ler os precedentes correspondentes e registrar o que será reaproveitado ou diferenciado.

## 7. Primeiro experimento proposto

Detalhado no [plano de ataque 04](../attack-plans/04-formacao-de-abstracoes.md).

- **Ambiente:** mundo pequeno e programável, com objetos, propriedades, relações, ações e consequências, regras escondidas em níveis e possibilidade de intervenção. A verdade de base é conhecida, mas não é usada como prova única de compreensão.
- **Comparação:** aprendiz com unidades fixas (Transformer pequeno de referência), aprendiz com motor de formação de unidades e ablações (sem face experimental; aceitação só por compressão).
- **Medidas:** experiências e processamento até dominar famílias reservadas, transferência para combinações inéditas, retenção, readaptação após mudança de regras, custo computacional total e tamanho da biblioteca.
- **Hardware:** até o checkpoint `62b30c3`, RTX 3050 de 6 GB, Ryzen 5 5500 e 16 GB de RAM; desde a decisão 021, Radeon RX 7600 de 8 GB, Ryzen 5 3600 e 32 GB ([ambiente local](ambiente-local.md)). Orçamento: 60 minutos e 4,5 GB de VRAM por execução (decisão 016).

## 8. Protocolo registrado do primeiro experimento

Registrado em 20/10/2026, **antes de qualquer treino ou aprendiz real**. Implementado em [next_ai/abstraction/protocol.py](../../next_ai/abstraction/protocol.py) e verificado em [tests/test_protocol.py](../../tests/test_protocol.py). Alterar a regra de decisão depois de existirem resultados exige nova decisão documentada e invalida a comparação já feita.

### Interface comum dos aprendizes

Todo aprendiz recebe e produz apenas IDs inteiros e oferece quatro operações: agir (dado o episódio até agora, devolver uma ação), aprender (com a própria tentativa e com a demonstração do professor), salvar e restaurar o estado. Uma ação malformada conta como passo perdido.

**Uma experiência** é um episódio em que o aprendiz tenta resolver a tarefa (até 40 passos), seguido da demonstração do plano mínimo pelo professor. O protocolo conta experiências e passos no ambiente.

### Origens de tarefas

| Origem | Uso | Quem acessa |
|---|---|---|
| `train` | Treino principal, só famílias de treino | Aprendiz e currículo |
| `validation` | Curva de aprendizado e ajustes de configuração | Aprendiz e agente |
| `adaptation` | Demonstrações da fase de poucos exemplos e da mudança de regra | Aprendiz |
| `external` | Toda avaliação de domínio, transferência e retenção; o mesmo conjunto para todas as execuções | Somente o protocolo |

### Fases

1. **Treino principal:** 4.000 experiências, com curva em validação a cada 500 e acerto final nas famílias de treino (origem externa).
2. **Poucos exemplos:** para cada uma das 28 famílias reservadas, a partir do mesmo estado salvo, demonstrações até 0, 1, 2, 4, 8, 16, 32 e 64, medindo o acerto externo em cada marco. **E90** é o menor número de demonstrações com acerto ≥ 90%; não atingir conta como 128.
3. **Mudança de regra** (`door-push`): a partir do estado salvo, E90 conjunto das famílias com porta sob a regra nova, e **retenção** como acerto nas famílias sem porta depois da readaptação.

**Critério de acerto na avaliação:** resolver com no máximo **2× os passos do plano mínimo**. Medido antes da decisão: um agente aleatório resolve 27% das tarefas de treino com 40 passos, mas cerca de 3% com esse limite e 0% nos grupos reservados.

**Registro obrigatório de cada execução:** aprendiz e configuração, semente, protocolo, versão do código (commit e alterações pendentes), estado, duração, experiências, passos, pico de RAM do processo e picos de VRAM do alocador do PyTorch. O pico de VRAM não inclui o contexto CUDA; o limite de 4,5 GB é verificado durante a execução. Os registros ficam em `experiments/<versão do mundo>/runs/`; diagnósticos de calibração, em `experiments/<versão do mundo>/diagnostics/`. As execuções rápidas (`runs/quick/`) só estimam custo e não entram na decisão.

### Regra de decisão de H1

Para cada grupo reservado, a pontuação de uma execução é a média geométrica de (E90 + 1) das suas famílias. A razão do grupo é a média geométrica das pontuações do aprendiz dinâmico dividida pela da referência, com intervalo de 95% por reamostragem **pareada** das sementes (2.000 reamostragens; a mesma semente gera as mesmas tarefas de treino para os dois aprendizes). Também são relatadas a fração de famílias que atingiram E90 em cada grupo e as curvas completas; o valor 128 para quem não domina é uma convenção.

**Emendas da decisão 017:** 50 tarefas externas por família; o conjunto externo com semente 0 é de desenvolvimento e cada registro grava seu papel; a comparação formal usa semente escolhida por avaliador separado após o congelamento; o grupo `new_pairing` é medido como diagnóstico, fora da regra; antes da decisão é obrigatório o controle com memória consultável.

| Condição | Resultado |
|---|---|
| Menos de 5 sementes por aprendiz, execução incompleta ou fora do orçamento | Inválido |
| Referência com acerto médio abaixo de 90% no treino | Inválido: corrigir a referência antes de comparar |
| Razão ≤ 0,5 e limite superior do intervalo < 1 | Vantagem no grupo |
| Limite inferior do intervalo > 0,5 | Sem vantagem no grupo, inclusive melhoria marginal |
| Mais de 1 grupo sem vantagem | **H1 refutada** |
| Vantagem em menos de 3 grupos | Inconclusiva |
| Vantagem em 3 ou mais grupos, mas tempo total acima de 2× a referência | Inconclusiva: repetir contra referência com processamento equiparado |
| Vantagem e custo aceito, mas retenção média mais de 5 pontos abaixo da referência | **H1 refutada** |
| Vantagem em 3 ou mais grupos, custo ≤ 2× e retenção preservada | **H1 confirmada** |

A referência usada na decisão deve ser a mais forte disponível. Ajustes de configuração usam apenas a origem `validation`, com o mesmo número de configurações testadas para a referência e para o aprendiz dinâmico.

### Verificação do protocolo

- Testes com dois aprendizes que não competem: um aleatório e um escrito à mão, que aprende as sequências de abertura pelas demonstrações e já conhece o formato do mundo.
- Configuração padrão, semente 0: o aleatório teve 1% de acerto no treino e nenhum E90 atingido, em 8,2 s. O escrito à mão teve 100% no treino, E90 = 0 em combinações novas, cadeias de 3 e padrões novos, E90 = 1 no baú e na mudança de regra, e retenção de 100%, em 3,3 s. Pico de RAM de 26 MB em ambos.
- Conclusões: os grupos reservados não são resolvidos por acaso e são resolvíveis com a abstração certa. O custo do próprio protocolo é desprezível diante do orçamento de 60 minutos.
- Limitação: o aprendiz escrito à mão mostra um teto possível, não uma meta. Ele usa conhecimento prévio do formato do mundo e não entra na comparação.

## 9. Referência com unidades fixas

Implementada em [transformer.py](../../next_ai/abstraction/transformer.py) (rede) e [baseline.py](../../next_ai/abstraction/baseline.py) (aprendiz), com testes em [tests/test_transformer.py](../../tests/test_transformer.py) e execução por `python -m scripts.run_baseline --seed N`.

### Componentes, premissas e custos

| Componente | O que faz | Premissa que carrega | Custo ou limite |
|---|---|---|---|
| Unidades fixas | Cada símbolo do mundo é um token, definido antes do treino | A segmentação da realidade é dada e nunca muda | Nenhuma unidade nova pode surgir, por mais que um padrão se repita |
| Embedding | Troca cada ID por um vetor aprendido; o significado vem da posição do vetor no espaço | Toda unidade é um ponto num espaço contínuo | Tabela cresce com o vocabulário |
| Atenção causal | Cada token consulta os anteriores e mistura o que for relevante; é o único ponto de troca entre tokens | Comparar tudo com tudo o que veio antes | Quadrático no comprimento; exige guardar chaves e valores (KV cache) na geração |
| RoPE | Gira coordenadas conforme a posição, para a atenção perceber distâncias | A ordem importa pela distância relativa | Sem pesos; custo pequeno |
| SwiGLU | Transforma cada token isoladamente; concentra a maior parte dos pesos | Todos os pesos trabalham para todo token | Custo igual para tokens fáceis e difíceis |
| RMSNorm | Estabiliza a escala dos vetores antes de cada sub-bloco | — | Barata |
| Residual | Soma a saída de cada sub-bloco ao fluxo, preservando o que existia | Profundidade fixa: todo token passa por todos os blocos | "Pensar mais" é impossível sem mudar a arquitetura |
| Perda (entropia cruzada) | Mede a surpresa da rede com o token correto das demonstrações | Aprender é prever o próximo token | Aprende ações e consequências misturadas, sem separar fato de procedimento |
| AdamW | Ajusta cada peso com passo adaptado ao histórico do seu gradiente | Todo aprendizado passa pelo gradiente de todos os pesos | Guarda dois valores extras por peso |
| Memória de demonstrações | Treina com lotes que misturam a demonstração nova com antigas | Reapresentar o passado evita esquecer | Cresce com a experiência; não comprime nada |

Configuração inicial: 4 blocos, largura 128, 4 cabeças, contexto 512, 810.112 pesos (o vocabulário de 48 IDs ocupa só 6.144 deles). Dois passos de gradiente por experiência, lote de 32, taxa de aprendizado 0,001.

### Descobertas de engenharia

- **KV cache:** sem ele, cada ação reprocessava o episódio inteiro. Com ele, só os tokens novos são processados. Verificado: logits idênticos à recomputação completa. Não reduziu o tempo neste caso, porque o gargalo era outro.
- **O gargalo era o custo fixo de cada operação, não a conta.** O perfil mostrou 90% do tempo em agir, cerca de 9 ms por passagem, para uma rede de 0,8 milhão de pesos. Cada passagem dispara dezenas de operações minúsculas; na GPU sob Windows, cada uma tem latência própria.
- **RoPE e RMSNorm reescritos** em formas equivalentes com menos operações (pares por metades em vez de intercalados; normalização fundida).
- **Treinar na GPU e agir na CPU:** agir com um token por vez custou 5,4 ms na CPU contra 15,4 ms na GPU; treinar com lotes custou 61 ms na GPU contra 168 ms na CPU. A cópia da CPU é sincronizada após cada aprendizado. A execução reduzida caiu de 516 s para 234 s.
- Lição para a pesquisa: em redes pequenas, o custo é dominado pela organização do cálculo, não pelo número de pesos. Comparações de eficiência precisam medir tempo real no hardware, não só contar parâmetros ou operações.

## 10. Orientações da revisão de 21/10/2026

Origem: discussão arquitetural do usuário com o agente revisor, trazida pelo usuário em 21/10/2026. O documento completo está em [contexto-formacao-abstracoes-2026-10-21.md](contexto-formacao-abstracoes-2026-10-21.md); abaixo fica o resumo. Tudo aqui é orientação e proposta, não decisão confirmada nem resultado.

### Direção

- Investigar **uma única instância** de IA que aprende continuamente, cria abstrações, revisa conhecimentos e preserva a capacidade de adquirir novas competências.
- Ideia central: não basta uma rede que nunca para de atualizar os pesos. A arquitetura deve aprender **o que precisa mudar, o que deve permanecer estável e quando um conhecimento novo justifica mudar a própria estrutura**. É a diferença entre treinamento contínuo e desenvolvimento cognitivo contínuo.
- Objetivo científico: verificar se criar, verificar, revisar e reutilizar abstrações explícitas torna o aprendizado de competências inéditas progressivamente mais eficiente, sem perda excessiva das anteriores e com custo computacional competitivo.

### Conclusões conceituais

- Pesos, gradientes e representações neurais continuam fundamentais, mas atualizações convencionais podem causar interferência entre competências.
- **Esquecimento catastrófico** (perder o que já sabia) e **perda de plasticidade** (perder a capacidade de aprender coisas novas) são problemas distintos e devem ser medidos separadamente.
- A arquitetura de longo prazo considera três tipos de plasticidade: **paramétrica** (pesos), **conceitual** (unidades e conceitos) e **estrutural** (a própria organização).
- O motor de abstrações usa as unidades de três faces (neural, estrutural e experimental) da seção 3.1.
- Possibilidade futura: um **controlador de plasticidade** que decide quando registrar experiências, revisar conceitos, atualizar pesos ou alterar estruturas.
- A especialização em domínios (medicina, programação, finanças etc.) deve **surgir da aprendizagem**, sem exigir arquiteturas diferentes desde o início.

### Fora do escopo atual

Múltiplas instâncias, fusão de conhecimentos entre modelos e arquitetura distribuída. Também não se antecipam controladores complexos nem mecanismos estruturais antes de evidência experimental (decisão 016).

## 11. Tipos de memória na implementação atual

Registro de 22/10/2026, a partir da orientação do revisor. Mapeia os quatro tipos de memória para o que existe no código, sem criar estruturas novas só para corresponder aos nomes.

| Tipo | O que é | Onde aparece hoje | Estado |
|---|---|---|---|
| **Trabalho** | Informação ativa do episódio | A cena montada pela percepção do motor: objetos visíveis, marcas, última ação sobre cada um, objetivo; no Transformer, o contexto e o KV cache | Presente na prática |
| **Episódica** | Experiências específicas | A memória do motor: cada cena com a ação do professor, as mais recentes, usada para testar propostas; no Transformer, o buffer de demonstrações e correções | Implementada |
| **Semântica** | Conceitos e regras gerais | A biblioteca de unidades do motor: regras com variáveis, condições e relações | Implementada em forma inicial |
| **Procedural** | Habilidades executáveis | A política do Transformer; no motor, as regras são executadas passo a passo, e os procedimentos (abrir uma porta) aparecem como cadeias de regras ligadas pela última ação | Parcial; não há um subsistema separado de habilidades automatizadas |

- **Face experimental:** não é um quinto tipo de memória. É uma camada de evidências que liga a episódica à semântica: confirmações e refutações de cada regra, as condições em que valeu e a origem dela (nova, generalizada, revisada).
- **Arquivo:** regras generalizadas, absorvidas, revisadas ou refutadas são guardadas com o motivo. É um estado de armazenamento, não um tipo de memória.
- **Correção:** o peso maior para evidências recentes ajuda na readaptação, mas **não** é metaplasticidade no sentido forte, que seria aprender a regular os próprios mecanismos de aprendizagem. Isso fica para uma fase posterior. A tabela "Conceitos do documento do revisor que viram algoritmo", no plano 04, usou "metaplasticidade parcial" para esse decaimento; leia-se "ponderação por recência".
