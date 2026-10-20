# Plano de ataque 01 — Preparar o ambiente local

Data de criação: 20/10/2026.

Estado: concluído em 20/10/2026; ambiente inicial validado e dependências registradas.

Documento histórico de uma etapa encerrada. As orientações de acompanhamento manual abaixo registram o formato usado na preparação; foram substituídas para o trabalho futuro pela decisão 014 em [decisoes.md](../decisoes.md) e pelas instruções vigentes de [AGENTS.md](../../AGENTS.md).

Passo atual: nenhum — os oito passos desta etapa foram concluídos. A próxima etapa ainda será planejada.

Referência do computador: [Ambiente local — PC do trabalho](../plans/ambiente-local.md). O hardware foi informado por imagem e o Windows 11 Pro, versão 10.0.26200, compilação 26200, foi informado no relatório enviado pelo usuário. O passo 1 foi concluído e seu check foi marcado pelo usuário.

## Objetivo da etapa

Preparar um ambiente local capaz de executar e treinar uma pequena rede neural a partir de pesos inicializados. Esta etapa termina com uma operação de treinamento simples funcionando e com o ambiente documentado para repetirmos o resultado.

Ela prepara a base para desenvolver o modelo do escritório. A arquitetura, os dados e o primeiro treinamento do modelo serão tratados em planos seguintes.

Referências: [visão do projeto](../visao-do-projeto.md), [decisões](../decisoes.md) e [stack proposta](../plans/stack-proposta.md).

## Como vamos trabalhar

- O agente explica e orienta no máximo um passo por resposta. Quando necessário, um passo pode ocupar várias respostas até resolvermos uma dificuldade.
- Você executa as ações orientadas e compartilha os resultados necessários para continuarmos. O agente pode ajudar a interpretar erros e preparar arquivos quando solicitado.
- Você e o agente podem marcar `[x]` quando houver evidência de conclusão. O agente está autorizado a atualizar os checks sem pedir nova confirmação.
- Mantemos o passo atual e as evidências no plano; avanços relevantes também entram no contexto mensal.
- Se um resultado mudar o caminho, ajustamos os passos pendentes e explicamos o motivo. Não tratamos uma instalação ou verificação planejada como algo já executado.

## Passo 1 — Conhecer o computador que usaremos

- [x] Levantei e compartilhei a configuração do computador.

**Por quê:** memória, processador, GPU e sistema operacional determinam quais ferramentas podemos usar e o tamanho inicial do experimento. A GPU ainda precisa ter sua compatibilidade verificada.

**O que você precisa fazer:** identificar sistema operacional e versão, modelo do processador, quantidade de RAM, modelo da GPU, memória dedicada da GPU e espaço livre em disco. No Windows, o Gerenciador de Tarefas, na aba Desempenho, ajuda a consultar CPU, RAM e GPU. Se algum dado não estiver disponível, informe isso para investigarmos juntos.

**Concluído quando:** tivermos os dados necessários para escolher a configuração do ambiente, com as limitações conhecidas registradas. Se não houver GPU compatível, avaliaremos uma configuração pequena em CPU.

## Passo 2 — Verificar as ferramentas existentes

- [x] Identifiquei as versões e os caminhos das ferramentas disponíveis.

**Por quê:** precisamos saber o que já existe no computador antes de instalar ou alterar algo. Um comando disponível no terminal pode apontar para uma instalação diferente da esperada.

**O que você precisa fazer:** na pasta do projeto, verificar Python e Git e compartilhar suas versões e os caminhos encontrados. A orientação desse passo trará os comandos adequados ao seu sistema. Se uma ferramenta estiver ausente, registrar a ausência, sem tentar resolver todos os itens de uma vez.

No PowerShell do PC do trabalho, execute:

```powershell
Get-Command python, py, git -ErrorAction SilentlyContinue | Select-Object Name, Source
python --version
py -0p
git --version
```

O primeiro comando mostra os caminhos encontrados; os demais mostram a versão padrão do Python, as instalações identificadas pelo launcher `py` e a versão do Git. Compartilhe a saída, inclusive mensagens de comando não encontrado. Esses comandos não instalam dependências.

**Concluído quando:** soubermos quais ferramentas estão presentes e o que precisa ser preparado.

## Passo 3 — Definir a configuração do ambiente

- [x] Registrei a configuração que usaremos e o motivo das escolhas.

**Por quê:** a combinação de Python, framework, sistema e aceleração precisa ser compatível com o computador. Essa escolha deve vir dos dados levantados.

**O que você precisa fazer:** revisar com o agente a proposta de Python + PyTorch e definir versão do Python, instalação do PyTorch e execução em CPU ou GPU. Registrar também a necessidade de drivers ou outros componentes, se houver. A verificação de compatibilidade deverá usar a documentação oficial vigente.

A primeira consulta deste passo, no PowerShell do PC do trabalho, será:

```powershell
nvidia-smi
```

Compartilhar a saída completa, inclusive eventual erro. Ela ajudará a identificar o driver instalado e o estado da GPU antes de escolher a instalação do PyTorch. Nenhuma instalação faz parte dessa consulta.

Resultado recebido: driver KMD 610.88, CUDA UMD 13.3 e RTX 3050 reconhecida. A proposta de Windows nativo + Python 3.11 + PyTorch 2.12.1 com CUDA 13.0 está detalhada em [ambiente-local.md](../plans/ambiente-local.md), com as fontes oficiais consultadas.

A próxima ação, ainda dentro deste passo, é confirmar o interpretador:

```powershell
py -3.11 -c "import sys; print(sys.version); print(sys.executable)"
```

Saída recebida: Python 3.11.9 de 64 bits, no caminho listado pelo launcher. Configuração inicial definida: Windows nativo, Python 3.11.9 e PyTorch 2.12.1 com CUDA 13.0. O comando não instalou ferramentas nem criou o ambiente virtual.

**Concluído quando:** tivermos uma configuração escolhida e os ajustes necessários identificados, sem pendências de compatibilidade que impeçam a instalação.

## Passo 4 — Preparar as ferramentas necessárias

- [x] As ferramentas exigidas pela configuração escolhida estão disponíveis no terminal.

**Por quê:** o ambiente isolado do projeto depende de uma instalação funcional do Python escolhido. Git permite registrar as mudanças do desenvolvimento.

**O que você precisa fazer:** instalar ou ajustar apenas as ferramentas ausentes ou incompatíveis identificadas anteriormente. Se houver mais de um ajuste independente, vamos tratá-los em respostas separadas. Depois, verificar novamente suas versões e caminhos.

Como Python e Git já estão disponíveis, a primeira ação é consultar os módulos necessários para criar o ambiente isolado com `pip`:

```powershell
py -3.11 -c "import venv, ensurepip; print('venv: OK'); print('pip incluido:', ensurepip.version())"
```

Compartilhe a saída completa. A consulta importa `venv` e identifica a versão de `pip` incluída com esse Python, sem criar o ambiente ou instalar pacotes. Se funcionar, não será necessário reinstalar o Python para esta preparação.

Resultado recebido: `venv: ok` e `pip incluido: 24.0`. Os módulos necessários estão disponíveis; não foi necessário reinstalar o Python.

**Concluído quando:** o terminal do projeto encontrar as ferramentas corretas. Se já estiverem prontas, registrar a verificação e concluir o passo sem reinstalar.

## Passo 5 — Criar o ambiente virtual do projeto

- [x] Criei e validei o ambiente virtual `.venv`.

**Por quê:** isolar as dependências evita misturar as bibliotecas do projeto com as de outros trabalhos e facilita repetir a configuração.

**O que você precisa fazer:** criar `.venv` usando o Python escolhido e verificar que os comandos de Python e instalação de pacotes estão usando esse ambiente. O agente fornecerá a instrução conforme o terminal. Se a ativação encontrar alguma restrição, podemos usar o executável da `.venv` diretamente.

No PowerShell, na raiz do projeto, executar:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -c "import sys; print(sys.version); print(sys.executable); print('Ambiente virtual:', sys.prefix != sys.base_prefix)"
.\.venv\Scripts\python.exe -m pip --version
```

O primeiro comando cria o ambiente com o Python 3.11. Os demais verificam a versão e o caminho desse ambiente e seu `pip`. Compartilhar a saída, inclusive erros. Esperamos Python 3.11.9, o executável dentro de `.venv`, `Ambiente virtual: True` e o caminho de `pip` dentro de `.venv`.

Usaremos o executável diretamente, sem precisar ativar o ambiente ou alterar a política de execução do PowerShell. A exclusão de `.venv/` já foi adicionada ao `.gitignore`.

**Concluído quando:** confirmarmos o caminho do interpretador do ambiente. A pasta `.venv` deverá ficar fora do versionamento.

## Passo 6 — Instalar e verificar o PyTorch

- [x] Instalei o PyTorch no ambiente e confirmei a execução no dispositivo escolhido.

**Por quê:** ele fornecerá as operações com tensores e os gradientes usados para aprender os pesos da nossa rede.

**O que você precisa fazer:** executar a instalação definida no passo 3 dentro da `.venv`, consultar a versão instalada e realizar uma operação simples no dispositivo escolhido. Confirmar o uso da GPU quando ela fizer parte da configuração; se não estiver disponível como esperado, investigar antes de avançar.

Primeira ação deste passo, no PowerShell na raiz do projeto:

```powershell
.\.venv\Scripts\python.exe -m pip install torch==2.12.1 --index-url https://download.pytorch.org/whl/cu130
```

O executável explícito mantém a instalação dentro da `.venv`. O índice oficial `cu130` fornece o pacote com CUDA 13.0. Instalar somente `torch` e suas dependências nesta ação; as bibliotecas de visão e áudio não fazem parte do experimento inicial.

O download pode ser grande. Aguardar o término e compartilhar as últimas linhas da saída ou o erro completo. Depois verificaremos a importação e a operação na GPU, ainda dentro do passo 6. A instalação, por si só, não conclui o check deste passo.

Instalação confirmada pela saída `Successfully installed`, incluindo `torch-2.12.1+cu130`. Agora executar a verificação no PowerShell da raiz do projeto:

```powershell
@'
import torch

print("PyTorch:", torch.__version__)
print("CUDA do pacote:", torch.version.cuda)
print("CUDA disponivel:", torch.cuda.is_available())
print("GPU:", torch.cuda.get_device_name(0))

x = torch.tensor([1.0, 2.0], device="cuda")
print("Dispositivo:", x.device)
print("Resultado:", (x * 2).tolist())
'@ | .\.venv\Scripts\python.exe -
```

O bloco envia o código ao Python da `.venv` e realiza uma multiplicação pequena na GPU. Esperamos CUDA disponível, a RTX 3050 identificada, dispositivo `cuda:0` e resultado `[2.0, 4.0]`. Compartilhar a saída completa para validar ou investigar qualquer erro. Este teste não treina um modelo.

Resultado recebido: CUDA disponível `True`, GPU `NVIDIA GeForce RTX 3050`, dispositivo `cuda:0` e resultado `[2.0, 4.0]`. O critério do check foi atendido.

A importação também emitiu `Failed to initialize NumPy: No module named 'numpy'`. Antes de avançar, instalar a dependência ausente na mesma `.venv`, conforme a [orientação oficial do NumPy](https://numpy.org/install/):

```powershell
.\.venv\Scripts\python.exe -m pip install numpy
```

Compartilhar o resultado da instalação. A versão efetivamente instalada será registrada após receber a saída. O aviso não impediu o cálculo na GPU, mas a integração com NumPy ainda não foi verificada.

Instalação recebida: `Successfully installed numpy-2.4.6`. Para confirmar a integração, executar:

```powershell
.\.venv\Scripts\python.exe -c "import numpy as np; import torch; print('NumPy:', np.__version__); print('PyTorch:', torch.__version__); print('Conversao:', torch.from_numpy(np.array([1.0, 2.0], dtype=np.float32)).tolist())"
```

Esperamos importar as bibliotecas sem o aviso anterior e obter `Conversao: [1.0, 2.0]`. A consulta verifica a conversão entre NumPy e PyTorch; não repete o teste de GPU já concluído. A notificação de atualização de `pip` é informativa e não muda a ação atual.

Resultado recebido: NumPy 2.4.6, PyTorch 2.12.1+cu130 e `Conversao: [1.0, 2.0]`, sem o aviso anterior na saída compartilhada. O ajuste foi validado.

**Concluído quando:** conseguirmos importar o PyTorch e executar a operação no dispositivo esperado. Não precisamos instalar TensorFlow, frameworks de agentes ou uma interface nesta etapa.

## Passo 7 — Validar um ciclo mínimo de aprendizado

- [x] Executei um exemplo pequeno com cálculo de gradientes e atualização de parâmetros.

**Por quê:** importar o framework não comprova que o caminho de treinamento funciona. Precisamos observar uma operação que calcule um erro, seus gradientes e uma atualização dos pesos.

**O que você precisa fazer:** executar um pequeno exemplo que construiremos juntos, usando dados artificiais, e verificar os resultados antes e depois da atualização. Registrar qualquer erro e sua correção. Esse exemplo valida o ambiente; ainda não será o modelo do escritório.

Exemplo preparado em [scripts/validate_training.py](../../scripts/validate_training.py). Na raiz do projeto, executar:

```powershell
.\.venv\Scripts\python.exe scripts\validate_training.py
```

O exemplo usa um único peso, inicializado em zero, entrada 1 e alvo 2. A previsão é `entrada * peso`; o erro é o quadrado da diferença para o alvo. O PyTorch calcula o gradiente e o SGD realiza um ajuste com taxa de aprendizado 0,1.

Resultado esperado por cálculo: gradiente -4, peso atualizado de 0 para aproximadamente 0,4 e erro reduzido de 4 para aproximadamente 2,56. O script verifica gradiente válido, atualização do peso e redução do erro. Esses resultados foram confirmados na saída do usuário e registrados ao final deste plano.

Todo o cálculo de aprendizado usa `cuda`. Não há inicialização aleatória, dados reais ou gravação de pesos. O exemplo é uma verificação do ambiente, sem avaliação de generalização ou de desempenho de uma LLM. A execução pelo usuário já foi recebida e validada.

**Concluído quando:** os gradientes forem válidos, os parâmetros forem atualizados e o exemplo funcionar novamente com a configuração registrada.

## Passo 8 — Registrar o ambiente e encerrar a etapa

- [x] Documentei o ambiente validado e as pendências para a próxima etapa.

**Por quê:** precisamos conseguir retomar o trabalho e repetir o teste sem depender da memória da conversa.

**O que você precisa fazer:** revisar com o agente o registro de hardware, versões, dispositivo utilizado, dependências e comando para repetir a verificação. Completar as instruções técnicas em [ambiente-local.md](../plans/ambiente-local.md), iniciado com o hardware informado, e registrar as versões das dependências no projeto. Atualizar o contexto mensal com um resumo e o próximo objetivo.

O usuário pediu uma rotina com menos digitação no PowerShell. A execução recorrente foi preparada em [.vscode/tasks.json](../../.vscode/tasks.json): com a pasta do projeto aberta no VS Code, pressionar **Ctrl+Shift+B** para executar a tarefa padrão `NEXT AI: Validar aprendizado`.

A tarefa usa diretamente o Python da `.venv` e o arquivo existente, sem exigir uma extensão adicional ou ativação manual do ambiente. A saída aparece no terminal integrado do editor. A configuração foi verificada como JSON; o acionamento pelo VS Code ainda será confirmado pelo usuário.

Essa ação oferece uma forma de repetir o exemplo a partir de uma configuração versionada. Referência: [tarefas do VS Code](https://code.visualstudio.com/docs/debugtest/tasks). O atalho foi preparado como facilidade adicional; a validação funcional do ambiente está respaldada pela execução do mesmo script já enviada pelo usuário, sem depender de uma nova execução pelo editor.

Registro final concluído: [requirements.txt](../../requirements.txt) contém as versões obtidas por `pip freeze` na `.venv`. O agente consultou a versão e o caminho do interpretador e os metadados de PyTorch, NumPy e `pip`, correspondentes aos resultados do usuário. A consulta `pip check` retornou `No broken requirements found.`

As instruções para recriar o ambiente e executar a validação estão em [ambiente-local.md](../plans/ambiente-local.md). Nenhuma reinstalação ou novo treinamento foi executado no encerramento.

**Concluído quando:** houver instruções suficientes para repetir o teste, você tiver revisado os resultados e todos os checks anteriores estiverem resolvidos.

## Critério de conclusão do plano

Você consegue executar um pequeno ciclo de aprendizado no ambiente isolado do projeto, no dispositivo escolhido, e repetir a execução a partir do registro produzido.

Ainda não há metas de desempenho do modelo nesta etapa. Elas serão definidas ao planejar o primeiro experimento, com o hardware conhecido.

## Registro de execução

### 20/10/2026 — Hardware do PC do trabalho informado

Recebida a imagem do usuário com processador, RAM, GPU, memória da GPU e armazenamento. Os dados e sua origem estão registrados em [Ambiente local — PC do trabalho](../plans/ambiente-local.md).

O passo 1 continua em andamento para confirmar o sistema operacional e sua versão. Não foram executadas instalações ou verificações de software no PC do trabalho. Os checks permanecem desmarcados para o usuário controlar.

### 20/10/2026 — Sistema operacional e detalhes do computador recebidos

Recebido o relatório de Informações do Sistema, com Windows 11 Pro, versão e compilação, arquitetura x64, detalhes do processador, placa-mãe e leitura de memória. Atualizada a referência do ambiente com esses dados.

O levantamento do passo 1 está completo e pronto para o usuário marcar o check. Os 1,24 GB de RAM disponíveis são uma leitura daquele momento e deverão ser reavaliados antes dos testes. O passo 2 ainda não foi iniciado.

### 20/10/2026 — Passo 2 iniciado

O usuário marcou o check do passo 1 e solicitou avançar para verificar as ferramentas existentes. Também autorizou o agente a atualizar checks respaldados por evidências. Preparadas as instruções de consulta no PowerShell; aguardando os resultados do PC do trabalho para concluir o passo 2.

### 20/10/2026 — Passo 2 concluído e configuração em análise

Recebidas as saídas de Python, launcher `py` e Git. Registrados versões e caminhos em [ambiente-local.md](../plans/ambiente-local.md) e marcado o check do passo 2. O Python padrão reportou 3.14.0; o launcher também listou Python 3.11; o Git reportou 2.51.2.windows.1.

Iniciado o passo 3 com a consulta ao driver NVIDIA. Aguardando a saída de `nvidia-smi` para prosseguir com a seleção da configuração; nenhum pacote foi instalado.

### 20/10/2026 — Driver registrado e configuração recomendada

Recebida a saída de `nvidia-smi`, com GPU reconhecida e 842 MiB usados de 6144 MiB naquele momento. Registrados driver, memória e a proposta de configuração com referências oficiais em [ambiente-local.md](../plans/ambiente-local.md).

O passo 3 permanece aberto: falta confirmar a execução e a versão completa do Python 3.11. Nenhum check adicional foi marcado e nenhuma instalação foi executada.

### 20/10/2026 — Python confirmado; passo 3 concluído

O usuário confirmou a execução do Python 3.11.9 de 64 bits e seu caminho pelo launcher. Marcado o check do passo 3 e registrada a configuração inicial em [ambiente-local.md](../plans/ambiente-local.md).

O passo 4 começa pela consulta aos módulos `venv` e `ensurepip` do Python selecionado. Aguardando a saída; ambiente virtual e pacotes ainda não foram preparados.

### 20/10/2026 — Ferramentas prontas; passo 4 concluído

Recebidos os resultados `venv: ok` e `pip incluido: 24.0`. Marcado o check do passo 4. Adicionada `.venv/` ao `.gitignore` e preparadas as instruções do passo 5 para criação e validação pelo usuário.

O passo 5 permanece aberto até receber a saída da criação e das verificações. O agente não criou o ambiente virtual nem instalou pacotes.

### 20/10/2026 — Ambiente virtual validado; passo 5 concluído

O usuário confirmou Python 3.11.9 em `C:\Dev\Produção\next-ai\.venv\Scripts\python.exe`, `Ambiente virtual: True` e `pip` 24.0 dentro de `.venv\Lib\site-packages\pip`. Marcado o check do passo 5.

Preparado o comando de instalação do PyTorch para o passo 6, ainda sem resultado recebido. A validação da GPU pelo PyTorch continua pendente.

### 20/10/2026 — Primeira tentativa de instalação cancelada

O usuário executou o comando de instalação e compartilhou a saída: após `Collecting torch==2.12.1`, o `pip` reportou `ERROR: Operation cancelled by user`. Não houve mensagem de instalação concluída na saída recebida.

O passo 6 permanece aberto. Aguardando esclarecer se a interrupção foi intencional ou ocorreu sem ação do usuário antes de orientar a continuação. Essa saída, isoladamente, não determina uma falha de compatibilidade ou de rede.

### 20/10/2026 — Instalação do PyTorch concluída

O usuário compartilhou a saída `Successfully installed`, com `torch-2.12.1+cu130` e dependências. Registradas as versões reportadas em [ambiente-local.md](../plans/ambiente-local.md).

Preparada a verificação de importação e cálculo na GPU. O passo 6 continua sem check até receber o resultado; não é necessário esclarecer o cancelamento anterior para prosseguir com essa validação.

### 20/10/2026 — Cálculo na GPU validado; aviso de NumPy registrado

O usuário confirmou a importação de `torch 2.12.1+cu130`, CUDA disponível, RTX 3050 e cálculo em `cuda:0` com resultado correto. Marcado o check do passo 6 por atender ao critério de execução no dispositivo escolhido.

Registrado o aviso de NumPy ausente. A orientação permanece no passo 6 para instalar essa dependência antes de iniciar o ciclo mínimo de aprendizado do passo 7. Instalação de NumPy ainda não confirmada.

### 20/10/2026 — NumPy instalado; integração a verificar

Recebido `Successfully installed numpy-2.4.6`. Atualizada a lista de pacotes conhecidos em [ambiente-local.md](../plans/ambiente-local.md). A versão do `pip` permanece 24.0; foi recebida apenas uma notificação de atualização disponível.

Preparada uma consulta de importação e conversão de um array NumPy em tensor para confirmar a integração. Aguardando o resultado no passo 6; o passo 7 ainda não foi iniciado.

### 20/10/2026 — Integração confirmada; início do passo 7

O usuário confirmou NumPy 2.4.6, PyTorch 2.12.1+cu130 e conversão `[1.0, 2.0]`, sem o aviso anterior na saída recebida. Encerrado o ajuste do passo 6.

Criado o exemplo de um peso em [validate_training.py](../../scripts/validate_training.py), para executar no passo 7. O agente preparou o arquivo e verificou sua sintaxe; nenhum ciclo de aprendizado foi executado pelo agente. Aguardando a saída do PC do trabalho para marcar o check.

### 20/10/2026 — Ciclo de aprendizado validado; execução pelo editor preparada

O usuário executou o exemplo na RTX 3050, em `cuda:0`, e compartilhou peso inicial 0, erro inicial 4, gradiente -4, peso atualizado 0,4, erro após o ajuste 2,56 e `Ciclo minimo de aprendizado: OK`. Marcado o check do passo 7.

O usuário pediu reduzir a interação manual com PowerShell. Criada a tarefa padrão do VS Code para executar o arquivo por Ctrl+Shift+B. O passo 8 permanece aberto para confirmar essa forma de execução e finalizar o registro reproduzível de dependências.

### 20/10/2026 — Encerramento do plano de configuração

Conferidos o Python 3.11.9, o executável da `.venv`, PyTorch 2.12.1+cu130, NumPy 2.4.6 e `pip` 24.0 por consulta local. Coletado `pip freeze` e salvo o inventário de dez pacotes em [requirements.txt](../../requirements.txt), incluindo a origem do build CUDA do PyTorch. `pip check` não encontrou dependências quebradas.

Completadas as instruções de recriação e retomada em [ambiente-local.md](../plans/ambiente-local.md). Marcado o passo 8 e encerrado o plano, com base nas verificações de instalação e na execução do ciclo de aprendizado compartilhada pelo usuário.

O acionamento pelo atalho do VS Code não foi confirmado. Ele permanece como facilidade adicional configurada, sem afirmar validação da interface. Não foi realizado teste de reinstalação em uma nova `.venv`.

Próximo objetivo proposto: planejar um primeiro modelo pequeno que aprenda sequências de texto, definindo dados, avaliação e limites de recursos antes da implementação. Essa etapa ainda não foi iniciada.
