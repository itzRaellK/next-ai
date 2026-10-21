# Instruções para agentes

As skills compartilhadas deste projeto ficam em [docs/guidelines/README.md](docs/guidelines/README.md). Leia o catálogo e carregue os arquivos `SKILL.md` pertinentes à tarefa.

Para compreender o projeto, consulte [docs/README.md](docs/README.md), a visão, as decisões e o contexto recente necessário. Preserve a distinção entre decisões confirmadas, propostas e resultados observados.

- Ao criar ou atualizar documentação, use a skill `documentar-projeto`.
- Ao registrar progresso relevante ou preparar uma passagem de trabalho, use `manter-contexto`.
- Ao planejar, executar ou registrar um experimento do modelo, use `registrar-experimentos`.

## Desenvolvimento e compreensão do projeto

O usuário revogou o formato de acompanhamento manual e o limite de um passo por resposta. Quando houver autorização para desenvolver, organize planos objetivos por parte, implemente, verifique e avance dentro do escopo solicitado, sem aguardar que o usuário escreva código, execute comandos ou observe cada demonstração. Não transforme explicações em condições para continuar o trabalho.

O usuário quer compreender como uma LLM é construída do zero: o que é cada componente, para que serve, por que foi escolhido e quais custos e limitações introduz. Explique as decisões em linguagem acessível, sem pressupor conhecimento de IA ou Python e sem exigir que ele programe manualmente. A explicação acompanha a implementação e as evidências.

Antes de iniciar cada parte do desenvolvimento, crie ou atualize seu plano em `docs/attack-plans/`. Inclua objetivo, justificativa, entregas, responsabilidades, critérios de conclusão e checklist. Registre pendências do usuário somente quando uma informação ou decisão dele for realmente necessária. O agente pode marcar checks respaldados por evidências; não marque ações apenas planejadas nem atribua validação manual ao usuário sem relato.

O plano ativo é o [04 — Formação de abstrações](docs/attack-plans/04-formacao-de-abstracoes.md); o plano 02 está pausado (decisão 016). Não expanda a arquitetura antes de comprovar o benefício do mecanismo central, e mantenha cada experimento capaz de refutar a hipótese.

Ao retomar, consulte o plano ativo e o contexto relevante. Informe o resultado, as decisões e as pendências reais. A observação opcional da interface não bloqueia uma etapa tecnicamente verificada. Uma solicitação limitada a documentação ou discussão não autoriza implementação, instalação ou treinamento.

O objetivo de pesquisa é identificar, com apoio de agentes como Codex e Claude, os problemas e custos dos modelos, entender suas causas e investigar soluções até experimentar uma arquitetura própria. Mantenha uma referência reproduzível, distinga hipóteses de gargalos medidos e compare propostas em condições equivalentes. Não prometa ganhos ou novidade sem evidências.

O usuário quer acompanhar visualmente testes e treinos pelo cubo ao vivo em `desktop/` (consulte `docs/plans/desktop-lab.md`). Rode as execuções pelos scripts que publicam progresso (`scripts.run_tests`, `scripts.diagnose_baseline`, `scripts.run_baseline`); elas abrem o cubo sozinhas. Use `NEXT_AI_NO_UI=1` só quando a janela atrapalhar uma medição ou não houver interface. Preserve a lógica nos scripts Python. A janela só observa; abrir a interface não deve iniciar treinamentos.

A direção visual confirmada é um cubo preto translúcido em 3D, com rotação e luz reativas e mensagens em balões inspirados em HQ. Os controles ficam em um painel secundário. A decisão 020 substitui essa interface pelo [cubo ao vivo em three.js](docs/attack-plans/05-cubo-ao-vivo.md): só o cubo, abrindo sozinho a cada teste ou treino para mostrar o progresso; enquanto o plano 05 não for implementado, a interface atual continua valendo. Preserve a distinção entre respostas cadastradas usadas para demonstrar a interface e futuras respostas geradas pelo modelo.

Desde a decisão 021, o desenvolvimento roda no PC de casa (Ryzen 5 3600, 32 GB, Radeon RX 7600 de 8 GB com PyTorch ROCm, sem CUDA); o PC do trabalho fica como histórico. Configuração e verificações em [docs/plans/ambiente-local.md](docs/plans/ambiente-local.md). Confira a máquina antes de medir: tempos de máquinas diferentes não se comparam, e cada registro anota a máquina no campo `machine`.

O objetivo é desenvolver e treinar do zero um modelo local, funcional, leve e robusto para o escritório. A configuração inicial foi concluída no plano 01; o ambiente validado está documentado em `docs/plans/ambiente-local.md`, com dependências em `requirements.txt`. A arquitetura e as demais tecnologias permanecem em aberto; consulte as decisões atuais e planeje a próxima etapa antes de implementá-la.

Use essas instruções dentro do escopo solicitado pelo usuário. Elas não autorizam iniciar treinamentos, instalar ferramentas ou alterar serviços externos por conta própria.
