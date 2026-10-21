# Formação de Abstrações — Contexto para o agente local

> **Origem:** documento do agente revisor, trazido pelo usuário em 21/10/2026 e guardado aqui sem alterações de conteúdo, só com a formatação em Markdown. Resume as discussões e os resultados relatados; não é resultado experimental novo nem decisão confirmada. As decisões continuam em [decisoes.md](../decisoes.md), o protocolo em [formacao-de-abstracoes.md](formacao-de-abstracoes.md) e o registro dos experimentos no [plano 04](../attack-plans/04-formacao-de-abstracoes.md).

Data: 21/10/2026
Destinatários: agente local de desenvolvimento e agente revisor de método
Natureza: consolidação das discussões e dos resultados relatados pelo usuário. Não é um novo resultado experimental nem uma auditoria do repositório.
Escopo: decisões arquiteturais, neuroplasticidade, estado experimental atual, interpretação, riscos e próximos passos.

## 1. Direção do projeto

A meta é investigar uma única instância de inteligência artificial capaz de aprender, rever conhecimentos e se desenvolver continuamente, sem depender de reiniciar todo o treinamento para cada conhecimento novo. O interesse principal é a arquitetura e os mecanismos de aprendizagem, mesmo que a hipótese principal não se confirme.

O mecanismo inicial investigado é a formação dinâmica de abstrações: novas unidades conceituais surgem a partir da experiência; são compostas, testadas, revisadas e, quando úteis, reutilizadas. O objetivo de longo prazo é uma arquitetura de aprendizagem independente do domínio: a mesma instância poderia se desenvolver como especialista em programação, medicina, finanças ou outros campos dependendo dos dados e experiências. Isso não demonstra competência ou segurança nessas áreas de alto risco.

Decisão de escopo: trabalhar primeiro em uma instância persistente. Não desenvolver agora clonagem, múltiplas instâncias, fusão de parâmetros ou intercâmbio entre agentes. Essas ideias foram discutidas e conscientemente adiadas. Não reabrir esse tema sem necessidade.

## 2. Fundamentos esclarecidos na discussão

### LLM convencional

- Em pré-treinamento autoregressivo, texto é tokenizado, convertido em IDs e embeddings, processado por camadas Transformer (atenção e transformações feed-forward) e usado para prever o token seguinte.
- Pesos e vieses são parâmetros ajustáveis. O treinamento usa uma função de perda, retropropagação e otimizador (por exemplo, AdamW). Uma forma simplificada é θ(t+1) = θ(t) − η ∇θ L.
- Os conceitos aprendidos podem aparecer implicitamente nos pesos e ativações. Um vocabulário fixo não impede abstração interna.
- Na inferência convencional, pesos permanecem fixos. Usar um fato no contexto, recuperá-lo por memória/RAG e aprender persistentemente por atualização paramétrica são operações distintas.
- Um modelo grande não se torna automaticamente plástico ou continuamente treinável por ter muitos parâmetros.

### Pesos, gradientes e interferência

- O gradiente reduz a perda definida, não garante preservar todas as competências antigas.
- Dois objetivos podem gerar gradientes localmente compatíveis ou conflitantes: g_A · g_B < 0 sugere interferência de primeira ordem; não é prova de perda de desempenho após várias etapas.
- Distinguir esquecimento catastrófico (perder competência antiga), perda de plasticidade (ficar menos capaz de aprender a próxima) e transferência negativa (conhecimento anterior prejudicar o próximo).
- Abordagens conhecidas que podem servir como componentes futuros: replay de experiências, regularização de parâmetros importantes, atualizações seletivas/adaptadores e renovação/crescimento de unidades. Todas têm custos e trade-offs.

### Paralelos com a aprendizagem biológica

- Neuroplasticidade: circuitos modificam conexões com a experiência; não significa que todo aprendizado deva alterar toda a estrutura.
- Sistemas complementares de aprendizagem: experiências específicas podem ser registradas rapidamente; regularidades são integradas mais gradualmente.
- Consolidação, reativação e esquecimento seletivo são fontes de inspiração, não especificações literais de um cérebro artificial.
- Metaplasticidade: a propensão de uma conexão ou módulo a aprender também pode variar conforme sua história.
- A comparação com o cérebro é fonte de hipóteses, não requisito de reproduzir biologicamente seus órgãos.

## 3. Hipótese arquitetural de longo prazo

Separar conceitualmente:

1. **Núcleo neural:** embeddings, atenção, redes e parâmetros que representam similaridades, auxiliam percepção e orientam busca.
2. **Biblioteca de unidades de abstração:** conceitos explícitos e componíveis que podem nascer e ser revisados.
3. **Memória e evidências:** experiências, condições em que ocorreram, proveniência e exceções que permitem corrigir regras.
4. **Motor de formação:** observa → propõe agrupamentos ou generalizações → testa compressão, previsão, composição e transferência → integra, revisa ou rejeita.
5. **Validação independente:** avalia mudanças, retenção, transferência e custo, sem depender da autoavaliação do aprendiz.
6. **Controlador de plasticidade (ideia futura):** decide se, onde e como atualizar memória, abstrações, parâmetros ou estrutura. Começar por heurísticas testáveis, não assumir uma rede controladora complexa.

Unidade de três faces:

- **Neural:** vetor/representação para reconhecer situações e orientar combinação.
- **Estrutural:** composição, relações, condições e regras inspecionáveis.
- **Experimental:** evidências confirmadas, refutadas e não testadas, com contexto e origem.

Três escalas de mudança:

- **Paramétrica:** atualização seletiva de pesos.
- **Conceitual:** criação/revisão/poda de abstrações.
- **Estrutural:** expansão, especialização ou renovação de módulos (somente depois de justificativa empírica).

Três velocidades de integração: registrar experiências rapidamente; consolidar conceitos após testes; alterar estrutura mais lentamente e com avaliação rigorosa. Novos dados não devem obrigatoriamente provocar ajuste imediato de pesos.

A ideia de plasticidade regulada pode ser expressa, como hipótese, por θ(t+1) = θ(t) − η [m(t) ⊙ g(t)], em que m(t) define quais atualizações são permitidas. Essa equação é ilustrativa; o problema difícil é escolher m(t) corretamente e evitar rigidez ou interferência.

Memória: preservar não só regras e exceções, mas amostras diversas de evidência e condições necessárias para descobrir se uma regra se tornou falsa. Surpresa, valor explicativo e valor de revisão não são a mesma grandeza. Arquivar não equivale a apagar. Não alegar garantia de retenção com testes finitos.

Especialização: a mesma arquitetura pode, em tese, adquirir competência de domínios distintos; não é necessário pressupor que todos os fatos estejam em parâmetros gigantescos. Memória externa, abstrações e especializações podem cooperar. Generalização entre domínios é hipótese a medir, não consequência garantida.

## 4. Princípios de investigação

- Entender, como definição de trabalho, é obter representações/descrições compactas que preveem e respondem a intervenções. Compressão sozinha não garante causalidade, nem verdade.
- Agrupar sequências recorrentes não equivale a descobrir abstrações transferíveis.
- Uma experiência é útil se ajuda previsão, transferência, execução ou revisão de uma regra; eventos altamente surpreendentes podem ser apenas ruído.
- Um ambiente precisa conter intervenções que tornem a abstração identificável e evitem atalhos espúrios.
- Avaliar em tarefas externas inéditas e contabilizar experiências, consultas ao professor, passos, processamento, tempo, memória, retenção e velocidade de readaptação.
- Desempenho em tarefas vistas, adaptação ao ambiente e maior capacidade geral de aprender são alegações distintas.
- Um agente que reflete sobre dados pode apenas reforçar um erro: a correção exige evidência e validação externa, sobretudo em medicina, finanças ou outras aplicações críticas.

## 5. Estado da implementação — histórico sintético

### Referência e protocolo

- Transformer convencional de aproximadamente 810.112 parâmetros (4 blocos, largura 128, 4 cabeças, contexto 512, vocabulário inicial de 48 IDs, segundo documentação anterior); controle com unidades de entrada fixas, mas capaz de aprender abstrações implícitas.
- Ambiente sintético de recipientes, chaves, padrões, sequências, ações primitivas, cadeias e regras mutáveis. A interface limita cada decisão a uma ação primitiva por passo; nenhuma macroação pode encurtar artificialmente o mundo.
- O ambiente v1 tinha viés: a igualdade de padrões era necessária em somente 15% das escolhas de chave; permitia atalhos por tipo de recipiente.
- A v2 removeu o atalho principal, elevou a necessidade de comparação de igualdade a 64% das escolhas e incluiu pares contrafactuais. Os resultados de v1 devem permanecer históricos, sem mistura com v2.
- Diagnósticos anteriores mostraram exposição ao erro: acertar ações isoladas sob histórico do professor era muito mais fácil do que resolver um episódio sozinho. DAgger passou a treinar também com estados visitados pelo aprendiz, com ação corrigida pelo professor.

### Resultados históricos relevantes (não validação formal de H1)

- Replay com maior peso para experiências recentes melhorou readaptação na v1; os testes eram pequenos e usavam poucas sementes.
- Na v2, diagnóstico de três sementes com DAgger, em comparação com a configuração C sem DAgger: sucesso autônomo ~0,55 → ~0,69; contrafactuais ~0,09 → ~0,36; padrões conhecidos em pares novos ~0,32 → ~0,63; padrões nunca vistos ~0,10 → ~0,56; retenção ~0,52 → ~0,72, a custo aproximado de 4,9 vezes no diagnóstico. Não atribuir isso automaticamente à formação explícita de abstrações: o motor novo ainda não havia sido implementado.
- O aumento de passos de gradiente em um diagnóstico anterior custou muito mais tempo sem ganho proporcional. Alterações de replay e DAgger foram mais informativas.

### Estado relatado em 21/10/2026 — máquina de casa

- RX 7600 (8 GB) funcionando com ROCm; não é CUDA. O relatório informa 58 testes aprovados e duas execuções da mesma semente com resultados idênticos sob a configuração usada.
- O Transformer usou aproximadamente 500 MB de VRAM reportada; verificar se essa métrica inclui todo o consumo do processo/contexto de GPU. Problema de suspensão de energia do Windows foi relatado como corrigido.
- Treino principal curto de 4.000 experiências: acerto no treinamento ~0,77 na configuração reportada, abaixo da condição mínima de 0,90.
- Com aproximadamente 14.000 experiências, a média de três sementes da referência ultrapassou 0,90. Há oscilação aproximada de ±0,05 entre pontos; a passagem média não garante domínio estável nem que cada semente individual supere o limiar.
- Proporção de correções do professor no lote: 0,25 → sucesso autônomo final ~0,82–0,87 e ~0,66 em 4.000 experiências; 0,50 → ~0,88–0,91 e ~0,72 em 4.000; 0,75 → ~0,89–0,95 e ~0,80 em 4.000. O relatório atribui a 0,75 cerca de 140 mil correções acumuladas, contra ~155 mil com 0,50, no regime examinado.
- Teste contrafactual de pares conhecidos atingiu aproximadamente 0,78 com o treinamento mais longo, indicando melhora da relação aprendida naquele domínio; não prova igualdade universal.
- Desempenho em padrões nunca vistos variou de 0,19 a 0,70 entre sementes; a origem da variação permanece em aberto e pede testes causais que controlem IDs, posições e embeddings.
- No protocolo executado com treino curto, nenhuma família nova de combinações, cadeias de 3 e baú atingiu o limiar após 64 demonstrações. Não extrapolar esse achado automaticamente para a referência calibrada com 14.000 experiências.
- Três execuções com proporção 0,90 ainda estavam rodando e não entram neste parecer. Não pressupor seus resultados.
- O motor de abstrações e o controle com memória consultável na hora de agir ainda não estavam implementados segundo o relatório. H1–H5 não foram testadas.

## 6. Protocolo e comparação justa

Hipótese H1 reformulada: em acesso equivalente à experiência e custo comparável, unidades explícitas, dinâmicas e reutilizáveis melhoram a eficiência de aquisição de competências inéditas frente às abstrações implícitas de uma referência bem calibrada, incluindo controle de memória consultável.

- A referência deve atingir pelo menos 90% nas famílias de treino antes de entrar na comparação formal; não reduzir esse limiar apenas para facilitar o trabalho.
- O protocolo original usava 4.000 experiências principais; elevá-las a ~14.000 altera o protocolo. Formalizar a emenda e aplicá-la de maneira comparável a ambos os aprendizes. Registrar também a curva e as experiências até alcançar o limiar, sem esconder eventuais vantagens de eficiência do novo motor.
- A comparação formal de H1 exige pelo menos cinco sementes por aprendiz pela regra registrada. Três sementes servem para calibração e piloto, não para confirmação final.
- Família reservada: avaliação com 50 tarefas por família segundo a emenda relatada; preservar isolamento das tarefas externas. E90: menor número de demonstrações até 90% em marcos fixos até 64; se não atinge, 128 é penalização convencional, não medição real de 128. Reportar curvas e taxa de famílias efetivamente dominadas.
- Intervalos de confiança por reamostragem pareada das sementes; não ajustar hiperparâmetros olhando a avaliação externa final. Preservar as regras de decisão e o limite de custo proporcional da H1; emendas são obrigatórias antes das comparações formais.
- DAgger fornece ações corrigidas pelo professor em novos estados: comparar os aprendizes com a mesma política de acesso a tentativas, demonstrações e orçamento de consultas, e contabilizar esses dados extras.
- Medir tempo de ponta a ponta (agir, treinar, buscas, verificações, avaliações), número de experiências/passos/consultas, RAM, pico de VRAM e configuração do hardware.
- Referência com memória consultável continua controle necessário antes de alegar benefício específico da formação de abstrações; caso contrário, podemos estar medindo apenas a vantagem de recuperar experiências.
- A avaliação final deve ficar isolada do processo de calibração e de quem desenvolve a arquitetura, com seeds/dados externos adequadamente separados.

## 7. Decisão pendente: orçamento por execução

Diagnóstico: a referência precisa de aproximadamente 14.000 experiências; estima-se 30–40 minutos para o treino e cerca de 22 minutos para avaliação de poucos exemplos, totalizando 52–62 minutos antes de possíveis variações e sobrecargas. O limite anterior de 60 minutos deixa pouca margem e pode ser ultrapassado.

Recomendação para aprovação do usuário: opção A, subir para até 90 minutos por execução completa, igualmente para todos os aprendizes, mantendo medições de custo e limite rígido de parada. Isso preserva melhor o desenho de avaliação do que encurtar a etapa de poucos exemplos com uma regra dependente de desempenho. Essa é uma recomendação; não registrar como decisão já aprovada sem manifestação do usuário.

Atenção: aumentar o teto de tempo não obriga cada aprendiz a consumir o mesmo tempo nem autoriza comparar arquiteturas com orçamento informacional desigual. Para H1, preservar simultaneamente as medidas de eficiência amostral e computacional. Se 90 min não bastarem, parar, documentar e reavaliar o protocolo antes da comparação formal.

Não escolher 0,75 contra 0,90 antes de receber os três resultados pendentes. Um teste completo piloto com limite e telemetria deve verificar a duração real. Medir estabilidade por semente, não apenas a média.

## 8. Próximos passos recomendados (em ordem)

1. Receber os resultados concluídos da proporção 0,90 e fechar a calibração usando somente validação; não inferir resultados de execuções ainda abertas.
2. Commitar código, ambiente v2, protocolo, diagnósticos, documentação e relatos relevantes, cuidando para não versionar checkpoints pesados ou dados sensíveis sem intenção.
3. Se aprovado, documentar a emenda de tempo de 90 min e a alteração de 4.000 → ~14.000 experiências, com paridade entre aprendizes e manutenção de curvas de eficiência. Proteger scripts com timeout e checkpoint de resultados.
4. Fixar a configuração candidata; executar protocolo completo piloto com 3 sementes para verificar custo, estabilidade, sucesso no treino, transferência e readaptação. Não chamar isso de confirmação de H1.
5. Executar testes causais da relação de igualdade (permutar padrões, posições e IDs; verificar pares contrafactuais). Evitar usar avaliação externa final na calibração.
6. Implementar e avaliar a referência com memória consultável durante a ação.
7. Só então implementar o motor mínimo de abstrações, com a mesma interface, ações primitivas, experiências, consultas ao professor, versionamento do ambiente e orçamento comparável.
8. Conduzir comparação formal com ≥5 sementes por aprendiz, avaliação final isolada, ablações e custos completos.

## 9. Pesquisas futuras — não ampliar o escopo agora

Uma vez concluída a hipótese central, investigar a plasticidade em três escalas: pesos, abstrações e estrutura. Controles potenciais: replay seletivo, importância de parâmetros, atualizações seletivas, renovação de unidades, metaplasticidade e experiências ativas.

Outra hipótese posterior: acompanhar uma única instância ao longo de domínios diferentes e medir retenção, transferência e a tendência de diminuir experiências necessárias para aprender novas famílias. Não confundir domínio de aplicação com arquitetura de aprendizagem. Em especialidades críticas, exigir fontes, evidências externas e supervisão adequada.

Não implementar nesta fase: sistema multiagente por arquitetura, fusão de modelos, transferência entre instâncias, autoalterações estruturais sem avaliação, controlador de plasticidade complexo ou uma aplicação médica/financeira operacional. Não transformar analogias com o cérebro em requisitos prematuros.

## 10. Solicitação objetiva ao agente local

- Tratar este arquivo como contexto de decisão e hipóteses, não como autorização irrestrita de alterações.
- Conferir o estado real do repositório, commits, documentação, scripts, métricas e relatórios antes de afirmar qualquer resultado novo.
- Separar em toda comunicação: medido, interpretação, hipótese, pendência e proposta de decisão.
- Manter o foco no Plano 04 e na comparação com referências fortes; a primeira instância de aprendizado contínuo é a prioridade arquitetural.
- Não declarar H1 confirmada nem originalidade inédita antes de implementar o motor, confrontar trabalhos prévios e cumprir o protocolo.

**Pergunta central que permanece aberta:** uma arquitetura que forma, revisa e reutiliza abstrações explícitas consegue tornar uma inteligência progressivamente mais eficiente em aprender conhecimentos inéditos, com plasticidade controlada e custo competitivo?
