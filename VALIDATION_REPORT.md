# Validation report

Date: 16 December 2026. Environment: Linux, Python 3.13.

## Checks run

| Check | Result |
| --- | --- |
| `pytest` | 36 passed |
| `ruff check .` | No issues |
| `mypy src` | No issues in 30 source files |
| `localbot eval` | Analyzer precision 1.00, recall 0.78 (2 expected misses); retrieval hit rate@3 1.00 (4 queries) |
| `localbot ingest`, `search`, `review` on the examples | Ran; review found 4 issues in the sample file |
| `localbot ask` with no model server | Stopped after 3 attempts with a clear error |
| Dataset validation | Shipped training and validation files pass |
| Relative Markdown links | All resolve |
| Clean install from the ZIP in a new virtual environment | Installed; 36 tests passed |

## Not verified
- **No real language model was run.** The Ollama provider was tested against a fake local server built from Ollama's API documentation.
- `scripts/benchmark.py` has not been run.
- `--dense` retrieval was tested with a stand-in embedding function only.
- Python 3.11 and 3.12, Windows and macOS were not tested.
- No training, sandbox, MCP, OpenHands, vLLM or Qdrant integration exists yet.
- The official Qwen3.8-27B model card was not retrieved; its figures come from a third-party listing of vendor results.
- GLM-5.3 and Kimi K3 licence texts were not reviewed.
- Ollama model tags in `config/models.yaml` were not confirmed by pulling them. A web usage limit stopped the last lookup.
- External links were not all re-checked at the end; [docs/SOURCES.md](docs/SOURCES.md) shows how each was obtained.
- The task brief received was cut off at section 15, item J ("Files cr..."). This report covers what that item most likely asked for.

## Files

```text
.env.example
.gitignore
CHANGELOG.md
CONTRIBUTING.md
LICENSE
README.md
SECURITY.md
VALIDATION_REPORT.md
config/agents.yaml
config/models.yaml
config/permissions.yaml
config/rag.yaml
config/scope.example.yaml
config/tools.yaml
datasets/README.md
datasets/evaluation/code_review.jsonl
datasets/evaluation/retrieval.jsonl
datasets/training/dpo_examples.jsonl
datasets/training/sft_examples.jsonl
datasets/validation/sft_examples.jsonl
docs/ARCHITECTURE.md
docs/GLOSSARY.md
docs/HARDWARE_REQUIREMENTS.md
docs/HARNESS.md
docs/IMPLEMENTATION_GUIDE.md
docs/KNOWLEDGE_AND_RAG.md
docs/LIMITATIONS_AND_ROADMAP.md
docs/MODELS.md
docs/PERFORMANCE.md
docs/SECURITY_ARCHITECTURE.md
docs/SOURCES.md
docs/TRAINING.md
examples/notes/bug-bounty/broken-object-level-authorization.md
examples/notes/bug-bounty/server-side-request-forgery.md
examples/notes/secure-development/file-upload.md
examples/notes/secure-development/sql-injection.md
examples/prompts.md
examples/vulnerable_app.py
knowledge/README.md
knowledge/bug-bounty/README.md
knowledge/code-review/README.md
knowledge/penetration-testing/README.md
knowledge/secure-development/README.md
knowledge/sources/README.md
knowledge/templates/research-note.md
knowledge/templates/vulnerability-report.md
pyproject.toml
requirements.txt
scripts/benchmark.py
scripts/ingest_knowledge.py
scripts/validate_dataset.py
skills/bug-bounty/SKILL.md
skills/code-review/SKILL.md
skills/penetration-testing/SKILL.md
skills/software-engineering/SKILL.md
src/localbot/__init__.py
src/localbot/agents/__init__.py
src/localbot/agents/skills.py
src/localbot/cli.py
src/localbot/evaluation/__init__.py
src/localbot/evaluation/datasets.py
src/localbot/evaluation/metrics.py
src/localbot/evaluation/runner.py
src/localbot/knowledge/__init__.py
src/localbot/knowledge/index.py
src/localbot/knowledge/notes.py
src/localbot/logging_setup.py
src/localbot/models/__init__.py
src/localbot/models/base.py
src/localbot/models/ollama.py
src/localbot/models/router.py
src/localbot/orchestrator/__init__.py
src/localbot/orchestrator/graph.py
src/localbot/reporting/__init__.py
src/localbot/reporting/findings.py
src/localbot/security/__init__.py
src/localbot/security/audit.py
src/localbot/security/permissions.py
src/localbot/security/redaction.py
src/localbot/security/scope.py
src/localbot/settings.py
src/localbot/tools/__init__.py
src/localbot/tools/analyzer.py
src/localbot/tools/gateway.py
src/localbot/tools/readonly.py
tests/conftest.py
tests/evaluation/test_runner.py
tests/integration/test_agent.py
tests/security/test_security.py
tests/unit/test_core.py
tests/unit/test_knowledge.py
```
