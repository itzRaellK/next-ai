# Ambiente local

Registro inicial: 20/10/2026.

Estado: desde 20/10/2026, o ambiente ativo é o **PC de casa** (decisão 021, [plano 06](../attack-plans/06-ambiente-pc-de-casa.md)). O PC do trabalho foi usado até o checkpoint `62b30c3`; todos os testes, calibrações e treinos registrados até ali rodaram nele, e a descrição dele fica abaixo como histórico.

## PC de casa — ambiente ativo

Levantado pelo agente na própria máquina em 20/10/2026, com hardware confirmado pelo usuário.

| Componente | Configuração |
|---|---|
| Processador | AMD Ryzen 5 3600, 6 núcleos e 12 threads |
| RAM | 32 GB |
| Placa de vídeo | AMD Radeon RX 7600, 8 GB, arquitetura gfx1102; driver 32.0.31041.1004 |
| Armazenamento | SSD WD Green SN350 de 1 TB (C:, ~530 GB livres) e HD Samsung de 160 GB (D:) |
| Sistema | Windows 11 Pro, compilação 26300 |
| Python | CPython 3.12.10 em `C:\GameDev\Cursos\python.exe` (pasta herdada de uma instalação anterior), pelo launcher `py -3.12` |
| Node e npm | 24.15.0 e 11.12.1 |
| Git | 2.56.0 |

### Pilha de aceleração

Sem CUDA, o PyTorch usa o **ROCm**, a pilha da AMD para GPU. No PyTorch, o ROCm se apresenta pelo mesmo nome de dispositivo `cuda`, então o código roda sem mudanças.

| Item | Valor |
|---|---|
| PyTorch | 2.9.1+rocm7.2.1, pacotes oficiais da AMD para Windows ([guia de instalação](https://rocm.docs.amd.com/projects/radeon-ryzen/en/latest/docs/install/installrad/windows/install-pytorch.html)) |
| ROCm (HIP) | 7.2.53211 |
| NumPy | 2.4.6 |
| Dependências fixadas | [requirements.txt](../../requirements.txt) |

A RX 7600 **não** está na [lista oficial de GPUs](https://rocm.docs.amd.com/projects/radeon-ryzen/en/latest/docs/compatibility/compatibilityrad/windows/windows_compatibility.html) do PyTorch no Windows, que inclui a RX 7700 e a 7900 XTX da mesma geração. Mesmo assim, ela funcionou nos testes. Por isso, convém evitar atualizar o driver sem repetir a validação.

### Verificações no PC de casa (20/10/2026)

| Verificação | Resultado |
|---|---|
| GPU vista pelo PyTorch | `AMD Radeon RX 7600`, gfx1102, `torch.cuda.is_available()` = `True` |
| Cálculo, multiplicação de matrizes e AdamW fundido na GPU | OK |
| [validate_training.py](../../scripts/validate_training.py) | Mesmos valores do PC do trabalho (peso 0,4; erro 4,0 → 2,56) e `Ciclo minimo de aprendizado: OK` |
| Suíte Python (57 testes) | Aprovada na RX 7600 e também numa `.venv` de teste só com CPU |
| Testes Node do cubo (4) | Aprovados após `npm ci` |
| Velocidade da referência com DAgger | 264 ms por experiência treinando na GPU e agindo na CPU com 1 thread; detalhes no [plano 06](../attack-plans/06-ambiente-pc-de-casa.md) |

### Recriar o ambiente

Na raiz do repositório, com Python 3.12 de 64 bits:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-cache-dir -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe scripts\validate_training.py
```

### Comparabilidade dos custos

O orçamento de 60 minutos e 4,5 GB foi definido no PC do trabalho. Tempos medidos em máquinas diferentes não são comparáveis. Por isso, cada registro de execução anota a máquina e o dispositivo (campo `machine`), e as comparações formais precisam rodar todos os aprendizes na mesma máquina. A RX 7600 tem 8 GB; o limite de 4,5 GB de pico continua valendo até uma nova decisão.

## Histórico — PC do trabalho

Usado até o checkpoint `62b30c3`. O conteúdo abaixo descreve aquele computador e o ambiente Python 3.11 + CUDA de então; não se aplica ao PC de casa.

## Identificação e origem dos dados

Esta é a configuração do **PC do trabalho**, informado pelo usuário como o computador modesto disponível para o projeto. Os dados foram transcritos da imagem de hardware e do relatório de Informações do Sistema enviados por ele em 20/10/2026.

Não presumir que a máquina na qual um agente executa comandos seja esse mesmo computador. As verificações de ferramentas, drivers e treinamento precisam corresponder ao PC do trabalho para validar este ambiente.

## Hardware informado

| Componente | Configuração informada |
|---|---|
| Processador | AMD Ryzen 5 5500 |
| Frequência exibida do processador | 3,60 GHz |
| Núcleos e processadores lógicos | 6 núcleos e 12 processadores lógicos |
| RAM instalada | 16,0 GB |
| Velocidade da RAM | 2667 MT/s |
| Placa de vídeo | NVIDIA GeForce RTX 3050 |
| Memória da placa de vídeo | 6 GB |
| Capacidade de armazenamento exibida | 932 GB |
| Armazenamento usado | 562 GB |
| Placa-mãe | ASRock B450M-HDV R4.0 |
| BIOS | American Megatrends Inc. P10.10, de 24/01/2024 |
| Modo da BIOS | UEFI |

O espaço livre estimado é de **aproximadamente 370 GB**, calculado por `932 - 562` a partir dos valores exibidos. Ele não foi medido separadamente e poderá mudar com o uso do computador. O tipo de armazenamento (SSD ou HD) não foi informado.

Esses valores descrevem a capacidade informada. Ainda não foram realizadas medições durante treinamento.

## Sistema operacional

| Item | Valor informado no relatório |
|---|---|
| Sistema operacional | Microsoft Windows 11 Pro |
| Versão | 10.0.26200 |
| Compilação | 26200 |
| Arquitetura do sistema | x64 |
| Localidade | Brasil |

## Memória disponível no momento do relatório

| Item | Valor informado |
|---|---|
| Memória física total | 15,9 GB |
| Memória física disponível | 1,24 GB |
| Memória virtual total | 38,9 GB |
| Memória virtual disponível | 8,92 GB |
| Espaço do arquivo de paginação | 23,0 GB |

Os **1,24 GB de RAM física disponíveis** representam uma leitura daquele momento, não um limite fixo do computador. A disponibilidade será verificada novamente antes dos testes para dimensionar o experimento junto com os programas usados no trabalho.

Os valores de memória virtual e paginação não devem ser somados à RAM física ou aos 6 GB de memória da GPU para definir o orçamento de treinamento. A leitura posterior de memória da GPU está registrada abaixo.

## Driver NVIDIA e estado da GPU

Origem: saída de `nvidia-smi` executado pelo usuário no PC do trabalho, em 20/10/2026 às 10:02:24.

| Item | Valor informado |
|---|---|
| GPU reconhecida | NVIDIA GeForce RTX 3050 |
| Modelo de driver | WDDM |
| NVIDIA-SMI e versão KMD | 610.88 |
| Campo CUDA UMD Version | 13.3 |
| Memória total da GPU | 6144 MiB |
| Memória usada na consulta | 842 MiB |
| Memória livre estimada na consulta | 5302 MiB, aproximadamente 5,18 GiB |
| Utilização da GPU na consulta | 8% |

A memória livre foi calculada por `6144 - 842`; o valor varia conforme os programas abertos. A consulta confirma que o driver reconhece a GPU, mas ainda não valida um treinamento com PyTorch.

O campo CUDA UMD identifica a versão da interface CUDA do driver. Ele não comprova a presença de um CUDA Toolkit local. Um driver mais novo pode executar aplicações construídas com versões anteriores de CUDA, conforme a [documentação da NVIDIA](https://docs.nvidia.com/deploy/cuda-compatibility/latest/why-cuda-compatibility.html).

## Configuração definida para o primeiro teste

Estado: seleção técnica concluída no passo 3; instalação, execução na GPU e integração com NumPy confirmadas no passo 6.

| Componente | Escolha e motivo |
|---|---|
| Sistema | Windows 11 Pro nativo, aproveitando o ambiente já disponível |
| Python | CPython 3.11.9 de 64 bits, cuja execução pelo launcher foi confirmada pelo usuário |
| Framework | PyTorch 2.12.1, com versão fixa como referência inicial reproduzível |
| Pacote de aceleração | Build CUDA 13.0 (`cu130`), com wheel oficial para Python 3.11 e Windows x64 |
| Dispositivo validado | RTX 3050, identificada pelo PyTorch e utilizada em cálculo em `cuda:0` |
| Isolamento | `.venv` criada pelo usuário com Python 3.11.9; interpretador e `pip` do ambiente validados |

O [catálogo oficial do PyTorch](https://pytorch.org/get-started/previous-versions/) documenta essa versão para Windows com CUDA 13.0, e o [índice oficial de wheels](https://download.pytorch.org/whl/cu130/torch/) lista `torch-2.12.1+cu130-cp311-cp311-win_amd64.whl`. A escolha é uma referência de versão fixa, sem afirmar que seja a versão mais recente.

A seleção foi baseada nas regras documentadas pela NVIDIA. No passo 6, o usuário confirmou a operação real em `cuda:0` com resultado numérico correto. Não foi relatada alteração de driver.

A consulta `py -3.11 -c "import sys; print(sys.version); print(sys.executable)"` foi executada pelo usuário. Resultado: Python 3.11.9, compilação MSC v.1938 de 64 bits (AMD64), no executável `C:\Users\israel.ramos\AppData\Local\Programs\Python\Python311\python.exe`.

## Informações e verificações pendentes

### Ferramentas existentes — saída recebida em 20/10/2026

O usuário executou as consultas do passo 2 no PowerShell do PC do trabalho e compartilhou os resultados.

| Consulta | Resultado |
|---|---|
| `python --version` | Python 3.14.0 |
| Caminho de `python` | `C:\Python314\python.exe` |
| Caminho do launcher `py` | `C:\Windows\py.exe` |
| Python 3.14 listado pelo launcher, com marcador de padrão | `C:\Users\israel.ramos\AppData\Local\Python\pythoncore-3.14-64\python.exe` |
| Python 3.11 listado pelo launcher | `C:\Users\israel.ramos\AppData\Local\Programs\Python\Python311\python.exe` |
| `git --version` | `2.51.2.windows.1` |
| Caminho de `git` | `C:\Users\israel.ramos\AppData\Local\Programs\Git\cmd\git.exe` |

O caminho resolvido por `python` difere do Python 3.14 listado pelo launcher `py`. A equivalência entre esses executáveis não foi verificada. Ao preparar a `.venv`, usaremos explicitamente o interpretador escolhido para evitar depender de qual comando está como padrão.

Na consulta posterior do passo 3, o Python 3.11 executou e confirmou a versão 3.11.9 e o caminho listado acima. Isso valida o interpretador, mas o ciclo de treinamento ainda depende da preparação e das verificações seguintes.

No passo 4, o usuário importou `venv` e `ensurepip` com esse Python. Resultado: `venv: ok` e `pip incluido: 24.0`. Essa consulta identificou o `pip` incluído com o Python; a verificação do ambiente criado foi recebida no passo 5, conforme abaixo.

### Ambiente virtual validado — saída recebida em 20/10/2026

| Verificação | Resultado recebido do usuário |
|---|---|
| Python do ambiente | 3.11.9 de 64 bits |
| Executável | `C:\Dev\Produção\next-ai\.venv\Scripts\python.exe` |
| `sys.prefix != sys.base_prefix` | `True` |
| `pip` do ambiente | 24.0, para Python 3.11 |
| Localização de `pip` | `C:\Dev\Produção\next-ai\.venv\Lib\site-packages\pip` |

Os resultados confirmam que o interpretador e o instalador de pacotes pertencem ao ambiente do projeto. A execução utiliza o caminho explícito do interpretador, sem depender da ativação no terminal.

### Estado das verificações

| Item | Estado |
|---|---|
| Hardware e sistema operacional | Informados pelo usuário; levantamento inicial completo |
| Python, Git e caminhos dos executáveis | Saídas recebidas e registradas; passo 2 concluído |
| Driver NVIDIA | GPU reconhecida pelo `nvidia-smi`; KMD 610.88 e CUDA UMD 13.3 informados |
| Configuração de aceleração do PyTorch | `torch 2.12.1+cu130` importado, CUDA disponível e cálculo na RTX 3050 confirmados |
| Suporte a ambiente virtual | Módulos `venv` e `ensurepip` disponíveis; `pip` incluído 24.0; passo 4 concluído |
| Ambiente virtual e dependências | `.venv` e `pip` validados; instalação de `torch` e dependências confirmada pelo usuário |
| Integração com NumPy | NumPy 2.4.6 e PyTorch importados; conversão `[1.0, 2.0]` confirmada sem o aviso anterior na saída recebida |
| Ciclo mínimo de aprendizado | Executado pelo usuário na RTX 3050; peso mudou e erro diminuiu; passo 7 concluído |
| Consistência de dependências | `pip check` retornou `No broken requirements found.` no encerramento |
| Registro de dependências | Dez pacotes obtidos por `pip freeze`, fixados em `requirements.txt` |
| Memória disponível antes e durante os testes | RAM disponível informada para um momento; medição do teste ainda pendente |
| Desempenho de treinamento e geração | Ainda não medido |

Os oito passos do [plano de ataque inicial](../attack-plans/01-prepare-environment.md) foram concluídos. As medições de recursos de um modelo e de qualidade do texto pertencem à etapa experimental seguinte. A pasta `.venv/` está excluída do versionamento no `.gitignore`.

## Configuração e reprodução do ambiente

### Retomar o ambiente existente

Usar o Python de `.venv\Scripts\python.exe` ou a tarefa de validação do VS Code descrita ao final deste documento. Não é necessário reinstalar as dependências para continuar o desenvolvimento no ambiente validado.

### Recriar em uma cópia do projeto

Pré-requisitos: Windows x64, CPython 3.11.9 disponível pelo launcher `py`, Git e acesso aos índices de pacotes. Para execução na GPU, usar uma GPU e driver compatíveis com o build CUDA selecionado.

Em uma cópia do projeto sem `.venv`, na raiz do repositório:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe scripts\validate_training.py
```

Esta receita é do PC do trabalho: desde a decisão 021, o [requirements.txt](../../requirements.txt) traz o ambiente ROCm do PC de casa, e a versão CUDA fica no histórico do Git (checkpoint `62b30c3`). Na época, o arquivo fixava os dez pacotes registrados pelo `pip freeze` da `.venv` e incluía o índice oficial adicional para resolver `torch==2.12.1+cu130`. O Python, o driver e as ferramentas básicas são registrados separadamente neste documento. O `pip` do ambiente validado é 24.0.

O registro foi conferido contra o ambiente existente; não foi realizado um novo download ou teste de reinstalação em outra `.venv`. As instruções acima são uma receita de recriação, sem alegar uma reinstalação já verificada.

### Histórico da instalação inicial

O interpretador e o `pip` da `.venv` estão validados. O comando de instalação preparado para o usuário é:

```powershell
.\.venv\Scripts\python.exe -m pip install torch==2.12.1 --index-url https://download.pytorch.org/whl/cu130
```

Na primeira tentativa, o `pip` acessou o índice e exibiu `Collecting torch==2.12.1`, seguido de `ERROR: Operation cancelled by user`. Em seguida, o usuário compartilhou uma instalação concluída com sucesso.

### Pacotes reportados na instalação concluída

Origem inicial: linhas `Successfully installed` enviadas pelo usuário em 20/10/2026. No encerramento, os dez pacotes também foram conferidos por `pip freeze` na `.venv` e registrados em [requirements.txt](../../requirements.txt). A consulta de metadados confirmou Python 3.11.9, PyTorch 2.12.1+cu130, NumPy 2.4.6 e `pip` 24.0, correspondentes às saídas enviadas pelo usuário. `pip check` retornou `No broken requirements found.`

| Pacote | Versão |
|---|---|
| torch | 2.12.1+cu130 |
| MarkupSafe | 3.0.3 |
| filelock | 3.32.3 |
| fsspec | 2026.7.0 |
| jinja2 | 3.1.6 |
| mpmath | 1.3.0 |
| networkx | 3.6.1 |
| sympy | 1.14.0 |
| typing-extensions | 4.16.0 |
| numpy | 2.4.6 |

### Verificação de execução na GPU — resultado recebido em 20/10/2026

| Verificação | Resultado do usuário |
|---|---|
| PyTorch importado | 2.12.1+cu130 |
| CUDA disponível | `True` |
| GPU identificada | NVIDIA GeForce RTX 3050 |
| Dispositivo do tensor | `cuda:0` |
| Multiplicação de `[1.0, 2.0]` por 2 | `[2.0, 4.0]` |

O teste confirma um cálculo pequeno na GPU; ainda não mede treinamento, memória de um modelo ou desempenho de geração.

A importação emitiu o aviso `Failed to initialize NumPy: No module named 'numpy'`. NumPy foi instalado em seguida no mesmo ambiente, com o comando:

```powershell
.\.venv\Scripts\python.exe -m pip install numpy
```

A [documentação oficial do NumPy](https://numpy.org/install/) orienta a instalação por `pip`. O usuário confirmou `Successfully installed numpy-2.4.6` e, na verificação posterior, importação das duas bibliotecas e conversão por `torch.from_numpy` com resultado `[1.0, 2.0]`. O aviso anterior não apareceu na saída compartilhada.

A instalação exibiu uma notificação de atualização do `pip` de 24.0 para 26.2.1. Não foi relatada atualização; a versão registrada do `pip` continua 24.0.

### Ciclo mínimo de aprendizado — resultado recebido em 20/10/2026

O usuário executou [validate_training.py](../../scripts/validate_training.py) na RTX 3050, em `cuda:0`, e compartilhou os seguintes resultados:

| Medida | Valor |
|---|---|
| Peso inicial | 0,000000 |
| Erro inicial | 4,000000 |
| Gradiente | -4,000000 |
| Peso atualizado | 0,400000 |
| Erro após o ajuste | 2,560000 |
| Verificação final | `Ciclo minimo de aprendizado: OK` |

O resultado valida o ciclo mínimo de cálculo de gradiente e atualização de parâmetro. Ainda não mede qualidade de uma LLM ou desempenho em tarefas do escritório.

### Execução recorrente no VS Code

Com a pasta do projeto aberta no VS Code, usar **Ctrl+Shift+B** para a tarefa padrão `NEXT AI: Validar aprendizado`, definida em [.vscode/tasks.json](../../.vscode/tasks.json). Ela chama o Python da `.venv` e o script de validação, sem digitação do comando ou ativação do ambiente.

A saída continua disponível no terminal integrado. A configuração foi preparada conforme a [documentação de tarefas do VS Code](https://code.visualstudio.com/docs/debugtest/tasks); o acionamento pelo editor ainda aguarda confirmação do usuário.
