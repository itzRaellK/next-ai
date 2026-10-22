# Plano de ataque 02 — Primeiro modelo de linguagem

Data de criação: 20/10/2026.

**Pausado em 20/10/2026 pela decisão 016.** O desenvolvimento ativo passou ao [plano 04](../attack-plans/04-formacao-de-abstracoes.md). Código, dados e documentação ficam preservados para servir de aplicação real futura. O estado abaixo é o do momento da pausa.

Estado: representação numérica implementada e verificada. Próxima entrega técnica: definição e implementação da rede de referência. Revisão de conteúdo dos exemplos pendente antes do primeiro treino. Nesta atualização, somente documentação foi alterada.

Próxima parte de desenvolvimento: 4 — Definir, implementar e verificar a rede pequena, em uma futura retomada autorizada. A observação da demonstração do passo 3 deixou de ser pré-requisito. A rede e o treinamento ainda não foram iniciados.

O usuário substituiu o acompanhamento manual por desenvolvimento direto com planos objetivos e explicações dos componentes, suas finalidades e justificativas. A revisão de conteúdo do passo 2 continua pendente, mas será conduzida pelo agente; questões ao usuário ficam reservadas a dúvidas reais sobre os fatos ou objetivos. A atualização atual registra o estado e corrige o fluxo, sem implementar a próxima parte.

## Objetivo da etapa

Construir um modelo pequeno de linguagem, treinado do zero, e medir sua capacidade de responder a perguntas delimitadas sobre um escritório fictício. A primeira entrega deve permitir preparar dados, treinar, salvar os pesos e avaliar respostas de forma repetível.

Este plano organiza as entregas da [proposta do primeiro experimento](primeiro-experimento.md). O [ambiente local](../plans/ambiente-local.md) já foi validado no [plano 01](01-prepare-environment.md).

O tokenizador inicial por bytes está implementado. Tamanho da rede, arquitetura, contexto e metas numéricas ainda serão definidos. A referência deverá ajudar a compreender os componentes e medir custos, formando uma base de comparação para a pesquisa de uma arquitetura própria.

## Como vamos trabalhar

Em trabalho autorizado, os agentes planejam, implementam, verificam e avançam diretamente, sem limite de um passo por resposta e sem depender de código escrito à mão ou demonstrações observadas pelo usuário. Explicar o que cada componente faz, por que é usado e quais custos e limitações apresenta. Usar a interface do laboratório para observar execuções e manter a lógica nos arquivos Python. Marcar checks por evidência; solicitações somente documentais não iniciam implementação ou treinamento.

## Passo 1 — Delimitar a primeira tarefa

- [x] Definimos as perguntas que a primeira versão deverá responder e o formato das respostas.

**Por quê:** a tarefa determina quais dados precisamos produzir e como mediremos acertos. Recuperar um fato, listar pessoas e calcular totais são capacidades diferentes.

**Participação já realizada pelo usuário:** enviou três exemplos fictícios, que definiram a capacidade inicial e o formato esperado de resposta.

**Tarefa definida a partir dos exemplos do usuário:** responder em português sobre setor de uma pessoa, suas tarefas e a pessoa responsável por uma tarefa, preservando a unidade quando essa informação existir. As respostas podem conter uma frase ou uma lista curta de atribuições.

Os três exemplos fornecidos estão registrados no [protocolo do experimento](primeiro-experimento.md). O escopo inicial usa somente fatos explícitos de um escritório fictício. Contagens, salários, cálculos e respostas sobre informações não fornecidas não serão presumidos como capacidades já aprendidas.

**Concluído quando:** houver uma tarefa inicial definida, exemplos de entrada e saída e uma delimitação explícita do que será avaliado nesta versão.

## Passo 2 — Preparar os dados e a avaliação

- [ ] Temos fatos fictícios, exemplos e divisões de treinamento, validação e teste verificadas.

**Por quê:** precisamos de respostas de referência e de perguntas reservadas para verificar o que o modelo aprendeu além das frases repetidas no treinamento.

**Execução prevista:** o agente confere os registros fictícios e as respostas geradas, preserva as formulações reservadas e separa recuperação de fatos conhecidos, informação ausente e eventuais relações novas. Consultar o usuário somente se houver ambiguidade de conteúdo não resolvida pela fonte e pelas decisões vigentes.

A primeira versão dos fatos está em data/office/seed.json (removido; tag `arquivo/assistente-escritorio`), transcrita dos exemplos do usuário. `null` significa informação não fornecida, não ausência comprovada de setor, tarefas ou unidade.

O usuário revisou e ampliou a base, incluindo nome completo, setores, unidades e tarefas compartilhadas. Também definiu que perguntas sem unidade devem listar todos os responsáveis conhecidos com suas unidades. Quando uma unidade for explícita, filtraremos por ela.

Criado o gerador prepare_office_data.py (removido; tag `arquivo/assistente-escritorio`), sem dependências adicionais. A execução produziu 132 exemplos de treinamento, 44 de validação e 44 de teste em data/office/prepared (removido; tag `arquivo/assistente-escritorio`). Cada divisão usa formulações próprias dos mesmos fatos conhecidos.

**Pendência antes do treinamento:** revisão de conteúdo pelo agente, comparando as respostas de treino com a fonte e as regras definidas. A prévia (removido; tag `arquivo/assistente-escritorio`) e a aba de dados continuam disponíveis para consulta opcional pelo usuário. O check permanece aberto até a revisão; não foi realizada nesta atualização documental. O hash do manifesto e a correspondência das três divisões com o gerador já foram verificados.

Após alterar os fatos em trabalho autorizado, regenerar os exemplos com o script existente ou a ação **Preparar dados** do laboratório. As tarefas do editor permanecem disponíveis. Não editar os arquivos gerados manualmente.

**Concluído quando:** os arquivos e suas divisões estiverem documentados, com checagens de consistência e uma avaliação definida antes de ajustar o modelo. O protocolo técnico ficará em `docs/plans/primeiro-experimento.md`.

## Passo 3 — Representar o texto em números

- [x] O tokenizador converte e reconstrói os textos necessários ao experimento.

**Por quê:** a rede recebe identificadores numéricos. A representação influencia comprimento das sequências, vocabulário e consumo de recursos.

**Entrega e validação:** o agente implementou a conversão, os testes e a ação **Laboratório → Texto em números**. O usuário pode consultar a demonstração quando desejar; observá-la não é condição para avançar.

**Implementação inicial deste passo:** tokenização por bytes UTF-8, com 256 valores possíveis e três identificadores especiais para preenchimento, início e fim. É uma escolha técnica inicial reversível, sem vocabulário aprendido a partir das divisões de avaliação. Letras acentuadas podem ocupar mais de um token. Essa representação ainda não tem pesos nem aprende fatos; fornece os números que a futura rede receberá.

- [x] Conversão verificada automaticamente, incluindo acentos e exemplos reais de treino.
Observação manual pelo usuário não relatada. A exigência anterior dessa observação foi removida pela nova forma de trabalho; não foi marcada como realizada.

**Concluído quando:** a conversão de ida e volta funcionar nos exemplos, incluindo acentos, e a configuração do tokenizador estiver registrada. Vocabulário aprendido deve usar apenas os dados de treinamento.

## Passo 4 — Implementar e verificar a rede pequena

- [ ] Temos uma arquitetura documentada que produz previsões e gradientes válidos.

**Por quê:** agora precisamos transformar sequências em previsões do próximo token, com uma arquitetura cuja operação possamos explicar e comparar.

**Execução prevista:** o agente documenta a escolha da referência e a função de cada componente, implementa a rede e verifica dimensões, gradientes e quantidade de parâmetros. Antes de treinar, define tamanho inicial, contexto e orçamento de memória e duração. O usuário recebe explicações e resultados, sem precisar executar cada componente.

**Concluído quando:** entrada, saída, função de perda e quantidade de parâmetros estiverem explícitas, e uma verificação pequena no hardware disponível passar. A escolha da arquitetura será registrada como decisão técnica.

## Passo 5 — Construir e executar o treinamento

- [ ] Executamos um treinamento reproduzível dentro do orçamento definido e salvamos seus artefatos.

**Por quê:** o aprendizado exige vários ajustes dos pesos, com acompanhamento de erro e validação, além de uma forma de retomar a execução.

**Execução prevista:** em uma retomada que inclua treinamento, o agente implementa o ciclo, registra configuração e critérios de interrupção e executa dentro do orçamento autorizado. A interface permite acompanhar os resultados. Criar este plano ou revisar documentação não autoriza iniciar o treino.

**Concluído quando:** tivermos código, versões dos dados, configuração, semente, histórico de treino e validação, pesos salvos, duração e consumo de recursos registrados. O agente não iniciará um treinamento apenas por ter escrito este plano.

## Passo 6 — Avaliar respostas e encerrar a etapa

- [ ] Avaliamos o modelo, registramos suas limitações e definimos o próximo experimento.

**Por quê:** reduzir o erro de treinamento não comprova que o modelo responde corretamente às perguntas ou que compensa seu custo de execução.

**Execução prevista:** o agente avalia respostas, memória e tempo, verifica o recarregamento dos pesos e registra acertos, falhas e limitações. A explicação ao usuário relaciona o comportamento observado aos componentes e às hipóteses do experimento.

**Concluído quando:** os resultados forem comparados às metas definidas, com acerto por grupo de perguntas, erros, respostas indevidas, recusas, tamanho dos pesos e condições de medição registrados. Usar validação para ajustes; reservar o teste final para a avaliação acordada.

## Critério de conclusão do plano

Um experimento de modelo de linguagem executado e documentado, com treinamento do zero, pesos recarregáveis e avaliação da tarefa definida. Um resultado abaixo da meta também será registrado: ele deverá orientar a próxima alteração, sem ser apresentado como um assistente pronto.

## Registro histórico de execução

### 20/10/2026 — Exemplos recebidos e passo 1 concluído

O usuário forneceu três exemplos fictícios: setor da Ana, tarefas da Carla e responsável por solicitar documentos na unidade Governador Valadares. Definido o escopo inicial de consultas sobre pessoas e atribuições e marcado o passo 1.

Criada a base de fatos em seed.json (removido; tag `arquivo/assistente-escritorio`), sem completar campos ausentes por inferência. O passo 2 está em andamento, aguardando revisão da base. Nenhum conjunto de treino, validação ou teste foi gerado; arquitetura e treinamento ainda não foram iniciados.

### 20/10/2026 — Base ampliada e dados de perguntas e respostas gerados

O usuário revisou a base e acrescentou setores, unidades e tarefas. A versão lida na geração contém Ana Clara da Silva em Atendimento/Almenara, Carla em Financeiro/Ipatinga e Jonas em Consumidor/Governador Valadares. Foram mantidas as alterações do usuário no arquivo de origem.

Confirmada a política de listar todos os responsáveis com suas unidades em perguntas sem filtro de unidade. Implementado o gerador, com tratamento de tarefas compartilhadas, nomes completos e primeiros nomes únicos, campos ausentes e combinações sem responsável informado.

Gerados arquivos de treino, validação e teste, manifesto com hash da fonte e prévia legível. Os sete testes de relações, filtro de unidade, ausência de informação, separação das perguntas, determinismo, identificadores duplicados e nomes ambíguos passaram. O passo 2 aguarda revisão da prévia pelo usuário. Nenhum modelo foi treinado.

### 20/10/2026 — Retomada pela representação de texto

O usuário autorizou começar o desenvolvimento das redes e informou não conhecer IA nem Python. Para manter uma única entrega compreensível, implementado somente o tokenizador UTF-8 por bytes em next_ai/tokenizer.py (removido; tag `arquivo/assistente-escritorio`), com inspeção em scripts/inspect_tokens.py (removido; tag `arquivo/assistente-escritorio`) e botão **Texto em números**. O roteiro permanece no passo 3 até o usuário observar a demonstração.

Antes da implementação, verificados o hash da fonte e a correspondência das três divisões com o gerador, sem modificar os arquivos. A revisão editorial do passo 2 continua pendente antes de treinar; não foi marcada como feita pelo usuário.

Passaram seis testes de tokenização e a inspeção de 132 registros/264 textos de treino. O maior texto isolado ocupou 138 tokens incluindo início e fim; isso não define o contexto da futura rede. A janela confirmou `Ana → [68, 113, 100] → Ana`, apresentação do resultado e manutenção dos controles anteriores. Nenhum peso, rede ou treinamento foi criado nesta entrega.

### 20/10/2026 — Forma de trabalho corrigida

O usuário revogou a exigência de uma peça por resposta, execução manual e observação antes de avançar. O passo 3 passa a concluído pelos resultados técnicos já registrados, sem afirmar observação manual. A próxima entrega é a rede de referência, ainda não iniciada. A revisão de conteúdo do passo 2 continua pendente sob responsabilidade do agente. Esta atualização é somente documental e não executou novos testes ou treinamentos.
