# Suspensão do Windows durante a calibração

Data: 21/10/2026. Estado: corrigido e verificado.

## O que aconteceu

As três execuções de diagnóstico com `correction_fraction = 0,9` (plano 04, calibração) começaram às 9h09. Às 9h24, o Windows suspendeu o PC por inatividade (evento Kernel-Power 42) e só retomou às 18h28. Ao acordar, a trava de tempo dos diagnósticos viu 33.595 s decorridos, encerrou as execuções com `orcamento excedido: tempo` e gravou o que já tinha medido: curva até 4.000 experiências, sem as medidas finais.

## Impacto

- Nenhum dado perdido nem corrompido. Os registros parciais estão em [experiments/v2/diagnostics/interrompidos/](../../experiments/v2/diagnostics/interrompidos/) e não entram na calibração.
- Cerca de 45 minutos de execução foram refeitos.
- As execuções anteriores do dia (experimentos 1 e 2) não tiveram lacunas de tempo nos eventos.

## Causa

O plano de energia suspende o PC por inatividade, e os scripts não avisavam o Windows de que havia trabalho em andamento. Um processo que só calcula não conta como atividade.

## Correção

`keep_awake` em [next_ai/live.py](../../next_ai/live.py): enquanto um `LiveRun` está aberto, ou seja, durante qualquer teste, diagnóstico ou protocolo, a execução pede ao Windows (`SetThreadExecutionState`) que não suspenda, e libera o pedido ao terminar. A tela ainda pode apagar, e o plano de energia do sistema não muda. Há um teste em `tests/test_live.py`, e o Windows aceitou o pedido na verificação manual. O `powercfg /requests`, que listaria o pedido, exige administrador e não foi executado.

A trava de tempo funcionou como previsto: parou e gravou os resultados parciais.
