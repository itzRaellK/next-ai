# Laboratório desktop local

Criado em 20/10/2026. Interface com cubo 3D aprovada pelo usuário para uso inicial. A barra superior própria foi implementada e verificada no [plano 03](../attack-plans/03-desktop-lab.md); seu uso manual ainda não foi confirmado.

Forma de trabalho atualizada: observar demonstrações e executar botões manualmente é opcional para o usuário. As verificações técnicas já registradas permitem continuar o desenvolvimento autorizado. Esta correção documental não iniciou o aplicativo nem repetiu testes.

## Finalidade

Executar os scripts existentes por uma janela própria e acompanhar sua saída em tempo real. O usuário pediu uma interface independente do terminal e da conversa com o agente, usando Electron e Python.

O modelo continua sendo desenvolvido do zero em Python e PyTorch. Esta entrega acrescenta seu painel de controle; o modelo de linguagem, seu treinamento e sua avaliação ainda serão implementados no [plano 02](../attack-plans/02-first-language-model.md).

## Arquitetura implementada

```mermaid
flowchart LR
    UI["Janela: HTML, CSS e JavaScript"] --> Bridge["Preload: ações permitidas"]
    Bridge --> Main["Electron: controle dos processos"]
    Main --> Python["Python da .venv: scripts existentes"]
    Python -->|stdout e stderr| Main
    Main -->|eventos com estado e saída| UI
```

- A interface está em [desktop](../../desktop/package.json), usando Electron 44.9.1. HTML, CSS e JavaScript são suficientes para esta versão; não foi acrescentado um framework de interface.
- O processo principal inicia `.venv/Scripts/python.exe` por `child_process.spawn`, sem shell e com argumentos fixos. A execução é sem buffer e usa UTF-8, permitindo receber linhas enquanto o script trabalha.
- O `preload` expõe funções específicas para consultar dados, iniciar, interromper e copiar a saída. A página usa isolamento de contexto, sandbox e não recebe acesso direto ao Node.js. Navegação e novas janelas são bloqueadas.
- Uma execução fica ativa por vez. Uma nova ação só é liberada depois que o processo termina. Fechar o aplicativo solicita o encerramento do processo ativo.
- A interface apresenta andamento indeterminado e tempo decorrido. Os scripts atuais não fornecem percentuais ou etapas de treinamento; esses valores não são inventados.

Não é necessário um servidor HTTP ou uma API web nesta entrega. Essa é uma escolha técnica inicial da implementação, ajustável se surgirem outros consumidores dos scripts.

## Cubo e balões

A tela principal apresenta um cubo preto translúcido, formado por seis faces em CSS 3D, com perspectiva, rotação e flutuação. A luz interna e o reflexo no chão usam gradientes e sombras. Não foram adicionados assets raster, um motor 3D ou bibliotecas novas. Transparência e emissão de luz são efeitos visuais de CSS; não há simulação física de refração.

O texto aparece em um balão claro, com cauda e sombra inspiradas em quadrinhos. Perguntas e respostas longas podem ser lidas com rolagem dentro do balão. O botão **Laboratório** abre os controles, dados e histórico em um painel lateral; Escape e o botão de fechar retornam ao cubo.

A moldura nativa foi removida (`frame: false`). A barra superior do aplicativo contém uma região para arrastar e três botões: minimizar, maximizar/restaurar e fechar. Os botões ficam fora da região de arraste, têm rótulos acessíveis e acionam apenas as operações permitidas pelo processo principal. Eventos de maximização atualizam o ícone e o rótulo de restaurar. Fechar usa o encerramento normal da janela, preservando a interrupção do processo ativo já existente.

O painel Laboratório usa um contêiner de diálogo com fundo próprio, limitado à área abaixo da barra. Enquanto aberto, torna o palco e seu cabeçalho inertes, controla foco e Escape e mantém os controles de janela disponíveis. Isso evita que um diálogo modal nativo torne a barra personalizada inacessível.

| Estado | Comportamento |
|---|---|
| Repouso | Rotação lenta, luz violeta discreta e flutuação |
| Aprendizado | Rotação mais rápida e luz âmbar durante o teste de um peso na GPU |
| Outras execuções | Movimento mais rápido e luz azul durante preparação ou testes |
| Fala | Luz violeta mais intensa e pontos animados enquanto a mensagem é apresentada |
| Conclusão, erro ou interrupção | Estado identificado por texto, com tonalidade correspondente |

O início, a interrupção e o fim de execuções usam os eventos reais do controle de processos. Consultar uma execução anterior no histórico não substitui o estado de um processo ativo. Ao ocultar a página, a rotação, flutuação e pulsação são pausadas. A preferência de movimento reduzido remove as animações.

O botão **Me mostre uma fala de exemplo** percorre respostas cadastradas na prévia de treino. O campo inferior pesquisa somente as perguntas dessa prévia, comparando texto normalizado e correspondências parciais. Se houver mais de uma correspondência, mostra a primeira; se não houver, informa a limitação. Essa consulta é uma demonstração da interface, identificada como **EXEMPLO DA BASE**; não chama Python, não gera novos fatos e não usa uma LLM. A geração de respostas pelo modelo permanece no plano 02.

## Ações disponíveis

| Botão | O que executa | Resultado esperado |
|---|---|---|
| Validar aprendizado | [validate_training.py](../../scripts/validate_training.py) | Teste de um peso na GPU, com gradiente, ajuste e redução de erro |
| Preparar dados | [prepare_office_data.py](../../scripts/prepare_office_data.py) | Atualização das divisões e do manifesto a partir de `seed.json` |
| Verificar consistência | [test_prepare_office_data.py](../../tests/test_prepare_office_data.py) | Sete testes das relações, casos desconhecidos e divisões dos exemplos |
| Texto em números | [scripts.inspect_tokens](../../scripts/inspect_tokens.py) | Demonstração visual de texto, IDs e reconstrução e verificação dos textos de treino |

Nenhuma dessas ações é iniciada automaticamente ao abrir a janela. O botão de aprendizado executa o pequeno teste do ambiente já existente; ainda não representa o treinamento de uma LLM.

A ação **Texto em números** usa o tokenizador inicial, sem pesos ou acesso à GPU. Após clicar, o painel mostra `Ana → [68, 113, 100] → Ana`. A saída detalha acentos, marcadores especiais e a verificação de ida e volta dos 264 textos de treino. O código não modifica os dados. Ao iniciar uma ação com o laboratório aberto, a interface rola até o painel de execução.

As telas adicionais mostram as fichas da base e uma amostra de treino, além das últimas 12 execuções da sessão. A interface avisa se o hash da base divergir do manifesto. A aba de dados é somente de leitura nesta versão.

## Abrir e preparar

Com as dependências prontas, abrir [Abrir NEXT AI.cmd](../../Abrir%20NEXT%20AI.cmd) na raiz do projeto. Após uma atualização do código, fechar a janela anterior antes de abrir novamente: uma segunda abertura apenas traz a instância existente para a frente. O acionador usa o executável local do Electron; as ações usam o Python da `.venv`, independentemente do Python padrão do Windows.

Para preparar outra cópia do repositório, recriar a `.venv` conforme [ambiente-local.md](ambiente-local.md) e, na pasta `desktop`, executar:

```powershell
npm.cmd ci
npx.cmd install-electron --no
```

Node.js 24.11.0 e npm 11.6.1 foram encontrados no ambiente do agente. O Electron exige Node.js >= 22.12.0 para essas ferramentas. As dependências JavaScript estão fixadas por `package-lock.json`. O pacote Electron pode obter o binário no primeiro uso; a instalação explícita acima deixa esse download para a preparação.

O acionador depende dos arquivos do repositório e das dependências locais. Ainda não há instalador independente nem empacotamento do Python. Não há envio de dados para um serviço externo durante o uso da interface.

## Verificação

Dentro de `desktop`:

```powershell
npm.cmd test
npm.cmd run smoke
```

Os testes Node verificam transmissão UTF-8, saída de erro, falhas de execução, exclusão de ações simultâneas, interrupção, limites do histórico e leitura dos dados com detecção de desatualização.

O modo `smoke` abre uma janela temporária visível, verifica o carregamento e aciona **Verificar consistência** e **Texto em números** pela própria interface. Confere o resultado dos sete testes Python de dados, o resultado visual do tokenizador, a exibição das pessoas e exemplos, as seis faces, a rotação ao longo do tempo, a fala de exemplo, a mudança de estado com a execução e a preferência por movimento reduzido. A checagem aguarda a ativação da linha do tempo gráfica antes de comparar transformações. Capturas ficam em `desktop/artifacts/`, ignoradas pelo Git. Esse modo não inicia o teste de aprendizado na GPU.

Em 20/10/2026 passaram oito testes Node e a verificação completa da janela: três ações disponíveis, sete testes Python concluídos com sucesso, três fichas e 12 exemplos de treino na prévia. O Electron foi executado fora do isolamento do agente para permitir os processos gráficos; o sandbox do aplicativo permaneceu habilitado. O cache do download foi direcionado a uma pasta temporária gravável. Nenhuma dessas particularidades do ambiente do agente deve ser confundida com uma validação manual feita pelo usuário.

Na revisão visual da mesma data, a verificação também confirmou a rotação efetiva, a fala cadastrada, estados de trabalho e conclusão e desativação das animações ao emular movimento reduzido. O estado de aprendizado está ligado ao botão existente, mas esse processo não foi executado novamente nesta revisão.

Após a aprovação do cubo, a verificação da barra própria confirmou minimizar, maximizar, restaurar e fechar a janela real. Confirmou também a atualização do rótulo de restaurar, o acesso aos botões com o laboratório aberto e a separação entre região de arraste e botões. Arraste e redimensionamento manual continuam sem confirmação; o teste automatizado não os simulou.

Na integração do tokenizador, a mesma verificação confirmou quatro ações e o cartão de conversão com texto original, três IDs e texto reconstruído. Os seis testes Python do tokenizador também passaram fora da janela. O acionamento manual dessa nova ação pelo usuário está pendente.

## Limites atuais

O histórico permanece apenas na sessão; cada execução retém as últimas 800 linhas, com limite de tamanho por linha. As mensagens completas dos scripts não são armazenadas em disco pela interface. O botão de copiar obtém o trecho retido.

O perfil local do Electron fica em `desktop/.local/`, ignorado pelo Git. Preferências e caches dessa pasta podem existir entre sessões; o histórico das execuções não é persistido. Os acionadores removem `ELECTRON_RUN_AS_NODE` do ambiente do processo iniciado, pois editores podem defini-la para outros fins.

A integração inicial usa o caminho de Python do Windows. A interrupção encerra o processo Python direto; os scripts atuais não iniciam outros processos. Treinamentos futuros precisarão tratar gravação de pesos e interrupção antes de serem adicionados ao painel.

Electron inclui Chromium e acrescenta consumo de memória. Esse custo deve ser medido no PC do trabalho antes de estabelecer um orçamento conjunto para a interface e o modelo. A leveza do modelo continua sendo objetivo; não foi medido consumo de RAM desta primeira interface.

Referências de implementação: [processos do Electron](https://www.electronjs.org/docs/latest/tutorial/process-model), [segurança do Electron](https://www.electronjs.org/docs/latest/tutorial/security), [barra de título própria](https://www.electronjs.org/docs/latest/tutorial/custom-title-bar), [regiões de arraste e interação](https://www.electronjs.org/docs/latest/tutorial/custom-window-interactions), [captura de páginas para verificação](https://www.electronjs.org/docs/latest/api/web-contents#contentscapturepagerect-opts) e [processos filhos do Node.js](https://nodejs.org/api/child_process.html).
