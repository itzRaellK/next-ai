# Avaliação formal de H1 — roteiro do avaliador separado

Registrado em 23/10/2026 (decisão 028), **antes** da avaliação. Destinado ao avaliador separado (outro agente ou uma pessoa), que escolhe e guarda a semente externa final e executa a avaliação. O agente desenvolvedor não escolhe a semente, não a lê e não acompanha resultados antes da publicação.

## 1. O que está congelado

| Item | Valor |
|---|---|
| Código | tag `h1-congelado`, commit `d117206`; o commit seguinte só traz documentação |
| Mundo | v2 (sem a variável `NEXT_AI_WORLD`, ou com `NEXT_AI_WORLD=v2`) |
| Aprendizes | `transformer-fixo` (C + DAgger 0,9), `transformer-memoria` (C + DAgger 0,9, 2 vizinhos), `motor` (isolado), `motor-transformer` (acoplado), como definidos em `scripts/run_h1.py` |
| Protocolo | `ProtocolConfig` do commit congelado com 16.000 experiências no treino principal, sem parada antecipada, e 90 min por execução (decisões 025 e 026) |
| Sementes de treino | 0, 1, 2, 3 e 4, pareadas entre os aprendizes |
| Regra de decisão | `protocol.decide`, sem alteração |
| Máquina | PC de casa (Ryzen 5 3600, RX 7600, ROCm), [ambiente-local.md](ambiente-local.md) |

## 2. Passo a passo do avaliador

1. Conferir o código: `git fetch`, `git checkout h1-congelado` e `git status`, que não pode mostrar nada em `next_ai/`, `scripts/`, `tests/`, `desktop/` nem nos `requirements`. Rodar `python -m scripts.run_tests`.
2. **Escolher a semente externa** fora da vista do desenvolvedor, por exemplo com `python -c "import secrets; print(1000 + secrets.randbelow(10**6))"`. Ela não pode ser 0 (conjunto de desenvolvimento). Guardar o número fora do repositório (por exemplo, `%USERPROFILE%\next-ai-avaliacao\semente-externa.txt`) e não mostrá-lo na conversa com o desenvolvedor.
3. Preparar a máquina: PC sem outro uso durante a avaliação, sem outras execuções e com o cubo fechado. As execuções impedem a suspensão do Windows sozinhas.
4. Rodar, numa sessão só:

   ```powershell
   $env:NEXT_AI_NO_UI = "1"
   .\.venv\Scripts\python.exe -m scripts.run_h1 --maquina casa-formal --external-seed <SEMENTE> --parallel 1
   ```

   São 20 execuções, uma por vez, em cerca de 18 a 22 h. Se algo interromper, rodar o mesmo comando de novo: as execuções já gravadas com sucesso são puladas. Não repetir execuções que terminaram com `orcamento excedido` ou qualquer outro estado.
5. Gerar o resultado: `python -m scripts.compare_h1 --maquina casa-formal`.
6. Publicar tudo (registros em `experiments/v2/runs/h1-casa-formal/`, a saída de `compare_h1` e o manifesto `execucao.json`), **inclusive falhas, execuções fora do orçamento e comparações inválidas**. A semente pode ser revelada junto com os resultados.

## 3. Como ler o resultado (definido antes de rodar)

- **Comparação principal:** `decide(transformer-fixo, motor)`. H1 trata de abstrações explícitas, e o motor isolado é a forma pura delas.
- **Comparações secundárias**, relatadas sem decidir H1: `decide(transformer-fixo, motor-transformer)`, `decide(transformer-memoria, motor)` e `decide(transformer-memoria, motor-transformer)`.
- **Controle com memória** (decisão 017): a comparação contra `transformer-memoria` precisa ser válida para descartar a explicação "a vantagem vem só de recuperar experiências".

| Principal | Controle com memória | Conclusão |
|---|---|---|
| Inválida (por exemplo, referência abaixo de 0,90 na média) | qualquer | **H1 inválida.** Sem repetir, recalibrar ou trocar a semente; uma nova tentativa exige outro ciclo e um conjunto externo novo |
| Válida | Válida | H1 confirmada, refutada ou inconclusiva conforme `decide`, considerando as duas comparações |
| Válida | Inválida (média abaixo de 0,90 ou orçamento excedido) | Resultado contra a referência relatado; **H1 não é declarada completa**, porque a explicação por memória não foi descartada |

Em qualquer caso, a conclusão vale só para o ambiente v2, as primitivas do motor e estas distribuições (decisão 026).

## 4. Orçamento da memória consultável

- Fica congelada com **2 vizinhos**. Nas medidas de desenvolvimento, levou 84,0 min no PC de casa (1 semente) e 56 a 64 min no PC do trabalho (5 sementes), abaixo dos 90.
- Não há otimização exata barata: o contexto recuperado já entra uma vez por episódio, e a ação reaproveita o cache. O custo extra vem da atenção sobre um contexto maior; reduzi-lo mudaria o comportamento.
- Se alguma execução passar de 90 min, ela fica com `orcamento excedido`, e a comparação contra esse aprendiz é inválida. **Não se repete com 1 vizinho depois de ver o resultado.**
