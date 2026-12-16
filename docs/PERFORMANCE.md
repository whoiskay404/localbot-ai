# Performance and evaluation

Optimise in this order: correct, verifiable, then fast. Never remove verification to gain speed.

## Levers

| Area | Guidance |
| --- | --- |
| Quantisation | Start near 4 or 5 bits; compare with a higher precision on your evaluation set |
| GPU acceleration, VRAM | Keep all layers on the GPU if possible; CPU offload is much slower |
| RAM | Needed for offload, the index and the OS; avoid swapping |
| Context window | Set `num_ctx` deliberately. Larger costs memory and time; too small truncates |
| KV cache | Grows with context and parallel requests; runtimes offer lower-precision cache options |
| Prompts | Keep stable text first so prefix caching can reuse it; keep skills concise |
| RAG, embeddings, reranking | Retrieve few, good chunks; rerank only the top candidates |
| Model routing | Small model for triage, larger for analysis, if measurements justify it |
| Parallel tools | Safe for independent read-only calls (planned; calls are sequential now) |
| Caching | Cache embeddings and unchanged ingestion (planned) |
| Batching, concurrency | vLLM for several users |
| Streaming | Improves perceived latency (planned) |
| Agent loop | Cap model calls, truncate tool output, stop when evidence is sufficient |

## What can be measured today

| Metric | How |
| --- | --- |
| Detection precision, recall, false positives | `localbot eval` (built-in checker only) |
| Retrieval hit rate and MRR | `localbot eval` |
| Latency, tokens per second, tool-call reliability | `python scripts/benchmark.py --model <tag>` (needs Ollama) |
| Memory | `ollama ps`, `nvidia-smi` or your OS monitor |
| Model accuracy, code correctness, patch quality | **Planned.** Needs a sandbox to run tests and a human rubric |

## Method
Fix the model tag, quantisation, `num_ctx`, temperature and hardware. Warm up, repeat, report median and worst case. Change one thing at a time.

For patch quality: a test fails before the patch, passes after, existing tests still pass, and a reviewer scores whether the root cause was removed.

## Current offline results
On the small shipped sets: precision 1.00, recall 0.78 (7 of 9; indirect SQL and path traversal are missed by design), retrieval hit rate at 3 of 1.00 on four queries. These are smoke tests of this code, not evidence about any model or real codebase.
