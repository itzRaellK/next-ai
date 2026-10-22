# Instruções para agentes

As skills compartilhadas deste projeto ficam em [docs/guidelines/README.md](docs/guidelines/README.md). Leia o catálogo e carregue os arquivos `SKILL.md` pertinentes à tarefa.

- Ao criar ou atualizar documentação, use a skill `documentar-projeto`.
- Ao registrar progresso relevante ou preparar uma passagem de trabalho, use `manter-contexto`.
- Ao planejar, executar ou registrar um experimento, use `registrar-experimentos`.

## O projeto

Pesquisa de uma IA de aprendizado contínuo que forma abstrações, construída do zero e medida num computador doméstico (decisão 022). Para entender o projeto, leia [docs/README.md](docs/README.md), a [visão](docs/visao-do-projeto.md), as [decisões](docs/decisoes.md) e o contexto recente. Preserve a distinção entre decisões confirmadas, propostas, hipóteses e resultados medidos.

O plano ativo é o [04 — Formação de abstrações](docs/attack-plans/04-formacao-de-abstracoes.md). O assistente do escritório, ponto de partida do projeto, foi arquivado: documentos em `docs/arquivo/` e código na tag `arquivo/assistente-escritorio`. Não o retome sem pedido do usuário.

## Forma de trabalho

O usuário não escreve código à mão nem acompanha uma etapa por resposta. Com autorização para desenvolver, organize planos objetivos por parte, implemente, verifique e avance dentro do escopo pedido, sem esperar que ele execute comandos ou observe demonstrações. Não transforme explicações em condições para continuar.

Explique cada componente em linguagem acessível, sem pressupor conhecimento de IA ou Python: o que é, para que serve, por que foi escolhido e que custos e limitações traz. A explicação acompanha a implementação e as evidências.

Antes de cada parte do desenvolvimento, crie ou atualize seu plano em `docs/attack-plans/`, com objetivo, justificativa, entregas, responsabilidades, critérios de conclusão e checklist. Registre pendências do usuário só quando uma decisão dele for necessária. Marque checks só com evidência.

Uma solicitação limitada a documentação ou discussão não autoriza implementação, instalação ou treinamento. Estas instruções também não autorizam, por si sós, iniciar treinamentos, instalar ferramentas ou alterar serviços externos.

## Método

- Cada experimento precisa poder refutar a sua hipótese, com a regra de decisão registrada antes de rodar.
- Compare toda proposta com uma referência reproduzível, nas mesmas condições de informação, tarefas e orçamento.
- Não expanda a arquitetura antes de comprovar o benefício do mecanismo central.
- Distinga hipóteses de gargalos medidos. Não prometa ganhos nem novidade sem evidência.

## Ambiente e execuções

O desenvolvimento roda no PC de casa: Ryzen 5 3600, 32 GB e Radeon RX 7600 de 8 GB com PyTorch ROCm, sem CUDA (decisão 021). Configuração e verificações em [docs/plans/ambiente-local.md](docs/plans/ambiente-local.md). Tempos de máquinas diferentes não se comparam; cada registro anota a máquina no campo `machine`.

Rode testes e treinos pelos scripts que publicam progresso (`scripts.run_tests`, `scripts.diagnose_baseline`, `scripts.run_baseline`). Eles abrem sozinhos o cubo ao vivo em `desktop/` ([desktop-lab.md](docs/plans/desktop-lab.md)) e impedem que o Windows suspenda o PC durante a execução. Use `NEXT_AI_NO_UI=1` só quando a janela atrapalhar uma medição ou não houver interface. A janela só observa: abri-la nunca inicia um treino.
