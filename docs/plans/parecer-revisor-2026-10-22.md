# Parecer do revisor — preparação para H1

Data: 22/10/2026. Documento do agente revisor, trazido pelo usuário em resposta ao [parecer do agente local](parecer-2026-10-22.md). Guardado como recebido. É orientação, não decisão; o que foi adotado está na decisão 026 de [decisoes.md](../decisoes.md).

**Projeto:** Formação de Abstrações\
**Base:** parecer técnico de 22/10/2026, Plano 04, Plano 08 e decisões 021–025.

## Avaliação geral

A infraestrutura experimental é suficiente para preparar a primeira avaliação formal de H1. O piloto do motor de abstrações é promissor, mas ainda não demonstra superioridade formal.

Recomendo preservar o protocolo, resolver os riscos de custo e validade, congelar as configurações e executar a avaliação independente.

## 1. Orçamento da memória consultável

**Decisão: manter o limite de 90 minutos por execução.**

Antes de qualquer alteração, executar um benchmark completo da referência com memória no PC de casa, usando dados de desenvolvimento e as 16.000 experiências previstas.

Registrar separadamente tempo de treinamento, recuperação, inferência, avaliação de poucos exemplos e adaptação.

Se a execução ultrapassar 90 minutos:

1. Investigar otimizações que preservem exatamente o comportamento do algoritmo.
2. Se necessário, testar a recuperação com um único vizinho em vez de dois, utilizando exclusivamente validação.
3. Congelar a configuração viável dentro do orçamento.

Não utilizar execução paralela para aparentar redução de custo. Comparações de tempo devem usar condições equivalentes de hardware e carga.

Se nenhuma configuração aceitável couber no orçamento, registrar **orçamento excedido**. Isso constitui um resultado de viabilidade computacional, não prova de inferioridade na aprendizagem. Não declarar a comparação completa de H1 válida sem resolver a exigência do controle com memória.

## 2. Referência abaixo de 90% na avaliação externa

**Decisão: preservar a regra de validade.**

A referência calibrada atingiu resultados de validação próximos ou superiores a 90%, mas existe risco de não atingir o limite no conjunto externo.

Antes do congelamento, verificar robustez em várias sementes de desenvolvimento e buscar uma configuração que supere o limiar com margem, se possível dentro do orçamento.

Caso a referência fique abaixo do mínimo no teste externo, registrar o resultado como **H1 inválida**, conforme o protocolo.

Não reduzir o limiar, trocar sementes, recalibrar usando a avaliação externa ou repetir avaliações até conseguir um resultado favorável.

Uma nova tentativa formal exigiria outro ciclo de desenvolvimento e um novo conjunto externo não utilizado anteriormente.

## 3. Orçamento como teto ou obrigação

**Decisão: teto computacional; protocolo de treinamento fixado.**

Manter as 16.000 experiências como orçamento máximo aprovado e preservar a sequência de treinamento registrada para esta rodada.

Não introduzir agora parada antecipada, pois isso alteraria o protocolo.

Registrar curvas de aprendizagem, experiências efetivamente consumidas, E90 das famílias inéditas, tempo e processamento.

Assim poderemos distinguir desempenho final de eficiência de aquisição de competências.

## 4. Contabilidade das correções do professor

**Decisão: registrar e analisar; não modificar automaticamente a regra de H1.**

Todos os aprendizes devem ter acesso ao mesmo tipo de supervisão e às mesmas regras de interação.

Registrar, separadamente:

- Episódios e passos executados.
- Demonstrações completas recebidas.
- Consultas e correções do professor.
- Tokens supervisionados.
- Custo computacional total.

O número diferente de correções pode ser consequência da própria competência do aprendiz: um agente que erra menos pode precisar de menos intervenções.

Portanto, contagens iguais não são necessariamente o melhor critério de justiça. Entretanto, diferenças de supervisão precisam aparecer nos resultados, pois podem influenciar a eficiência de aprendizagem.

## 5. Assimetria de desenvolvimento

**Decisão: reconhecer explicitamente a vantagem prévia de desenho do motor.**

O motor foi desenvolvido conhecendo as famílias e a estrutura do ambiente. A nova semente externa protege contra ajustes diretos aos exemplos finais, mas não elimina esse viés arquitetural.

Garantir oportunidade comparável de calibração na validação para as referências, sem acesso aos resultados externos.

Não interpretar uma vitória no ambiente v2 como demonstração de inteligência geral.

O resultado poderá sustentar uma conclusão restrita ao ambiente, às primitivas e às distribuições avaliadas.

## 6. Premissas da linguagem de abstrações

**Decisão: manter a linguagem atual congelada para H1.**

O motor utiliza primitivas relacionadas a objetos, atributos, igualdade e ações.

Essas escolhas favorecem problemas representáveis com essa linguagem. Não devemos escondê-las nem alterá-las durante a comparação formal.

Após H1, realizar um experimento independente com relações diferentes, começando por uma relação expressável por composição e avançando para relações que exigiriam novas primitivas.

Um mundo com ordenação (`maior que`) seria interessante, desde que as experiências ofereçam informações suficientes para descobrir a ordem.

O objetivo posterior será investigar se o aprendiz consegue desenvolver novos tipos de abstração, e não apenas novas regras utilizando igualdade.

## 7. Avaliador separado

**Decisão: avaliação externa efetivamente isolada.**

1. Congelar o commit do código, configurações, protocolo, orçamento, dependências e critérios de decisão.
2. Registrar as versões exatas utilizadas na comparação.
3. Entregar ao avaliador independente apenas os materiais necessários para executar e auditar o experimento.
4. O avaliador escolhe e mantém reservada a semente externa, sem fornecer resultados ao desenvolvedor antes do congelamento.
5. Executar os quatro aprendizes no PC de casa, usando sementes pareadas e condições equivalentes.
6. Preservar logs completos, estados, tempos e critérios de validade.
7. Aplicar a regra `protocol.decide` sem modificações.
8. Publicar os resultados, inclusive eventuais falhas ou avaliações inválidas.

Se uma avaliação externa for utilizada para recalibração, ela deixa de ser um teste independente para uma rodada posterior.

## 8. Verificações adicionais

Antes do congelamento, confirmar que a memória consultável:

- Não recupera demonstrações da própria avaliação.
- Não perde informações essenciais do episódio atual por truncamento de contexto.
- Não recebe vantagens ocultas de informação.
- Mantém custos de recuperação e treinamento contabilizados.
- Preserva o isolamento entre famílias após `snapshot` e `restore`.

Também esclarecer qual commit identifica exatamente o código avaliado e qual identifica apenas a atualização documental.

## Sequência de execução

1. Benchmark completo da referência com memória no PC de casa, utilizando somente dados de desenvolvimento.
2. Resolver o orçamento de 90 minutos e confirmar a robustez da referência convencional.
3. Congelar os quatro aprendizes, configurações e protocolo.
4. Transferir a avaliação externa para o avaliador separado.
5. Executar pelo menos cinco sementes pareadas no PC de casa.
6. Aplicar o protocolo e apresentar os resultados por família, aprendiz, semente e custo.
7. Concluir H1 como confirmada, refutada, inconclusiva ou inválida, exclusivamente conforme os critérios registrados.

## Orientação final

Não acrescentar novos mecanismos à arquitetura durante esta etapa.

Os resultados já justificam investigar seriamente a formação explícita de abstrações, mas não justificam concluir antecipadamente que o motor é superior a Transformers bem calibrados.

O resultado científico mais valioso será uma comparação independente que identifique claramente **onde, quanto e a que custo** a formação de abstrações melhora — ou não — o aprendizado de competências inéditas.

## Um detalhe que merece atenção

A configuração de DAgger com 90% de correções no lote produziu resultados de validação de 0,90, 0,93 e 0,95 nas três sementes. A primeira semente está exatamente no limiar: a condição de validade está muito próxima da variação natural de desempenho observada durante o treinamento. Dar prioridade a verificar essa estabilidade antes de comprometer 18–22 horas com as execuções formais.

O parecer do agente local cita `440e327` como estado do código e `b38f3ed` como o commit do parecer: o registro do congelamento deve deixar essa distinção explícita.

**Conclusão do revisor:** autoriza o benchmark completo de desenvolvimento no PC de casa, mas ainda não a avaliação externa definitiva.
