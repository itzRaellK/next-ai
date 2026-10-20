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

- [x] Relação com o [plano 02](02-first-language-model.md): pausado e preservado para integração futura. O tokenizador dele não será reaproveitado no motor experimental inicial.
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

**Concluído quando:** houver código testado, configuração, sementes, histórico, pesos recarregáveis e resultados registrados.

## Passo 4 — Unidade de três faces e motor de formação (versão mínima)

- [ ] O aprendiz propõe, testa, integra, revisa e rejeita unidades durante o aprendizado.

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
- Implementado [protocol.py](../../next_ai/abstraction/protocol.py): interface comum dos aprendizes, fases de treino, poucos exemplos e mudança de regra, medições obrigatórias, interrupção por orçamento, gravação em `experiments/runs/` e regra de decisão de H1. Detalhes no [protocolo registrado](../plans/formacao-de-abstracoes.md#8-protocolo-registrado-do-primeiro-experimento).
- Problema encontrado pelo teste do aprendiz aleatório: com 40 passos, o acaso resolve 27% das tarefas de treino e "dominaria" famílias de uma ação. Corrigido antes de qualquer resultado: na avaliação, só vale resolver com no máximo 2× os passos do plano mínimo (acaso: ~3% no treino, 0% nos reservados).
- Verificação: 12 testes novos (39 na suíte), incluindo confirmação, refutação, melhoria marginal, custo alto, perda de retenção e comparações inválidas. Protocolo completo com aprendizes de teste: 3,3 s e 8,2 s, 26 MB de RAM.
