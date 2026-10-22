# Visão do projeto

Atualizada em 21/10/2026 pela decisão 022. A visão anterior, do assistente para um escritório, está em [arquivo/visao-assistente-escritorio.md](arquivo/visao-assistente-escritorio.md).

## Objetivo

Investigar, construindo do zero e medindo, uma **única instância de IA capaz de aprender continuamente**: adquirir competências novas sem reiniciar o treinamento, revisar o que sabe e preservar a capacidade de continuar aprendendo.

O mecanismo investigado primeiro é a **formação dinâmica de abstrações**. A partir da experiência, surgem unidades que são compostas, testadas, revisadas e, quando úteis, reutilizadas. A pergunta central é:

> Uma arquitetura que forma, revisa e reutiliza abstrações explícitas consegue tornar uma inteligência progressivamente mais eficiente em aprender coisas inéditas, com plasticidade controlada e custo competitivo?

O interesse é a arquitetura e os mecanismos de aprendizagem, mesmo que a hipótese principal não se confirme. Um resultado negativo bem medido também é resultado.

## Objetivo de compreensão

O usuário quer entender como uma IA é construída por dentro: o que é cada componente, para que serve, por que foi escolhido e que custos e limitações traz. As explicações acompanham a implementação e as evidências, em linguagem acessível, sem pressupor conhecimento de IA ou Python.

## Como trabalhamos

- O usuário não escreve código à mão. Os agentes planejam, implementam, verificam e explicam dentro do escopo autorizado, com um plano em `docs/attack-plans/` para cada parte.
- Cada experimento precisa poder **refutar** a sua hipótese. A regra de decisão é registrada antes de rodar, com várias sementes e um conjunto de avaliação externo que nenhum ajuste consulta.
- Toda ideia nova é comparada com uma **referência forte e reproduzível** nas mesmas condições: mesma informação, mesmas tarefas e orçamento comparável.
- Não se amplia a arquitetura antes de comprovar o benefício do mecanismo central.
- Hipótese, interpretação e resultado medido ficam sempre separados.

## "Do zero" e local

Os pesos começam aleatórios; nenhum modelo pré-treinado é carregado. Usar bibliotecas como o PyTorch é compatível com isso. Tudo roda num computador doméstico (Ryzen 5 3600, 32 GB, Radeon RX 7600 de 8 GB; ver [ambiente-local.md](plans/ambiente-local.md)), o que obriga a experimentos pequenos e bem desenhados.

## Estado atual

| Parte | Estado |
|---|---|
| Ambiente sintético (mundo de recipientes, chaves, padrões e etiquetas) | Versão 3, validada |
| Protocolo de avaliação e regra de decisão de H1 | Registrados; emenda de 90 min e até 16.000 experiências aprovada (decisão 023) |
| Referência (Transformer pequeno com DAgger) | Calibrada na validação: ~0,9 de acerto com 16.000 experiências |
| Motor de formação de abstrações | Implementado; piloto promissor e teste de relação nova (nível 2) cumprido; comparação formal pendente |
| Hipóteses H1 a H5 | H1 com piloto favorável (3 sementes, sem validade formal); nenhuma confirmada ou refutada |

Detalhes no [plano 04](attack-plans/04-formacao-de-abstracoes.md) e no [protocolo](plans/formacao-de-abstracoes.md).

## Escopo

**Agora:** uma instância, um ambiente sintético controlado e a comparação entre abstrações implícitas (nos pesos de uma rede) e explícitas (unidades criadas e reutilizadas).

**Fora do escopo por enquanto:** múltiplas instâncias, fusão de modelos, controlador de plasticidade complexo, mudanças estruturais automáticas sem avaliação e qualquer aplicação operacional.

## Aplicações futuras

Se o mecanismo se mostrar útil, a mesma arquitetura poderia ser levada a domínios reais. O ponto de partida do projeto, um assistente que responde perguntas sobre um escritório, é uma dessas aplicações possíveis. O código e os dados fictícios dele estão na tag `arquivo/assistente-escritorio`, e os documentos em [docs/arquivo/](arquivo/README.md). Em domínios críticos (jurídico, médico, financeiro), qualquer aplicação exigirá fontes, validação externa e supervisão.
