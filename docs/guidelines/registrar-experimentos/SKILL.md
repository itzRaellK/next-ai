---
name: registrar-experimentos
description: Planejar ou registrar experimentos do NEXT AI com condições reproduzíveis, regra de decisão prévia e medidas de qualidade, custo, generalização e eficiência amostral. Use para trabalho experimental solicitado, sem iniciar treinamentos apenas para documentar uma ideia.
---

# Registrar experimentos do modelo

Consulte a [visão](../../visao-do-projeto.md), as [decisões](../../decisoes.md), o [protocolo de formação de abstrações](../../plans/formacao-de-abstracoes.md) e o plano ativo. Preserve a escolha de treinar do zero.

## Planejamento

Mantenha o protocolo em `docs/plans/<experimento>.md`. Identifique a hipótese, a tarefa, os dados, a referência de comparação e os critérios para avaliar o resultado. Defina o orçamento de memória e duração conforme o hardware conhecido; marque como pendente o que ainda não foi levantado.

O plano objetivo de cada parte fica em `docs/attack-plans/<nn>-<etapa>.md`, com links para o protocolo. No trabalho autorizado, o agente implementa, verifica e progride sem limite de um passo por resposta nem dependência de execução manual pelo usuário. Explique componentes, justificativas e resultados ao longo do trabalho. Marque checks somente com evidência; escrever um protocolo ou atualizar o estado não autoriza executar um experimento.

Cada experimento precisa poder refutar sua hipótese. Defina antes de executar a regra que declara a hipótese confirmada, refutada ou inconclusiva, considerando desempenho, custo, generalização para tarefas inéditas e eficiência amostral juntos. Use várias sementes e mantenha um conjunto de avaliação externo que currículos e ajustes não possam consultar. Não acrescente componentes à arquitetura antes de comprovar o benefício do mecanismo central.

Para investigar uma arquitetura própria, parta de uma referência reproduzível e formule hipóteses específicas sobre os problemas a resolver. Registre onde medir memória, tempo, qualidade e robustez, e diferencie causas suspeitas de gargalos confirmados. Separe mudanças na arquitetura de mudanças em precisão numérica, executor, tokenização ou dados, para não atribuir ganhos à causa errada. Agentes podem apoiar análise e implementação; suas sugestões exigem verificação e comparação.

Separe treinamento, validação, adaptação e avaliação externa conforme a capacidade investigada, e registre quais famílias, combinações e padrões foram reservados. A calibração usa só a validação; a avaliação externa final fica isolada de quem desenvolve (decisão 017).

Use ambientes sintéticos e dados fictícios. A inclusão de dados reais deve corresponder a uma etapa explicitamente definida do projeto.

## Resultados

Acrescente as execuções e conclusões ao documento do experimento, com referências aos artefatos efetivamente produzidos. Separe o protocolo planejado do que foi executado.

Registre o necessário para interpretar e reproduzir a execução:

- Versão do código e do ambiente sintético, divisões de avaliação, configuração e semente.
- Arquitetura e quantidade de parâmetros.
- Máquina (campo `machine`), duração e pico de RAM/VRAM; se houve processos em paralelo ou a janela do cubo aberta.
- Experiências, passos e consultas ao professor usados.
- Qualidade por família de tarefas, curvas de aprendizado, generalização, retenção e readaptação, com os erros mais comuns.

Compare variantes em condições equivalentes e explicite diferenças de orçamento. Uma melhora em poucas sementes ou num conjunto pequeno não demonstra robustez geral.

Documente execuções malsucedidas com suas evidências. Se houver um incidente que exija investigação e correção, registre-o em `docs/incidents` e vincule-o ao experimento. Atualize o contexto com a conclusão relevante e o próximo passo proposto.
