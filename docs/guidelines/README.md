# Guidelines e skills dos agentes

Fonte compartilhada de instruções para Codex, Claude, Gemini e outros agentes que trabalhem neste repositório. Cada skill contém um `SKILL.md` com nome, descrição e instruções em Markdown, sem depender de ferramentas exclusivas de um agente.

## Catálogo

| Skill | Quando usar |
|---|---|
| [documentar-projeto](documentar-projeto/SKILL.md) | Criar, revisar ou organizar documentação nas pastas apropriadas de `docs` |
| [manter-contexto](manter-contexto/SKILL.md) | Registrar progresso relevante, pendências e passagens de trabalho no histórico mensal |
| [registrar-experimentos](registrar-experimentos/SKILL.md) | Planejar ou registrar experimentos reproduzíveis de qualidade, leveza e robustez do modelo |

## Uso pelos agentes

Os arquivos [AGENTS.md](../../AGENTS.md), [CLAUDE.md](../../CLAUDE.md) e [GEMINI.md](../../GEMINI.md) apontam para esta fonte comum. A leitura automática desses pontos de entrada depende do agente e de sua configuração; também é possível pedir explicitamente a leitura de uma skill pelo caminho.

Carregue apenas as skills pertinentes ao trabalho. Os arquivos permanecem no repositório; não se presume instalação em diretórios globais de agentes.

## Manutenção

Crie novas skills em `docs/guidelines/<nome-em-kebab-case>/SKILL.md`, com frontmatter YAML contendo `name` e `description`. A descrição deve indicar quando usar a skill. Inclua somente instruções que mudem decisões ou preservem convenções deste projeto.

Atualize o catálogo quando uma skill for adicionada ou renomeada. Evite duplicar instruções entre os agentes ou copiar para uma skill o conteúdo de documentos que já têm uma fonte própria.
