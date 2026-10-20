---
name: registrar-experimentos
description: Planejar ou registrar experimentos do modelo NEXT AI com condições reproduzíveis e medidas de qualidade, memória, velocidade e robustez. Use para trabalho experimental solicitado, sem iniciar treinamentos apenas para documentar uma ideia.
---

# Registrar experimentos do modelo

Consulte a [visão](../../visao-do-projeto.md), as [decisões](../../decisoes.md) e o [primeiro experimento](../../plans/primeiro-experimento.md). Preserve a escolha de treinar do zero; a arquitetura e a stack devem refletir o estado atual das decisões.

## Planejamento

Mantenha o protocolo em `docs/plans/<experimento>.md`. Identifique a hipótese, a tarefa, os dados, a referência de comparação e os critérios para avaliar o resultado. Defina o orçamento de memória e duração conforme o hardware conhecido; marque como pendente o que ainda não foi levantado.

O plano objetivo de cada parte fica em `docs/attack-plans/<nn>-<etapa>.md`, com links para o protocolo. No trabalho autorizado, o agente implementa, verifica e progride sem limite de um passo por resposta nem dependência de execução manual pelo usuário. Explique componentes, justificativas e resultados ao longo do trabalho. Marque checks somente com evidência; escrever um protocolo ou atualizar o estado não autoriza executar um experimento.

Cada experimento precisa poder refutar sua hipótese. Defina antes de executar a regra que declara a hipótese confirmada, refutada ou inconclusiva, considerando desempenho, custo, generalização para tarefas inéditas e eficiência amostral juntos. Use várias sementes e mantenha um conjunto de avaliação externo que currículos e ajustes não possam consultar. Não acrescente componentes à arquitetura antes de comprovar o benefício do mecanismo central.

Para investigar uma arquitetura própria, parta de uma referência reproduzível e formule hipóteses específicas sobre os problemas a resolver. Registre onde medir memória, tempo, qualidade e robustez, e diferencie causas suspeitas de gargalos confirmados. Separe mudanças na arquitetura de mudanças em precisão numérica, executor, tokenização ou dados, para não atribuir ganhos à causa errada. Agentes podem apoiar análise e implementação; suas sugestões exigem verificação e comparação.

Separe treinamento, validação e teste conforme a capacidade investigada. Para recuperação de fatos aprendidos, reserve formulações de perguntas, sem confundir isso com cobrar fatos nunca apresentados ao modelo. Para relações novas, registre quais combinações foram reservadas.

Use dados fictícios nos experimentos iniciais. A inclusão de dados reais deve corresponder a uma etapa explicitamente definida do projeto.

## Resultados

Acrescente as execuções e conclusões ao documento do experimento, com referências aos artefatos efetivamente produzidos. Separe o protocolo planejado do que foi executado.

Registre o necessário para interpretar e reproduzir a execução:

- Versão do código e dos dados, divisões de avaliação, configuração e semente.
- Arquitetura, quantidade de parâmetros, tokenização e configuração de geração.
- Hardware, ambiente, duração e pico de RAM/VRAM no treinamento e na execução.
- Qualidade por tarefa, respostas inventadas, recusas indevidas e casos de erro.
- Tamanho dos pesos, latência e velocidade, com comprimentos de entrada e saída e condições de medição.

Compare variantes em condições equivalentes e explicite diferenças de orçamento. Uma redução no tamanho só atende ao objetivo do projeto se preservar a qualidade necessária; uma melhora em um conjunto pequeno não demonstra robustez geral.

Documente execuções malsucedidas com suas evidências. Se houver um incidente que exija investigação e correção, registre-o em `docs/incidents` e vincule-o ao experimento. Atualize o contexto com a conclusão relevante e o próximo passo proposto.
