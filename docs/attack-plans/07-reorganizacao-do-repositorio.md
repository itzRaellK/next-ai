# Plano de ataque 07 — Reorganização do repositório

Data de criação: 21/10/2026.

Estado: concluído em 21/10/2026 (decisão 022).

## Objetivo

Alinhar o repositório ao objetivo atual. O projeto começou como um assistente para um escritório e virou pesquisa de uma IA de aprendizado contínuo que forma abstrações. Código, dados e documentos das duas fases estavam misturados, e a visão, o AGENTS.md e o índice ainda descreviam o assistente.

## Decisões do usuário (21/10/2026)

- **Pesquisa primeiro:** o objetivo oficial é a pesquisa do plano 04. O assistente do escritório deixa de ser o objetivo e fica como possível aplicação futura.
- O código e os dados do escritório saem da árvore e ficam preservados na tag `arquivo/assistente-escritorio`.
- Os documentos de fases encerradas vão para `docs/arquivo/`, com um índice.

## Entregas

| Entrega | Conteúdo |
|---|---|
| Tag `arquivo/assistente-escritorio` | Último commit com o código e os dados do escritório |
| Remoção do código do escritório | `data/office/`, `next_ai/tokenizer.py`, `scripts/prepare_office_data.py`, `scripts/inspect_tokens.py`, os testes deles e a tarefa do VS Code |
| `docs/arquivo/` | Planos 01, 02 e 03, primeiro experimento, stack proposta, visão do assistente e ambiente do PC do trabalho, com índice |
| `docs/estudo/` | Material conceitual (antigo `docs/context/data.md`, que não era histórico mensal) |
| Visão, índice, AGENTS.md e skills | Reescritos para o objetivo de pesquisa |
| `README.md` na raiz | O que é o projeto, estado, como rodar e onde está cada coisa |
| Decisão 022 | Registro da redefinição |

## Responsabilidades

| Quem | O quê |
|---|---|
| Agente | Executar, verificar links e testes, documentar, commitar e fazer o push |
| Usuário | Decidir objetivo e destino do histórico (feito) |

## Checklist

- [x] Tag criada antes de qualquer remoção.
- [x] Código e dados do escritório removidos; nenhum módulo restante dependia deles.
- [x] Documentos movidos com links atualizados.
- [x] Visão, índice, AGENTS.md, skills e README reescritos.
- [x] Testes Python e Node aprovados após a remoção.
- [x] Nenhum link local quebrado nos documentos vigentes.
- [x] Commit e push da branch e da tag.

## Fora do escopo

Mudanças na pesquisa (código de `next_ai/abstraction/`, protocolo, emenda de orçamento) e decisões sobre os próximos passos do plano 04.
