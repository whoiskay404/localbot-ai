# Agent harness and orchestration

Snapshot: 16 December 2026. Versions are the latest on the package index on that day; dates are each repository's latest commit. Feature descriptions are summaries from project documentation and prior knowledge, not tests by this project.

## Comparison

| Framework | Version | Last commit | Licence | Fit |
| --- | --- | --- | --- | --- |
| [LangGraph](https://github.com/langchain-ai/langgraph) | 1.3.3 | 15 Dec | MIT | Explicit state graph, checkpoints, interrupts. **Primary.** |
| [OpenHands Software Agent SDK](https://github.com/OpenHands/software-agent-sdk) | 1.71.1 | 16 Dec | MIT | Software-engineering agent with sandboxed workspaces. **Supplementary, planned.** |
| [Pydantic AI](https://github.com/pydantic/pydantic-ai) | 2.81.0 | 16 Dec | MIT | Typed single agents. Good lighter alternative. |
| [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) | 1.28.0 | 16 Dec | MIT | Successor to AutoGen. |
| [AutoGen](https://github.com/microsoft/autogen) | 0.7.5 | 12 Nov | MIT code, CC BY 4.0 docs | **In maintenance mode** per its README. Do not start new work on it. |
| [CrewAI](https://github.com/crewAIInc/crewAI) | 1.15.52 | 16 Dec | MIT | Role-based multi-agent teams; less direct control of each transition. |
| [Open Interpreter](https://github.com/openinterpreter/open-interpreter) | see repository | 14 Dec | Apache 2.0 | Now a terminal coding agent. It executes commands, so it is not a fit for a permission-gated gateway. |

## Decision

**LangGraph** is primary because every transition is code you can read and test, loops can be bounded, and it supports interrupts for approval. A hand-written loop would also work at this size; LangGraph is chosen for the planned approval and persistence features.

**OpenHands** suits multi-file implementation tasks. It runs commands, so integrate it only inside an isolated container with no host credentials, behind a Tier 1 approval.

**MCP** ([specification](https://github.com/modelcontextprotocol/modelcontextprotocol), [Python SDK](https://github.com/modelcontextprotocol/python-sdk)) is planned for external tools. An MCP server is third-party code: pin it, review it, and map each of its tools to a permission tier. Tool descriptions and outputs are untrusted.

**Serving:** [Ollama](https://github.com/ollama/ollama) (MIT) for one user. [vLLM](https://github.com/vllm-project/vllm) (Apache 2.0) when you need batching and concurrency on suitable GPUs. [llama.cpp](https://github.com/ggml-org/llama.cpp) (MIT) for fine control and CPU offload.

## Implemented workflow

```mermaid
flowchart LR
  A[retrieve notes] --> B[model]
  B -- tool calls, under limit --> C[tool gateway]
  C --> B
  B -- error, under limit --> B
  B -- answer or limit --> D[check citations]
```

## Capability status

| Capability | Status |
| --- | --- |
| Repository inspection, file analysis | Implemented (read-only tools) |
| Source-code review, static analysis | Implemented for a few Python rules |
| Knowledge retrieval, report drafting, skill loading | Implemented |
| Model routing | Implemented (static, by skill) |
| Tool discovery | Implemented for built-in tools (schemas filtered by policy); MCP planned |
| Workflow state, bounded retries, error recovery, execution logs | Implemented (in memory; JSONL audit) |
| Approval checkpoints | Gateway hook implemented; no interactive prompt yet because only Tier 0 tools exist |
| Task planning, persistent checkpoints, test execution | Planned |
