# Private knowledge and RAG

## Pipeline

```mermaid
flowchart LR
  A[Notes] --> B[Ingest] --> C[Parse] --> D[Clean and redact] --> E[Deduplicate] --> F[Metadata] --> G[Chunk] --> H[Embed] --> I[(Index)] --> J[Retrieve] --> K[Rerank] --> L[Model context] --> M[Cited answer]
```

| Stage | What happens | Status |
| --- | --- | --- |
| Notes | Markdown under `knowledge/` | Implemented |
| Ingest | Walk files; skip templates, READMEs and symlinks leaving the folder | Implemented |
| Parse | YAML front matter and headings; code fences respected | Implemented (Markdown only; PDF and HTML planned) |
| Clean and redact | Remove HTML comments, redact common secret patterns | Implemented |
| Deduplicate | Hash of normalised text | Implemented (exact duplicates only) |
| Metadata | Topic, confidence, category, line range | Implemented; other fields stay in the file |
| Chunk | By heading, long sections split at blank lines | Implemented |
| Embed | Ollama `/api/embed` with `--dense` | Implemented; not tested against a real embedding model |
| Index | SQLite FTS5, vectors stored as JSON | Implemented |
| Retrieve | BM25 keyword search, optionally fused with cosine similarity by reciprocal rank fusion | Implemented |
| Rerank | Cross-encoder over the top candidates | Planned |
| Context | Numbered `[K1]` blocks marked as untrusted | Implemented |
| Cited answer | Warns on invented or missing citations | Implemented. It checks numbers, not whether the note supports the claim. |

Metadata filtering by category exists in `KnowledgeIndex.search(category=...)` but is not exposed in the CLI.

## Options considered

Descriptions below are from general knowledge; only licences and versions were checked.

| Tool | Use it when | Licence |
| --- | --- | --- |
| SQLite FTS5 (current) | One user, thousands of chunks, exact terms matter | Public domain |
| [Qdrant](https://github.com/qdrant/qdrant) | Persistent hybrid search with rich filters. **Recommended next step.** | Apache 2.0 |
| [Chroma](https://github.com/chroma-core/chroma) | Simple embedded vector store | Apache 2.0 |
| [FAISS](https://github.com/facebookresearch/faiss) | A fast similarity library; you manage metadata and storage | MIT |
| [LlamaIndex](https://github.com/run-llama/llama_index) | Many document connectors and ready pipelines | MIT |
| LangChain retrieval | Already using LangChain components | MIT |
| [Open WebUI Knowledge](https://github.com/open-webui/open-webui) | A chat interface with document upload | Custom licence with branding conditions |

**Embeddings and rerankers [R]:** start with `bge-m3` for embeddings and test `bge-reranker-v2-m3` for reranking. Compare a Qwen embedding model on your own queries. Check each model card's licence. These choices were not benchmarked here.

**Keyword, semantic, hybrid.** Keyword search wins on identifiers (CVE numbers, header names, function names). Semantic search helps with paraphrases. Hybrid covers both.

## Precision and hallucination control
1. One topic per note; specific headings; include synonyms.
2. Keep `datasets/evaluation/retrieval.jsonl`-style queries for your own notes and track hit rate and MRR.
3. Retrieve few chunks. More context adds noise.
4. Require citations and open the cited lines before relying on them.
5. Record `confidence` and `source`; delete or correct stale notes.
6. Accept "no matching notes" as a result.

## Privacy
Notes are git-ignored by default and the index lives in `var/`, also ignored. Redaction is pattern based and will miss things, so never put live credentials or client personal data in notes. Delete `var/` to remove the index.
