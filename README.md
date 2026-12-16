# localbot-ai

A local, permission-gated AI assistant for offensive security research,bug Bounty, penetration testing secure code review and code writing 

**Status: early foundation (0.1.0).** The code paths below are tested offline, using scripted models and a stand-in for the Ollama server. It has **not yet been run against a real model**.

## Vision
A modular assistant that reasons over your own notes and code, shows its evidence, separates hypotheses from verified findings, and acts only within permissions enforced in code. Models, serving engines, databases and tools should be replaceable.

## Capabilities

| Implemented | Planned |
| --- | --- |
| Local model chat through Ollama | vLLM provider, streaming |
| Four specialist skills with automatic selection | MCP tools, OpenHands integration |
| Retrieval from private Markdown notes with citations | Qdrant, reranker, PDF ingestion |
| Python static security checks (7 rules) | Semgrep, dependency audit, data-flow |
| Structured findings and report drafts | Patch testing in a sandbox |
| Read-only tools behind a permission gateway | Approved Tier 1 and Tier 2 tools |
| Dataset validator, offline evaluation, benchmark script | Model-quality evaluation, fine-tuning |

## Architecture

```mermaid
flowchart LR
  U[You] --> C[CLI] --> W[LangGraph workflow]
  W --> S[Skill]
  W --> K[(Notes index)]
  W --> M[Local model]
  W --> G[Tool gateway] --> T[Read-only tools]
  G --> A[(Audit log)]
```

## Technology
Python 3.11+, LangGraph, Pydantic, PyYAML, SQLite FTS5, Ollama.

## Model strategy
Default: Qwen3.8-27B locally, with gpt-oss-20b as a small alternative. GLM-5.3 has the strongest independent cyber results among the open-weight models reviewed, but needs server hardware. Evidence and caveats: [docs/MODELS.md](docs/MODELS.md).

## Knowledge
Notes in `knowledge/` are parsed, redacted, chunked and indexed, then cited as `[K1]` with file and line. They are git-ignored by default. See [docs/KNOWLEDGE_AND_RAG.md](docs/KNOWLEDGE_AND_RAG.md).

## Skills
[Bug bounty](skills/bug-bounty/SKILL.md), [penetration testing](skills/penetration-testing/SKILL.md), [code review](skills/code-review/SKILL.md), [software engineering](skills/software-engineering/SKILL.md).

## Installation
```bash
git clone https://github.com/whoiskay404/localbot-ai.git
cd localbot-ai
python3 -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest
```

## Configuration
Copy `.env.example` to `.env`. Edit `config/models.yaml` to match `ollama list`. Limits are in `config/agents.yaml`, permissions in `config/permissions.yaml`, retrieval in `config/rag.yaml`.

## Usage
These work without a model:
```bash
localbot review examples/vulnerable_app.py
localbot ingest examples/notes
localbot search "ssrf cloud metadata"
localbot eval
```
This needs Ollama and a pulled model:
```bash
localbot ask "How do I check for IDOR using two accounts I own?" --skill bug-bounty
localbot ask "Review vulnerable_app.py" --skill code-review --workspace examples
```
More in [examples/prompts.md](examples/prompts.md) and the [implementation guide](docs/IMPLEMENTATION_GUIDE.md).

## Security model
Deny by default; only read-only tools exist; no shell; no network tools; non-local model hosts are refused unless you override it. Test only systems you are authorised to test. Details: [docs/SECURITY_ARCHITECTURE.md](docs/SECURITY_ARCHITECTURE.md).

## Documentation
[Architecture](docs/ARCHITECTURE.md) · [Harness](docs/HARNESS.md) · [Training](docs/TRAINING.md) · [Performance](docs/PERFORMANCE.md) · [Hardware](docs/HARDWARE_REQUIREMENTS.md) · [Limitations](docs/LIMITATIONS_AND_ROADMAP.md) · [Glossary](docs/GLOSSARY.md) · [Sources](docs/SOURCES.md) · [Validation report](VALIDATION_REPORT.md)

## Roadmap
Real-model evaluation, then better retrieval and analysis, then sandboxed execution. See [the roadmap](docs/LIMITATIONS_AND_ROADMAP.md).

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md). Report security issues as described in [SECURITY.md](SECURITY.md).

## License
[MIT](LICENSE), copyright Karabo Kosi. Models and third-party tools have their own licences.
