# Direção de pesquisa: rede associativa plástica e ligações entre rede, memória e motor

Registrado em 23/10/2026 (decisão 029). **É direção de pesquisa para depois de H1, não plano de execução**: nada foi implementado, e o código congelado de H1 (tag `h1-congelado`) não muda. Origem: discussão do usuário com o agente revisor, depois do encerramento do [plano 10](../attack-plans/10-ponte-neural.md). Continua a [direção sobre símbolos, relações e operações](direcao-simbolos-e-relacoes.md).

## Princípio

A rede neural, o motor de abstrações e a memória devem colaborar no aprendizado, **sem que um mecanismo precise substituir as competências do outro**.

**Ideia central (23/10/2026):** a intenção não é apenas uma IA que armazena mais conhecimento, mas um sistema cuja própria organização neural e simbólica evolua com aquilo que aprende. A direção matemática está documentada; falta descobrir experimentalmente se ela produz essa capacidade.

| Parte | Papel |
|---|---|
| Motor de abstrações | Verifica e executa conhecimentos |
| Transformer | Aprende representações neurais (pesos lentos) |
| Rede associativa plástica (futura) | Desenvolve conexões que se ajustam com a experiência, sem substituir as anteriores |

Conexões aprendidas não são automaticamente consideradas conhecimento verdadeiro: passam pela validação experimental do motor.

## O que os experimentos mostraram, e o que não mostraram

- **Ponte v0:** PN1 inconclusiva. Houve ganho, mas o controle embaralhado empatou, e o ganho é atribuível ao efeito da ponte no treino.
- **Ponte v1:** PN2 refutada **nas condições testadas** (1 semente, v3-atualidades, 6.000 experiências): 0,74 contra 0,84 do acoplado; o controle embaralhado chegou a 0,81, e as cadeias de 3 caíram de 0,68 para 0,22. A ponte sem conteúdo (0,73) indica que parte da perda vem da própria mudança de arquitetura e do fluxo de decisão, não só da qualidade dos vetores.
- **O que isso não mostra:** que uma ligação entre rede e memória nunca possa passar pelo caminho de decisão, nem que a aprendizagem bidirecional entre rede e motor seja impossível. Mostra que as pontes v0 e v1, nas configurações testadas, não produziram a vantagem pretendida.
- **Hipótese refutada:** injetar continuamente os vetores das regras no Transformer, pela ponte v1, melhora o aprendizado.
- **Hipótese em aberto:** é possível criar uma ligação bidirecional entre conhecimento explícito, representações neurais e plasticidade que melhore a aprendizagem contínua.

## Pergunta central da próxima fase

Como permitir que a rede descubra representações que ainda não existem na linguagem do motor, e que o motor transforme essas representações em conceitos verificáveis e reutilizáveis? E como uma rede de conexões plásticas pode descobrir e preservar associações úteis, enquanto o motor consolida parte delas em abstrações verificáveis e, depois, ajuda a consolidá-las nos pesos neurais?

## Três formas de ligação (ordem proposta, depois de H1)

1. **Memória corrigindo o motor.** Usar as ligações entre episódios e regras (camada B do plano 08) para investigar a refutação por competição, a revisão contextual e a preservação de regras válidas. **Ressalva:** a proveniência fornece evidências, mas ainda é preciso um mecanismo que distinga regra inválida, regra válida mas não prioritária naquela cena e mudança real do ambiente. Não se pressupõe que a proveniência, sozinha, resolva essa classificação.
2. **Rede propondo, motor verificando.** A rede sugere conceitos, predicados e relações candidatos; o motor os testa contra evidências e só os incorpora se previrem e transferirem. A execução continua com o motor.
3. **Motor ensinando a rede.** Aprendizado neural auxiliar orientado pelas abstrações explícitas (por exemplo, prever qual regra se aplicaria), sem tirar das regras a execução em que já são confiáveis.

## Arquitetura investigada

```
NÚCLEO NEURAL — pesos lentos          Transformer · representações gerais
        ↕
REDE ASSOCIATIVA PLÁSTICA             pesos rápidos · associações · previsões · hipóteses   ← a peça nova
        ↕
SISTEMA DE MEMÓRIA                    trabalho · episódica · semântica · procedural
        ↕
MOTOR DE ABSTRAÇÕES                   propõe e verifica regras · consolida · executa
```

A rede plástica teria **estado neural próprio, que persiste entre experiências**, em vez de só receber vetores de memória dentro do Transformer. Os quatro tipos de memória **não** viram módulos neurais independentes nesta fase: antes, é preciso demonstrar que uma rede plástica pequena aprende associações úteis e as preserva.

### Formulação inicial (proposta do revisor, a validar)

Unidade com conexões mutáveis e plasticidade de três fatores (atividade das duas unidades e um sinal global $\delta_t$):

$$h_i(t+1)=\sigma\Big(\sum_j w_{ij}(t)\,h_j(t)+b_i\Big), \qquad \Delta w_{ij}=\eta\,h_i h_j\,\delta_t$$

Pesos lentos mais pesos rápidos, num módulo de dimensões compatíveis (não em todos os pesos do Transformer):

$$W_{\text{efetivo}}(t)=W_{\text{lento}}+\alpha F_t$$

Atualização associativa por correção de erro, com decaimento $\lambda$ e uma porta $g_t$ que decide quando a atualização é permitida:

$$F_{t+1}=(1-\lambda)F_t+\eta\,g_t\,\frac{(v_t-F_t k_t)\,k_t^\top}{\lVert k_t\rVert^2+\varepsilon}$$

$k_t$ representa uma situação e $v_t$ um alvo de associação. A equação não resolve sozinha a descoberta de conceitos: falta aprender representações úteis para $k_t$ e definir de onde vêm os alvos $v_t$. É aí que entram os episódios e as abstrações verificadas. Não se pretende simular disparos e dinâmica temporal (redes de spikes); não é necessário para testar a hipótese de aprendizagem.

### Ciclo pretendido

Experiência → mudança dos pesos rápidos → hipótese de relação → verificação pelo motor → consolidação → atualização gradual dos pesos lentos (com replay e testes de retenção). No sentido inverso, conceitos já verificados podem supervisionar as representações neurais, sem assumir ações que as regras já executam bem.

## O que resolver antes de implementar

- **O que a rede plástica deve prever.** Não ações (seria outra política competindo com o motor), mas **relações ou consequências** entre objetos e eventos. Exemplo: no v3-taxonomia, prever a compatibilidade de pares inéditos antes de qualquer demonstração deles.
- **Um contrato para conceitos e relações candidatos**, diferente das regras executáveis atuais. Hoje o motor não representa livremente novos predicados; sem esse contrato, a rede pode descobrir uma regularidade que o motor não tem como expressar.
- **O que fica nos pesos rápidos e o que merece consolidação nos pesos lentos.** Pergunta acrescentada pelo revisor e considerada fundamental para investigar aprendizado contínuo e esquecimento: que critério decide se uma associação continua provisória, é descartada pelo decaimento $\lambda$ ou é consolidada? Candidatos a investigar, sem decisão: sobreviver à verificação do motor, utilidade repetida em previsão e transferência, e ausência de interferência nas competências já consolidadas (medida por replay e testes de retenção).
- **Os quatro problemas difíceis:** atribuição de crédito (qual conexão contribuiu), estabilidade (aprender sem destruir competências; a perda de plasticidade em sequências longas de tarefas é documentada), abstração (distinguir associação acidental de relação reutilizável) e consolidação (quando a experiência muda só a memória rápida e quando merece mudar conhecimento duradouro).

## Investigação proposta, em etapas (H1 congelada e separada)

1. **Rede plástica isolada:** conexões rápidas que aprendem associações novas sem atualizar os pesos lentos.
2. **Ligação com a memória episódica:** experiências atualizam as associações, com persistência e recuperação controladas.
3. **Ligação com as abstrações:** a rede propõe conceitos e relações candidatos, **sem interferir nas ações**; o acoplado continua executando como antes.
4. **Validação pelo motor:** verificar as propostas com evidências e medir previsão, transferência e retenção.
5. **Consolidação neural:** só então investigar se o conhecimento verificado pode orientar os pesos lentos sem esquecimento, e com que critério uma associação passa dos pesos rápidos para os lentos.

Depois de H1, este documento vira um plano experimental próprio em `docs/attack-plans/`.

**Primeiro experimento (rede pequena, dimensão 128, matriz plástica fora do caminho de decisão):**

| Condição | O que testa |
|---|---|
| Motor acoplado original | Referência |
| Rede associativa com conexões congeladas | Capacidade extra sem aprendizagem durante a operação |
| Rede associativa com plasticidade | O benefício das atualizações pela experiência |
| Rede com associações embaralhadas desde o treino | Se as associações corretas importam |

Mais um controle com capacidade neural equivalente e sem memória relevante. **Medida principal:** aprender relações inéditas com poucas experiências, em especial prever relações novas na primeira tentativa, antes das demonstrações; não aumentar o acerto em tarefas que o motor já resolve. Também retenção, custo e interferência. Reservar relações e conjuntos novos, para não adaptar outra arquitetura demais a um mundo. Se a rede plástica não superar os controles, não se avança para a consolidação.

## Precedentes indicados pelo revisor (não conferidos pelo agente)

| Trabalho | O que desenvolveu |
|---|---|
| Fast Weights (Ba e colegas, 2016) | Pesos que mudam rápido para registrar o passado recente |
| Differentiable Plasticity (Miconi e colegas, 2018) | Redes que aprendem como as próprias conexões devem mudar |
| Titans (2025) | Memória neural de longo prazo atualizável durante o processamento |
| Nested Learning / Hope (2025) | Componentes de aprendizagem em diferentes frequências de atualização |
| Perda de plasticidade (Nature, 2024) | Redes convencionais perdem a capacidade de aprender em sequências longas de tarefas |

Esses trabalhos indicam que pesos plásticos e memórias de várias velocidades são tecnicamente plausíveis. Não indicam que a combinação proposta aqui funcione. A contribuição possível está em integrá-los à formação de abstrações verificáveis, à memória episódica e à preservação de competências. Antes de implementar, estudar esses trabalhos e registrar o que se reaproveita e o que se diferencia.
