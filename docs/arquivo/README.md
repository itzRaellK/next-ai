# Arquivo

Documentos de fases encerradas, guardados para consulta (decisão 022, plano 07). Não descrevem o estado atual; os links e números dentro deles valem para a época em que foram escritos.

| Documento | Fase |
|---|---|
| [visao-assistente-escritorio.md](visao-assistente-escritorio.md) | Visão original: assistente que responde perguntas sobre um escritório, inspirações biológicas iniciais |
| [01-prepare-environment.md](01-prepare-environment.md) | Plano 01: preparação do ambiente no PC do trabalho (Python 3.11, CUDA) |
| [02-first-language-model.md](02-first-language-model.md) | Plano 02: primeiro modelo de linguagem do escritório; dados fictícios e tokenizador por bytes; pausado na decisão 016 |
| [primeiro-experimento.md](primeiro-experimento.md) | Protocolo do plano 02: aprender fatos de um escritório fictício |
| [stack-proposta.md](stack-proposta.md) | Ferramentas consideradas para o assistente |
| [03-desktop-lab.md](03-desktop-lab.md) | Plano 03: primeira interface (painel e balões), substituída pelo cubo ao vivo do plano 05 |
| [ambiente-pc-do-trabalho.md](ambiente-pc-do-trabalho.md) | Hardware e verificações do PC do trabalho (RTX 3050), usado até o checkpoint `62b30c3` |

O código e os dados do assistente (`data/office/`, o tokenizador por bytes, o preparo dos dados e os testes deles) foram retirados da árvore. Para recuperá-los:

```powershell
git checkout arquivo/assistente-escritorio -- data/office next_ai/tokenizer.py scripts/prepare_office_data.py scripts/inspect_tokens.py tests/test_tokenizer.py tests/test_prepare_office_data.py
```
