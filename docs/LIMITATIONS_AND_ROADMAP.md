# Limitations and roadmap

| Limitation | Mitigation |
| --- | --- |
| Hardware | Smaller or quantised models; rent hardware for non-sensitive work |
| Model intelligence | Treat output as a hypothesis; verify with tools and tests |
| Hallucinations | Retrieval, citations, verified-status rule, manual checks |
| Context limits | Chunking, targeted reads, set `num_ctx`, watch truncation warnings |
| Tool-calling errors | Strict validation, errors returned to the model, call cap, benchmark per model |
| Retrieval errors | Better notes, hybrid search, reranker, retrieval test set |
| Outdated research | Date notes and `MODELS.md`; review quarterly |
| Fine-tuning limits | Use RAG for facts; adapters and regression tests |
| Autonomy risk | Keep Tier 0 until sandboxing and approval exist |
| Prompt injection | Enforcement in code; verify answers |
| Data leakage | Local models, ignore rules, redaction; check `git status` |
| Model licensing | Read the licence of each model and quantisation |
| Deployment complexity | Start with Ollama and SQLite; add services only when measured need appears |
| Analyzer coverage | Seven Python patterns, no data flow; add Semgrep |

## Roadmap
1. **0.1 (this release):** local chat, skills, retrieval, static review, report drafts, read-only tools.
2. **0.2:** run against your hardware; real-model evaluation; interactive CLI; streaming.
3. **0.3:** Qdrant, reranker, PDF ingestion, Semgrep and dependency audit.
4. **0.4:** container sandbox, approval prompts, test execution, patch evaluation.
5. **0.5:** MCP client, OpenHands integration, vLLM provider.
6. **Later:** scoped Tier 2 requests; LoRA adapter if evaluation justifies it.
