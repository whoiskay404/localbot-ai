# localbot-ai

# Local Security & Engineering AI Stack (`local-sec-ai`)

> **Disclaimer:** Use offensive security tooling, exploitation workflows, and penetration testing agents **strictly against systems you own or have explicit written authorization to test**, within defined rules of engagement and isolated/sandboxed environments.

A blueprint for building a **private, local-first AI system** for **Bug Bounty hunting**, **Penetration Testing**, **Code Review**, and **Code Writing**—covering model selection, uncensored/abliterated models, agent harnesses, custom skill training from your own notes, performance tuning without quality loss, and practical limitations.

---

## Table of Contents

1. [Core AI & Security-AI Glossary](#1-core-ai--security-ai-glossary)
2. [Best Models for Bug Bounty, Pentesting, Code Review & Coding](#2-best-models-for-bug-bounty-pentesting-code-review--coding)
3. [Top 5 Uncensored / Abliterated / Unrestricted Model Families](#3-top-5-uncensored--abliterated--unrestricted-model-families)
4. [Best Agent Harnesses for Tool Calling & Autonomous System Control](#4-best-agent-harnesses-for-tool-calling--autonomous-system-control)
5. [Training & Building Precise Skills from Your Own Notes](#5-training--building-precise-skills-from-your-own-notes)
6. [Performance Optimization Without Sacrificing Output Quality](#6-performance-optimization-without-sacrificing-output-quality)
7. [Current Limitations & How to Overcome Them](#7-current-limitations--how-to-overcome-them)
8. [Suggested Repository Structure](#8-suggested-repository-structure)

---

## 1. Core AI & Security-AI Glossary

* **LLM (Large Language Model):** A neural network trained on massive text and code corpora to predict tokens, reason over multi-step problems, write/review code, and emit structured tool calls.
* **Agent:** An LLM wrapped in a goal-driven control loop that observes state, plans steps, invokes tools (shell, browser, HTTP client, code search, scanners), reads tool outputs, and iterates until a task is complete or halted.
* **Harness:** The runtime infrastructure surrounding the LLM that manages the agent loop, tool schemas/execution, permissions/sandboxing, context window compaction, session persistence, and protocols such as **MCP (Model Context Protocol)**. While the *model* is the brain, the *harness* is the nervous system and hands.
* **Fine-Tuning (LoRA / QLoRA / DoRA):** Adapting a pre-trained model's weights on domain-specific examples (e.g., vulnerability writeups, secure/insecure code diffs, exploit reasoning traces) so it follows your preferred methodology and formats natively:
  * **LoRA (Low-Rank Adaptation):** Freezes base weights and trains small low-rank adapter matrices.
  * **QLoRA:** Loads base weights in 4-bit precision while training LoRA adapters, drastically cutting VRAM requirements.
  * **DoRA (Weight-Decomposed Low-Rank Adaptation):** Decomposes weights into magnitude and direction components for fine-grained adaptation.
* **RAG (Retrieval-Augmented Generation):** Indexing your private notes, methodologies, checklists, and writeups into a searchable store (vector/lexical/hybrid index) so the agent retrieves relevant chunks at query time instead of relying solely on parametric memory.
* **Unsloth** *(often misspelled "Unsolth")*: An open-source framework and local studio for fast, memory-efficient LLM fine-tuning and export (supporting LoRA/QLoRA/DoRA, GGUF export, and local workflows).
* **Uncensored vs. Abliterated vs. Unrestricted** *(note: "alliterated" is typically a typo for **abliterated**)*:
  * **Uncensored:** Broadly describes models trained or post-processed with minimal refusal training on sensitive or dual-use technical topics.
  * **Abliterated:** A surgical weight-editing technique that identifies the "refusal direction" in a model's activation space and orthogonalizes/removes it so the model stops triggering canned refusal responses—without necessarily retraining every capability from scratch.
  * **Unrestricted:** Models or local deployments free of external vendor API filters, content classifiers, or cloud rate limits, giving you full control over prompts, tools, and execution environments.

---

## 2. Best Models for Bug Bounty, Pentesting, Code Review & Coding

For **code review, patch/exploit analysis, tool calling, and multi-file engineering**, prioritize models with strong reasoning, structured JSON/tool-call adherence, and large context windows:

| Model / Family | Best For | Hardware / Deployment Notes | Key Strengths |
| :--- | :--- | :--- | :--- |
| **Qwen3-Coder (`30B`, `80B-A3B`, `480B-A35B`)** | Local coding, code review, agentic tool loops | `30B` fits ~18–24 GB unified/VRAM setups; `80B-A3B` suits multi-GPU / high-RAM workstations; `480B-A35B` is heavyweight/server scale | Dedicated coding checkpoints, strong repo comprehension, practical local scaling across sizes |
| **Qwen 3.6 / 3.8 (`27B` / `35B-A3B` MoE)** | Single-GPU / workstation balance of reasoning, coding & context | Strong fit for 24–32 GB VRAM GPUs or 64 GB+ unified memory | Good balance between intelligence, speed, and room for larger context windows |
| **GLM-5.2** | Long-horizon coding agents, complex repo tasks, terminal work | Large open-weights architecture; self-host on high-memory infra or run via endpoint | Strong long-horizon agentic coding and multi-step execution |
| **DeepSeek V4 / V4.1 Flash** | Deep reasoning, bug hunting logic, vulnerability analysis | Very large MoE architecture; best via high-memory server/endpoint if full weights exceed local VRAM | High reasoning depth and strong analytical problem solving |

> **Practical Rule:** Use a **reasoning/coding-strong model** for vulnerability hypotheses, threat modeling, and code review, and pair it with a **fast local model** for high-volume log parsing, recon summarization, or formatting.

---

## 3. Top 5 Uncensored / Abliterated / Unrestricted Model Families

When building a local security/red-team/bug-bounty lab, refusals on dual-use security concepts (e.g., payload crafting, auth bypass analysis, deserialization chains, or binary inspection) can stall workflows. Below are **five prominent uncensored / abliterated / unrestricted model families** to evaluate in your lab:

1. **Abliterated / Uncensored DeepSeek V4 Lineage (e.g., DeepSeek V4.1 Flash abliterated builds)**
   * **Why it stands out:** Combines strong reasoning capability with refusal removal.
   * **Watch-out:** Abliteration can slightly reduce general benchmark accuracy or affect strict tool-call formatting—always test tool reliability before automating loops.
2. **Uncensored / Abliterated GLM Lineage (e.g., GLM-5.3 Flash Uncensored / abliterated variants)**
   * **Why it stands out:** Strong agent-loop stability and multi-step instruction adherence with reduced refusal friction.
   * **Watch-out:** Check exact model license terms and verify quantized builds on your target hardware.
3. **Uncensored / Abliterated MiMo-V2.6 Family**
   * **Why it stands out:** Notable cyber/security reasoning and multimodal capability (useful when inspecting screenshots, architecture diagrams, or UI flows alongside logs/code).
   * **Watch-out:** Verify specific release variant and quantization quality.
4. **Abliterated / Security-Tuned Qwen3 / Qwen 3.8 Variants (e.g., Qwen3 abliterated builds & Qwen 3.8 local setups)**
   * **Why it stands out:** Qwen's strong coding and tool-use foundation makes abliterated/uncensored variants popular for local red-teaming, reverse engineering, and code auditing on consumer/prosumer hardware.
   * **Watch-out:** Compare an abliterated checkpoint side-by-side against a clean/lightly filtered base model on your actual tasks—sometimes clever system framing beats aggressive weight surgery.
5. **Abliterated Llama / Open-Weight Instruct Variants**
   * **Why it stands out:** Widely supported across inference engines, fine-tuning scripts, and custom abliteration recipes.
   * **Watch-out:** Older or smaller base weights may lag newer coding/reasoning models on complex multi-file bugs.

---

## 4. Best Agent Harnesses for Tool Calling & Autonomous System Control

A great model still needs a reliable **harness** to execute shell commands, edit files, call security tools, enforce boundaries, and maintain state.

### General Autonomous Coding & System Harnesses
* **OpenCode:** Terminal/IDE-friendly open-source coding agent supporting local model endpoints, LSP context, plan/build modes, and extensible tooling.
* **OpenHands:** Autonomous software/system agent harness capable of running inside isolated container environments for multi-step execution.
* **Goose:** Extensible open-source agent (CLI/desktop) supporting local models (such as Ollama) and **MCP (Model Context Protocol)** tool integrations.
* **Pi:** Lightweight, minimal terminal harness designed for custom extensions, lazy-loaded skills, and tight control over context and tool execution.

### Bug Bounty, Pentesting & Security-Oriented Harnesses / Tooling
* **PentAGI:** Self-hosted multi-agent platform with containerized security tooling for orchestrated reconnaissance and testing workflows.
* **Strix & Shannon:** Open-source security testing harnesses supporting source-aware/whitebox and application testing workflows with local/custom model backends.
* **HexStrike AI (via MCP):** Exposes security/recon/analysis tools over **MCP** so an agent harness can invoke structured security utilities cleanly.

### Recommended Architecture for Autonomous System & Bug Bounty Work
1. **Inference Server:** `llama.cpp` or `vLLM` (or `Ollama` for quick local iteration) serving an OpenAI-compatible API with explicit tool/function-calling support.
2. **Agent Harness:** OpenCode, Goose, or OpenHands connected to your local endpoint.
3. **Tool Layer (MCP + CLI):** Wrap approved recon, HTTP/API testing, static analysis (`semgrep`, `rg`, `git`), and test runners as explicit tools with strict arguments.
4. **Isolation Layer:** Run autonomous execution inside **Docker containers / VMs** with network allowlists, read-only mounts where possible, and human-in-the-loop approval for destructive or external actions.

---

## 5. Training & Building Precise Skills from Your Own Notes

Do **not** dump raw, messy notes straight into fine-tuning. Instead, use a **three-layer skill architecture**:

### Layer 1: Structured Knowledge Base + RAG (Fastest, Zero Retraining)
Turn your scattered bug bounty notes, methodology checklists, and past findings into clean, atomic Markdown files:
* `notes/methodology/idor-authz.md`
* `notes/methodology/ssrf-cloud-metadata.md`
* `notes/code-review/deserialization-patterns.md`
* `notes/false-positives/common-noise.md`

**How to make it precise:**
* Use consistent headings: **Trigger / Signal**, **How to Test**, **How to Verify Impact**, **False Positive Traps**, and **Remediation**.
* Chunk by section/heading rather than arbitrary character counts.
* Include exact commands, request/response patterns, and code snippets from your own wins.

### Layer 2: Skill Files & MCP Tools (Procedural Playbooks)
Give the agent explicit **Skills** (reusable markdown playbooks + helper scripts) that load only when relevant so your system prompt stays sharp:
* **Code Review Skill:** Checks auth boundaries, trust boundaries, input validation, crypto/session handling, and race conditions before suggesting refactors.
* **Bug Bounty Recon & Triage Skill:** Enforces scope checks, rate limits, deduplication, and proof-of-impact verification before marking a finding valid.

### Layer 3: Fine-Tuning with Unsloth (Style, Reasoning & Domain Calibration)
Use **Unsloth** when you want the model to *naturally think, structure outputs, and write code/PoCs* like your best work without repeating huge instructions every turn:

1. **Convert Notes into High-Signal Training Pairs (JSONL):**
   Create `train.jsonl` and `val.jsonl` using instruction/chat format (`system`, `user`, `assistant`). Good examples include:
   * *Code Review pairs:* Vulnerable/buggy snippet + diff context -> structured vulnerability analysis, exploitability condition, and minimal safe patch.
   * *Bug Bounty Triage / Hypothesis pairs:* Endpoint behavior, headers, auth flow, and notes -> prioritized attack hypotheses, test payloads, and proof-of-impact criteria.
   * *Tool-Calling pairs:* Goal + environment state -> exact tool call and argument reasoning.
2. **Train with QLoRA / LoRA in Unsloth:**
   * Start from a strong base or instruct checkpoint (matching chat templates strictly between training and inference).
   * Keep learning rates conservative (`1e-4` to `2e-4` for LoRA/QLoRA depending on rank and dataset size) and use a **validation split (`val.jsonl`)** to catch overfitting early.
3. **Export & Evaluate:**
   * Export merged weights or GGUF, then run a **fixed benchmark suite** of your real past bugs and code reviews against the base model to prove it actually improved.

---

## 6. Performance Optimization Without Sacrificing Output Quality

Speeding up local AI often ruins quality if you cut corners blindly. Follow this order:

1. **Prioritize Model Size & Architecture Over Aggressive Compression:**
   * A **well-quantized medium/large model** (`Q6_K`, `Q8_0`, or Unsloth Dynamic 2.0 quants like `UD-Q4_K_XL` where sensitive layers keep higher precision) usually beats an overly crushed low-bit quant (`IQ2` / heavy `Q2`/`Q3`) on complex code review and multi-step reasoning.
2. **Tune KV Cache Carefully:**
   * Long context windows consume significant VRAM for the KV cache. Test `Q8_0` or `F16` KV cache and verify tool-call accuracy and needle/code recall on long prompts before dropping to lower cache precisions.
3. **Right-Size Context Length & Use Compaction:**
   * Huge context windows slow prompt processing and cause **context rot** (attention dilution). Keep active context focused on relevant files, tool outputs, and distilled findings; summarize or reset stale tool outputs cleanly.
4. **Offload Smartly (Especially for MoE Models):**
   * Keep attention layers and active routing/hot weights in fast VRAM where possible, and offload cold/inactive MoE experts to system RAM only when throughput remains acceptable for your workflow.
5. **Match Sampling Parameters to the Task:**
   * Use **low temperature (`0.0`–`0.3`)** for code review, exploit verification, JSON/tool calling, and deterministic patches; use slightly higher temperature only when brainstorming diverse edge-case hypotheses.
6. **Always A/B Benchmark:**
   * Change **one knob at a time** (quantization, context size, KV cache, or system prompt) and test on a fixed set of 10–20 real tasks.

---

## 7. Current Limitations & How to Overcome Them

| Limitation | Why It Happens | How to Overcome It |
| :--- | :--- | :--- |
| **VRAM & Compute Bottlenecks** | Large coding/reasoning models and long contexts exceed consumer GPU memory. | Pick right-sized models/MoEs for your hardware, use smart quantization (`Q6_K` / `UD-Q4_K_XL`), and offload non-critical tasks to smaller/faster models. |
| **Context Rot & Lost Tool Calls** | Long tool histories bury key constraints or corrupt tool-call syntax. | Use harnesses with context compaction/sub-agents, keep tool outputs concise/filtered, and validate schemas before execution. |
| **Abliteration Side Effects** | Removing refusal directions can slightly degrade reasoning or calibration ("brain damage"). | Benchmark abliterated vs. base models on your own tasks; fine-tune on clean domain data afterward to reinforce quality. |
| **False Positives & Hallucinated Bugs** | LLMs can invent vulnerabilities or claim impact without real proof. | Require **reproducible PoCs, trace evidence, or concrete code paths**; separate *hypothesis* from *verified finding*. |
| **Scope, Safety & Blast Radius** | Autonomous agents with shell/network access can hit out-of-scope targets or break environments. | Enforce scope allowlists outside the LLM, run inside isolated containers/VMs, log every command, and gate risky actions with approval. |

---

## 8. Suggested Repository Structure

```text
local-sec-ai/
├── README.md
├── config/
│   ├── models.example.yaml
│   └── harness.example.json
├── prompts/
│   ├── code-reviewer.md
│   ├── bug-bounty-hunter.md
│   └── pentest-triage.md
├── skills/
│   ├── authz-idor-check/SKILL.md
│   ├── ssrf-analysis/SKILL.md
│   └── secure-patch-review/SKILL.md
├── notes/                  # Your curated markdown notes (gitignored if private/sensitive)
├── training/
│   ├── prepare_dataset.py
│   ├── train_unsloth.py
│   └── eval_suite.jsonl
└── scripts/
    ├── start_inference.sh
    └── run_sandbox_agent.sh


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
