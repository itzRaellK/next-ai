# Fundamentos e estrutura de IA — anotações da conversa

Acervo das explicações conceituais trocadas durante a pesquisa, organizado como material de estudo. Começou em 20/10/2026.

O texto parte de como os LLMs funcionam e chega às ideias para uma nova forma de IA. As partes II a IV são **especulação fundamentada**: princípios conhecidos combinados em propostas que ainda não foram testadas. Também entram contribuições de outros agentes trazidas pelo usuário e as correções feitas ao longo da conversa (Parte V). O registro formal da proposta e do experimento fica em [formacao-de-abstracoes.md](../plans/formacao-de-abstracoes.md).

**Sumário**

- Parte I — Como um LLM funciona
  1. O que um LLM faz, no fundo
  2. IA é estatística?
  3. O fluxo real dentro de um LLM
- Parte II — Outras formas de inteligência
  4. Um "cérebro virtual" pensaria se aprendesse linguagem?
  5. As sete perguntas de projeto de qualquer IA
  6. Um organismo que estuda sozinho
- Parte III — Princípios para uma nova forma de IA
  7. Entender é comprimir
  8. Esquecer, preservar e revisar
  9. Como a vida aprende
  10. Formar unidades de pensamento
- Parte IV — O que é preciso para construir
- Parte V — Correções e ressalvas registradas

---

# Parte I — Como um LLM funciona

## 1. O que um LLM faz, no fundo

### A resposta curta

Um LLM faz uma coisa só: **recebe um texto e devolve uma aposta sobre qual é o próximo pedaço**. Todo o resto (conversa, código, tradução, "raciocínio") sai de repetir isso muitas vezes.

### O que entra e o que sai

O modelo não lê letras. Um tokenizador transforma o texto em números de identificação:

```
"Ana" → [68, 113, 100]
```

A rede recebe essa sequência e devolve uma **lista de probabilidades**, uma para cada token possível (259, no tokenizador por bytes do projeto):

```
Entrada: "Ana Clara da Silva trabalha no setor A"
Saída:   t → 62%   b → 3%   v → 2%   ... (todas somam 100%)
```

A rede não "decide a resposta" de uma vez; só diz o quanto cada próximo token é provável.

### Como sai um texto inteiro

Um programa simples, fora da rede, repete um laço:

```
1. Dá o texto atual para a rede
2. Recebe as probabilidades
3. Escolhe um token (o mais provável ou um sorteio ponderado)
4. Cola esse token no fim do texto
5. Volta ao passo 1, até sair o token de fim
```

Isso se chama geração **autorregressiva**: cada token novo vira entrada do próximo.

- **A escolha no passo 3 é configurável.** Pegar sempre o mais provável deixa o texto previsível; sortear dá variedade e abre espaço para erro. A "temperatura" regula esse sorteio.
- **A rede inteira roda de novo a cada token.** Uma resposta de 50 tokens são 50 passagens completas. É a primeira raiz do "por que é pesado".

### Como isso vira conversa

O modelo não sabe o que é uma conversa: ele **continua documentos**. Um chat é um documento num formato combinado:

```
[INÍCIO] Pergunta do usuário [SEPARADOR] Resposta do assistente [FIM]
```

Depois de ver muitos documentos nesse formato, ao receber `[INÍCIO] pergunta [SEPARADOR]`, a continuação mais provável é uma resposta.

### Como isso vira "conhecimento"

Para acertar o próximo token em

```
"Quem é responsável por mega-sena? Responsáveis por mega-sena: Ana Clara da Silva (Almenara); J"
```

a rede *precisa* ter guardado que Jonas cuida de mega-sena. **O conhecimento aparece como efeito colateral de prever bem.** Num modelo grande, prever bem exige captar gramática, fatos, estilo e um pouco de lógica.

| Banco de dados | LLM |
|---|---|
| O fato fica numa linha, num lugar exato | O fato fica **espalhado** por milhões de números, misturado com os outros |
| Atualizar = editar a linha | Atualizar = treinar de novo e torcer para não estragar outros fatos |
| Se não acha, responde "não encontrado" | **Sempre** produz algum próximo token |

Daí nascem três problemas clássicos:

- **Alucinação:** o modelo gera o texto mais *plausível*, que nem sempre é o *verdadeiro*.
- **Fatos difíceis de atualizar:** não dá para editar um número e trocar um fato.
- **Tamanho:** guardar muito conhecimento de forma espalhada exige muitos pesos.

### Como os modelos grandes são feitos

1. **Pré-treino:** prever o próximo token em trilhões de tokens. Aqui surgem a língua e o conhecimento geral. É a fase cara.
2. **Ajuste por instruções:** exemplos de pergunta e resposta, para o modelo responder em vez de só continuar texto.
3. **Ajuste por preferência:** respostas avaliadas por humanos ou outros modelos puxam o modelo na direção das melhores.

Um modelo treinado só na fase 2, com poucos exemplos, aprende os padrões desses exemplos, não a língua.

> **Em uma frase:** um LLM é uma função gigante que, dado um texto, estima o próximo token; o conhecimento fica espalhado nos pesos porque guardá-lo ajuda a prever; e a geração é esse cálculo repetido, um token por vez.

## 2. IA é estatística?

É estatística, mas não do tipo desvio padrão. Construir uma "IA" só com estatística mostra onde ela quebra.

### Versão puramente estatística: contar

Conte o que vem depois de cada trecho nos textos de treino:

```
Depois de "setor A" → apareceu "t" 12 vezes
Probabilidade de "t" = 12/12 = 100%
```

Isso já é um modelo de linguagem (n-grama), estado da arte até por volta de 2010. Ele quebra em dois pontos:

1. **Explosão de tamanho:** olhar 5 tokens para trás, com 259 tokens possíveis, dá 259⁵ ≈ 1 trilhão de combinações. A tabela não cabe.
2. **Não generaliza:** se uma frase exata nunca apareceu, a contagem é zero. Ele não sabe que "atua" e "trabalha" são quase a mesma coisa.

### O que a rede neural muda

A rede estima a mesma probabilidade, mas troca a tabela por uma **função com parâmetros ajustáveis**, que comprime os padrões. Cada token e cada contexto viram um **vetor** num espaço onde coisas parecidas ficam próximas. Se "atua" e "trabalha" ficam perto, o que vale para um vale para o outro: isso é generalizar.

O ID de um token é só uma etiqueta: 68 não é "maior" nem "parecido" com 67. Logo na entrada, a rede troca cada ID por um vetor aprendido (o *embedding*), e as contas acontecem sobre esses vetores.

### Os três ingredientes

| Área da matemática | Papel | Onde aparece |
|---|---|---|
| Probabilidade e estatística | *O que* se aprende: a distribuição do próximo token; *como* se mede o erro | Perda e geração |
| Álgebra linear | *Como* se representa e calcula: vetores e matrizes | Quase todas as contas e o custo de GPU |
| Cálculo e otimização | *Como* se aprende: derivadas dizem para que lado mexer cada peso | O treino |

**IA moderna é estimativa estatística feita com uma função gigante de álgebra linear, ajustada por cálculo.** A estatística clássica usa poucos parâmetros interpretáveis e premissas fortes; a rede usa milhões de parâmetros sem significado individual e quase nenhuma premissa explícita. Ela troca premissas por dados e computação, e isso explica tanto por que funciona quanto por que é cara.

### As premissas que todo LLM atual carrega

| Premissa | Custo ou problema | Pergunta para uma arquitetura nova |
|---|---|---|
| Texto vira **tokens discretos** antes de tudo | Bytes geram sequências longas; subpalavras são uma regra fixa decidida antes do treino | A rede poderia decidir sozinha como agrupar? |
| O objetivo é **prever o próximo token** | Aprende o plausível, não o verdadeiro | Outro objetivo separaria fato de incerteza? |
| **Todos os pesos trabalham para cada token** | Um "a" custa o mesmo que uma pergunta difícil | O esforço poderia ser proporcional à dificuldade? |
| **O conhecimento mora espalhado nos pesos** | Muitos pesos; difícil atualizar ou apagar | Fatos poderiam ficar separados e editáveis? |
| A **atenção** compara cada token com todos os anteriores | Custo cresce com o quadrado do tamanho do texto | Dá para lembrar sem comparar tudo com tudo? |
| Aprender = **gradiente em todos os pesos**, só no treino | Treino caro; o modelo não aprende em uso | Aprendizado local ou contínuo? |

Várias têm linhas de pesquisa abertas (MoE, Mamba, RAG, bytes com *patches* dinâmicos). Uma proposta nova precisa encaixar nesse mapa.

## 3. O fluxo real dentro de um LLM

"Conhecimento → acesso → raciocínio → resposta" é o que *parece* acontecer. Por dentro, essas etapas não existem separadas:

```
texto → tokens → vetores → [camada 1] → ... → [camada N] → probabilidade do próximo token
                              (todas iguais na estrutura)           ↓
                              └──── cola o token no texto e repete ────┘
```

Cada camada faz sempre duas coisas: **mistura informação entre tokens** (atenção) e **transforma cada token sozinho** (camada feed-forward, onde pesquisas de interpretabilidade indicam que boa parte dos fatos parece morar).

| Etapa aparente | O que acontece de verdade |
|---|---|
| Conhecimento | Diluído nos mesmos números que fazem gramática e estilo |
| Acesso | Não há busca: todos os pesos participam de cada token |
| Raciocínio | Profundidade fixa (N camadas por token); para "pensar mais", o modelo precisa **escrever mais** |
| Resposta | Token a token, da esquerda para a direita, sem voltar atrás |

**Num LLM, o pensamento é o próprio texto.** Um fluxo em que cada etapa tem um papel diferente já seria outra arquitetura.

---

# Parte II — Outras formas de inteligência

## 4. Um "cérebro virtual" pensaria se aprendesse linguagem?

Depende do que existe **dentro** dele. A linguagem é a saída do pensamento, não a fonte. Se o "cérebro" for só um previsor de texto, vira o que os LLMs já são. Se tiver mecanismos próprios (memória, modelo do mundo, noção do que não sabe), a linguagem vira uma janela para algo que processa a realidade.

### "Pensar" são três perguntas

| Pergunta | Dá para responder? |
|---|---|
| **Capacidade:** resolve problemas novos, combina informações, percebe que não sabe? | Sim, com testes |
| **Compreensão:** as palavras estão ligadas a coisas reais ou só a outras palavras? | Em parte; debate aberto |
| **Experiência:** existe "alguém lá dentro"? | Ninguém sabe medir hoje |

### A grande inversão

Na natureza, a ordem foi corpo, percepção, previsão do ambiente, ação, e só no fim a linguagem complexa, numa única espécie. Corvos resolvem quebra-cabeças de várias etapas; abelhas voltam à colmeia depois de quilômetros. Os LLMs fizeram o inverso: começaram pela linguagem e ganharam algum modelo do mundo de brinde. É como aprender o mundo pelas sombras na caverna de Platão: o texto carrega muita estrutura da realidade, mais do que se imaginava, mas não tudo.

Em humanos, linguagem e pensamento são separáveis: pessoas com afasia grave continuam fazendo contas, lógica e xadrez, e a rede cerebral da linguagem é distinta da usada para raciocinar (Fedorenko e colegas, *Nature*, 2024).

### O que cada cérebro ensina

Cada cérebro é uma solução diferente para entender o ambiente com pouca energia. Jakob von Uexküll chamou de *Umwelt* o mundo próprio de cada animal: o carrapato vive num mundo de três sinais e é competente nele.

| Cérebro | Princípio | Premissa de LLM que questiona |
|---|---|---|
| Mosca e abelha (10⁵ a 10⁶ neurônios) | **Ativação esparsa:** no olfato da mosca, só ~5% de ~2.000 neurônios respondem a cada odor (Dasgupta e colegas, *Science*, 2017) | Todos os pesos trabalham sempre |
| Polvo (~2/3 dos neurônios nos braços) | **Processamento distribuído** | Um bloco homogêneo faz tudo |
| Hipocampo e córtex | **Dois sistemas de memória:** fatos gravados rápido, habilidades consolidadas devagar | Conhecimento espalhado e gravado só no treino |
| Cérebros em geral | **Aprendizado contínuo** | Treinar e congelar |
| Macacos e ratos | **Metacognição:** desistem quando estão inseguros | Não há "não sei" embutido |

O caso de Henry Molaison (H.M.) ilustra a separação entre fato e habilidade: sem boa parte do hipocampo, deixou de gravar fatos novos, mas seguiu aprendendo habilidades motoras sem lembrar de ter treinado.

### Cuidados

- **Aviões não batem asas:** extrair princípios, não copiar a forma.
- **Ter o mapa não é entender:** as 302 conexões do *C. elegans* são conhecidas desde 1986, e reproduzir seu comportamento ainda é um desafio.
- **Eficiente na biologia não é eficiente na GPU:** uma ideia esparsa pode fazer menos contas e rodar mais devagar.
- **Ideia bonita não é resultado:** sem um grupo de controle, não se sabe se ajudou.

## 5. As sete perguntas de projeto de qualquer IA

Todo sistema inteligente responde a estas perguntas. O LLM é uma combinação de respostas; uma IA nova escolhe diferente em algumas, de forma coerente.

| Pergunta | Resposta do LLM | Alternativas |
|---|---|---|
| 1. Unidade do pensamento | Tokens | Conceitos ou estados internos, grafos, programas |
| 2. Onde mora o conhecimento | Diluído nos pesos | Memória explícita; modelo do mundo simulável |
| 3. Como é acessado | Tudo, sempre | Só o necessário, buscado pelo conteúdo |
| 4. Como raciocina | Profundidade fixa; pensa escrevendo | Ciclo interno até ter certeza; busca; simulação; satisfação de restrições |
| 5. Como aprende | Gradiente em massa, depois congela | Contínuo, com poucos exemplos, agindo |
| 6. O que otimiza | Próximo token (plausível) | Consequências, coerência, objetivos |
| 7. Como responde | Token a token | Planejar e depois verbalizar; refinar tudo de uma vez |

Várias alternativas existem isoladas: modelos que pensam em vetores contínuos, que repetem o mesmo bloco quantas vezes for preciso, modelos de difusão para texto, previsão num espaço de conceitos. Juntá-las num sistema treinável é o espaço aberto.

### Exemplo de forma diferente

```
Entrada → PERCEPÇÃO (estados de conceito, não tokens)
            ↓
       ESTADO DE TRABALHO ◄────────────────┐
            ├─ consulta a MEMÓRIA (escrever = aprender, apagar = esquecer)
            ├─ transforma o estado (raciocínio)
            └─ estável e confiante? ── não ─┘
                       │ sim
                       ▼
       LINGUAGEM (só no fim, verbaliza o estado)
```

### Problemas difíceis

1. Treinar ciclo e memória juntos; o gradiente lida mal com gravar e apagar.
2. Definir "conceito" sem que todos colapsem no mesmo vetor.
3. Obter linguagem sem trilhões de tokens.
4. A IA clássica dos anos 1970–80 já tinha esse fluxo (base de conhecimento, motor de raciocínio) e falhou porque tudo era escrito à mão. A forma nova precisa de etapas separadas *e aprendidas*: o objetivo antigo da IA neuro-simbólica.

## 6. Um organismo que estuda sozinho

Um LLM é como um **livro**: escrito uma vez e depois só lido. Um modelo que aprende sozinho seria um **estudante**: um processo contínuo, organizado como **órgãos com funções diferentes**.

| Órgão | Função |
|---|---|
| Espaço de trabalho | Palco pequeno onde fica o pensamento atual; os órgãos competem para entrar. A limitação obriga a focar |
| Modelo do mundo | Imaginação: simular consequências antes de agir |
| Memórias | De trabalho (segundos), episódica (o que aconteceu), semântica (conhecimento consolidado, **com origem e confiança**), procedural (habilidades automáticas) |
| Metacognição | "Quão certo estou?", "isso contradiz algo?"; perceber lacunas |
| Motivação | Curiosidade pelo que está quase entendendo, desconforto com contradições, objetivos externos |
| Sentidos e mãos | Humanos como professores; outras IAs como colegas não confiáveis por padrão; código como laboratório para **verificar** |
| Sono | Reprisa episódios, extrai padrões, compila raciocínios repetidos em habilidades, resolve contradições, faz provas para si mesmo |

**Um dia na vida:** perguntam sobre uma biblioteca nova; a memória não traz nada; a metacognição aponta a lacuna; ele lê a documentação, pergunta a outra IA, testa em código e descobre que a outra IA errou; registra o episódio e reduz a confiança naquela fonte; no sono, consolida o conhecimento verificado; no dia seguinte, responde na hora, citando a origem.

**Riscos:** atribuir crédito entre órgãos; curiosidade viciada em ruído; aprender sempre sem se desorganizar; segurança de um sistema que escolhe o que estudar e se modifica.

Um órgão a mais, sugerido por outro agente: **revisão de conhecimento.** Quando um experimento contradiz uma crença, é preciso distinguir hipótese errada, experimento mal construído, ambiente que mudou e exceção. E testar código mostra um comportamento sob certas condições, não uma verdade universal.

---

# Parte III — Princípios para uma nova forma de IA

## 7. Entender é comprimir

### Definições sem cérebro

| Capacidade | Definição de trabalho |
|---|---|
| Entender | Ter uma descrição **curta** que gera muitas observações e responde "e se...?" |
| Pensar | Buscar e combinar descrições até resolver o problema |
| Aprender | Trocar descrições longas por curtas: de decorar casos para achar a regra |
| Reproduzir | Executar a descrição ou transmiti-la a outro sistema |

Quem entende multiplicação tem o *método*, não a tabela de resultados. Quanto mais curta a descrição que explica tudo o que foi visto, mais se entendeu. Um LLM comprime bastante, mas guarda o resultado de forma opaca: mesmo que tenha "achado o método", ninguém consegue extraí-lo.

### Vantagens que só máquinas têm

Cópia perfeita, fusão do que várias cópias aprenderam, salvar e restaurar o próprio estado, autoinspeção, cálculo exato e reescrita do próprio funcionamento.

### Uma forma derivada disso

```
observação → INTUIÇÃO (rede neural: "que regras devem servir?")
           → BUSCA (combina regras da biblioteca)
           → VERIFICAÇÃO: explica o caso novo? continua explicando os antigos?
                          ficou mais curta? não quebrou competências?
                          sim → grava na BIBLIOTECA     não → desfaz
```

- **Biblioteca de entendimentos:** regras e programas curtos, legíveis e componíveis, cada um com escopo, origem e as observações que explica.
- **Intuição neural:** não guarda o conhecimento; guia a busca e melhora a cada busca.
- **Verificação como portão:** nada entra sem passar nos testes de todas as competências anteriores. Aprender sem esquecer deixa de depender de cuidado e passa a depender de teste.

**Revisão como compressão:** diante de uma contradição, comparam-se as revisões candidatas (trocar a regra, adicionar uma condição de versão, registrar uma exceção, desconfiar do experimento) e fica a que explica todas as observações com a descrição mais curta.

**Problemas abertos:** o mundo nem sempre cabe em regras curtas; a busca explode; "curto" depende da linguagem interna das regras; o portão só protege o que foi testado.

## 8. Esquecer, preservar e revisar

Esquecer pode ser condição da inteligência, não falha. Memória boa **preserva capacidades, não registros**.

### Uma medida para decidir

Pergunte, para cada experiência: **quanto ela ainda surpreende, dado o que se entende?**

| Surpresa residual | Destino |
|---|---|
| Quase zero (as regras preveem) | Pode sair: é reconstruível |
| Alta e isolada | Exceção: preservar |
| Alta e repetida | Sinal de regra que falta: estudar |

### Correções e refinamentos (de outro agente)

- **Surpresa não é valor.** Uma sequência aleatória surpreende muito e ensina nada; uma confirmação num limite raro surpreende pouco e pode ser essencial. Três propriedades distintas: **surpresa**, **valor explicativo** e **valor de revisão** (pode ajudar a descobrir que estou errado?).
- **As regras mudam.** Descartar os casos "explicados" impede descobrir depois que a variável real era outra. Comprimir demais produz **dogmatismo**.
- **Esquecer não é deixar de consultar.** Compressão operacional (consultar menos) é diferente de compressão estrutural (guardar menos). Também importa o custo de reconstruir o que foi descartado.

### Consequências

- Três níveis: ativo, arquivado, apagado; uma amostra variada de evidências por regra; as condições de cada experiência.
- Esquecer também passa pelo portão de verificação.
- Existem dois mínimos: o necessário para **manter** o que se sabe e o necessário para **continuar aprendendo**. Um sistema pode esquecer sem perder nada hoje e ficar pior em aprender amanhã.
- Aprendizado robusto = comprimir **preservando evidências e procedimentos suficientes para revisar**.

> Inteligência é guardar o que não dá para reconstruir, mais o suficiente para descobrir que se estava errado.

**Pergunta aberta:** se uma IA muda a própria forma de aprender, como saber que ficou mais inteligente e não só melhor nos próprios testes? Separar quem aprende, quem propõe mudanças e quem avalia.

## 9. Como a vida aprende

| | Treino de um LLM | Vida |
|---|---|---|
| Ordem | Tudo ao mesmo tempo, embaralhado | Em etapas, cada uma apoiada na anterior |
| Estrutura | Tamanho fixo | Cresce, ramifica e poda |
| Ponto de partida | Pesos aleatórios | Instintos de nascença |
| Como aprende | Observando | Agindo, brincando, errando, sendo ensinado |
| Duração | Uma fase, depois congela | A vida toda |
| Coordenação | Um sinal central (gradiente) | Regras locais e poucos sinais globais |

1. **O genoma guarda receitas, não conhecimento.** ~750 MB não descrevem ~100 trilhões de conexões; descrevem regras de construção e de aprendizado (gargalo genômico, Zador, 2019). Três escalas: evolução da receita, desenvolvimento, experiência.
2. **Começar pequeno e crescer:** crescer onde trava, podar o que não serve e endurecer a base que já funciona.
3. **Regras locais e sinais globais:** cada parte aprende com seus vizinhos; poucos sinais transmitidos a todos (surpresa, valor, novidade) coordenam. Módulos encaixáveis como peças de Lego. O preço: aprendizado local ainda perde para o gradiente.
4. **Etapas, ajuda e brincadeira:** currículo logo acima do nível atual (a "zona de desenvolvimento proximal" de Vygotsky), experimentos inventados pelo próprio aprendiz e repetição que vira automatismo.

**Avaliação:** a vida tira o avaliador de dentro do sistema. A medida de inteligência é a **eficiência para aprender tarefas novas que o sistema não escolheu** (na linha de Chollet, 2019).

**Desenvolvimento acelerado (contribuição de outro agente):** a máquina não precisa repetir a trajetória da evolução. Pode simular, experimentar em paralelo, copiar habilidades e restaurar estados. É preciso separar velocidade de execução, eficiência de aprendizagem e **transferência**. A pergunta-guia: *qual a próxima experiência que produz a maior melhoria duradoura na capacidade de aprender?* Três níveis do que evolui: conhecimento, forma de aprender e a própria estrutura.

## 10. Formar unidades de pensamento

### Tokenizar e abstrair são o mesmo tipo de processo

O tokenizador dos LLMs (BPE) funde pedaços frequentes ("ca" + "sa" → "casa") **uma vez, antes do treino, e congela**. Na vida, o mesmo movimento continua sempre: sons viram palavras, palavras viram expressões, ações viram procedimentos ("arrancar o carro"). Criar uma unidade nova é comprimir; repetir até virar reflexo é transformar dez peças em uma; unidades de um domínio servem de peça em outro.

### Agrupar não é abstrair (contribuição de outro agente)

- **Agrupamento:** transformar padrões recorrentes em unidades compactas (`ABCABCABC` → `ABC`).
- **Abstração:** descobrir relações que valem quando os detalhes mudam ("abrir" vale para porta, gaveta e arquivo, com mecânicas diferentes).

Repetição não é compreensão, e um conceito fundamental pode aparecer poucas vezes. Uma unidade nova deve melhorar previsão, execução e transferência, não só comprimir.

### A unidade de três faces

| Face | Função |
|---|---|
| Neural | Vetor que reconhece situações semelhantes e guia a busca |
| Estrutural | Composição, relações e condições; permite combinar com exatidão e inspecionar |
| Experimental | Onde foi confirmada, refutada ou não testada |

Diante de uma contradição, investigam-se as condições de aplicação em vez de descartar o conceito.

### O motor de formação de abstrações

```
observa → propõe unidade → testa (compressão, previsão, composição, transferência)
        → útil: integra     insuficiente: revisa ou rejeita
```

A inovação não estaria na tokenização, nos vetores ou nas regras isoladas, mas no mecanismo que decide **quando uma experiência vira unidade, o que ela significa e quando pode ser reutilizada**.

**A pergunta mais profunda:** quem define as unidades primitivas? Começar com letras, pixels ou objetos já impõe uma segmentação da realidade. Uma inteligência que se forma de verdade talvez precise descobrir sozinha quais distinções vale a pena fazer: objeto, evento, relação, causa.

---

# Parte IV — O que é preciso para construir

**Não é preciso uma matemática nova, e sim uma organização nova.**

| Nível | Precisa mudar? |
|---|---|
| Substrato: vetores e matrizes | Não. É o que o hardware faz bem; vetor = ponto onde distância é semelhança; matriz = transformação |
| Interface: tokenização | Sim, como consequência: vira o próprio motor de aprendizado |
| Representação: o que cada vetor significa | Sim, central |
| Mecanismos: raciocinar, aprender, crescer, esquecer | Sim, onde mora a novidade |
| Sinais e objetivo | Sim, a maior alavanca |
| Ambiente | Sim, sem ele não há desenvolvimento |

Vetores dão semelhança e generalização, mas não composição exata nem inspeção. Por isso cada unidade precisa de mais de uma face, e a ponte entre elas é o problema mais difícil.

**Peças necessárias:** a unidade de várias faces; criação e poda; previsão em cada nível com erro local; composição e busca como raciocínio; sinais globais; ambiente com estrutura escondida em vários níveis e currículo; avaliação externa por eficiência de aprendizado.

**Por onde começar:** um ambiente com estrutura conhecida e intervenção possível; uma referência convencional como grupo de controle; depois o mecanismo de unidades. Não expandir a arquitetura antes de provar o mecanismo central.

---

# Parte V — Correções e ressalvas registradas

- **LLMs têm sinais internos de incerteza.** O problema é calibração e uso, não ausência total.
- **Separar linguagem e raciocínio não é comprovadamente necessário.** LLMs já formam representações internas que vão além de palavras.
- **Vários mecanismos já existem em protótipos** (memória com consolidação, agentes que viram experiência em habilidades, aprendizado com várias velocidades). O inédito seria o conjunto integrado, contínuo e confiável.
- **Lembrar, aprender e modificar a própria inteligência são capacidades diferentes.** Um agente pode lembrar e pesquisar muito bem sem aprender de forma permanente.
- **Tokens fixos não significam abstrações fixas.** Um Transformer forma abstrações **implícitas** nos pesos; a comparação real é com abstrações **explícitas**, criadas, compostas e verificadas.
- **Consolidar (o "sono") não garante, por si só, aprender sem destruir competências anteriores.** A garantia precisa vir de verificação.
