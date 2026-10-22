# Plano de ataque 05 — Cubo ao vivo

Data de criação: 20/10/2026.

Estado: concluído em 20/10/2026. O usuário rejeitou os logs nas faces; as informações ficam num painel ao lado do cubo, e o cubo é vidro translúcido de cerca de 70% de opacidade. Referência técnica em [desktop-lab.md](../plans/desktop-lab.md).

Substitui a interface do [plano 03](../arquivo/03-desktop-lab.md) como forma principal de acompanhar o trabalho. A interface anterior fica preservada no histórico do Git.

## Objetivo

Acompanhar visualmente, numa janela própria, o progresso de qualquer teste, calibração ou treino, sem depender do terminal ou do chat e sem precisar apertar nada.

## O que o usuário pediu

- A janela **abre sozinha** sempre que um teste ou treino roda, e mostra aquela execução.
- **Só o cubo na tela**, em three.js, nas cores já criadas: escuro translúcido com degradê lilás-rosa.
- Ver o progresso com atraso de **até 1 minuto**; tempo real rigoroso não é necessário.
- Informações de andamento: estado ("em treinamento"), etapa ("etapa 2 de 3"), percentual e números principais.
- O usuário duvida que pôr os logs nas faces do cubo seja boa ideia, mas quer **ver um protótipo** antes de decidir.

## Desenho

### O cubo

| Elemento | Escolha |
|---|---|
| Biblioteca | three.js, instalado localmente pelo npm (funciona sem internet) |
| Material | Vidro escuro translúcido sobre o fundo `#0d0c11` |
| Bordas | Degradê do lilás (`#c1a4ed`, `#cbb3ff`) ao rosa (`#b43c59`), com brilho suave |
| Núcleo | Luz interna que pulsa a cada ponto de verificação e fica mais forte conforme o acerto melhora |
| Movimento | Giro lento; mais rápido durante o treino, calmo ao terminar |
| Estados | Aguardando (escuro), em execução, avaliando, concluído, falha ou orçamento excedido (vermelho breve) |
| Desempenho | No máximo 30 quadros por segundo; 10 nas execuções que entram em comparação formal |

### Como mostrar as informações

- **Protótipo A, logs nas faces:** cada face funciona como uma tela (estado e percentual; números principais; curvas; últimas linhas do log; nome da execução e orçamento). Quando chega informação nova, o cubo gira até mostrar a face que mudou, para alguns segundos e volta a girar. Será construído para o usuário avaliar.
- **Alternativa B, cubo limpo:** o cubo só expressa o estado por luz, cor e movimento; uma linha de texto discreta abaixo dele traz estado, etapa e percentual, e os detalhes aparecem ao passar o mouse. Adotada se o protótipo A não ficar legível ou agradável.

A escolha entre A e B é do usuário, depois de ver o protótipo.

### Acompanhamento das execuções

```
script Python  ──grava eventos──►  experiments/live/<execução>.jsonl  ──observa──►  app do cubo
```

- Os scripts de teste, calibração e treino publicam eventos em linhas JSON: início, etapa, progresso, ponto de verificação (perda, acerto com o histórico do professor, acerto sozinho), fim, erro.
- Atualização no máximo a cada minuto para os acertos, que exigem episódios de avaliação; a perda pode ser enviada com mais frequência, pois sai quase de graça.
- Ao iniciar uma execução, o script abre o app se ele não estiver aberto; se já estiver, o app passa a mostrar a execução nova. Uma opção permite rodar sem janela.
- O app **só observa**: não inicia treinos ao abrir. Um botão de interromper aparece ao passar o mouse, opcional.
- Cada registro de execução anota se o app estava aberto, para preservar a comparabilidade dos tempos (decisão 016).
- `experiments/live/` fica fora do Git: são arquivos de acompanhamento, não resultados.

## Responsabilidades

| Quem | O quê |
|---|---|
| Agente | Implementar, testar e verificar abertura automática, eventos, cubo e protótipo A |
| Usuário | Avaliar o protótipo A e escolher entre A e B |

## Passos

- [x] **1. Eventos de progresso** nos scripts (`run_baseline`, `diagnose_baseline`, testes), com formato documentado e testes.
- [x] **2. Abertura automática** do app pelos scripts, com instância única e opção sem janela.
- [x] **3. Cubo em three.js** com material, cores, núcleo, estados e limite de quadros.
- [x] **4. Protótipo A** com os logs nas faces.
- [x] **5. Avaliação do usuário:** protótipo A rejeitado; adotado o painel ao lado do cubo, variação da alternativa B.
- [x] **6. Registro e documentação**, atualizando [desktop-lab.md](../plans/desktop-lab.md) e as instruções dos agentes.

## Critérios de conclusão

Uma execução de diagnóstico abre o app sozinha e aparece nele com atraso de até 1 minuto; o cubo reflete o estado; o registro da execução anota que o app estava aberto; o usuário escolheu a forma de mostrar as informações.

## Registro de execução

### 20/10/2026 — Implementação

- Python: [next_ai/live.py](../../next_ai/live.py) (`LiveRun` e abertura do app), ligado a `scripts.diagnose_baseline`, `scripts.run_baseline` (via `run_protocol(..., live=...)`) e ao novo `scripts.run_tests`. Registros anotam `ui_open`. `experiments/live/` no `.gitignore`. 3 testes novos em `tests/test_live.py`; 57 na suíte Python.
- Desktop: `main.cjs`, `preload.cjs`, `index.html`, `styles.css` e `renderer.js` reescritos; `lib/live-state.cjs` e `lib/live-watcher.cjs` novos; `lib/job-runner.cjs`, `lib/workspace.cjs` e seus testes removidos. three.js 0.186.1 instalado (sem vulnerabilidades no `npm install`). 4 testes Node.
- Ajustes visuais a partir das capturas: retirada a luz interna, que criava um "chão" cinza; vidro desenhado só por fora e com menos reflexo; halo menor; placa escura atrás do texto; bordas menos estouradas e limiar maior do *bloom*, que eliminaram pontos rosados nas laterais; núcleo acima do limiar para continuar brilhando, mais discreto no protótipo A.
- Teste de fumaça com janela real: passou em 10 de 11 rodadas; a falha isolada não teve causa confirmada.
- Ponta a ponta: `scripts.run_tests` abriu o cubo sozinho; a segunda execução reaproveitou a mesma instância.
- Pendente: avaliação do usuário (passo 5) e medir o custo do cubo aberto sobre os tempos.

### 20/10/2026 — Escolha do usuário e versão final

- Logs nas faces rejeitados. Removidos as telas nas faces, o giro até a face e a alternância de modos. As informações passaram para um painel HTML ao lado do cubo (estado, execução, etapa, percentual com barra, tempo do orçamento, números do último ponto de verificação, curvas com a linha tracejada da meta de 90% e log). Em janelas estreitas, o painel desce para baixo do cubo e rola.
- Cubo como vidro escuro translúcido com opacidade 0,7, um pouco menor que as arestas: as arestas da frente ficam nítidas e as de trás aparecem atenuadas. O halo do núcleo é desenhado por cima do vidro, como luz que atravessa.
- Uma tentativa com vidro de transmissão (fosco físico) deixou o cubo opaco e escondeu o núcleo; foi trocada pela opacidade simples.
- Retirado o ajuste de tons (*tone mapping*), que escurecia o fundo da cena em relação ao painel; limiar do *bloom* acima da luminância das arestas, para só o núcleo brilhar sem pontos nas arestas finas.
- Teste de fumaça atualizado: confere estado, etapa, percentual, números e log no painel, limite de quadros e captura as larguras normal e estreita. Passou nas rodadas após a versão final.
