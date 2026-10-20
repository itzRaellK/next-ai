# Plano de ataque 03 — Laboratório desktop

Data de criação: 20/10/2026.

Estado: direção visual aprovada pelo usuário; barra própria implementada e verificada automaticamente.

O desenvolvimento do modelo tem como referência o [plano 02](02-first-language-model.md). O usuário substituiu o acompanhamento manual por desenvolvimento direto com planos objetivos. Observações manuais não relatadas permanecem registradas, são opcionais e não bloqueiam o avanço técnico.

Situação atual: cubo aprovado, barra própria e ações existentes implementadas e verificadas. O uso e as limitações estão documentados. Não há ação obrigatória do usuário para permitir a próxima parte do modelo. A interface não contém uma rede treinada.

## Objetivo

Construir uma interface desktop local em Electron para executar os scripts Python e acompanhar seus resultados em tempo real. O usuário pediu uma janela própria para trabalhar sem depender de comandos no terminal ou da conversa com o agente.

A aplicação usa o Python da `.venv` existente. Os scripts e o modelo continuam em Python; a interface e o controle dos processos ficam no Electron. A arquitetura técnica está registrada em [desktop-lab.md](../plans/desktop-lab.md).

## Passo 1 — Primeira janela funcional

- [x] A interface local carrega a base e consegue solicitar as execuções existentes.

**Por quê:** precisamos de uma entrega utilizável para validar o fluxo antes de incluir o treinamento do modelo de linguagem.

**O que será feito:** criar uma janela com visão geral, pessoas/unidades/tarefas, preparação de dados, teste de aprendizado na GPU, testes de consistência, saída ao vivo, estado da execução e interrupção. Os comandos disponíveis serão definidos no aplicativo, usando argumentos explícitos e apenas uma execução por vez.

**O que você precisa fazer:** abrir a primeira versão quando ela estiver preparada e observar a janela. Não será necessário digitar comandos para os testes da rotina.

**Concluído quando:** código, dependências e acionador estiverem preparados e os testes automatizados da comunicação e do carregamento da janela passarem. A validação visual pelo usuário pertence ao próximo passo.

## Passo 2 — Validar a experiência pela janela

- [ ] Observação manual opcional: o usuário validou todos os botões, dados e acompanhamento das execuções.

**Por quê:** carregar a janela automaticamente não comprova que a interação está adequada ao trabalho do usuário.

**Responsabilidades vigentes:** o agente verifica os fluxos necessários ao desenvolvimento e registra limitações. O usuário pode usar a interface e relatar ajustes quando desejar; isso não é uma obrigação de acompanhamento manual. O limite de uma execução simultânea no aplicativo permanece uma característica técnica.

**Concluído quando:** os fluxos usados estiverem confirmados e os problemas observados tiverem sido corrigidos ou explicitamente registrados.

### Revisão visual solicitada em 20/10/2026

**Objetivo:** colocar o cubo e suas falas no centro da interface. Os controles dos scripts ficam disponíveis em um painel secundário.

**Por quê:** o primeiro painel funcional não correspondeu ao layout desejado pelo usuário, que quer uma presença visual animada para o assistente.

**Ações do agente neste passo:** construir seis faces com profundidade e transparência, iluminação interna e rotação; ligar intensidade e movimento aos eventos reais das execuções; apresentar falas em balões e preservar acesso aos dados, logs e interrupção. Uma prévia de respostas cadastradas poderá exercitar a fala, identificada como exemplo; não será apresentada como inferência de um modelo treinado.

**Participação realizada:** o usuário aprovou o cubo e o balão para uso inicial. Ajustes adicionais podem ser relatados sem bloquear a implementação do modelo.

- [x] Cubo, luz e balões implementados e verificados na janela.
- [x] Usuário aprovou a direção visual.

**Critérios técnicos:** animação reage ao início e ao término das execuções, balão permite ler a mensagem inteira, controles anteriores continuam acessíveis e o movimento respeita a preferência por animação reduzida. Nenhum treinamento será iniciado para demonstrar o visual.

### Barra superior própria solicitada em 20/10/2026

**Objetivo e motivo:** integrar a moldura superior ao visual aprovado, substituindo os controles padrão do Windows por uma barra do aplicativo.

**Ações:** acrescentar região para arrastar a janela e botões acessíveis de minimizar, maximizar/restaurar e fechar. Preservar redimensionamento, manter os controles disponíveis com o laboratório aberto e encaminhar as ações ao processo principal por funções específicas do preload.

**Uso opcional:** reabrir a aplicação após mudanças de código carrega a barra própria. Não é condição para avançar nas próximas entregas técnicas.

- [x] Barra própria implementada e verificada automaticamente.

**Concluído quando:** os botões controlarem a janela real e seu estado de maximização, o fechamento encerrar o aplicativo e a região de arraste estiver definida sem cobrir os botões. O arraste manual pelo usuário será registrado separadamente dos testes automatizados.

## Passo 3 — Consolidar o uso e retomar o modelo

- [ ] O uso local está documentado e o desenvolvimento do modelo pode continuar pela interface.

**Por quê:** a ferramenta precisa acompanhar o projeto sem duplicar a lógica de treinamento ou esconder seus resultados.

**Execução prevista:** manter as instruções de uso e acrescentar ações do modelo conforme os componentes forem implementados. A explicação acompanha as entregas, sem exigir demonstração pelo usuário.

**Concluído quando:** dependências e instruções estiverem registradas, limitações da primeira versão explícitas e o [plano 02](02-first-language-model.md) pronto para retomada no passo de dados. A integração de treinamento e métricas de uma LLM virá quando esses componentes existirem.

## Registro

O plano foi criado antes da implementação. Nenhum modelo novo é treinado automaticamente ao abrir a janela. O formato original de acompanhamento foi substituído pela decisão 014 em [decisoes.md](../decisoes.md): planos objetivos e progresso direto no escopo autorizado. Relatos anteriores abaixo preservam as condições da época.

Verificação de 20/10/2026: oito testes Node passaram, incluindo transmissão, cancelamento e falhas. O teste da janela Electron acionou o botão de consistência, recebeu a saída dos sete testes Python e confirmou conclusão, três pessoas e 12 exemplos distintos na prévia. O teste de aprendizado na GPU não foi repetido. O teste da janela precisou executar fora do isolamento do agente; o sandbox da aplicação permaneceu habilitado. A validação manual do usuário continua pendente.

Revisão visual de 20/10/2026: confirmadas seis faces com profundidade, mudança da transformação do cubo ao longo do tempo, fala de exemplo, estados `working` e `succeeded` ligados ao teste Python real, abertura do painel e consulta dos dados. Emulação de movimento reduzido confirmou a remoção da rotação e da flutuação. A verificação gráfica agora usa uma janela temporária visível e aguarda a linha do tempo das animações iniciar antes de comparar quadros. Não foram instaladas novas bibliotecas nem executado treinamento para testar o visual.

Barra própria em 20/10/2026: removida a moldura nativa, criados controles e região de arraste e verificados minimizar, maximizar, restaurar e fechar a janela real. O estado visual do botão acompanha a maximização. O painel mantém os controles de janela acessíveis, com foco por teclado e fundo inerte para o conteúdo principal. O teste gráfico também executou os sete testes Python de dados e manteve as verificações do cubo. Arraste e redimensionamento manual pelo usuário não foram confirmados.
