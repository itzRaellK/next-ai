# Plano de ataque 04 — Formação de abstrações

Data de criação: 20/10/2026.

Estado: plano criado; nenhuma parte implementada. Próxima entrega: passo 1, o ambiente sintético. A implementação começa quando o usuário autorizar o desenvolvimento.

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

### Pendências reais do usuário

- [ ] Definir a relação com o [plano 02](02-first-language-model.md) (assistente do escritório): pausar, manter em paralelo ou reaproveitar o tokenizador e os dados como tarefa secundária.
- [ ] Confirmar ou ajustar o orçamento proposto por execução de treino: até 1 hora e até 5 GB de VRAM na RTX 3050.

## Passo 1 — Ambiente sintético com estrutura escondida

- [ ] O ambiente gera episódios reproduzíveis, aceita intervenções e expõe a estrutura de base para avaliação.

**Por quê:** é a fonte de experiência. Precisa ter estrutura em níveis para que existam unidades a descobrir, e permitir ações para que relações causais possam ser testadas, não só observadas.

**Execução prevista:**
- Mundo discreto com objetos, propriedades (por exemplo, aberto/fechado e trancado), relações e ações primitivas. As ações têm consequências determinadas por regras escondidas.
- Regras em níveis: transições primitivas, procedimentos compostos (por exemplo, destrancar e depois abrir) e objetivos que exigem combinar procedimentos.
- Famílias de tarefas para treino e famílias **reservadas** para transferência, com combinações inéditas de procedimentos conhecidos e objetos com mecanismos novos que compartilham uma abstração ("abrir").
- Mudanças de regra programáveis, para medir readaptação.
- Observações como fluxo de eventos com identificadores atômicos, sem rótulos semânticos. Fornecer eventos como primitivas é uma limitação registrada.
- Sementes fixas, gerador determinístico e testes.

**Concluído quando:** houver gerador com testes de determinismo, separação entre famílias, validade das intervenções e mudanças de regra, além de documentação das regras e das famílias reservadas.

## Passo 2 — Protocolo de avaliação e orçamento

- [ ] Métricas, critérios de domínio e orçamento estão definidos antes de qualquer treino.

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
