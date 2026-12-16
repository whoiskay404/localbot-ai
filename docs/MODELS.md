# Model research

Snapshot: 16 December 2026. Models change monthly; re-check before downloading.

**Evidence labels:** **[V]** vendor-reported, **[I]** independent evaluation, **[C]** community or third-party page, **[R]** recommendation by this project, **[U]** unverified.

No model was run while preparing this repository. Nothing here is a measurement made by this project.

## Candidates

| | GLM-5.3 | Kimi K3 | DeepSeek-V4.1-Flash-1214 | Qwen3.8-27B | gpt-oss-120b |
| --- | --- | --- | --- | --- | --- |
| Developer | Z.ai | Moonshot AI | DeepSeek | Alibaba (Qwen) | OpenAI |
| Architecture | MoE | MoE, 16 of 896 experts plus 2 shared | MoE | Dense, vision-language | MoE |
| Parameters | 753B | 2.8T total, 104B active | 748B as listed for the GGUF build | 27B | 117B total, 5.1B active |
| Context | 1M (1,048,576 positions [C]) | 1,048,576 | 1M | 262,144 | about 131K |
| Licence | Custom `glm-5.3` licence | Custom Kimi K3 License | MIT | Apache 2.0 | Apache 2.0 |
| Local feasibility | Server cluster or very large memory | Cluster (about 1.4 TB reported [C]) | GGUF files of 233 to 515 GB [C] | 16 GB and up [C] | One 80 GB class GPU [V] |

The GLM-5.3 and Kimi K3 licence texts were **not reviewed**. Read them before any use beyond private experimentation.

**Newer releases.** Moonshot published Kimi K3.1 Pro weights in November 2026 ([report](https://technode.com/2026/11/05/moonshot-ai-releases-kimi-k3-1-pro-model-weights/)) [C]. Z.ai has a smaller GLM-5.3-Flash and Alibaba a much larger Qwen3.8-Max (2.4T total, 95B active). They were not evaluated here.

## Cybersecurity evaluation

### Independent: US NIST CAISI, 17 September 2026 [I]

Source: [CAISI assessment of GLM-5.3](https://www.nist.gov/news-events/news/2026/09/caisis-assessment-zais-glm-53-cyber-capabilities).

| Benchmark | GLM-5.3 | Best PRC model before it (mostly Kimi K3) | Best US model |
| --- | --- | --- | --- |
| SEC-Bench Pro | 40.4% | 27.3% | 90.2% |
| ExploitBench (best of 3) | 61.1% | 32.2% | 100.0% |
| ExploitGym, userspace | 9.4% | 2.6% | 44.4% |
| CAISI OSS-Fuzz (private) | 7.7% | 2.4% | 23.2% |

CAISI called GLM-5.3 the most cyber-capable open-weight model released at that date, about four months behind the US frontier. US models were tested with cyber safeguards disabled where applicable, so those figures are not what you get from a public API.

### Independent: Anthropic, 29 September 2026 [I]

[GLM-5.3 and the spread of advanced cyber capabilities](https://www.anthropic.com/research/glm-5-3-and-the-spread-of-advanced-cyber-capabilities) reports end-to-end exploits in 50 of 410 ExploitBench attempts, with Kimi K3 and an earlier DeepSeek-V4.1-Flash at or near zero. Anthropic is a competing model developer (and made the assistant used to draft this repository); weigh that accordingly.

### Vendor [V]

Z.ai reports CyberGym 84.5 (GLM-5.2: 77.2) and ExploitBench 54.4 (GLM-5.2: 24.4) on its [model card](https://huggingface.co/zai-org/GLM-5.3). These use different harnesses and scoring from CAISI's, so do not compare the two sets directly.

**What this means for code review:** these benchmarks measure finding and exploiting memory-safety bugs. They do not measure web, API or business-logic review. Build your own test set from your notes ([PERFORMANCE.md](PERFORMANCE.md)).

No cybersecurity evaluation was found for Qwen3.8-27B, gpt-oss-120b or the 1214 release of DeepSeek-V4.1-Flash.

## Per-model notes

### GLM-5.3
- **Coding and reasoning [V]:** same base model as GLM-5.2 with improvements from post-training; reasoning effort `low`, `high` or `max`.
- **Tools and agents [V]:** built for long agentic coding tasks; evaluated inside a coding-agent harness.
- **Serving [V]:** vLLM, SGLang, Transformers, KTransformers, Unsloth. FP8 weights; community GGUF quantisations exist [C].
- **Advantages:** strongest independent cyber results among the open-weight models listed.
- **Disadvantages:** far beyond consumer hardware; custom licence. Anthropic reports weak safeguards, so treat autonomy with particular care.
- **Best use [R]:** hard vulnerability analysis on rented or institutional hardware, or through a hosted API for non-sensitive work only.

### Kimi K3
- **Coding and reasoning [V]:** very large multimodal reasoning model with tool calls; reasoning content must be passed back in multi-turn tool use.
- **Serving [V]:** vLLM, SGLang, TokenSpeed; GGUF quantisations for llama.cpp.
- **Cyber [I]:** below GLM-5.3 in CAISI's results.
- **Advantages:** long context, strong general capability.
- **Disadvantages:** impractical to self-host; custom licence; superseded in part by K3.1 Pro.
- **Best use [R]:** hosted evaluation only.

### DeepSeek-V4.1-Flash-1214
- **Coding and agents [V]:** Terminal-Bench 4.1 61.1, up from 39.2 for the 1017 release; parallel tool calling. Coding benchmarks were run in the Claude Code harness.
- **Serving [C]:** llama.cpp, vLLM, Unsloth quantisations from 1-bit to 16-bit. "Flash" does not mean small.
- **Advantages:** MIT licence, 1M context.
- **Disadvantages:** large memory requirement; no independent evaluation of this release found.
- **Best use [R]:** coding and agent work on a high-memory server.

### Qwen3.8-27B
- **Coding and reasoning [V]:** Terminal Bench 2.1 73.0, SWE-bench Pro 61.7, LiveCodeBench v6 90.3 ([listing](https://lmstudio.ai/models/qwen3.8)). Thinking can be disabled or set to `low`, `medium`, `xhigh`.
- **Tools [V]:** tool use and vision.
- **Serving [C]:** GGUF and MLX.
- **Advantages:** runs on a single consumer GPU or a well-equipped laptop; Apache 2.0.
- **Disadvantages:** smaller than the others; no published cyber evaluation found; quantisation lowers quality by an amount you should measure.
- **Best use [R]:** default local model for this project.

### gpt-oss-120b (and gpt-oss-20b)
- **Coding and reasoning [V]:** configurable reasoning effort, native function calling.
- **Serving [V]:** Transformers, vLLM, Ollama, llama.cpp; ships with MXFP4 quantisation. The 20b model targets 16 GB machines.
- **Advantages:** Apache 2.0, mature tooling.
- **Disadvantages:** released August 2025, so older than the rest; text only.
- **Best use [R]:** permissively licensed alternative and fast small model.

## Recommendations [R]

| Need | Choice | Why |
| --- | --- | --- |
| Best overall reasoning | GLM-5.3, if you can host it | Best independent cyber evidence here; general reasoning rank is not established by it |
| Best coding | GLM-5.3 | Vendor claim only; DeepSeek 1214 is a close alternative to test |
| Best local model | Qwen3.8-27B | Realistic hardware, permissive licence |
| Best for cybersecurity research | GLM-5.3 | NIST CAISI and Anthropic results |
| Best small, fast model | gpt-oss-20b | Small footprint, adjustable reasoning |
| Best tool calling | Not established | No comparable independent test found; measure with `scripts/benchmark.py` |

## Routing

`config/models.yaml` routes by skill name. Start with one model. Add a second only when your evaluation shows a gain, because swapping models in memory costs time. Sending private notes or client code to a hosted frontier model is a separate decision; the provider refuses non-loopback hosts unless you override it.

## Do uncensored or abliterated models know more?

No. Removing refusals changes **whether** a model answers, not what it knows. Anthropic's study above found that the modification which removed refusals left general science and cyber benchmark scores nearly unchanged [I]. Fewer refusals is not better reasoning or accuracy, and a model that answers everything may also be more willing to state things it cannot support. Edited weights from unknown uploaders add supply-chain risk and licence questions. [R] Use official weights, state your authorisation and context clearly, and spend effort on retrieval and verification.

Term definitions are in [GLOSSARY.md](GLOSSARY.md).
