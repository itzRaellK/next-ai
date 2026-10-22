# NEXT AI

Pesquisa de uma IA de **aprendizado contínuo** que forma as próprias abstrações, construída do zero e medida num computador doméstico.

A pergunta central: uma arquitetura que cria, revisa e reutiliza abstrações explícitas aprende coisas inéditas com menos experiências do que uma rede convencional, sem esquecer o que já sabia e com custo competitivo? Objetivo, método e escopo estão na [visão do projeto](docs/visao-do-projeto.md).

## Estado atual

| Parte | Estado |
|---|---|
| Mundo sintético (recipientes, chaves, padrões e regras escondidas) | Versão 2, validada |
| Protocolo de avaliação e regra de decisão da hipótese H1 | Registrados antes de qualquer treino |
| Referência: Transformer pequeno (~810 mil pesos) com correções do professor (DAgger) | Calibrada: ~0,9 de acerto na validação com 16.000 experiências |
| Motor de formação de abstrações | Implementado; no piloto (3 sementes, sem validade formal), domina as tarefas inéditas com 0 a 4 demonstrações, onde o Transformer não domina com 64 |
| Hipóteses H1 a H5 | H1 com piloto favorável (3 sementes, sem validade formal); nenhuma confirmada ou refutada |

O trabalho ativo e os resultados de cada experimento estão no [plano 04](docs/attack-plans/04-formacao-de-abstracoes.md).

## Como funciona o experimento

1. **Mundo sintético** ([world.py](next_ai/abstraction/world.py)): portas, cofres, gavetas e baús que se abrem com sequências de ações escondidas e chaves com o mesmo padrão da fechadura. O aprendiz só vê números, sem rótulos. Algumas famílias de tarefas ficam reservadas para medir se ele aprende coisas novas rápido.
2. **Protocolo** ([protocol.py](next_ai/abstraction/protocol.py)): todo aprendiz passa pelas mesmas fases (treino, poucos exemplos em tarefas inéditas e mudança de regra), com a mesma informação e o mesmo orçamento, e é avaliado em tarefas que nunca usou para aprender.
3. **Referência** ([transformer.py](next_ai/abstraction/transformer.py), [baseline.py](next_ai/abstraction/baseline.py)): um Transformer no padrão dos modelos abertos atuais, o grupo de controle.
4. **Motor de abstrações** ([engine.py](next_ai/abstraction/engine.py)): forma regras explícitas com variáveis e relações, testa cada uma na memória e revisa as que falham; pode ser acoplado ao Transformer, que decide quando nenhuma regra é confiável.

## Ambiente

Windows 11, Python 3.12, PyTorch 2.9.1 com ROCm 7.2.1 numa Radeon RX 7600 (sem CUDA). Detalhes e verificações em [ambiente-local.md](docs/plans/ambiente-local.md).

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-cache-dir -r requirements.txt
.\.venv\Scripts\python.exe scripts\validate_training.py
cd desktop; npm ci; cd ..
```

No PC do trabalho (NVIDIA, Python 3.11), use `py -3.11` e `requirements-cuda.txt` no lugar ([ambiente-local.md](docs/plans/ambiente-local.md#pc-do-trabalho--ambiente-cuda-restaurado-22102026)).

Se o `npm ci` não baixar o executável do Electron, rode `node desktop\node_modules\electron\install.js`.

## Como rodar

| Comando | O que faz |
|---|---|
| `.venv\Scripts\python.exe -m scripts.run_tests` | Suíte de testes Python |
| `.venv\Scripts\python.exe -m scripts.validate_world` | Revalida o mundo sintético |
| `.venv\Scripts\python.exe -m scripts.inspect_world` | Mostra grupos, soluções e um episódio codificado |
| `.venv\Scripts\python.exe -m scripts.diagnose_baseline --label <nome> --dagger --recent-fraction 0.5 --correction-fraction 0.9 --experiences 16000` | Diagnóstico da referência na validação |
| `.venv\Scripts\python.exe -m scripts.run_baseline --dagger --recent-fraction 0.5 --correction-fraction 0.9` | Protocolo completo com a referência |
| `.venv\Scripts\python.exe -m scripts.run_engine [--acoplado] [--sem-relacoes] [--sem-evidencia]` | Protocolo completo com o motor de abstrações e suas variantes |
| `cd desktop; npm test` | Testes do cubo ao vivo |

Os scripts abrem sozinhos o **cubo ao vivo**, uma janela que mostra o progresso, e impedem a suspensão do Windows enquanto rodam. Com `NEXT_AI_NO_UI=1`, rodam sem janela. Os resultados ficam em `experiments/<versão do mundo>/`.

## Organização

| Caminho | Conteúdo |
|---|---|
| `next_ai/abstraction/` | Mundo sintético, protocolo, Transformer de referência e motor de abstrações |
| `next_ai/live.py` | Publicação do progresso para o cubo ao vivo |
| `scripts/` | Execuções, diagnósticos e verificações |
| `tests/` | Testes Python |
| `desktop/` | Cubo ao vivo (Electron e three.js) |
| `experiments/` | Registros das execuções, por versão do mundo |
| `docs/` | Visão, decisões, planos, protocolos, contexto e incidentes ([índice](docs/README.md)) |

## Histórico

O projeto começou como um assistente que responderia perguntas sobre um escritório, treinado do zero. A discussão sobre por que os modelos atuais custam tanto e esquecem ao aprender levou à pesquisa atual, que virou o objetivo na decisão 022. O código e os dados fictícios do assistente estão na tag `arquivo/assistente-escritorio`, e os documentos daquela fase em [docs/arquivo/](docs/arquivo/README.md).

Desenvolvido com apoio de agentes de IA (Claude, Codex), seguindo as instruções de [AGENTS.md](AGENTS.md).
