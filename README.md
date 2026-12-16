# LocalBot AI

Local AI engineering, security research, and autonomous agent workflows for **Bug Bounty Hunting**, **Penetration Testing**, **Code Review**, and **Code Writing**.

> **Scope & Safety Notice:** Only run security testing, scanning, or exploitation workflows against targets where you have explicit written authorization or valid bug bounty program scope. Always verify generated proof-of-concept (PoC) steps manually before reporting.

---

## Repository Layout

```text
localbot-ai/
├── README.md                        # Main repository documentation
├── .gitignore                       # Ignore large GGUF weights, datasets, and sensitive recon logs
├── config/
│   └── modelfile.localbot.example   # Custom Ollama Modelfile with system prompt & context settings
├── harnesses/                       # Sandbox & isolated execution notes
├── knowledge-base/                  # Personal bug bounty & pentest notes (for RAG)
│   ├── recon-playbooks/
│   ├── auth-idor-notes/
│   ├── web-vulns/
│   └── code-review-checklists/
├── training/                        # Fine-tuning schemas & Unsloth notes
└── scripts/
    └── ingest-notes.py              # Starter script to chunk Markdown notes for local RAG
```
---

## Core Terminology

Understanding how the pieces fit together prevents choosing the wrong tool when something breaks:

* **LLM (Large Language Model):** The neural network that predicts tokens, reasons over code or logs, and decides which tool or response to produce next.
* **Agent:** An LLM paired with a loop, memory/state, and tools so it can pursue multi-step goals (inspect files, run commands, read output, iterate) rather than only answering one prompt at a time.
* **Harness:** The surrounding runtime software that actually executes the agent loop—managing tool definitions, shell/file execution, context window packing, error recovery, session state, and permission/sandbox gates. The model is the engine; the harness is the chassis and controls.
* **Fine-Tuning:** Further training a pre-trained model on domain-specific examples (such as vulnerability patterns, patch diffs, or coding conventions) so its style, reasoning habits, and domain vocabulary shift permanently toward your task.
* **LoRA & QLoRA:** Parameter-efficient fine-tuning methods. **LoRA** freezes base weights and trains small adapter matrices, cutting memory and adapter size. **QLoRA** loads the base model in 4-bit precision while training adapters, allowing fine-tuning on consumer GPUs.
* **RAG (Retrieval-Augmented Generation):** Indexing your own notes, writeups, checklists, and code snippets into searchable chunks/embeddings so the model retrieves relevant facts at query time instead of relying solely on memorized weights.
* **Unsloth:** An open-source training framework designed to speed up LLM fine-tuning (LoRA/QLoRA/RL) and reduce VRAM overhead while exporting cleanly to LoRA adapters, merged weights, or GGUF for local runtimes.
* **Uncensored vs. Abliterated vs. Unrestricted:**
  * **Uncensored:** Trained or tuned with minimal refusal behavior on sensitive or dual-use topics.
  * **Abliterated:** The "refusal direction" in activation/weight space is identified and projected/removed without full retraining, reducing knee-jerk refusals while keeping most base capabilities intact.
  * **Unrestricted:** A workflow or model setup without external moderation filters or refusal wrappers—though **true** capability still depends on model size, training data, and your harness/sandbox guardrails.

---

## Best Models for Security, Code Review & Code Writing

No single model wins every step automatically; strong workflows pair capable coding/reasoning models with manual PoC verification.

* **Code-Heavy AppSec, Code Review & Tool Workflows:** **Qwen 3.8 (27B)** and **Qwen 3.6 (35B-A3B MoE)** are strong local baselines for code analysis, patch review, and structured tool calling when you have sufficient VRAM or unified memory.
* **Large-Context / Heavy Reasoning:** Larger open-weight and frontier-class models (such as **GLM-5.3** or **DeepSeek V4 Pro** variants where hardware or endpoints allow) help when analyzing large repositories, multi-step chains, or long traces.
* **Practical Multi-Model Split:**
  1. Use a fast model for initial recon summarization, log filtering, and triage.
  2. Use a stronger reasoning/coding model for auth/logic analysis, exploit chain design, and patch/code generation.
  3. Reproduce every claimed finding yourself before trusting it.

---

## Top 5 Uncensored / Abliterated / Unrestricted Local Models

Always verify checksums, chat templates, and tool-calling support before running:

1. **Qwen 3.8 27B Abliterated (GGUF)** — Strong coding and technical reasoning in a ~16–17 GB 4-bit footprint (fits 24 GB GPUs comfortably with context room; tight 4-bit variants can squeeze onto 16 GB).
2. **Gemma 4 31B Abliterated / "Heretic" (GGUF)** — Solid general reasoning and multimodal/vision support (~17 GB at `Q4_K_M`), well-suited to 24 GB VRAM or high-memory unified setups.
3. **Qwen 3.6 14B Abliterated (GGUF)** — Practical mid-weight option (~9 GB at `Q4_K_M`) for 12 GB GPUs when balancing speed, coding ability, and reduced refusals.
4. **Llama 3.1 8B Abliterated (GGUF)** — Lightweight fast option (~5–6 GB depending on quant) for 8 GB VRAM machines, quick triage, or lightweight experiments.
5. **Hermes 3 (70B) / GLM 5.1 Abliterated ("Heretic")** — High-capacity options for multi-GPU or 64 GB–128 GB+ unified-memory systems when you want larger-parameter depth and fewer refusals.

---

## Best Agent Harnesses for Tool Calling & Autonomous System Management

For local models, **the harness makes or breaks reliability**:

* **Best Overall Multi-Backend Local Harness: OpenCode** — Connects cleanly to **Ollama**, **LM Studio**, and **llama.cpp** (`llama-server`) with terminal workflows and tool calling. Configure permissions deliberately.
* **Best Minimalist Harness for Smaller Local Models: Pi** — Uses a lean core tool set (`read`, `write`, `edit`, `bash`) so small local models don't waste context tokens on bloated tool schemas. Pair with container/VM isolation.
* **Best Git-Disciplined Code & Patch Harness: Aider** — Strong for tight git commits, repo maps, and text/diff edit formats that tolerate models whose native JSON tool calling is imperfect.
* **Other Notable Harnesses:** **Goose** (desktop/CLI/MCP with Ollama support), **Cline** (editor-centric approval flow—enable compact prompts for local models), and **Codex CLI** (terminal/sandbox workflows with `--oss` local options).

### Autonomous System Rules
* Run autonomous shell agents inside **isolated containers, VMs, or dedicated test environments**, never on an unisolated primary machine with sensitive credentials.
* Require human approval before destructive commands, external network actions, or out-of-scope requests.

---

## Training & Building a Custom Bug Bounty Knowledge Skill

Combine **RAG** for updatable facts with **fine-tuning (Unsloth QLoRA)** for consistent methodology and style:

### 1. Build a Precise Bug Bounty Knowledge Base from Your Own Notes
1. **Structure notes atomically:** Split into clean Markdown files by topic—IDOR/access control checklists, SSRF/auth bypass patterns, API fuzzing notes, false-positive traps, and accepted/rejected report lessons.
2. **Tag metadata:** Include target type (web, API, mobile, cloud), vulnerability class, precondition, verification steps, and false-positive notes.
3. **Chunk & index:** Chunk by headings/sections (keeping code blocks and HTTP examples intact), embed locally, and retrieve top-k passages before reasoning.
4. **Keep a "Known False Positives & Pitfalls" file:** Prevents the model from repeating bad assumptions.

### 2. Train Domain Skills with Unsloth (QLoRA)
1. **Curate high-signal examples:** Build ChatML (`messages` with `system`, `user`, `assistant`) JSONL examples covering vulnerability root-cause analysis, turning recon notes into safe verification steps, and reviewing PR diffs.
2. **Mask prompt loss & watch validation loss:** Train adapters on assistant responses rather than echoing user prompts, and monitor validation loss to avoid overfitting.
3. **Export for your runtime:** Save LoRA adapters for iteration, or export to **GGUF** (matching the chat template) for Ollama / `llama.cpp`.

---

## Performance Optimization Without Sacrificing Output Quality

* **Raise Context Length Intentionally:** Low defaults (like 4K) starve code review and multi-step tool loops. Increase `num_ctx` to match your VRAM while keeping prompts focused.
* **Choose Smart Quantization:** Prefer `Q4_K_M` or `Q5_K_M` (or `IQ4_XS` when VRAM is tight) over ultra-low 2-bit quants for code syntax and multi-step logic.
* **Tune Sampling for Technical Accuracy:** Use lower `temperature` (`0.1`–`0.3`) for code review, triage, and tool calls; reserve higher values for edge-case brainstorming.
* **Avoid Silent Context Truncation:** Reset sessions or summarize state between distinct phases (recon vs. hypothesis vs. report drafting).
* **Offload Heavy Grunt Work:** Use deterministic CLI tools (`rg`, `jq`, parsers, linters) to filter noise before passing distilled output to the model.

---

## Current Limitations & How to Overcome Them

| Limitation | Impact on Security & Coding Workflows | Practical Workaround |
| :--- | :--- | :--- |
| **VRAM / Unified Memory Ceiling** | Caps model size and maximum context window; causes slow CPU offloading. | Match model size to VRAM, use MoE or clean `Q4_K_M`/`Q5_K_M` quants, and keep context focused. |
| **Context Degradation & Truncation** | Long tool loops lose early constraints or silently drop older turns. | Reset sessions per task, externalize state to files/notes, and use RAG instead of dumping raw logs. |
| **Tool-Call & Formatting Drift** | Smaller local models can emit malformed arguments or loop on errors. | Use harnesses with forgiving edit/tool loops, keep tool lists concise, and test 50–100 calls first. |
| **Hallucinated PoCs or False Positives** | Models can invent convincing-looking payloads or misread auth logic. | Enforce a strict rule: **no finding is real until manually reproduced** against actual responses. |
| **Autonomous Execution Risk** | Shell access can damage local files or hit unintended targets if unguarded. | Run inside isolated sandboxes/VMs, enforce allowlists/scope checks, and keep human sign-off. |




# LocalBot AI

Local AI engineering, security research, and autonomous agent workflows for **Bug Bounty Hunting**, **Penetration Testing**, **Code Review**, and **Code Writing**.

> **Authorization & Safety Notice:** Only test, scan, or run payloads against targets where you have explicit written permission or valid bug bounty scope. Store test payloads cleanly, keep lab/sandbox isolation strict, and manually verify every finding before reporting.

---

## 1. Repository Architecture (`localbot-ai/`)

```text
localbot-ai/
├── README.md                        # Architecture, models, harnesses, hardware & setup guide
├── .gitignore                       # Ignores large GGUF weights, indexes, and sensitive recon/loot
├── config/
│   ├── modelfile.localbot.example   # Custom Ollama / local server settings & system prompt
│   └── strata-connect-notes.md      # Local endpoint & context settings for harnesses
├── harnesses/
│   └── sandbox-policy.md            # Isolation, permissions, and human-approval rules
├── skills/                          # Modular *.md skill playbooks loaded by agents/prompts
│   ├── bug-bounty-triage.md
│   ├── auth-idor-review.md
│   ├── code-audit-pr.md
│   └── poc-verification.md
├── payloads/                        # Categorized test payloads for authorized lab/scope testing
│   ├── xxe/
│   ├── xss/
│   ├── sql/
│   └── ssrf-auth/
├── knowledge-base/                  # Personal notes, writeups, and false-positive logs (for RAG)
├── training/                        # Unsloth / QLoRA dataset schemas & training notes
└── scripts/
    └── ingest-notes.py              # Starter script to chunk Markdown notes into JSONL
