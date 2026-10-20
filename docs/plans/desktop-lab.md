# Laboratório desktop: cubo ao vivo

Atualizado em 20/10/2026 pelo [plano 05](../attack-plans/05-cubo-ao-vivo.md) e pela decisão 020. A interface anterior (painel, ações e balões, do [plano 03](../attack-plans/03-desktop-lab.md)) foi substituída e fica no histórico do Git.

## Finalidade

Acompanhar visualmente o progresso de testes, diagnósticos e treinos numa janela própria, sem terminal nem chat e sem apertar nada. A janela **só observa**: nunca inicia uma execução.

## Como funciona

```mermaid
flowchart LR
    Script["Script Python<br/>(testes, diagnóstico, protocolo)"] -->|eventos em linhas JSON| Arquivo["experiments/live/&lt;execução&gt;.jsonl"]
    Script -->|abre, se não estiver aberto| App["App Electron"]
    Arquivo -->|lido a cada 1 s| Observador["lib/live-watcher.cjs"]
    Observador -->|estado| Cubo["renderer.js<br/>cubo em three.js"]
```

- **Publicação:** [next_ai/live.py](../../next_ai/live.py) (`LiveRun`) grava início, etapa, avanço, pontos de verificação, linhas de log e fim. O avanço é espaçado (padrão: no máximo a cada 2 s). Erros fecham a execução com estado "erro".
- **Abertura automática:** ao começar, a execução abre o app. Se ele já estiver aberto, a instância existente só vem para frente (instância única). Com `NEXT_AI_NO_UI=1`, roda sem janela. Cada registro anota `ui_open`.
- **Observação:** [lib/live-watcher.cjs](../../desktop/lib/live-watcher.cjs) acompanha sempre o arquivo mais recente, lê só o que foi acrescentado e espera linhas incompletas. Execução sem evento de fim cujo processo morreu aparece como interrompida. [lib/live-state.cjs](../../desktop/lib/live-state.cjs) transforma eventos em estado e calcula o percentual geral (etapas concluídas mais a fração da atual).
- `experiments/live/` fica fora do Git: são arquivos de acompanhamento, não resultados.

## Scripts que aparecem no cubo

| Comando | O que mostra |
|---|---|
| `python -m scripts.run_tests` | Testes Python: avanço e falhas |
| `python -m scripts.diagnose_baseline --label ...` | Treino, padrões e contrafactual, mudança de regra; perda, acertos e erro mais comum a cada ponto |
| `python -m scripts.run_baseline --seed N` | As três fases do protocolo; curva de validação e E90 por família |

## A janela

- **Cubo**, à esquerda: three.js 0.186.1, instalado localmente pelo npm, carregado por mapa de importação com hash na política de segurança. Vidro escuro translúcido (opacidade 0,7), um pouco menor que as arestas, de modo que as arestas da frente ficam nítidas e as de trás atenuadas. Bordas em degradê do rosa `#b43c59` (embaixo) ao lilás `#cbb3ff` (em cima). Núcleo que brilha mais conforme o acerto melhora, pulsa a cada ponto de verificação e fica vermelho em falha ou interrupção; o halo atravessa o vidro.
- **Painel ao lado:** estado, nome da execução, etapa, percentual com barra, tempo usado do orçamento de 60 minutos, números do último ponto de verificação, curvas (com linha tracejada na meta de 90%) e as últimas linhas do log. Em janelas estreitas, o painel desce para baixo do cubo e rola.
- Sem luz real nem ajuste de tons: a luz interna iluminava o vidro por dentro, e o ajuste de tons escurecia o fundo da cena em relação ao painel. Só o núcleo passa do limiar do *bloom*.
- No máximo 30 quadros por segundo; 10 em execuções de comparação formal ou com movimento reduzido.
- Controles discretos no canto: interromper (com confirmação, só durante uma execução), minimizar e fechar.
- Os logs nas faces do cubo foram prototipados e rejeitados pelo usuário (decisão 020).

## Verificação

- `npm test` em `desktop/`: estado e observador (4 testes).
- `npm run smoke`: abre a janela real, simula uma execução, confere estado, etapa, percentual, números e log no painel e o limite de quadros, e salva capturas nas larguras normal e estreita em `desktop/artifacts/` (fora do Git). Na versão com logs nas faces, passou em 10 de 11 rodadas; a falha isolada não teve causa confirmada.
- Ponta a ponta: `scripts.run_tests` com janela abriu o cubo; uma segunda execução reaproveitou a mesma instância.

## Limitações

- O custo do cubo aberto sobre os tempos medidos ainda não foi quantificado; por isso as execuções formais limitam a animação e o registro anota `ui_open`.
- O acompanhamento atualiza a cada ponto de verificação (acertos) e a cada ~2 s (avanço).
