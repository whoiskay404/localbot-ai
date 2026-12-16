# Glossary

| Term | Meaning |
| --- | --- |
| Open-weight model | The trained weights can be downloaded. Training data and code may not be available, and the licence may restrict use. |
| Open-source model | Weights plus enough code and data information to study, modify and rebuild it, under an open licence. Many "open" releases are only open-weight. |
| Base model | Pretrained to continue text; not yet shaped to follow instructions. |
| Instruction-tuned model | Trained further to follow instructions in a chat format. |
| Fine-tuned model | Any model given extra training on narrower data. |
| Reasoning model | Trained to produce intermediate reasoning before answering; slower, often better on multi-step problems. |
| Coding model | Trained or tuned with emphasis on code and software tasks. |
| MoE (mixture of experts) | Only some parameter blocks run for each token. Compute scales with active parameters; memory still scales with total parameters. |
| Dense model | All parameters run for every token. |
| Quantised model | Weights stored at lower precision to save memory, with some quality loss. |
| Uncensored model | Informal label for a model tuned or modified to refuse less. No standard definition. |
| Unrestricted model | Marketing or community label. Licence terms and law still apply. |
| Abliterated model | A model whose weights were edited to suppress refusal behaviour. |
| AI agent | A model that chooses actions, observes results and continues toward a goal. |
| Agent harness | The software around the model: prompts, tool execution, context management, limits and permissions. |
| Orchestrator | The component deciding which step runs next and keeping workflow state. |
| Tool calling / function calling | The model emits a structured request naming a function and arguments; the application decides whether to run it. The two terms are used interchangeably. |
| MCP (Model Context Protocol) | An open protocol for exposing tools and data to AI applications through a common interface. |
| Execution environment | Where tools actually run, such as a process, container or virtual machine. |
| Agent memory | Information carried across steps (state) or sessions (stored notes, history). |
| Human-in-the-loop | A person approves or corrects before the workflow continues. |
| Autonomous execution | Steps run without per-step approval, within set limits. |
| RAG | Retrieval-augmented generation: fetch relevant documents and give them to the model at answer time. |
| Embedding | A vector representing text meaning, used for similarity search. |
| Reranker | A model that reorders retrieved passages by relevance to the query. |
