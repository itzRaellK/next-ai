# Direção de pesquisa: novos símbolos, relações e operações

Registro: 23/10/2026. Estado: **proposta de linha de pesquisa para depois de H1**, trazida pelo usuário (texto do revisor). Não é decisão nem plano de execução. A avaliação formal de H1 continua intacta e prioritária (decisões 025 e 026).

Os precedentes citados (sistemas complementares de aprendizagem, corpos pedunculados de insetos, integração de trajetória, plasticidade de três fatores, DreamCoder, VisualPredicator, aprendizagem causal) foram **citados pelo revisor e não conferidos pelo agente**.

## Pergunta central

> Podemos construir um aprendiz que desenvolva não apenas novas regras, mas novos símbolos, relações e operações a partir da experiência, preservando a capacidade de verificar o que descobriu?

Em vez de reproduzir um cérebro, a ideia é perguntar quais princípios matemáticos permitem que humanos, outros animais e insetos aprendam, formem conceitos, criem associações e mudem de comportamento, e combiná-los numa arquitetura própria.

## De onde vem a pergunta: o que já medimos

- **v3-taxonomia** ([diagnóstico](diagnostico-v3-taxonomia.md)): o motor formava regras novas, mas não inventava uma linguagem de relações. Sabia representar igualdade; diante da relação taxonômica, passou de 1 regra geral (v2) para 702 regras de pares decorados, sem dedução, sem transferência entre recipientes e 9× mais lento.
- **Refutação por competição** ([diagnóstico das revisões](diagnostico-revisoes.md)): regras corretas eram refutadas quando o professor escolhia agir sobre outro objeto. A evidência mistura **validade** de uma regra e **relevância** para a decisão do momento, ou seja, a atribuição de crédito.
- **Plano 08** ([memória morfogênica](memoria-morfogenica.md)): acrescentar ligações e reorganização não melhorou o desempenho por si só.
- **Acoplado instrumentado:** regras conduziram os procedimentos, e a rede cobriu as escolhas que as regras não alcançavam, com acerto modesto no primeiro gesto.

## Três níveis de aprendizagem

| Nível | Exemplo | Estado no motor |
|---|---|---|
| Aprender **valores** | Memorizar que Carnivora se relaciona com Mammalia | É o que ele fez no v3-taxonomia |
| Aprender **relações** | Descobrir uma regularidade reutilizável entre categorias | Só a igualdade, que nós fornecemos |
| Aprender **operações sobre relações** | Descobrir que duas relações compostas produzem uma terceira | Não existe; é o nível a investigar |

## Inspirações biológicas como mecanismos testáveis

| Origem | Mecanismo observado | Tradução matemática possível |
|---|---|---|
| Humanos | Memórias episódicas e aprendizagem gradual de regularidades | Memória rápida + consolidação de representações |
| Mamíferos | Aprendizagem por recompensa e consequências | Erro de previsão + atualização de políticas |
| Moscas (*Drosophila*) | Representações sensoriais esparsas e aprendizagem associativa modulada por reforço | Codificação esparsa + plasticidade condicionada |
| Formigas e abelhas | Integração de movimentos para navegação | Acumulação vetorial e estimativa de estado |
| Diversos animais | Aprendizagem de sequências e comportamentos | Composição de políticas e procedimentos reutilizáveis |

Não significa que esses organismos usem literalmente essas equações. A ideia é extrair mecanismos computacionais testáveis, não copiar estruturas. Os insetos lembram que eficiência de aprendizagem não depende só da quantidade de parâmetros.

## Quatro operações fundamentais

**A. Perceber e prever.** Um estado interno aprendido a partir de observações e ações, e uma previsão da próxima observação:

$$z_t = f_\theta(o_{\le t}, a_{<t}), \qquad \hat o_{t+1} = g_\theta(z_t, a_t), \qquad \mathcal{L}_{pred} = -\log P(o_{t+1} \mid z_t, a_t)$$

A experiência não serviria só para ensinar a ação correta, mas para melhorar um modelo de como o mundo funciona. Isso reduziria a dependência das correções do professor.

**B. Aprender associações por consequências.** Plasticidade de três fatores:

$$\Delta w_{ij} = \eta \, e_{ij} \, \delta_t$$

Aqui $w_{ij}$ é a força da conexão, $e_{ij}$ é o traço de participação recente, $\delta_t$ é o sinal de reforço ou erro e $\eta$ é a taxa de aprendizagem. A ligação com o nosso diagnóstico é direta: uma regra válida não deveria receber evidência negativa só porque outra ação foi escolhida. É preciso **separar a evidência sobre a validade da evidência sobre a relevância**.

**C. Formar conceitos a partir de experiências.** Um conceito candidato, aprendido e não fornecido:

$$z_i \in \mathbb{R}^d, \qquad C_i(x) = P_\phi(C_i \mid x)$$

E a unidade simbólica com identidade e versões:

$$U_i = (z_i, \phi_i, E_i, V_i)$$

Os componentes são: representação neural, definição estrutural, evidências e histórico de versões. Preserva as três faces originais (neural, estrutural, experimental) e acrescenta identidade e versionamento, como a linhagem do plano 08. O símbolo é uma referência estável a algo com significado operacional: permite reconhecer, prever e verificar.

**D. Descobrir novos tipos de relação.** Em vez de programar uma relação `É_UM`, oferecer mecanismos gerais para construir e testar relações candidatas. Exemplo com a cadeia real Muridae → Rodentia → Mammalia:

$$R_{nova}(x, z) = \exists y \, [R(x, y) \land R(y, z)]$$

Existe um intermediário que liga dois conceitos. Nem toda relação é transitiva: a composição precisa ser **testada** contra previsões. O sistema não precisaria conhecer a palavra "taxonomia" para testar relações composicionais. Há um limite inevitável: é preciso alguma capacidade expressiva inicial, porque não existe descoberta a partir de nenhuma estrutura. **O desafio é descobrir quais primitivas gerais bastam para outras surgirem.**

## Quando um símbolo merece existir

Explicar exemplos já vistos não basta: memorizar centenas de pares também explica, mas não transfere. Uma função candidata:

$$J(U) = \underbrace{\Delta P}_{\text{previsão}} + \alpha \, \underbrace{\Delta T}_{\text{transferência}} - \lambda \, \underbrace{K(U)}_{\text{complexidade}} - \mu \, \underbrace{I(U)}_{\text{interferência}}$$

Os termos são:
- $\Delta P$: a melhora de previsão em dados reservados;
- $\Delta T$: a melhora em tarefas novas;
- $K(U)$: o custo de representar a unidade;
- $I(U)$: o prejuízo a competências anteriores.

As constantes $\alpha$, $\lambda$ e $\mu$ seriam determinadas experimentalmente. Uma regra que decora 100 pares pode custar muito mais que uma relação válida para milhares de combinações. Mas uma regra compacta e falsa também não deve vencer só por ocupar menos: por isso a face experimental continua.

## Papel de cada componente

| Componente | Pergunta que responde |
|---|---|
| Representação neural | Que padrões parecem existir? |
| Propositor estrutural | Que relação poderia explicar esses padrões? |
| Avaliador experimental | A relação realmente prevê algo novo? |
| Memória episódica | Quais experiências sustentam ou contradizem a hipótese? |
| Rede de ligações (plano 08) | De que outros conceitos ela depende? |
| Consolidação | Vale preservar a descoberta como conhecimento reutilizável? |

A rede morfogênica não precisa ser quem descobre conceitos; pode ser a estrutura que os conecta. O plano 08 mostrou que ligações e reorganização sozinhas não melhoram o desempenho, então essa arquitetura é uma hipótese nova a avaliar, não uma capacidade comprovada.

## O que investigar primeiro (proposta)

A capacidade de **inventar predicados e operadores** a partir da experiência. A proposta não começa por linguagem natural, neurônios mais complexos ou memórias maiores. O primeiro experimento seria um em que o aprendiz recebe experiências com relações desconhecidas e precisa descobrir uma representação que explique e preveja casos novos.

Esse experimento combinaria três propriedades de inspiração biológica: aprendizagem associativa local, representações neurais flexíveis e consolidação de regularidades. A contribuição seria transformar regularidades em unidades simbólicas novas, com definição, evidência e operações próprias.

Os mundos do [plano 09](../attack-plans/09-mundo-fora-do-padrao.md) servem de ambiente: o v3-taxonomia exige composição, e o v3-mapa exige uma relação de três objetos.

**Mudança possível no papel do Transformer:** hoje ele decide quando as regras não bastam. Ele também poderia **propor** conceitos e relações candidatos, para o mecanismo estrutural e experimental transformá-los em conhecimento verificável. Assim, participaria da expansão da própria linguagem de abstrações, numa evolução da ponte entre as faces neural e estrutural, sem abandonar o motor.

## Cuidados registrados

- Isso ainda não é demonstrar aprendizagem semelhante à humana.
- Relações causais exigem cuidado extra: padrões observacionais podem não bastar para identificar o mecanismo, e intervenções ajudam.
- Registrar quem decide (como no acoplado instrumentado) sustenta hipóteses, mas a contribuição causal exige ablação.
- Avaliar com regra de decisão registrada antes, referência comparável e mundos com relações que o aprendiz não conhece de antemão, como manda o [AGENTS.md](../../AGENTS.md).

## Continuação: ponte neural–memória e plasticidade guiada por conceitos

Registro: 23/10/2026, mesma origem (texto do revisor trazido pelo usuário) e mesmo estado: **proposta para depois de H1**, sem implementação. A teoria de sistemas complementares de aprendizagem e os trabalhos de metaplasticidade e aprendizagem contínua foram citados pelo revisor e não conferidos pelo agente.

**Ideia:** não pensar nas memórias como recipientes que alimentam uma rede, mas ligar **os próprios pesos** aos sistemas de memória. Experiências formam representações, representações ativam conceitos, conceitos orientam decisões, e as evidências regulam como o conhecimento se consolida nos parâmetros.

### Arquitetura proposta

```
REDE NEURAL PRINCIPAL         pesos compartilhados θ · representações · previsão
        ↕ ativações e sinais de aprendizagem
PONTE NEURAL–MEMÓRIA          identifica conceitos relevantes · recupera · regula atualizações
        ↕
Trabalho (estado temporário)  ·  Episódica (experiências e resultados)
Semântica (conceitos e relações)  ·  Procedural (habilidades e políticas)
        ↕
MOTOR DE ABSTRAÇÕES E CONSOLIDAÇÃO   propõe · testa · integra · revisa · preserva
```

A parte nova é a **ponte**, com duas responsabilidades:
1. ligar as ativações da rede aos conceitos e experiências relevantes;
2. ligar o conhecimento aprendido aos grupos de parâmetros que participam dele, para orientar futuras atualizações. É a parte mais experimental.

### Símbolos ligados a representações distribuídas, sem correspondência de um para um

Um conceito não corresponde a um neurônio ou peso: as representações são distribuídas, e os mesmos parâmetros participam de vários conceitos. Uma unidade, por exemplo `U_42 = relação de compatibilidade entre dois objetos`, teria:

$$U_i = (k_i, \phi_i, E_i)$$

Os componentes são: o vetor neural da unidade ($k_i$), a definição estrutural ou simbólica ($\phi_i$) e as evidências ($E_i$). A rede produz $z_t = f_\theta(o_t)$, e a ponte faz uma **atenção sobre conceitos**:

$$s_i = \frac{(W_q z_t)^\top k_i}{\sqrt d}, \qquad \alpha_i = \operatorname{softmax}(s_i)$$

Os pesos $\alpha_i$ dizem quais conceitos são relevantes para a observação. Isso liga ativações e memória semântica, mas ainda não liga as abstrações à plasticidade dos pesos.

### Matriz de vínculos entre conceitos e grupos de pesos

Os parâmetros são divididos em $G$ grupos (blocos, projeções de atenção, MLPs ou adaptadores), e a ponte estima:

$$B \in [0, 1]^{N \times G}$$

Aqui $B_{ij}$ estima a participação do grupo $j$ na representação da abstração $i$. Exemplo ilustrativo do revisor (valores inventados):

| | G1 | G2 | G3 | G4 |
|---|---|---|---|---|
| U1 | 0,90 | 0,20 | 0,10 | 0,30 |
| U2 | 0,20 | 0,85 | 0,70 | 0,10 |
| U3 | 0,10 | 0,30 | 0,65 | 0,90 |

A matriz seria aprendida por roteamento e **verificada por intervenção**: desativar grupos e ver que capacidades caem. Ativação alta não prova responsabilidade.

### Três velocidades de aprendizagem

| Velocidade | Mecanismo | O que muda |
|---|---|---|
| Rápida | Memória de trabalho e episódica | Estado e registros, sem mudar os pesos na hora |
| Intermediária | Conceitos e adaptadores | Representações e especializações revisáveis |
| Lenta | Consolidação neural | Pesos compartilhados, depois de validação e testes de retenção |

Regra de atualização candidata, com plasticidade por grupo:

$$\theta_{g,t+1} = \theta_{g,t} - \eta \, p_{g,t} \, \nabla_{\theta_g} \mathcal{L}$$

Aqui $p_{g,t}$ controla quanto o grupo $g$ pode mudar: grupos ligados a competências consolidadas mudam menos, e grupos com capacidade livre aprendem mais rápido. **Risco:** proteger demais tira a plasticidade. A proposta precisa ser comparada com replay e com a atualização convencional, e não pode ser uma máscara fixa.

### Exemplo no v3-taxonomia

Diante de "Muridae é um Rodentia" e "Rodentia é um Mammalia", com a pergunta "Muridae abre Mammalia?":

1. a episódica guarda as experiências;
2. a rede aprende representações que sugerem regularidades;
3. a ponte as liga às abstrações e propõe candidatos;
4. o motor estrutural experimenta composições;
5. a face experimental verifica as composições em exemplos não usados para formá-las;
6. a semântica incorpora a relação validada;
7. a consolidação melhora os pesos aos poucos, conferindo a retenção.

A descoberta não dependeria de programar `É_UM`, mas de uma linguagem de composição geral o bastante. Essa linguagem mínima é ela mesma uma hipótese de projeto.

### Primeiro experimento proposto

Não a arquitetura inteira, mas três componentes no Transformer atual (~810 mil pesos):

1. o encoder existente;
2. uma memória de abstrações (unidades com vetor e evidências);
3. uma ponte aprendível que recupera conceitos a partir das ativações e devolve informação útil para a decisão.

Comparação com três braços:
1. o motor atual;
2. com recuperação neural das unidades;
3. com atualização neural guiada pelos vínculos.

Medidas: recuperação, transferência e retenção. A modulação da plasticidade só vem depois. **Controle obrigatório:** vínculos embaralhados. Se a ponte ganhar mesmo com associações erradas, não está aprendendo o que imaginamos. Tudo numa linha nova, preservando o código congelado de H1.

### Parecer do agente local (comentário, não decisão)

- **O que já existe para isso:**
  - a face neural do acoplado (o Transformer decide quando nenhuma regra é confiável);
  - a configuração B do plano 08 (linhagem e evidência por regra, o "$E_i$");
  - a memória consultável (busca por semelhança, parecida com a atenção sobre conceitos);
  - o acoplado instrumentado, que já mede quem decide cada ação.
- **Granularidade:** o Transformer atual tem 4 blocos, cada um com atenção e MLP. São uns 8 a 12 grupos naturais. Com tão poucos grupos, a matriz $B$ será grosseira; adaptadores pequenos por conceito dariam mais resolução, mas acrescentam parâmetros, e isso precisa entrar na comparação de custo.
- **Precedentes próximos, não conferidos nesta sessão:** a regra de plasticidade por grupo lembra a proteção de parâmetros importantes da aprendizagem contínua (por exemplo, consolidação elástica de pesos). A comparação justa precisa incluir um desses métodos, além de replay, para não atribuir à ponte um ganho que um regularizador simples já daria.
- **O ponto mais frágil, já apontado pelo revisor:** ligar conceitos a pesos exige **intervenção** (desligar grupos, embaralhar vínculos). Correlação de ativação não basta, como registrar quem decide não bastou para provar causa no acoplado.
- **Ordem sugerida, coerente com o que já foi decidido:**
  1. H1 formal;
  2. correção da evidência (validade × relevância), medida que o diagnóstico de revisões já justifica;
  3. a ponte com recuperação e controle embaralhado;
  4. só então a plasticidade guiada.

