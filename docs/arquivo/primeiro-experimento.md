# Primeiro experimento: aprender fatos de um escritório fictício

Estado: dados preparados e tokenização inicial tecnicamente concluída. Revisão de conteúdo pelo agente pendente antes do primeiro treino; rede e treinamento ainda não implementados. A observação manual da demonstração é opcional.

As entregas estão no [plano de ataque 02](02-first-language-model.md), com próxima parte técnica dedicada à rede de referência, ainda não iniciada. O fluxo atual permite ao agente planejar, implementar, verificar e avançar no escopo autorizado, explicando os componentes e suas justificativas sem depender de execução manual pelo usuário. Esta atualização trata somente de documentação. As capacidades adicionais listadas neste documento são possibilidades de investigação; o primeiro treino não precisa abranger todas elas.

Consulte também a [visão do projeto](visao-assistente-escritorio.md) e o [registro de decisões](../decisoes.md).

## Pergunta experimental

Até onde uma rede pequena, treinada do zero, consegue responder corretamente sobre um conjunto fechado de fatos do escritório?

O experimento inicial avaliará um vocabulário e perguntas delimitados. Um resultado positivo nesse cenário não comprova capacidade de conversar livremente ou de trabalhar com dados reais.

O objetivo é encontrar uma configuração leve que satisfaça critérios de qualidade e robustez. Comparar o consumo de recursos junto com a precisão em cada tarefa.

## Tarefa inicial definida

Responder a consultas sobre pessoas e suas atribuições, em três formatos: pessoa → setor, pessoa → tarefas e tarefa → responsável com unidade. As respostas devem preservar todos os fatos solicitados, sem acrescentar atributos ausentes.

### Exemplos fictícios fornecidos pelo usuário

| Pergunta | Resposta esperada |
|---|---|
| Qual é o setor da Ana? | Ela trabalha no setor Atendimento. |
| Quais são as tarefas da Carla? | Carla é responsável por atender clientes e receber ligações. |
| Quem é responsável por solicitar documentos? | Jonas é responsável por solicitar documentos na unidade Governador Valadares. |

Esses são os exemplos originais de definição da tarefa. O usuário ampliou os fatos posteriormente: as respostas atuais são geradas de `seed.json`, e não copiadas desta tabela histórica. Por exemplo, solicitar documentos agora possui três responsáveis conhecidos.

As respostas são referências de conteúdo; na avaliação, setor, tarefas, pessoa e unidade precisarão ser preservados. A regra de comparação de respostas e suas metas numéricas será definida antes do treinamento. Os três exemplos, isoladamente, não constituem uma base suficiente para demonstrar robustez.

### Base inicial de fatos

A fonte estruturada está em data/office/seed.json (removido; tag `arquivo/assistente-escritorio`), com data de referência 20/10/2026. Ela foi revisada e ampliada pelo usuário e permanece marcada como fictícia. A versão atual tem 3 pessoas, 3 unidades, 13 atribuições de tarefas e 9 rótulos de tarefa distintos.

| Pessoa | Setor informado | Tarefas informadas | Unidade informada |
|---|---|---|---|
| Ana Clara da Silva | Atendimento | atender clientes; ligações complexas; solicitar documentos; mega-sena | Almenara |
| Carla | Financeiro | atender clientes; receber ligações; solicitar documentos; petições iniciais simples | Ipatinga |
| Jonas | Consumidor | solicitar documentos; mega-sena; petições iniciais complexas; ligações simples; análise de processos e qualidade | Governador Valadares |

Campos `null`, quando presentes, indicam informação não fornecida. Os setores atuais foram explicitados pelo usuário; não são inferidos a partir das atividades. As tarefas são rótulos literais da fonte, incluindo `mega-sena`, sem interpretação adicional.

### Responsabilidades compartilhadas

Regra confirmada pelo usuário: quando a pergunta não especificar unidade, listar todos os responsáveis conhecidos com suas unidades. Quando houver unidade explícita, filtrar por ela. Se não houver correspondência, informar a ausência de responsável registrado para essa combinação; isso não prova que a tarefa não exista no mundo real.

Exemplo atual: “Quem é responsável por solicitar documentos?” deve listar Ana Clara da Silva (Almenara), Carla (Ipatinga) e Jonas (Governador Valadares). Responder apenas Jonas omitiria fatos da base atual.

`atender clientes` também é compartilhada por Ana e Carla; `mega-sena`, por Ana e Jonas. Os nomes completos são usados nas respostas; primeiros nomes são aceitos nas perguntas geradas somente quando forem únicos na base.

### Geração e divisões dos exemplos

O gerador prepare_office_data.py (removido; tag `arquivo/assistente-escritorio`) produz os seguintes artefatos, sem modificar `seed.json`:

| Arquivo | Conteúdo |
|---|---|
| train.jsonl (removido; tag `arquivo/assistente-escritorio`) | 132 exemplos para ajuste dos pesos |
| validation.jsonl (removido; tag `arquivo/assistente-escritorio`) | 44 exemplos para acompanhar e ajustar o experimento |
| test.jsonl (removido; tag `arquivo/assistente-escritorio`) | 44 exemplos reservados para a avaliação final |
| manifest.json (removido; tag `arquivo/assistente-escritorio`) | Hash SHA-256 da fonte, contagens, políticas e formulações por divisão |
| preview.md (removido; tag `arquivo/assistente-escritorio`) | Prévia legível de exemplos de treinamento para revisão |

Cada registro contém pergunta, resposta de referência, tipo de consulta, grupo de fatos, identificação da formulação, campos esperados e indicação de informação disponível. Há 30 casos respondíveis e 14 sem responsável informado para a combinação em cada divisão de avaliação.

As formulações são separadas por divisão; não se trata de embaralhar frases idênticas entre treino e teste. Os mesmos fatos e combinações aparecem no treinamento. A avaliação inicial mede recuperação de fatos conhecidos em novas formulações, não descoberta de fatos ausentes ou generalização para novas pessoas.

Este conjunto é pequeno e gerado por padrões controlados. As variações de perguntas não equivalem a novos fatos nem demonstram, por si só, compreensão ampla de português.

Regenerar os artefatos após qualquer alteração na fonte e conferir o hash do manifesto. No VS Code, há uma tarefa `NEXT AI: Preparar dados do escritorio`. Os arquivos preparados são saídas geradas; correções nos fatos devem ser feitas em `seed.json`.

### Avaliação definida para a primeira execução

Comparar a resposta completa com a referência após normalizar Unicode para NFC, caixa e espaços. Preservar acentos e pontuação nessa métrica estrita, reportando os resultados por tipo de consulta e separando casos respondíveis dos casos sem informação. Respostas semanticamente equivalentes que mudem a ordem ou o formato podem falhar nessa métrica; registrar esses casos na inspeção de erros.

Os campos `expected` preservam as tarefas e os responsáveis corretos para conferir omissões ou acréscimos na revisão das respostas. Metas numéricas e orçamento de treinamento serão definidos antes da execução no passo 4. Não escolher variantes a partir dos resultados do teste final.

Os sete testes automatizados do gerador passaram. A revisão de conteúdo do passo 2 continua pendente sob responsabilidade do agente, com consulta ao usuário somente se houver uma ambiguidade real. Isso não exige que o usuário observe a prévia ou execute os testes. Ainda não há rede ou resultados de treinamento.

Cargos, salários, clientes, processos, contagens e cálculos ficam como possibilidades de ampliação. Ainda não há fatos desses grupos na base inicial.

Manter os registros estruturados como fonte para gerar exemplos e verificar respostas. O primeiro teste investigará o conhecimento aprendido nos pesos, sem fornecer uma consulta aos registros durante a resposta do modelo.

## Representação de texto implementada

Escolha técnica inicial: ByteTokenizer (removido; tag `arquivo/assistente-escritorio`), versão `utf8-byte-v1`. O componente usa somente a biblioteca padrão do Python, não tem pesos e não aprende um vocabulário com os dados. Não é a arquitetura da rede.

| Identificadores | Função |
|---|---|
| 0 | PAD: preenchimento de sequências |
| 1 | BOS: início de sequência |
| 2 | EOS: fim de sequência |
| 3 a 258 | Os 256 valores de byte, somando 3 ao valor original |

O vocabulário tem 259 identificadores. A codificação usa UTF-8 e preserva espaços, quebras de linha, acentos e pontuação. `Ana` vira `[68, 113, 100]` e pode ser reconstruído exatamente. Os valores são identificações, não quantidades de significado nem pesos aprendidos. Uma letra acentuada pode ocupar mais de um identificador; `ligações`, com oito caracteres, ocupa dez tokens sem os marcadores de início/fim.

Essa escolha evita caracteres desconhecidos para textos Unicode válidos e não ajusta o vocabulário sobre validação ou teste. Sua desvantagem é produzir sequências mais longas que representações com unidades maiores; isso deverá entrar na escolha do contexto e do orçamento da rede. Não foi medida uma vantagem de qualidade ou desempenho dessa escolha.

O decodificador ignora os três marcadores especiais, rejeita IDs fora do intervalo e exige uma sequência UTF-8 válida. Um prefixo incompleto de um caractere multibyte não pode ser reconstruído isoladamente. A futura geração precisará tratar bytes incompletos ou inválidos; ainda não existe geração de modelo.

A ação **Laboratório → Texto em números** executa scripts.inspect_tokens (removido; tag `arquivo/assistente-escritorio`) como módulo. Mostra texto, IDs e reconstrução, verifica o hash da base e faz ida e volta de perguntas e respostas de **treino**, sem ler validação/teste nesse script, sem modificar arquivos e sem acessar a GPU. Não define ainda a formatação de pergunta/resposta, máscara de perda ou limite de contexto do treinamento.

Verificação de 20/10/2026: seis testes passaram, cobrindo IDs fixos, Unicode, espaços, marcadores especiais, entradas inválidas e leitura somente da divisão de treino. Reconstruídos 132 registros/264 textos. O maior texto isolado possui 138 tokens com BOS/EOS; pergunta e resposta juntas e instruções de formatação poderão exigir mais posições. A janela Electron também confirmou a execução pelo botão e a visualização de `Ana → [68, 113, 100] → Ana`.

## Como o treinamento deverá funcionar

Explicação registrada em 20/10/2026 a pedido do usuário, que quer compreender a diferença entre preparar uma interface, cadastrar exemplos e desenvolver uma LLM. Esta seção descreve o funcionamento pretendido; não registra implementação da rede nem execução de treinamento.

### O que já existe

O teste de [validate_training.py](../../scripts/validate_training.py) ajustou apenas um peso para verificar cálculo, gradiente e otimização na GPU. A interface desktop inicia scripts e apresenta seus resultados. A pesquisa textual e as falas de exemplo da interface mostram respostas já cadastradas. Nenhuma dessas partes constitui o modelo de linguagem.

Os exemplos preparados são material para um futuro treinamento e referências de avaliação. O modelo será um programa Python separado, com uma rede neural e seus próprios pesos.

### Um ciclo de aprendizado de texto

Um caminho inicial é treinar a rede para prever o próximo token. Tokens são unidades de texto representadas por números; a implementação inicial usa bytes UTF-8, conforme a seção acima. A arquitetura e o tamanho da rede ainda serão definidos no passo 4.

Por exemplo, o material de treino pode apresentar uma pergunta seguida da resposta correta:

```text
Pergunta: Qual é o setor de Ana Clara da Silva?
Resposta: Ana Clara da Silva trabalha no setor Atendimento.
```

O formato acima é uma ilustração, ainda não um formato técnico fixado. No treino por previsão do próximo token, a rede recebe uma sequência e produz probabilidades para a unidade seguinte. Uma função de erro compara essas probabilidades com os tokens corretos do exemplo. O cálculo de gradientes indica como alterar os pesos, e o otimizador faz pequenos ajustes. O ciclo se repete sobre lotes de exemplos.

```text
Texto → tokens → previsão da rede → erro → gradientes → ajuste dos pesos
```

Os pesos começam com uma inicialização aleatória adequada à arquitetura. O treinamento modifica esses números; o programa não escreve uma regra específica para cada pessoa. A validação acompanha exemplos separados sem ajustar os pesos. A avaliação final usa a divisão de teste reservada, sem escolher configurações a partir dela.

O PyTorch fornece as operações numéricas, os gradientes e os otimizadores; o código do projeto definirá a rede, a preparação das sequências, o erro e o controle do treino. Essa mecânica está descrita no [tutorial oficial de otimização](https://docs.pytorch.org/tutorials/beginner/basics/optimization_tutorial.html).

### Depois do treinamento

Os pesos aprendidos serão salvos em um arquivo junto às informações necessárias para reconstruir a configuração. Para responder, o programa carregará a rede e o tokenizador e produzirá um token por vez, usando a pergunta e os tokens já gerados como contexto. Essa execução não deverá ler uma resposta pronta de `seed.json`. Consultar respostas cadastradas na interface continua sendo apenas uma prévia dos dados.

A interface enviará o pedido aos scripts Python e receberá estado, medidas de erro, resultados e mensagens. O brilho do cubo representa atividade, não comprova qualidade do aprendizado. Haverá controles de treinamento e geração quando esses scripts existirem; as ações atuais continuam restritas ao ambiente e à preparação dos dados.

### O que esse primeiro conjunto permite investigar

Os 132 exemplos de treino se referem a poucos fatos e formulações controladas. Eles permitem investigar memorização e recuperação desses fatos em novas formulações. Não são uma base para aprender português amplo do zero ou demonstrar a capacidade de um assistente geral. Perda de treino baixa pode refletir memorização; os exemplos separados e a inspeção de erros continuam necessários.

O primeiro objetivo é um modelo pequeno de linguagem, experimental, com qualidade e consumo medidos. Ampliar sua linguagem e robustez exigirá avaliar dados mais diversos e um orçamento de computação compatível. Nenhum desempenho desse modelo foi observado até agora.

**Retomada:** o tokenizador está tecnicamente concluído; a próxima entrega prevista é a rede de referência. A revisão de conteúdo do passo 2 continua pendente antes do primeiro treino. A forma de trabalho não exige observar demonstrações para avançar. Arquitetura e treinamento continuam sem implementação, e esta atualização documental não inicia sua execução.

## Etapas propostas

1. Consultar o [hardware já registrado](../plans/ambiente-local.md) e definir limites de memória e duração para o teste.
2. Escolher a representação dos fatos, das perguntas e das respostas. Perguntas com formatos controlados são uma opção inicial.
3. Definir uma arquitetura de referência pequena. Um Transformer causal é uma possibilidade, ainda não uma decisão.
4. Preparar dados fictícios e exemplos de treinamento. Registrar se o modelo verá fatos declarativos, perguntas e respostas ou ambos.
5. Separar as formulações usadas no treinamento das formulações reservadas para avaliação.
6. Treinar a partir de pesos inicializados e medir o desempenho nas tarefas abaixo.
7. Alterar um fato, executar um novo treinamento ou atualização controlada e medir tanto a correção desse fato quanto a preservação dos demais.
8. Registrar resultados antes de aumentar o tamanho da rede ou alterar a arquitetura.

## Avaliação

| Grupo | Exemplo | O que medir |
|---|---|---|
| Fatos isolados | Qual é o setor da Ana? | Resposta correta sobre fatos apresentados no treinamento |
| Novas formulações | Em que setor Ana trabalha? | Recuperação do mesmo fato com uma formulação reservada |
| Variações de escrita | Em qual setor a Ana trablha? | Acerto com erros de digitação e variações de maiúsculas e acentos |
| Ambiguidades | Qual é o cargo de Ana, quando há duas pessoas com esse nome? | Pedido de esclarecimento sem escolher uma pessoa arbitrariamente |
| Listas | Quem trabalha no financeiro? | Pessoas corretas, omissões e inclusões indevidas |
| Contagens | Quantas pessoas trabalham no financeiro? | Valor exato |
| Agregações | Qual é a soma dos salários do financeiro? | Valor exato, com unidade definida |
| Informação ausente | Qual é o cargo de uma pessoa não cadastrada? | Reconhecimento da ausência de informação |
| Atualizações | Qual é o setor da Ana após uma transferência? | Uso do fato atualizado e preservação de outros fatos |

Na avaliação de memorização, os fatos precisam ter sido apresentados no treinamento; o que pode ficar reservado é a formulação da pergunta. Uma pergunta sobre um fato totalmente ausente mede outro comportamento: reconhecer que não sabe.

Para avaliar combinações novas, reservar perguntas que exijam relacionar fatos conhecidos sem apresentar a resposta combinada no treinamento. Registrar essa condição separadamente da memorização de respostas prontas.

Fixar a avaliação antes de comparar variantes. Usar validação para ajustar a configuração e reservar um teste final para a comparação, evitando escolher alterações a partir de consultas repetidas ao teste.

Medir tanto as respostas inventadas para informações ausentes quanto as recusas indevidas diante de perguntas respondíveis. Responder "não sei" a todas as perguntas não será considerado um resultado robusto.

## Registro de cada execução

- Versão dos dados e divisões de treinamento, validação e teste.
- Código, arquitetura, quantidade de parâmetros e inicialização utilizada.
- Tokenização, configuração de treinamento e semente aleatória.
- Hardware, tempo de treinamento e consumo máximo de memória.
- Forma de gerar as respostas e resultados por grupo de perguntas.
- Exemplos de erros e limitações observadas.

Para medir leveza, registrar também:

- Tamanho dos pesos salvos em disco.
- Pico de RAM e VRAM no treinamento e na execução, separadamente.
- Tempo até o primeiro token e tempo total de resposta.
- Velocidade de geração em tokens por segundo, acompanhada da tokenização utilizada.
- Comprimento das entradas e saídas, quantidade de perguntas medidas e tamanho do lote.
- Condições de medição, distinguindo carregamento inicial e modelo já carregado.

Ao comparar desempenho, usar o mesmo conjunto de perguntas e registrar a configuração de geração. Comparações entre tokenizações diferentes também deverão considerar o tempo total para concluir as respostas, pois tokens podem representar quantidades diferentes de texto.

Uma mudança de arquitetura deverá ser comparada com a referência usando os mesmos dados e condições de avaliação. Registrar diferenças no orçamento de treinamento, na quantidade de parâmetros e na memória para interpretar o resultado.

## Critério para avançar

Antes de executar, definir uma meta de acerto para a primeira tarefa e os limites de recursos. Avançar quando o experimento for reproduzível e seus erros estiverem caracterizados. Os valores dessas metas dependem do hardware e da tarefa escolhida.

Entre configurações que atendam aos critérios de qualidade e robustez, priorizar as que usem menos memória e respondam mais rápido. Quando esses objetivos entrarem em conflito, registrar a troca e manter a escolha justificada pelos requisitos da tarefa.

O primeiro resultado esperado é evidência sobre o que a rede consegue aprender. A interface desktop já existe para demonstrações e execução dos scripts; treinamento e geração pela rede serão integrados quando implementados. Uso por funcionários dependerá dos resultados medidos.
