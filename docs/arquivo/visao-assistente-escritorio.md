# Visão do projeto

Registro inicial: 20/10/2026.

## Objetivo

Desenvolver um assistente que ajude as pessoas do escritório a consultar informações objetivas sobre a organização. O modelo será desenvolvido e treinado do zero, com experimentação local em um computador de configuração e GPU modestas.

O projeto tem também um objetivo de compreensão e pesquisa: entender como uma LLM é criada do zero, o que constitui cada parte, para que serve e por que determinada solução é usada. A implementação local deverá tornar essas escolhas e suas consequências observáveis.

Desenvolver uma arquitetura própria é uma direção concreta de pesquisa. Com apoio de agentes como Codex e Claude, o usuário quer identificar os maiores problemas dos modelos, investigar por que exigem tantos recursos e propor soluções para causas específicas. A arquitetura futura deverá ser orientada por hipóteses, referências e medições; ainda não há uma proposta nova implementada ou superioridade demonstrada.

## Forma de trabalho vigente

O usuário não pretende escrever código à mão nem acompanhar uma execução por resposta. O desenvolvimento seguirá com planos objetivos por parte, implementação e validação pelos agentes e avanço direto dentro do escopo autorizado. As explicações acompanharão as entregas, apresentando componentes, finalidade, justificativas e limitações em linguagem acessível.

Essa orientação substitui o formato anterior de no máximo um passo por resposta. Observar uma demonstração permanece opcional quando a verificação técnica já foi realizada. Solicitações restritas a documentação ou discussão continuam sem autorizar implementação ou treinamento.

## Leveza e robustez como objetivos centrais

Construir um modelo funcional que use o mínimo de recursos possível, mantendo a qualidade necessária para ajudar o escritório. Leveza e robustez serão avaliadas em conjunto; reduzir o modelo só será uma melhoria útil se as tarefas continuarem atendendo aos critérios de qualidade definidos.

| Objetivo | Significado no projeto | Como avaliar |
|---|---|---|
| Funcionalidade | Responder às perguntas das tarefas escolhidas | Acerto por tarefa, com respostas de referência |
| Leveza | Caber no computador disponível e consumir poucos recursos | Tamanho dos pesos em disco, pico de RAM e VRAM, latência e velocidade de geração |
| Robustez | Manter respostas corretas diante de variações de entrada e reconhecer limites | Perguntas reformuladas, erros de digitação, ambiguidades, informação ausente e atualização de fatos |

Medir os recursos de treinamento e de execução separadamente. Um modelo pequeno em disco ainda precisa ser avaliado em uso, com o comprimento das entradas e respostas registrado.

O hardware e a primeira tarefa já estão registrados. Os limites numéricos de memória, tempo e precisão ainda precisam ser definidos para o experimento. A quantidade de parâmetros será uma variável experimental, sem tamanho fixado neste momento.

## Conhecimento do escritório

O universo de informações discutido inclui:

- Clientes e quantidade de clientes.
- Tipos de processos atendidos e sua relação com os clientes.
- Pessoas que trabalham no escritório e quantidade de pessoas.
- Setores, cargos e vínculos entre pessoas e setores.
- Salários e outros dados objetivos necessários às consultas.

As definições de cada dado precisam ser explícitas. Por exemplo, a contagem de clientes depende de considerar todos os cadastrados ou apenas os ativos e de uma data de referência.

## Exemplos de perguntas

| Pergunta | Capacidade necessária |
|---|---|
| Qual é o cargo de uma determinada pessoa? | Recuperar um fato |
| Quais pessoas trabalham em um setor? | Recuperar uma lista completa a partir de uma condição |
| Quantas pessoas trabalham no escritório? | Recuperar um total ou contar registros |
| Quais clientes possuem determinado tipo de processo? | Relacionar clientes e processos |
| Qual é a soma dos salários de um setor? | Relacionar dados e realizar uma agregação |
| Quem ocupa um cargo que não aparece nos dados? | Reconhecer a ausência de informação |

Essas capacidades serão avaliadas separadamente. Acertar um fato isolado não comprova capacidade de listar, contar ou calcular corretamente.

## O que significa desenvolver do zero

Criar a implementação e treinar o modelo a partir de pesos inicializados, sem carregar pesos de um modelo de linguagem previamente treinado. A arquitetura, a representação dos dados e o procedimento de treinamento serão escolhas do projeto; os pesos serão ajustados durante o aprendizado.

Usar bibliotecas de cálculo e treinamento é compatível com essa decisão. Desenvolver do zero não exige implementar manualmente cada operação matemática.

Uma arquitetura conhecida pode servir como referência experimental. A escolha da arquitetura permanece em aberto, assim como eventuais modificações próprias.

## Direção da investigação de eficiência

A investigação deverá separar os custos dos componentes e das condições de uso. Pesos, resultados intermediários, gradientes, estado do otimizador, mecanismos de contexto e ambiente de execução são dimensões a medir, conforme a arquitetura escolhida. Essa lista orienta perguntas de pesquisa; não identifica ainda o maior gargalo deste projeto.

Cada proposta deverá indicar o problema observado, sua hipótese de causa, a modificação sugerida e como comparar custo e qualidade com uma referência. Melhorias de implementação e mudanças arquiteturais devem ser distinguidas. Uma demonstração em poucos fatos fictícios não comprova eficiência ou robustez em outras escalas e tarefas.

## Hipóteses a investigar

- Uma rede pequena pode aprender e recuperar uma parte útil dos fatos de um universo delimitado.
- Diferentes formulações de uma pergunta podem produzir resultados diferentes, mesmo sobre um fato aprendido.
- Relações, contagens e cálculos podem exigir mecanismos além da recuperação de fatos isolados.
- Aprender fatos novos e corrigir fatos antigos pode afetar respostas que antes estavam corretas.

Essas hipóteses ainda não foram testadas. Poucos dados internos não garantem aprendizado suficiente da língua portuguesa para uma conversa ampla.

## Inspirações biológicas para uma arquitetura própria

Registro de 20/10/2026. Estado: **propostas de pesquisa**, surgidas em discussão com o usuário. Nenhuma foi implementada ou medida.

Atualização: a discussão evoluiu para a linha de formação de abstrações, consolidada em [formacao-de-abstracoes.md](../plans/formacao-de-abstracoes.md) e confirmada como direção na decisão 015. Esta seção preserva a etapa inicial da discussão.

A pergunta de partida: se um "cérebro virtual" aprendesse linguagem natural, ele conseguiria pensar e responder? Cérebros de humanos, insetos e outros animais entendem a realidade de formas diferentes; isso poderia orientar um novo padrão de LLM?

### Premissas da discussão

- **"Pensar" tem três sentidos.** Capacidade (resolver problemas novos, combinar fatos, reconhecer que não sabe) pode ser medida. Compreensão ancorada na realidade é um debate em aberto. Experiência subjetiva não tem medida conhecida e não será prometida nem negada pelo projeto.
- **Linguagem não é a fonte do pensamento.** Em humanos, a rede cerebral da linguagem é distinta da usada para raciocinar; pessoas com afasia grave continuam fazendo contas, lógica e xadrez (Fedorenko e colegas, *Nature*, 2024). Os LLMs fizeram o caminho inverso dos animais: começaram pela linguagem e obtiveram algum modelo do mundo como efeito colateral.
- **Cada cérebro resolve o mesmo problema com restrições diferentes.** O *Umwelt* (von Uexküll) é o mundo próprio de cada organismo, definido por seus sentidos e necessidades. Um mundo estreito pode ser tratado com alta competência e baixo custo.

### Princípios observados e premissas de LLM que questionam

| Origem | Princípio | Premissa atual questionada |
|---|---|---|
| Mosca e abelha (10⁵ a 10⁶ neurônios) | Ativação esparsa: no olfato da mosca, só ~5% de ~2.000 neurônios respondem a cada odor (Dasgupta e colegas, *Science*, 2017) | Todos os pesos trabalham para cada token |
| Polvo (~2/3 dos neurônios nos braços) | Processamento distribuído em módulos semi-independentes | Um bloco homogêneo faz tudo |
| Hipocampo e córtex humanos | Dois sistemas de memória: fatos gravados rápido, habilidades consolidadas devagar (sistemas complementares, McClelland e colegas, 1995) | Conhecimento espalhado nos pesos e gravado só no treino |
| Cérebros em geral | Aprendizado contínuo durante o uso | Treinar e depois congelar |
| Macacos e ratos | Metacognição: desistem de tarefas quando estão inseguros | Não há "não sei" embutido |

O caso de Henry Molaison (H.M.) ilustra a separação entre fato e habilidade: após a remoção de boa parte do hipocampo, deixou de gravar fatos novos, mas continuou aprendendo habilidades motoras. No escritório, falar português é habilidade estável; "a Carla trabalha em Ipatinga" é fato que muda.

### Hipóteses propostas para o NEXT AI

1. **Fatos separados da habilidade de linguagem.** Manter a linguagem nos pesos e os fatos do escritório em uma memória editável consultada pelo modelo. Comparar com a referência: atualização de um fato sem retreinar, preservação dos demais fatos e resposta "não sei" quando não houver registro. É a proposta mais alinhada ao caso de uso e à hipótese de esquecimento ao corrigir fatos.
2. **Custo proporcional à dificuldade.** Um caminho barato para recuperar um fato e um caminho mais caro só para combinar ou calcular. Medir custo por pergunta e acerto por tipo de capacidade. As misturas de especialistas existentes usam blocos idênticos; módulos heterogêneos (memorizar, calcular, falar) são uma linha menos explorada.
3. **Escolha do *Umwelt*.** O modelo perceberia diretamente os registros estruturados (pessoas, setores, tarefas, unidades), usando a linguagem para interpretar a pergunta e formular a resposta, em vez de aprender os fatos apenas por frases sobre eles.
4. **Sinal de confiança treinado.** Um mecanismo explícito para abster-se quando a informação não estiver disponível, avaliado com perguntas sobre fatos ausentes.

### Cuidados metodológicos

- Extrair princípios, não copiar a forma: "aviões não batem asas". A maior parte do avanço moderno veio de engenharia, não de reprodução fiel da biologia.
- Conhecer as conexões não basta: o mapa completo dos 302 neurônios do *C. elegans* existe desde 1986, e reproduzir fielmente seu comportamento ainda é um desafio aberto.
- Eficiência biológica não implica eficiência na GPU. A RTX 3050 é otimizada para matrizes densas; uma ideia esparsa pode fazer menos operações e ainda rodar mais devagar. Medir no hardware real.
- Toda proposta será comparada a uma referência padrão reproduzível em condições equivalentes. Sem essa comparação, não se atribui ganho à ideia.

## Requisitos para um assistente utilizado pelo escritório

O assistente deverá lidar com atualização dos dados e indicar quando não possui informação suficiente. A qualidade será medida pela correção das respostas, além da fluência do texto.

O acesso às informações deverá respeitar o perfil do usuário. Salários, por exemplo, podem exigir acesso restrito. Essa autorização deverá ser aplicada pelo sistema; um modelo treinado com dados restritos não deve ser tratado como mecanismo de controle de acesso.

O primeiro experimento usará dados fictícios. A utilização de dados reais e a disponibilização do assistente serão etapas posteriores.

## Questões em aberto

- Qual orçamento de memória e duração usaremos por experimento, considerando o [hardware já registrado](../plans/ambiente-local.md)?
- Qual arquitetura de referência e tamanho de rede adotar para a tarefa inicial já definida?
- Como formatar as sequências de entrada e saída usando a tokenização inicial por bytes?
- Quais partes concentram os custos medidos e que mudanças justificariam uma arquitetura alternativa?
- Que material será necessário para aprender a linguagem das perguntas e respostas?
- Como atualizar informações e representar sua data de referência?
- Qual precisão e tempo de resposta serão aceitáveis para cada tarefa?
