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

## Requisitos para um assistente utilizado pelo escritório

O assistente deverá lidar com atualização dos dados e indicar quando não possui informação suficiente. A qualidade será medida pela correção das respostas, além da fluência do texto.

O acesso às informações deverá respeitar o perfil do usuário. Salários, por exemplo, podem exigir acesso restrito. Essa autorização deverá ser aplicada pelo sistema; um modelo treinado com dados restritos não deve ser tratado como mecanismo de controle de acesso.

O primeiro experimento usará dados fictícios. A utilização de dados reais e a disponibilização do assistente serão etapas posteriores.

## Questões em aberto

- Qual orçamento de memória e duração usaremos por experimento, considerando o [hardware já registrado](plans/ambiente-local.md)?
- Qual arquitetura de referência e tamanho de rede adotar para a tarefa inicial já definida?
- Como formatar as sequências de entrada e saída usando a tokenização inicial por bytes?
- Quais partes concentram os custos medidos e que mudanças justificariam uma arquitetura alternativa?
- Que material será necessário para aprender a linguagem das perguntas e respostas?
- Como atualizar informações e representar sua data de referência?
- Qual precisão e tempo de resposta serão aceitáveis para cada tarefa?
