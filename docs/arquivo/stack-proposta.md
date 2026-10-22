# Stack proposta

Data: 20/10/2026. Estado: Python, PyTorch e NumPy validados; tokenização inicial por bytes implementada; interface Electron com HTML, CSS e JavaScript implementada. As demais tecnologias desta página são possibilidades, não adoções confirmadas.

As versões efetivamente instaladas estão em [ambiente-local.md](../plans/ambiente-local.md) e [requirements.txt](../../requirements.txt). Este documento mantém as possibilidades de evolução da stack; a arquitetura do modelo ainda será definida.

Consulte também a [visão do projeto](visao-assistente-escritorio.md) e o [registro de decisões](../decisoes.md).

## Núcleo do primeiro experimento

Python e PyTorch formam o núcleo escolhido para implementar a rede, o treinamento, a avaliação e a geração de respostas. O ambiente está validado; essas rotinas de modelo de linguagem ainda não foram implementadas. A combinação permite definir uma rede própria e treinar seus pesos do zero.

| Componente | Proposta | Finalidade |
|---|---|---|
| Linguagem | Python | Preparar dados, implementar a arquitetura e executar experimentos |
| Framework de treinamento | PyTorch | Operações com tensores, diferenciação automática, camadas e otimização |
| Representação de texto | Tokenizador fixo UTF-8 por bytes, já implementado; subpalavras permanecem como alternativa a avaliar | Converter texto em identificadores e reconstruir o texto |
| Dados e configurações | JSON/JSONL e ferramentas da biblioteca padrão | Manter fatos fictícios, exemplos, divisões de avaliação e configuração reproduzível |
| Avaliação | Rotinas próprias em Python | Medir fatos corretos, listas completas, contagens, informação ausente e robustez |
| Medição de desempenho | Temporizadores e ferramentas de profiling do PyTorch | Investigar tempo, memória e operações mais custosas |
| Ambiente | Ambiente virtual e dependências com versões registradas | Reproduzir a execução no hardware escolhido |

A tokenização é uma escolha experimental. Caracteres e bytes simplificam o início, mas podem produzir sequências longas. Um tokenizador de subpalavras pode ser treinado com nosso material sem carregar pesos de uma LLM existente.

O PyTorch fornece as operações matemáticas; a definição da arquitetura e do treinamento permanece sob controle do projeto. Desenvolver uma arquitetura própria não exige substituir o framework de treinamento.

## Papel das demais tecnologias

| Tecnologia | Papel possível | Momento proposto |
|---|---|---|
| TensorFlow | Alternativa ao PyTorch para construir e treinar redes | Escolher um framework principal; combinar os dois não é necessário para o experimento |
| FastAPI | Disponibilizar o modelo por uma API Python | Quando a geração local estiver validada e houver necessidade de integração |
| HTML/CSS/JavaScript e Electron | Interface desktop e controle dos processos Python | Implementados; TypeScript e API HTTP não foram adicionados |
| Java | Integrar serviços existentes do escritório | Se houver uma integração concreta que justifique essa linguagem |
| LangChain | Integrar modelos, ferramentas e componentes de agentes | Se a aplicação precisar dessas abstrações |
| LangGraph | Organizar fluxos com estado e múltiplas etapas | Se a aplicação exigir esse tipo de fluxo |
| C++ e kernels de GPU | Implementar operações especializadas ou um executor otimizado | Depois de identificar gargalos por medição |

LangChain e LangGraph atuam na aplicação que utiliza o modelo. A implementação da rede, a função de perda e o ajuste dos pesos pertencem à camada de treinamento.

## Como as partes podem se conectar

Atualmente, a janela Electron aciona scripts pelo Python da `.venv` e recebe estado e saída por comunicação entre processos. Há preparação de dados, teste do ambiente, consistência dos dados e inspeção do tokenizador. Ainda não há execução de treinamento ou geração por uma rede de linguagem.

Os agentes podem conduzir as execuções autorizadas e integrar novas rotinas ao laboratório, sem exigir comandos manuais do usuário. Um servidor HTTP é uma alternativa futura caso haja uma necessidade concreta; não faz parte da integração atual. As explicações deverão esclarecer a função de cada tecnologia e a razão de sua escolha.

## Hardware e otimização

O hardware do PC do trabalho e a configuração validada estão em [ambiente-local.md](../plans/ambiente-local.md). Usar essa referência para selecionar o orçamento dos experimentos, sem presumir que o ambiente de execução de um agente seja o mesmo computador.

O PyTorch oferece operações nativas otimizadas acessíveis pelo Python. A linguagem usada para coordenar o treinamento não determina, sozinha, o desempenho do modelo.

Quantização, compilação e execução fora do PyTorch poderão ser investigadas depois de termos uma referência de qualidade e desempenho. Cada mudança deverá preservar a qualidade medida.

Uma arquitetura própria pode exigir suporte adicional em ferramentas de inferência. Exportar os pesos para um formato não garante que outro executor implemente as operações e a geração necessárias.

## Referências

- [PyTorch: construção de redes com módulos](https://docs.pytorch.org/tutorials/beginner/basics/buildmodel_tutorial.html).
- [PyTorch: instalação conforme sistema e hardware](https://pytorch.org/get-started/locally/).
- [Hugging Face Tokenizers: treinamento de um tokenizador](https://huggingface.co/docs/tokenizers/quicktour).
- [TensorFlow: requisitos de instalação e suporte de GPU no Windows](https://www.tensorflow.org/install/pip).
- [LangChain: visão geral](https://docs.langchain.com/oss/python/langchain/overview).
- [LangGraph: referência e finalidade](https://reference.langchain.com/python/langgraph/overview).
- [FastAPI: documentação](https://fastapi.tiangolo.com/).
