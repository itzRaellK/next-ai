# Registro de decisões

## 001 — Desenvolver e treinar o modelo do zero

Data: 20/10/2026. Estado: confirmado pelo usuário.

O projeto seguirá com desenvolvimento e treinamento do zero. Fine-tuning de um modelo previamente treinado foi discutido, mas não é o caminho escolhido para o início do projeto.

O objetivo combina construir um assistente para o escritório e investigar o funcionamento de modelos, incluindo a possibilidade de uma arquitetura própria.

> O treino do zero continua valendo; o objetivo foi redefinido pela decisão 022.

Consequência: será necessário investigar tanto o aprendizado da linguagem quanto o aprendizado dos fatos. A capacidade de um assistente pronto não deve ser pressuposta no primeiro experimento.

## 002 — Conhecimento inicial centrado no escritório

Data: 20/10/2026. Estado: confirmado pelo usuário.

O assistente deverá trabalhar com informações objetivas sobre clientes, tipos de processos, pessoas, setores, cargos, salários e outros fatos da organização.

Consequência: recuperação de fatos, listas, contagens, relações e cálculos precisam ser tratados como capacidades distintas na avaliação.

> Substituída pela decisão 022: o escritório deixou de ser o objetivo e ficou como possível aplicação futura.

## 003 — Começar pela documentação em docs

Data: 20/10/2026. Estado: confirmado pelo usuário.

Registrar a visão e as decisões antes de iniciar a implementação. Esta etapa cria a documentação inicial do projeto.

## 004 — Priorizar um modelo funcional, leve e robusto

Data: 20/10/2026. Estado: confirmado pelo usuário.

O objetivo é construir um LLM que funcione e seja o mais leve e robusto possível para ajudar o escritório, mantendo o desenvolvimento e treinamento do zero.

Consequência: cada configuração deverá ser avaliada pela correção das respostas, pelo comportamento diante de variações e informações insuficientes, e pelo consumo de memória e tempo de execução. Reduzir a quantidade de parâmetros, isoladamente, não comprova uma melhoria.

As metas numéricas serão definidas após o levantamento do hardware e a escolha da primeira tarefa. A arquitetura permanece em aberto.

## 005 — Centralizar skills e guidelines em docs/guidelines

Data: 20/10/2026. Estado: confirmado pelo usuário.

Manter em `docs/guidelines` as skills utilizadas pelos agentes do projeto, incluindo Codex, Claude e Gemini. Uma das skills deverá orientar a manutenção da documentação nos destinos corretos, além do histórico em `docs/context`.

Consequência: usar uma fonte compartilhada de instruções e separar documentação de referência, planos, incidentes, contexto e guidelines. Os pontos de entrada dos agentes devem apontar para essa fonte.

## 006 — Desenvolvimento assistido com planos de ataque por etapa

Data: 20/10/2026. Estado: confirmado pelo usuário.

Atualização: a decisão 014 substitui a exigência de acompanhamento manual e o limite de um passo por resposta. Permanecem a pasta de planos e os checks por evidência. O texto abaixo preserva o acordo original.

Conduzir o desenvolvimento com participação do usuário e orientação de no máximo um passo por resposta. Cada etapa terá um plano de ataque em `docs/attack-plans`, diretamente dentro de `docs`, separado de `docs/plans`.

Cada plano deverá explicar o objetivo, o motivo de cada passo, as ações necessárias e os critérios para conclusão. Os checks serão marcados pelo usuário, salvo solicitação em contrário. O plano poderá descrever o caminho completo; a execução seguirá um passo de cada vez.

Consequência: manter o passo atual explícito e usar o contexto mensal para resumir avanços e apontar para o plano ativo. A pasta `docs/plans` continua destinada às propostas e referências técnicas já existentes.

## 007 — Autorizar o agente a atualizar checks concluídos

Data: 20/10/2026. Estado: confirmado pelo usuário.

O agente também poderá marcar os checks dos planos de ataque quando houver evidência de que o passo foi concluído, sem solicitar nova autorização. O usuário continua podendo atualizá-los diretamente.

Esta decisão atualiza a regra de marcação dos checks da decisão 006. Permanece a orientação de no máximo um passo por resposta, sem antecipar a execução dos passos seguintes.

## 008 — Configuração técnica inicial para o PC do trabalho

Data: 20/10/2026. Estado: seleção técnica inicial implementada e validada no encerramento do plano de ambiente.

Usar Windows 11 Pro nativo, Python 3.11.9 de 64 bits e PyTorch 2.12.1 com CUDA 13.0 (`cu130`) como configuração inicial. O usuário confirmou a execução desse Python e forneceu a consulta ao driver NVIDIA; a disponibilidade do pacote foi conferida nas fontes oficiais, registradas em [ambiente-local.md](plans/ambiente-local.md).

A seleção aproveita ferramentas existentes e fixa uma referência reproduzível. A versão é uma escolha inicial de trabalho; não constitui garantia de desempenho ou de operação na GPU antes dos testes previstos. A arquitetura e as tecnologias adicionais continuam em aberto.

Atualização de implementação em 20/10/2026: a instalação, o cálculo em CUDA, a integração com NumPy e um ciclo de aprendizado de um peso foram confirmados. O [plano 01](arquivo/01-prepare-environment.md) foi encerrado; as dependências foram registradas em [requirements.txt](../requirements.txt) e a consistência verificada por `pip check`. Isso valida o ambiente inicial, sem estabelecer desempenho ou qualidade de uma LLM.

## 009 — Listar responsáveis com suas unidades

Data: 20/10/2026. Estado: confirmado pelo usuário.

Quando uma atividade tiver mais de um responsável e a pergunta não especificar unidade, responder com todos os responsáveis conhecidos e suas unidades. O usuário escolheu essa opção após identificar atividades compartilhadas na base fictícia.

Uma pergunta com unidade explícita deve considerar essa restrição. A geração de exemplos deve acompanhar a fonte atual: após a ampliação, solicitar documentos está associado a Ana Clara da Silva em Almenara, Carla em Ipatinga e Jonas em Governador Valadares.

## 010 — Laboratório desktop para executar os testes

Data: 20/10/2026. Estado: interface desktop solicitada pelo usuário; Electron com Python adotado como implementação inicial, com validação manual pendente.

O usuário pediu uma UI independente do terminal e do chat, sugerindo Electron para executar os scripts Python. A primeira versão usa Electron 44.9.1 com HTML, CSS e JavaScript, acionando o Python da `.venv` e recebendo a saída em tempo real.

Consequência: os testes passam a ter botões, estado, saída e controle de interrupção. As rotinas continuam nos scripts existentes; abrir o painel não inicia aprendizado. O [plano 03](arquivo/03-desktop-lab.md) trata da interface, enquanto o [plano 02](arquivo/02-first-language-model.md) mantém pendente a revisão dos exemplos e o desenvolvimento do modelo. O custo de memória da UI ainda precisa ser medido.

## 011 — Cubo 3D como presença visual do assistente

Data: 20/10/2026. Estado: direção visual solicitada explicitamente pelo usuário; primeira implementação aguardando avaliação.

O usuário esclareceu que deseja um cubo negro translúcido em 3D, com rotação e emissão de luz durante treinamentos e respostas, e texto apresentado em balões inspirados em HQ. Essa orientação substitui o painel de cartões como tela principal da decisão 010; o laboratório e seus scripts continuam acessíveis em um painel secundário.

A implementação inicial usa CSS 3D no Electron, sem novas dependências. Estados dos processos controlam luz e movimento. Falas de exemplo exercitam a apresentação e são identificadas como respostas cadastradas; a LLM ainda não foi implementada. A aprovação da aparência final e a medição de recursos continuam pendentes no [plano 03](arquivo/03-desktop-lab.md).

## 012 — Manter o cubo e usar uma barra de janela própria

Data: 20/10/2026. Estado: confirmado pelo usuário; barra implementada e verificada automaticamente, uso manual pendente.

O usuário aprovou manter o visual do cubo por enquanto e pediu uma moldura superior própria, incluindo fechar, maximizar e minimizar. Isso confirma a direção visual da decisão 011 para a etapa atual, sem congelar futuros ajustes.

A janela usa controles desenhados no aplicativo e encaminha suas ações ao processo principal do Electron. O painel de laboratório mantém esses controles acessíveis. A implementação de treinamento continua separada; o usuário também pediu compreender seu funcionamento, registrado no [protocolo do primeiro experimento](arquivo/primeiro-experimento.md).

## 013 — Representação inicial por bytes UTF-8

Data: 20/10/2026. Estado: escolha técnica inicial implementada após autorização do usuário para iniciar o desenvolvimento das redes; observação pela interface pendente.

Adotado um tokenizador fixo de bytes UTF-8, com 256 valores de byte e três marcadores especiais (PAD/BOS/EOS), totalizando 259 IDs. A representação é reversível para texto Unicode válido e não aprende vocabulário sobre treino, validação ou teste. O usuário não escolheu explicitamente essa técnica; é uma implementação inicial reversível para demonstrar a entrada numérica da futura rede.

A escolha favorece implementação pequena, ausência de caracteres desconhecidos e nenhuma dependência adicional. Pode alongar sequências, especialmente com acentos e outros caracteres multibyte. O orçamento de contexto e a arquitetura deverão considerar esse custo. Não foi medida superioridade sobre outras tokenizações.

Consequência: o passo ativo é o 3 do [plano 02](arquivo/02-first-language-model.md), com **Texto em números** no laboratório. A revisão editorial dos dados do passo 2 continua pendente antes de treinar; não foi tratada como aprovação do usuário. O tokenizador não contém pesos, não aprende fatos e não define a arquitetura da rede.

Atualização pela decisão 014: a observação manual da demonstração é opcional. O passo 3 foi marcado como tecnicamente concluído pelas verificações já registradas, sem atribuir essa observação ao usuário. A próxima entrega prevista é a rede de referência, ainda não implementada.

## 014 — Desenvolvimento direto, compreensão e pesquisa de arquitetura

Data: 20/10/2026. Estado: confirmado explicitamente pelo usuário.

O usuário revogou o acompanhamento de uma peça por resposta, a necessidade de executar cada passo e a intenção de escrever o código à mão. O trabalho futuro seguirá com planos objetivos por parte, implementação, verificação e progressão direta pelos agentes dentro do escopo autorizado. Essa decisão substitui a restrição de ritmo da decisão 006 e remove a observação manual como condição para concluir uma entrega tecnicamente verificada. Não transforma verificações não realizadas em checks concluídos.

O objetivo de compreensão permanece: entender a criação de uma LLM do zero, o que é cada componente, para que serve e por que é usado daquela forma. As explicações devem acompanhar o desenvolvimento, cobrindo decisões, alternativas, custos e limitações, sem se tornar bloqueios pedagógicos para continuar.

O usuário também confirmou uma direção concreta de pesquisa: com apoio de agentes como Codex e Claude, identificar problemas dos modelos, investigar suas causas e custos e pensar em soluções para experimentar uma arquitetura própria. Isso requer referência reproduzível, hipóteses e comparações; não há ainda uma arquitetura nova, um gargalo principal medido ou um ganho demonstrado.

A solicitação desta atualização é somente documental. Não autoriza nesta resposta implementar a rede, modificar a interface ou os dados, instalar dependências, executar testes ou iniciar treinamento. Nenhuma dessas ações foi realizada. A falta de observação manual da demonstração não constitui mais bloqueio; a revisão técnica do conteúdo dos dados e a definição do orçamento continuam necessárias antes de treinar.

## 015 — Linha de pesquisa: formação de abstrações

Data: 20/10/2026. Estado: direção confirmada pelo usuário para desenvolvimento; arquitetura e hipóteses permanecem propostas.

Após discussão sem as restrições do assistente do escritório, o usuário pediu documentar a proposta e uma estrutura inicial para começar a desenvolver. A linha central é investigar como unidades de pensamento podem surgir da experiência: um motor que propõe, testa, integra e revisa unidades com faces neural, estrutural e experimental, avaliado pela eficiência de aprender tarefas inéditas. A fundamentação está em [formacao-de-abstracoes.md](plans/formacao-de-abstracoes.md), e a execução, no [plano 04](attack-plans/04-formacao-de-abstracoes.md).

Consequência: o próximo desenvolvimento previsto é o ambiente sintético do plano 04. A relação com o [plano 02](arquivo/02-first-language-model.md) (assistente do escritório) aguarda definição do usuário. Nenhum código, treino ou medição foi realizado nesta atualização, e nenhum ganho foi demonstrado.

## 016 — Plano 02 pausado, plano 04 prioritário e orçamento experimental

Data: 20/10/2026. Estado: confirmado pelo usuário, com o limite de VRAM ajustado pelo agente à capacidade medida.

- **Plano 02 pausado** como desenvolvimento ativo. Código, dados e documentação do assistente do escritório ficam preservados para servir de aplicação real depois de resultados em ambientes controlados.
- **Plano 04 é a prioridade.** Primeira meta: demonstrar, de forma reproduzível, se a formação dinâmica de abstrações traz vantagens reais sobre unidades fixas.
- **Sem reaproveitar o tokenizador** do plano 02 no motor experimental inicial, para não introduzir estrutura previamente definida na comparação.
- **Orçamento por execução:** até 60 minutos (testes rápidos de 2 a 5 min, exploratórios de 10 a 20 min, completos até 60 min). O usuário aprovou até 5 GB de VRAM condicionado à capacidade real. `nvidia-smi` mostrou 6.144 MiB totais e 1.255 MiB já ocupados em repouso; o limite adotado é **4,5 GB** de pico por execução, para manter margem ao sistema.
- **Registro obrigatório por execução:** pico de memória, tempo, quantidade de exemplos ou experiências processadas, configuração, semente e resultados.
- **Falseabilidade:** o experimento precisa ser capaz de mostrar que a hipótese está errada. Desempenho, custo, generalização para tarefas inéditas e eficiência amostral entram juntos na comparação; maior precisão com custo muito maior não é vitória.
- **Avaliação externa preservada:** várias sementes e um conjunto de avaliações que o currículo adaptativo não pode usar.
- **Orientação aos agentes:** não expandir a arquitetura antes de comprovar o benefício do mecanismo central.

## 017 — Emendas ao protocolo do plano 04 e calibração da referência

Data: 20/10/2026. Estado: confirmado pelo usuário, a partir da revisão metodológica de um segundo agente. Registrado antes de qualquer comparação formal.

- **Semente 0 exploratória.** A primeira execução completa da referência fica preservada e não entra na decisão. O conjunto externo com `external_seed = 0` passa a ser **conjunto de desenvolvimento**, porque o agente que desenvolve já viu seus resultados.
- **Avaliação final isolada.** A comparação formal usa uma semente externa escolhida por um avaliador separado (o usuário ou o segundo agente), aplicada somente depois de congelar as configurações. O agente de desenvolvimento não executa nem consulta essa avaliação antes do congelamento.
- **H1 reformulada.** A comparação é entre abstrações **implícitas** (aprendidas nos pesos de uma rede, sem unidades reutilizáveis explícitas) e **explícitas** (unidades criadas, compostas, verificadas e reutilizadas). Tokens fixos não significam ausência de abstração.
- **Intervalo pareado** por semente, já que a mesma semente gera as mesmas tarefas de treino para todos os aprendizes.
- **50 tarefas externas por família.** Relatar à parte a fração de famílias que atingem E90 e as curvas completas. O valor 128 para quem não domina é uma convenção, não uma medida.
- **Paridade de informação.** Todos os aprendizes recebem a própria tentativa e a demonstração. Se um aprendiz usar as tentativas, a referência comparada precisa de uma variante que também as use.
- **Ações primitivas.** Toda unidade composta é executada como ações primitivas, cada uma consumindo um passo; a interface já impõe uma ação primitiva por chamada.
- **Controle intermediário** obrigatório antes da decisão: Transformer com memória consultável, sem formação explícita de unidades.
- **Diagnóstico de pares inéditos** (`new_pairing`): cada tipo trancado usa metade dos padrões de treino; o diagnóstico testa a outra metade. Separa "não aprendeu a relação" de "não sabe usar IDs nunca treinados". Não entra na regra de decisão.
- **Calibração da referência:** uma variável principal por experimento, decidida só pela validação, com custos registrados. O motor dinâmico não está autorizado nesta etapa.
- **Proposto, pendente:** enriquecer o ambiente com propriedades irrelevantes e condições que variem de forma independente.

## 018 — Versão 2 do ambiente: relações descobríveis

Data: 20/10/2026. Estado: confirmado pelo usuário, com a revisão do segundo agente.

Motivo: na versão 1, só 15% das situações de destrancar exigiam a relação "mesmo padrão"; nos outros 85%, havia uma única chave ou bastava o atalho "cada tipo usa uma metade dos padrões", criado pela emenda de metades da decisão 017. O ambiente não permitia distinguir a regra verdadeira de uma associação superficial.

- **Princípio:** uma inteligência não pode ser responsabilizada por não descobrir uma relação que suas experiências não permitem identificar de forma confiável. O ambiente não facilita a descoberta para o motor de abstrações nem a dificulta para a referência; nenhum aprendiz recebe a regra pronta.
- **Resultados da versão 1** (semente 0 exploratória e calibrações A, B e C) ficam preservados como exploratórios e não se misturam aos da versão 2.
- **Versão 2:** sem correlação entre tipo de recipiente e padrão; chaves erradas que competem com a certa tornam a igualdade necessária em pelo menos 50% das situações relevantes (investigar também 70%, sem transformar em regra universal); diversidade mantida, com tarefas em que a relação não importa.
- **Diagnóstico contrafactual:** mesmo recipiente, mesmas posições e mesmo objetivo; só muda qual chave é compatível, alternando a posição da correta. Em validação, serve ao desenvolvimento; o conjunto externo independente fica para a comparação final e não orienta ajustes.
- **Generalizações separadas:** combinações inéditas de padrões conhecidos e padrões nunca vistos são medidas à parte.
- **Revalidação antes de treinar:** solução, demonstrações corretas, ausência de vazamento da resposta e mesma informação para todos os aprendizes.
- Sequência: preservar B e C → versionar e corrigir o ambiente → validar distribuição e contrafactuais → recalibrar a referência → só então o motor de abstrações.

## 019 — Correções do professor e experimento DAgger

Data: 20/10/2026. Estado: DAgger e commit autorizados pelo usuário, com a revisão do segundo agente; motor de abstrações continua aguardando a validação da referência.

- **Nova informação do protocolo, igual para todos:** em cada experiência de treino ou adaptação, além da tentativa e da demonstração, o aprendiz recebe as **correções do professor**: para cada estado que visitou na própria tentativa, a ação do plano mínimo a partir daquele estado. Qualquer aprendiz futuro recebe exatamente a mesma informação; usá-la ou não é escolha do aprendiz. A avaliação não recebe correções.
- **DAgger como experimento isolado:** mesma arquitetura e mesmos hiperparâmetros da configuração candidata C (metade do lote recente); muda só o uso das correções, que entram na perda apenas nos tokens da ação corrigida.
- **Escolha de configuração com 3 sementes**, observando juntos o acerto autônomo e a generalização relacional (contrafactual e pares novos). Melhorar a execução não equivale a aprender a relação.
- **A condição mínima de 90% no treino permanece**, sem alteração por dificuldade.

## 020 — Cubo ao vivo em three.js

Data: 20/10/2026. Estado: direção confirmada pelo usuário; forma de exibir as informações a decidir após protótipo.

- A interface passa a ser **só o cubo**, em three.js, escuro translúcido com degradê lilás-rosa, e abre sozinha a cada teste ou treino para mostrar o progresso, com atraso de até 1 minuto. O usuário não precisa apertar nada.
- Instalação do three.js autorizada.
- Logs nas faces do cubo serão prototipados para o usuário ver; ele duvida da ideia, e a alternativa é um cubo limpo com uma linha discreta de texto. A escolha fica para depois do protótipo.
- O app só observa e não inicia treinos ao abrir. A animação é limitada nas execuções de comparação, e cada registro anota se o app estava aberto.
- **Escolha após o protótipo (20/10/2026):** o usuário avaliou que os logs nas faces ficaram ruins. As informações ficam **num painel ao lado do cubo**, e o cubo é **vidro translúcido, cerca de 70% opaco**, não transparente.
- Substitui, como forma principal de acompanhamento, a interface com painel e balões da decisão 011; o código anterior fica no histórico do Git. Plano no [plano 05](attack-plans/05-cubo-ao-vivo.md), implementado depois do experimento DAgger.

## 021 — Desenvolvimento passa para o PC de casa

Data: 20/10/2026. Estado: confirmado pelo usuário.

- Daqui em diante, desenvolvimento, testes e treinos rodam só no **PC de casa**: Ryzen 5 3600, 32 GB de RAM e Radeon RX 7600 de 8 GB, sem CUDA. Tudo o que foi registrado até o checkpoint `62b30c3` rodou no PC do trabalho (RTX 3050) e continua válido como histórico daquela máquina.
- Pilha adotada pelo agente, reversível: Python 3.12 e PyTorch 2.9.1 com ROCm 7.2.1, pacotes oficiais da AMD. A RX 7600 funciona, embora fique fora da lista oficial. O código não muda, porque o ROCm usa o mesmo dispositivo `cuda` do PyTorch. Detalhes no [plano 06](attack-plans/06-ambiente-pc-de-casa.md) e em [ambiente-local.md](plans/ambiente-local.md).
- **Comparabilidade:** tempos de máquinas diferentes não se comparam. Cada registro anota a máquina (`machine`), e as comparações formais rodam todos os aprendizes no PC de casa. Os resultados de qualidade do PC do trabalho (acertos, contrafactual etc.) servem de orientação; para entrar numa comparação, precisam ser repetidos aqui.
- O orçamento da decisão 016 (60 minutos e 4,5 GB de pico) continua valendo; a RX 7600 tem 8 GB, e uma eventual ampliação depende de decisão do usuário.

## 022 — Pesquisa primeiro: redefinição do objetivo e reorganização do repositório

Data: 21/10/2026. Estado: confirmado pelo usuário.

- O objetivo oficial passa a ser a **pesquisa de uma IA de aprendizado contínuo que forma abstrações** (plano 04), descrita na nova [visão do projeto](visao-do-projeto.md). O assistente do escritório deixa de ser o objetivo e fica como possível aplicação futura. Substitui a decisão 002 e a parte de objetivo da decisão 001; o treino do zero continua valendo.
- O código e os dados do assistente (dados fictícios, tokenizador por bytes da decisão 013, preparo dos dados e testes) saem da árvore e ficam na tag `arquivo/assistente-escritorio`. O plano 02 deixa de estar pausado e passa a encerrado.
- Os documentos de fases encerradas vão para [docs/arquivo/](arquivo/README.md); o material conceitual vai para `docs/estudo/`. Execução no [plano 07](attack-plans/07-reorganizacao-do-repositorio.md).

## 023 — Branch de pesquisa da Rede Morfogênica de Memória

Data: 22/10/2026. Estado: confirmado pelo usuário.

- Abre a branch `research/morphogenic-memory`, a partir de `13aab0c`, para investigar uma camada de memória auto-organizável (MMN) que liga episódios, regras, evidências e procedimentos e trabalha com o Transformer e o motor de abstrações. Arquitetura em [memoria-morfogenica.md](plans/memoria-morfogenica.md); execução no [plano 08](attack-plans/08-memoria-morfogenica.md).
- Princípio: não criar memórias para imitar categorias do cérebro; dar contratos às funções que o sistema já executa e deixar que as relações entre elas sejam criadas, verificadas e reorganizadas pelo aprendizado.
- O motor atual é preservado e reproduzível; o protocolo oficial do plano 04 não muda. A MMN é hipótese própria (M1 a M3) e não substitui a avaliação formal de H1.
- Desenvolvimento e testes podem rodar no PC do trabalho; comparações formais seguem a decisão 021.
- **Decidido pelo usuário em 22/10/2026:** executar o plano 08 do início ao fim, com as etapas 3 em diante como exceção registrada à regra de não expandir a arquitetura antes de comprovar o mecanismo central, sempre comparadas com a configuração A. Ao concluir, rodar os testes com no máximo 1 hora por execução (o limite de 60 minutos da decisão 016, sem a emenda de 90) e testar a configuração A.

## 024 — Encerramento experimental do plano 08

Data: 22/10/2026. Estado: confirmado pelo usuário. Branch `research/morphogenic-memory`, commits `d03cf86` e `550f84d`.

- O plano 08 está concluído como experimento, com resultados negativos para M1, M2 e M3 nas condições avaliadas. Isso não mostra que recuperação, reorganização ou procedimentos sejam inúteis em geral: as implementações testadas não cumpriram os critérios registrados, neste ambiente e com estas sementes. Ficam registrados, sem virar hipótese confirmada, o compromisso de D (readaptação melhor, retenção pior) e a retenção média maior de E.
- A configuração B fica como instrumentação de proveniência, linhagem e auditoria de regras, sem interferir nas decisões. C, D e E continuam disponíveis para reprodução (`--mmn`), desativados no comportamento padrão.
- Diagnóstico limitado das revisões que antecedem perdas de competência, com B, comparando execuções de retenção alta e baixa. Concluído no [relatório](plans/diagnostico-revisoes.md), sem correção.
- Nenhum mecanismo novo de memória antes de concluir o diagnóstico; a prioridade volta a ser comprovar ou refutar H1 no plano 04, com referência calibrada, controle com memória consultável, pelo menos 5 sementes e avaliação externa isolada. Exploratório e formal continuam separados.
- Push da branch de pesquisa autorizado depois de verificar os arquivos; sem merge automático na `main`.

## 025 — Retomada da avaliação de H1

Data: 22/10/2026. Estado: confirmado pelo usuário.

- O diagnóstico do plano 08 está aprovado. A **refutação por competição** fica registrada como questão arquitetural futura: uma regra não ser a escolha certa num momento não significa que seja falsa. É preciso distinguir pelo menos três casos: aplicada e falhou; válida, mas sem relevância para o objetivo; e deixou de valer porque o ambiente mudou. A correção fica adiada até a conclusão de H1, e a política de refutação não muda durante a avaliação.
- Autorizado implementar já o **controle com memória consultável**, usando só informação disponível ao aprendiz, com custos de armazenamento, recuperação e inferência medidos à parte.
- **Emenda ao protocolo, aprovada:** até 90 minutos por execução formal e até 16.000 experiências de treino, iguais para todos os aprendizes, com registro do consumo efetivo de experiências, demonstrações e correções. Substitui a proposta de emenda de 21/10/2026 e o limite de 1 hora reafirmado na decisão 023, apenas para a avaliação formal.
- Avaliação formal no **PC de casa** (decisão 021). Desenvolvimento, testes funcionais e diagnósticos podem rodar no PC do trabalho, sem misturar resultados. O usuário pediu, além disso, testes de direção no PC do trabalho nesta branch.
- Pelo menos 5 sementes pareadas. **Avaliador separado obrigatório:** outro agente, com acesso controlado ao protocolo, prepara e guarda o conjunto externo final (semente e tarefas) sem entregá-lo ao agente desenvolvedor antes do congelamento.
- Competidores: Transformer convencional, Transformer com memória consultável, e motor de abstrações isolado e acoplado. Configurações e critérios congelados antes da avaliação final.
- Sem novas arquiteturas de memória, crescimento estrutural ou controladores de plasticidade durante a avaliação de H1.

## 026 — Preparação de H1 conforme o parecer do revisor

Data: 22/10/2026. Estado: orientação do revisor ([parecer](plans/parecer-revisor-2026-10-22.md)), encaminhada pelo usuário e adotada como plano de trabalho.

- Autorizado o **benchmark completo de desenvolvimento no PC de casa**; a avaliação externa definitiva ainda não.
- **Orçamento:** mantém 90 min. Se a memória consultável passar disso, primeiro otimizações que preservem exatamente o comportamento; depois, se preciso, 1 vizinho, escolhido só pela validação; senão, registrar "orçamento excedido" e não declarar H1 completa. Sem paralelismo para reduzir tempo aparente.
- **Validade da referência:** o mínimo de 0,90 continua. Verificar a robustez em várias sementes de desenvolvimento antes de congelar, de preferência com margem. Se falhar no externo, H1 é **inválida**, sem recalibrar, trocar sementes ou repetir.
- **16.000 experiências como teto**, com o treino fixado e sem parada antecipada nesta rodada. Curvas, consumo, E90, tempo e processamento registrados.
- **Supervisão** registrada e analisada separadamente (episódios, passos, demonstrações, correções e tokens supervisionados), sem mudar a regra de H1.
- Reconhecida a **vantagem de desenho** do motor: a conclusão vale só para o ambiente v2, suas primitivas e distribuições. A linguagem de abstrações fica congelada para H1.
- **Avaliador separado** conforme a seção 7 do parecer. O registro do congelamento distingue o commit do código do commit da documentação.
- Nenhum mecanismo novo na arquitetura nesta etapa.

## 027 — Linha única de pesquisa na branch `research/ponte-neural`

Data: 23/10/2026. Estado: confirmado pelo usuário.

- As branches de pesquisa foram consolidadas na `research/ponte-neural`, com a estrutura dela. Ela já continha a `research/mundo-v3` inteira e a `research/morphogenic-memory` até `94486cf`; o único commit que faltava (`a46de7b`, roteiro do PC de casa) entrou por merge, sem conflitos.
- Depois de conferir que todos os commits estavam contidos, as branches `research/morphogenic-memory` e `research/mundo-v3` foram excluídas, no GitHub e no local. O histórico delas continua no da `ponte-neural`.
- A `main` continua separada e sem merge: guarda o teste de nível 2 com o mundo v3 de etiquetas, cuja numeração de decisões (023 e 024) difere desta linha.
- Daqui em diante, a avaliação formal de H1 e os planos 08 a 10 seguem nesta branch. As menções a branches nos planos são históricas.

## 028 — Congelamento e regras da avaliação formal de H1

Data: 23/10/2026. Estado: confirmado pelo usuário ("fechar os pontos"), antes de qualquer avaliação externa. A avaliação ainda **não** foi autorizada a rodar.

- **Código congelado:** tag `h1-congelado`, commit `d117206`. O único ajuste foi o detector de alterações, que agora só considera o código. O commit seguinte só traz documentação. Verificado antes de congelar: o mundo v2 do código atual é idêntico ao do ensaio (símbolos, vocabulário, famílias, objetos, objetivos e soluções), e o motor isolado e o acoplado reproduzem exatamente os registros do bench feito com o código do ensaio (`ee5db6a`). O código da ponte neural (plano 10) não muda o comportamento padrão dos aprendizes.
- **Comparação principal:** motor isolado × Transformer. O acoplado e as comparações contra a memória consultável são secundárias. Fixado antes de ver resultados, para não escolher depois a comparação mais favorável.
- **Controle abaixo de 0,90:** vale o contrato de `protocol.decide` (média das sementes). Se a comparação contra a memória consultável sair inválida, o resultado contra a referência é relatado, mas H1 não é declarada completa (decisão 017).
- **Orçamento da memória:** 2 vizinhos, congelados (84 min em casa, 56 a 64 min no trabalho). Execução formal em sequência, com o PC dedicado e o cubo fechado. Passou de 90 min: `orcamento excedido`, sem repetir nem trocar para 1 vizinho.
- **Avaliador separado:** segue o [roteiro](plans/avaliacao-formal-h1.md), que define a escolha e a guarda da semente, os comandos, a leitura do resultado e a publicação, inclusive de falhas.

## 029 — Encerramento do plano 10 e direção da rede associativa plástica

Data: 23/10/2026. Estado: confirmado pelo usuário, a partir da orientação do revisor. Só documentação; o código congelado de H1 não muda.

- **Plano 10 encerrado por enquanto**, sem ponte v2. A PN1 (v0) ficou inconclusiva, e a PN2 (v1) foi refutada nas condições testadas. As conclusões se limitam às configurações e à semente avaliadas e não constituem restrição arquitetural geral.
- **Princípio adotado como orientação:** rede neural, motor e memória colaboram no aprendizado, sem que um mecanismo substitua as competências do outro.
- **Direção registrada, para depois de H1** ([rede-associativa-plastica.md](plans/rede-associativa-plastica.md)): (1) memória corrigindo o motor, com a ressalva de que a proveniência sozinha não classifica regra inválida, não prioritária ou mudança do ambiente; (2) rede propondo, motor verificando; (3) motor ensinando a rede. A peça nova a investigar é uma rede associativa de pesos rápidos, com estado próprio, aprendendo em paralelo e fora do caminho de decisão no início.
- Os quatro tipos de memória não viram módulos neurais independentes nesta fase. Ordem: H1 formal primeiro.

## Propostas aguardando definição

- A emenda ao protocolo de 21/10/2026 (90 min e 16.000 experiências) foi aprovada na decisão 025.

As três propostas iniciais da fase do escritório (dados fictícios, referência conhecida e orçamento após levantar o hardware) foram absorvidas pelo plano 04 e pelas decisões 016 a 021, e saíram desta lista em 21/10/2026.
