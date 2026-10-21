# Plano de ataque 06 — Ambiente no PC de casa

Data de criação: 20/10/2026.

Estado: concluído em 20/10/2026. A partir desta data, o desenvolvimento, os testes e os treinos rodam só no PC de casa (decisão 021).

## Objetivo

Preparar o PC de casa (Ryzen 5 3600, 32 GB de RAM, Radeon RX 7600 de 8 GB) para continuar o plano 04 sem CUDA, com o mesmo código, testes verificados e um custo de execução medido.

## Por que

Tudo o que foi feito até o checkpoint `62b30c3` rodou no PC do trabalho, numa RTX 3050 com CUDA. A placa daqui é AMD, e o PyTorch para AMD usa outra pilha (ROCm). Era preciso saber se a GPU funciona, quanto custa uma execução aqui e o que muda na comparação de custos do protocolo.

## Responsabilidades

| Quem | O quê |
|---|---|
| Agente | Instalar, verificar, medir, registrar e explicar |
| Usuário | Informar o hardware e autorizar a instalação (feito em 20/10/2026) |

## Passos

- [x] **1. Levantamento.** Hardware, sistema, Python, Node e disco conferidos na própria máquina.
- [x] **2. Python 3.12.** O PyTorch da AMD para Windows exige Python 3.12; o 3.12 registrado no launcher estava quebrado e foi reinstalado (3.12.10).
- [x] **3. GPU.** PyTorch 2.9.1+rocm7.2.1 oficial da AMD instalado numa `.venv` de teste; a RX 7600 (gfx1102) foi reconhecida e fez cálculos e passos de AdamW, embora não conste da lista oficial de compatibilidade.
- [x] **4. Medição.** Velocidade da referência com DAgger comparada entre CPU e GPU.
- [x] **5. Ambiente principal.** `.venv` recriada com ROCm, dependências fixadas em `requirements.txt`, `pip check`, validação mínima e suíte Python aprovadas.
- [x] **6. Cubo.** `npm ci` e testes Node em `desktop/`.
- [x] **7. Registro da máquina.** Cada registro de execução passa a anotar máquina e dispositivo (`machine_info` em `protocol.py`).
- [x] **8. Documentação.** [ambiente-local.md](../plans/ambiente-local.md), decisão 021, contexto e instruções dos agentes.

## Critérios de conclusão

Testes Python e Node aprovados nesta máquina; treino em GPU verificado; custo por experiência medido; registros identificam a máquina; documentos distinguem resultados do PC do trabalho e do PC de casa.

## Registro de execução

### 20/10/2026

- Testes: 57 Python aprovados na CPU (PyTorch 2.12.1+cpu, 9 s) e na RX 7600 (ROCm, 13 s); validação mínima de aprendizado na GPU com os mesmos números do PC do trabalho; 4 testes Node aprovados.
- Medição com a configuração candidata (C + DAgger), 200 a 300 experiências de treino após aquecimento, semente 0:

  | Treino em | Agir em | Agir (ms/exp) | Aprender (ms/exp) | Total (ms/exp) |
  |---|---|---|---|---|
  | CPU, 6 threads | CPU | 293 | 507 | 799 |
  | RX 7600 | CPU, 6 threads | 331 | 65 | 395 |
  | RX 7600 | CPU, 1 thread | 217 | 47 | **264** |
  | RX 7600 | RX 7600 | 350 | 46 | 396 |

  Na GPU, aprender fica cerca de 8× mais rápido que na CPU; o gargalo passa a ser agir, um token por vez. Com 1 thread de CPU, o tempo cai um terço, porque as operações são pequenas demais para dividir entre núcleos. Agir na GPU não ajuda. Estimativa, não medida: cerca de 18 min para as 4.000 experiências do diagnóstico com DAgger (~15 min no PC do trabalho).
- Cubo: o `npm ci` instalou o pacote `electron` sem o executável, e a primeira execução do protocolo começou sem janela (`ui_open: false`). O binário foi baixado com `node node_modules/electron/install.js`; depois disso, o teste de fumaça (`npm run smoke`) passou e o cubo abriu durante a execução. Causa da falha no `npm ci` não confirmada.
- Aviso do ROCm: a atenção com eficiência de memória ainda é experimental nesta GPU e fica desligada; o PyTorch usa outro método de atenção, sem erro.
- Limitações: PyTorch 2.9.1 aqui contra 2.12.1 no trabalho; a GPU funciona fora da lista oficial da AMD, então uma atualização de driver pode quebrar o suporte. A primeira chamada à GPU numa sessão de teste demorou mais de 5 minutos sem saída e foi interrompida; a segunda levou 6 s. Causa não confirmada (hipótese: compilação ou cache inicial do ROCm).
