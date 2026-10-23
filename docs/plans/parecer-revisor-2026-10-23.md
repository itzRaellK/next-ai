# Parecer do revisor sobre o ensaio de H1 — 23/10/2026

Documento do agente revisor, trazido pelo usuário depois do ensaio completo de H1 no PC do trabalho ([plano 04](../attack-plans/04-formacao-de-abstracoes.md#2223102026--ensaio-completo-de-h1-no-pc-do-trabalho)). Resumido pelo agente local, com as observações e pedidos preservados. É orientação, não decisão.

## Leitura do revisor

- O projeto saiu de um piloto com referência insuficientemente treinada para uma comparação em que o Transformer tem **competência real** (robustez média de 0,949, todas as sementes acima de 0,90) e, ainda assim, transfere muito menos.
- **H1 foi confirmada pelo critério no ensaio de desenvolvimento, não na avaliação formal independente.** A distinção deve ser preservada.
- Os três resultados que mais chamaram a atenção:
  1. a referência agora aprende bem;
  2. a transferência continua muito diferente (famílias novas dominadas: 9–16 nos Transformers, 26–28 no motor isolado, 28 em todas as sementes no acoplado);
  3. a readaptação: o motor acoplado se readaptou nas 5 sementes; o Transformer, em 1. Uma única mudança de regra ainda não demonstra aprendizagem contínua de longo prazo.
- Maior transferência não exigiu mais tempo: o acoplado levou ~16 min, contra 42 do Transformer.
- **A versão acoplada** (99% de acerto, retenção de 0,95 a 0,98, 28 famílias e readaptação nas 5 sementes) sugere complementaridade entre regras explícitas e rede, mas ainda não mostra qual componente produz cada melhoria.
- Parte da vantagem pode vir das primitivas fornecidas (linguagem estrutural adequada ao mundo sintético). A conclusão defensável é restrita: representações explícitas e testáveis facilitam muito a transferência **neste ambiente**, mesmo contra uma referência neural competente. Não é superioridade sobre Transformers em geral.

## Pontos de cuidado antes do congelamento

| Ponto | Situação | Consequência |
|---|---|---|
| Transformer convencional | Robusto na validação, uma semente próxima do limiar | Ainda pode falhar na avaliação externa |
| Transformer com memória | Média 0,902 e uma semente em 0,84 | Risco maior de invalidar comparações |
| Verificação de código modificado | Resultados não versionados acionaram o aviso | Corrigir para garantir rastreabilidade |

Pedidos do revisor: conferir o contrato exato de `protocol.decide` (exigência por semente ou pela média), sem alterar a regra em função do resultado; verificar se a regra usa intervalos de confiança e os custos de supervisão previstos. Cinco sementes são o mínimo aprovado, não garantia de precisão estatística.

**Resposta do agente local (conferida no código e no protocolo registrado antes de qualquer treino):**

- **Pela média:** "referência com acerto médio abaixo de 90% no treino → inválido" ([formacao-de-abstracoes.md](formacao-de-abstracoes.md#8-protocolo-registrado-do-primeiro-experimento)). `decide` faz exatamente isso. No ensaio, a memória consultável passou com média 0,902, apesar da semente em 0,84.
- **Intervalo:** a regra usa intervalo de 95% por reamostragem pareada das sementes (2.000 reamostragens). Vantagem num grupo exige razão ≤ 0,5 e limite superior < 1.
- **Custo:** entra só pelo tempo total (máximo de 2× a referência). A supervisão é registrada e analisada à parte (decisão 026), fora da regra.

## Como proceder no PC de casa

1. **Compatibilidade e velocidade:** testes, bench curto, conferência dos resultados determinísticos e tempos dos 4 aprendizes na RX 7600.
2. **Robustez na validação:** 5 sementes, com atenção especial à memória consultável; só conjuntos de desenvolvimento.
3. **Auditoria e congelamento:** corrigir o detector de alterações, separar código de artefatos e registrar o commit exato, sem mudar os critérios de H1.
4. **Avaliação independente:** só depois do congelamento, com a semente externa reservada pelo avaliador separado.

Repetir a fila inteira de desenvolvimento em casa é útil, mas não obrigatório se a portabilidade e a robustez bastarem. Acima de tudo, não usar por engano o conjunto externo final antes do congelamento.

## O que o revisor quer examinar com os dados de casa

A robustez por semente, os tempos reais dos 4 aprendizes e a consistência da regra de decisão.

## Perguntas em aberto

Se a arquitetura consegue descobrir novas primitivas, lidar com observações menos estruturadas ou preservar competências em longas sequências de mudanças. Recomendação: não mexer mais na arquitetura até congelar.
