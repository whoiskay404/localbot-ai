# Architecture

```mermaid
flowchart TB
  U[Operator] --> CLI
  CLI --> SK[Skill loader]
  CLI --> G[LangGraph workflow]
  G --> R[Model router] --> M[(Ollama on loopback)]
  G --> K[Knowledge index] --> DB[(SQLite FTS5 and optional vectors)]
  G --> GW[Tool gateway]
  GW --> P[Permission policy]
  GW --> T[Read-only tools]
  GW --> AL[(Audit log)]
  N[Private Markdown notes] --> K
```

| Module | Responsibility | Replace it by |
| --- | --- | --- |
| `models/` | `ModelProvider` protocol, Ollama client, router | Adding a provider class (vLLM is planned) |
| `agents/` | Skill loading and selection | Editing `skills/*/SKILL.md` |
| `orchestrator/` | Retrieve, call model, run tools, finalise | Another graph or framework |
| `knowledge/` | Parse, chunk, index, search | A Qdrant backend with the same `search` result |
| `tools/` | Gateway, read-only tools, analyzer | Registering a `Tool` and listing it in the policy |
| `security/` | Permissions, scope, redaction, audit | |
| `reporting/` | Finding schema and Markdown drafts | |
| `evaluation/` | Metrics, offline runner, dataset validation | |

## Design decisions
- **Few dependencies.** LangGraph, Pydantic and PyYAML. The HTTP client and search index use the standard library.
- **Deny by default.** The model can only request; the gateway decides.
- **Hypotheses first.** A finding cannot be marked verified without a description of how it was proven.
- **Source checkout.** Configuration and skills are read from the repository, so install with `pip install -e .`.
