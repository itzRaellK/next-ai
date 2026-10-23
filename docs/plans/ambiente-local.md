# Ambiente local

Registro inicial: 20/10/2026.

Estado: desde 20/10/2026, o ambiente ativo é o **PC de casa** (decisão 021, [plano 06](../attack-plans/06-ambiente-pc-de-casa.md)). O PC do trabalho foi usado até o checkpoint `62b30c3`; todos os testes, calibrações e treinos registrados até ali rodaram nele. A descrição dele está em [ambiente-pc-do-trabalho.md](../arquivo/ambiente-pc-do-trabalho.md).

## PC de casa — ambiente ativo

Levantado pelo agente na própria máquina em 20/10/2026, com hardware confirmado pelo usuário.

| Componente | Configuração |
|---|---|
| Processador | AMD Ryzen 5 3600, 6 núcleos e 12 threads |
| RAM | 32 GB |
| Placa de vídeo | AMD Radeon RX 7600, 8 GB, arquitetura gfx1102; driver 32.0.31041.1004 |
| Armazenamento | SSD WD Green SN350 de 1 TB (C:, ~530 GB livres) e HD Samsung de 160 GB (D:) |
| Sistema | Windows 11 Pro, compilação 26300 |
| Python | CPython 3.12.10 em `C:\Python312\python.exe`, do pacote oficial do NuGet (Python Software Foundation), sem instalador. Até 23/10/2026 ficava em `C:\GameDev\Cursos`, pasta que foi apagada; a `.venv` foi recriada a partir do novo local |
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

## PC do trabalho — ambiente CUDA restaurado (22/10/2026)

Pedido do usuário: configurar o repositório no PC do trabalho (Ryzen 5 5500, 16 GB, RTX 3050, Python 3.11; descrição em [ambiente-pc-do-trabalho.md](../arquivo/ambiente-pc-do-trabalho.md)). O `requirements.txt` do PC de casa usa ROCm e Python 3.12 e não instala aqui. A pilha CUDA do checkpoint `62b30c3` voltou como [requirements-cuda.txt](../../requirements-cuda.txt):

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-cache-dir -r requirements-cuda.txt
```

| Verificação (22/10/2026) | Resultado |
|---|---|
| PyTorch | 2.12.1+cu130, `torch.cuda.is_available()` = `True`, `NVIDIA GeForce RTX 3050` |
| `pip check` | Sem conflitos |
| [validate_training.py](../../scripts/validate_training.py) | `Ciclo minimo de aprendizado: OK` |
| Suíte Python (53 testes) | Aprovada |
| Testes Node do cubo (4), após `npm ci` | Aprovados |

A decisão 021 diz que o trabalho segue só no PC de casa. Este ambiente serve para desenvolver e testar aqui; resultados medidos nesta máquina não entram em comparação formal com os do PC de casa, e a mudança da decisão 021 depende do usuário.

### Comparabilidade dos custos

O orçamento de 60 minutos e 4,5 GB foi definido no PC do trabalho. Tempos medidos em máquinas diferentes não são comparáveis. Por isso, cada registro de execução anota a máquina e o dispositivo (campo `machine`), e as comparações formais precisam rodar todos os aprendizes na mesma máquina. A RX 7600 tem 8 GB; o limite de 4,5 GB de pico continua valendo até uma nova decisão.
