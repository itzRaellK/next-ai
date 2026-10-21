# NEXT AI

Documentação do projeto de um assistente local para o escritório, com modelo desenvolvido e treinado do zero.

O objetivo combina construir um modelo funcional, leve e robusto, compreender os componentes de uma LLM e investigar seus problemas e custos para experimentar uma arquitetura própria. Agentes como Codex e Claude apoiarão planos objetivos, implementação e validação. As explicações acompanham as entregas; o usuário não precisa programar à mão ou executar uma etapa por resposta.

Aqui registramos ideias, decisões, planos, experimentos, resultados e incidentes. As propostas ainda não validadas devem permanecer identificadas como propostas.

## Documentos

- [Visão do projeto](visao-do-projeto.md): objetivo, conhecimentos e capacidades esperadas do assistente.
- [Primeiro experimento](plans/primeiro-experimento.md): como o treinamento funciona e como investigar o aprendizado de fatos em uma rede pequena.
- [Stack proposta](plans/stack-proposta.md): ferramentas para desenvolver, treinar, avaliar e disponibilizar o modelo.
- [Registro de decisões](decisoes.md): decisões confirmadas e questões em aberto.
- [Guidelines e skills](guidelines/README.md): instruções compartilhadas pelos agentes.
- [Plano de ataque 01 — Preparar o ambiente local](attack-plans/01-prepare-environment.md): roteiro inicial do desenvolvimento assistido, com explicações e checks.
- [Plano de ataque 02 — Primeiro modelo de linguagem](attack-plans/02-first-language-model.md): tokenizador concluído tecnicamente; próxima entrega é definir e implementar a rede de referência.
- [Plano de ataque 03 — Laboratório desktop](attack-plans/03-desktop-lab.md): interface anterior, substituída pelo plano 05 (decisão 020).
- [Plano de ataque 04 — Formação de abstrações](attack-plans/04-formacao-de-abstracoes.md): primeiro experimento da arquitetura própria; ambiente v2 e protocolo concluídos; referência com unidades fixas em calibração.
- [Plano de ataque 05 — Cubo ao vivo](attack-plans/05-cubo-ao-vivo.md): interface só com o cubo em three.js, abrindo sozinha para mostrar o progresso das execuções; concluída: cubo translúcido com painel de progresso ao lado.
- [Formação de abstrações](plans/formacao-de-abstracoes.md): proposta de arquitetura própria, princípios, hipóteses, precedentes e questões em aberto.
- [Contexto da revisão de 21/10/2026](plans/contexto-formacao-abstracoes-2026-10-21.md): documento do agente revisor sobre direção, plasticidade, comparação justa e próximos passos do plano 04; orientação, não decisão.
- [Laboratório desktop: cubo ao vivo](plans/desktop-lab.md): como as execuções publicam progresso e o cubo em three.js as acompanha; verificação e limites.
- [Plano de ataque 06 — Ambiente no PC de casa](attack-plans/06-ambiente-pc-de-casa.md): migração para a Radeon RX 7600 com ROCm; concluído, com testes e custo medido.
- [Ambiente local](plans/ambiente-local.md): PC de casa (ativo) e PC do trabalho (histórico), com verificações e receita de recriação.

## Organização

| Pasta | Conteúdo |
|---|---|
| `context/` | Histórico mensal de progresso, pendências e passagens de trabalho |
| `attack-plans/` | Planos objetivos por parte, com entregas, justificativas, responsabilidades e checks por evidência |
| `plans/` | Propostas técnicas, instruções de ambiente e protocolos com resultados dos experimentos |
| `incidents/` | Incidentes investigados, causas e correções |
| `guidelines/` | Skills e convenções de trabalho dos agentes |

Visão e decisões ficam nos documentos de referência da raiz de `docs`. O contexto resume o trabalho e aponta para esses documentos, sem substituí-los.

## Situação atual

Estado documentado em 20/10/2026. Esta atualização corrigiu objetivos e forma de trabalho; não alterou código, dados, dependências ou interface e não executou testes ou treinamentos.

| Parte | Estado e evidência já registrada |
|---|---|
| Máquina ativa | PC de casa desde 20/10/2026 (decisão 021): Ryzen 5 3600, 32 GB e Radeon RX 7600 de 8 GB com PyTorch ROCm; até o checkpoint `62b30c3`, PC do trabalho com RTX 3050. Referência em [ambiente-local.md](plans/ambiente-local.md) |
| Ambiente Python | Plano 01 concluído; Python 3.11.9, PyTorch 2.12.1+cu130 e NumPy 2.4.6 na `.venv`, dependências fixadas e `pip check` sem inconsistências |
| Aprendizado na GPU | Um ajuste de um único peso validado; é um teste do ambiente, não treinamento de LLM |
| Dados | Base fictícia com 3 pessoas; 132 exemplos de treino, 44 de validação e 44 de teste; sete testes do gerador aprovados e integridade conferida |
| Tokenizador | UTF-8 por bytes, 259 IDs; seis testes aprovados e 264 textos de treino reconstruídos; componente sem pesos |
| Interface | Electron com cubo 3D aprovado, balões, barra própria e quatro ações; integração verificada e oito testes Node registrados |
| Rede de linguagem | Ainda não implementada; arquitetura, dimensões, contexto e quantidade de parâmetros por definir |
| Treinamento e geração pela rede | Ainda não implementados; não há pesos de uma LLM treinada ou respostas geradas por ela |
| Pesquisa de eficiência | Direção confirmada; ainda não há perfil de custos da rede, gargalo medido ou arquitetura alternativa implementada |
| Arquitetura própria | Plano 04 ativo (decisões 015 e 016); ambiente v2 revalidado e protocolo com emendas (decisões 017 e 018); referência Transformer implementada e em calibração, ainda abaixo da condição mínima; motor de abstrações não iniciado. Plano 02 pausado |

O plano 02 continua sendo a referência para o primeiro modelo. A tokenização está tecnicamente concluída; observar a demonstração é opcional e não bloqueia a próxima entrega. Antes do primeiro treino, ainda será necessário revisar o conteúdo dos exemplos, fixar configuração, metas e orçamento e implementar rede, treinamento, salvamento e avaliação. Essas tarefas não foram executadas nesta atualização.

O desenvolvimento futuro seguirá diretamente dentro do escopo autorizado, com explicações sobre o que cada parte faz, para que serve e por que foi escolhida. A pesquisa de arquitetura própria deverá usar hipóteses e comparações reproduzíveis, distinguindo redução de recursos, qualidade e robustez. O conjunto pequeno atual não demonstra domínio amplo de português ou capacidade de um assistente geral.

O laboratório permanece disponível pelo acionador [Abrir NEXT AI.cmd](../Abrir%20NEXT%20AI.cmd). As falas da interface continuam sendo exemplos cadastrados. Observações manuais não relatadas permanecem identificadas como tais e não serão tratadas como aprovação ou como bloqueio automático do desenvolvimento.
