---
name: documentar-projeto
description: Criar, atualizar ou organizar a documentação do NEXT AI nas pastas corretas de docs, distinguindo documentos de referência, planos, incidentes, contexto e skills.
---

# Documentar o projeto

Consulte o [índice de documentação](../../README.md) e os documentos afetados antes de editar. Escreva em português e mantenha os nomes e formatos já estabelecidos quando continuarem adequados.

## Destino de cada conteúdo

Todos os caminhos abaixo são relativos à raiz do repositório.

| Conteúdo | Destino |
|---|---|
| Visão, objetivos e escopo vigentes | `docs/visao-do-projeto.md` |
| Decisões confirmadas e suas consequências | `docs/decisoes.md` |
| Planos objetivos por parte do desenvolvimento, com entregas e checks | `docs/attack-plans/<nn>-<etapa>.md` |
| Propostas técnicas, instruções de ambiente e protocolos de experimentos | `docs/plans/<assunto>.md` |
| Falhas investigadas, impacto, causa e correções | `docs/incidents/<aaaa-mm-dd>-<assunto>.md` |
| Histórico de progresso e passagem de trabalho | `docs/context/<mm-aaaa>.md` |
| Material conceitual de estudo | `docs/estudo/<assunto>.md` |
| Documentos de fases encerradas, sem atualização | `docs/arquivo/`, com o índice `docs/arquivo/README.md` |
| Instruções reutilizáveis para agentes | `docs/guidelines/<skill>/SKILL.md` |
| Navegação e estado geral da documentação | `docs/README.md` |

Se um assunto não couber nesses destinos, escolha uma pasta pelo propósito e atualize o índice. Crie somente a estrutura necessária ao conteúdo existente.

## Regras de atualização

- Atualize a fonte do assunto; o contexto mensal deve resumir e apontar para ela. Uma entrada em `context` não substitui um plano, uma decisão ou um relato de incidente.
- Nos planos de ataque, registre objetivo, justificativa, entregas, responsáveis, validação e checks. O agente conduz o trabalho autorizado sem depender de execução manual ou demonstrações observadas pelo usuário. Atribua ações ao usuário somente quando forem necessárias. Registre o estado e a próxima entrega, com checks respaldados por evidências.
- Ao explicar componentes do modelo, registre o que são, sua finalidade, o motivo da escolha e os custos ou limitações relevantes. Diferencie uma intenção de pesquisa, uma hipótese técnica, uma referência implementada e um ganho medido.
- Identifique propostas, escolhas confirmadas, trabalho implementado e resultados medidos. Uma sugestão do agente não constitui decisão do usuário.
- Ao alterar uma decisão, preserve o registro anterior e indique a decisão que a substitui.
- Registre somente verificações executadas e resultados observados. Quando um erro não tiver causa confirmada, deixe isso explícito.
- Use links relativos entre documentos. Ao mover ou renomear arquivos, atualize as referências existentes e preserve o conteúdo útil.
- Evite copiar dados reais de clientes, pessoas e salários para a documentação; use exemplos fictícios e referências ao local autorizado dos dados quando necessário.

Antes de concluir, verifique links locais e coerência entre o índice e os documentos alterados. Registre mudanças relevantes no contexto usando a skill correspondente; pequenas correções editoriais não exigem entrada de histórico.
