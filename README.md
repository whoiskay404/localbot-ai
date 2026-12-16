# LocalBot AI

Local AI engineering, offensive security research, and autonomous agent workflows for **Bug Bounty Hunting**, **Penetration Testing**, **Code Review**, and **Code Writing**.

> **Authorization & Scope Notice:** Only test, scan, or run payloads against targets where you have explicit written authorization or valid bug bounty program scope. Run autonomous agents inside isolated environments and manually verify every finding before reporting.

---

## 1. Repository Layout

~~~text
localbot-ai/
├── README.md                        # Complete setup, models, harnesses, hardware & workflow guide
├── .gitignore                       # Ignores GGUF weights, indexes, and sensitive recon/scope logs
├── config/
│   ├── modelfile.localbot.example   # Custom model/server parameters & system instructions
│   └── harness-endpoints.example    # Local OpenAI-compatible URLs & context limits
├── harnesses/
│   └── sandbox-policy.md            # Container/VM isolation, tool permissions & approval gates
├── skills/                          # Focused *.md playbooks loaded by agents on demand
│   ├── bug-bounty-triage.md
│   ├── auth-idor-review.md
│   ├── code-audit-pr.md
│   └── poc-verification.md
├── payloads/                        # Categorized reference payloads for authorized lab/scope testing
│   ├── xxe/
│   ├── xss/
│   ├── sql/
│   └── ssrf-auth/
├── knowledge-base/                  # Personal security notes, writeups & false-positive logs (RAG)
├── training/                        # Unsloth / QLoRA dataset schemas & fine-tuning notes
└── scripts/
    └── ingest-notes.py              # Indexes Markdown notes into searchable JSONL chunks
~~~

---

## 2. Core AI & Security Terminology

* **LLM (Large Language Model):** The neural network that predicts tokens, reasons over code, configs, or logs, and decides what text or tool call to emit next.
* **Agent:** An LLM paired with a loop, state/memory, and tools so it can pursue multi-step tasks (read files, run commands, inspect output, iterate) rather than answering a single prompt.
* **Harness:** The runtime software running the agent loop—managing tool definitions, shell/file execution, context window packing, compaction, error recovery, and permission gates. The model is the engine; the harness is the execution chassis.
* **Fine-Tuning (LoRA & QLoRA):** Further training a base model on domain examples (vulnerability patterns, patch diffs, security reports). **LoRA** trains small adapter matrices while keeping base weights frozen; **QLoRA** loads the base model in quantized precision (such as 4-bit) to cut memory requirements during adapter training.
* **RAG (Retrieval-Augmented Generation):** Chunking and indexing your own notes, checklists, and writeups so relevant passages are retrieved into context at query time instead of relying solely on memorized weights.
* **Unsloth:** An open-source fine-tuning framework that speeds up LoRA/QLoRA training, lowers VRAM usage, and supports exporting adapters or GGUF weights for local runtimes.
* **Uncensored vs. Abliterated vs. Unrestricted:**
  * **Uncensored:** Tuned or trained with minimal refusal behavior on sensitive or dual-use technical topics.
  * **Abliterated:** A technique that identifies and removes/projects out the "refusal direction" in model activations/weights without full retraining, reducing unnecessary refusals while aiming to preserve base capabilities.
  * **Unrestricted:** A setup or workflow without external moderation wrappers—though real-world capability still depends on model size, training data, and your harness/sandbox controls.

---

## 3. Model Stack: Roles & Selection

| Model | Profile & Footprint | Best Use in Workflow | Key Trade-Offs |
| :--- | :--- | :--- | :--- |
| **BugTraceAI-CORE-Ultra 27B** | 27B dense model built on a Qwen3.6-27B abliterated/thinking foundation and fine-tuned for offensive security (~15 GB at `Q4_K_S` up to ~21 GB at `Q6_K`) | Deep vulnerability reasoning, exploit chain analysis, Nuclei templates, PoC scripts, and remediation guidance | Needs ~24–32 GB VRAM (or smart GPU+RAM offload) plus room for context |
| **Qwen3.6-27B** | 27B dense model strong at coding, reasoning, and structured analysis | Code review, PR audits, writing clean code/patches, and serving as a base for custom fine-tuning | Strong general engineering baseline; pair with security skills/checklists |
| **HIDra-30B-A3B** | Abliterated ~30B Mixture-of-Experts (MoE) model with ~3B active parameters per token (~20 GB at `Q4_K_M`) | Fast tool-calling loops, coding, and security workflows where low active compute speeds token generation | ~20 GB footprint still needs enough VRAM/memory bandwidth + KV cache space |
| **BugTraceAI-CORE-Pro 12B** | 12B dense BugTraceAI CORE variant with a smaller memory footprint | Fast recon/log triage, initial finding checks, report drafting, and tighter VRAM budgets | Less deep reasoning capacity on complex multi-step bugs than 27B–30B models |

---

## 4. Agent Harnesses & Local Engines

### Harnesses for Tool Calling & Autonomous Execution
* **OpenCode:** Coding and terminal agent harness that connects to local OpenAI-compatible servers (`llama.cpp`, Ollama, Strata) for file edits, code search, and shell commands. Configure explicit context limits so session compaction triggers cleanly before overflow.
* **OpenClaw:** Autonomous agent harness supporting tools, skills, and multi-channel workflows. Always isolate autonomous execution inside a container or VM with tight permission boundaries.
* **Hermes (Hermes Agent):** Agent harness capable of running against local endpoints with tool calling and multi-step loops. Pair it with a generous context window (such as 32K–64K+ when hardware allows) so tool schemas and outputs do not crowd out instructions.

### Runtime & Sizing Tools
* **Strata:** Local inference runtime and CLI (`strata launch`, `strata connect`) designed to run models (including MoE architectures) across GPU plus system RAM/SSD caching while exposing local OpenAI- and Anthropic-compatible endpoints for harnesses like **OpenCode**, **OpenClaw**, and **Hermes**.
* **LLMfit:** Hardware-aware sizing CLI/TUI (`llmfit system`, `llmfit fit --perfect -n 5`) that inspects your CPU, RAM, and GPU VRAM and recommends fitting models, quantizations, and context lengths before you download large weights.

---

## 5. Hardware: RTX 5090 (32 GB) vs. 64 GB Combos

* **NVIDIA RTX 5090 (32 GB GDDR7):** Provides **32 GB of high-bandwidth VRAM** on a single card. Easily accommodates **BugTraceAI-CORE-Pro 12B**, **BugTraceAI-CORE-Ultra 27B** (`Q4_K_S` ~15 GB or `Q6_K` ~21 GB), or **HIDra-30B-A3B** (`Q4_K_M` ~20 GB) with room left for **32K–64K context** without slow CPU offloading.
* **64 GB Alternatives (Multi-GPU & System RAM Combos):**
  * **Dual 24 GB GPUs (48 GB combined VRAM, e.g., 2x RTX 3090) + 64 GB System RAM:** Lets you split layers/tensors across cards (`-ts` in `llama.cpp` or multi-GPU server flags) and run larger quants or models with plenty of headroom. Check PSU wattage, case airflow, and PCIe spacing first.
  * **12–16 GB GPU + 64 GB System RAM:** Cost-effective entry point using **Strata** or `llama.cpp` offloading for MoE models or smaller dense models, at lower tokens/sec than fitting everything in fast VRAM.

---

## 6. Skills (`skills/*.md`) & Payload Folders (`payloads/`)

### Dedicated Skill Files (`skills/*.md`)
Keep each `*.md` skill focused on one workflow and load only the relevant file per task:
* `skills/bug-bounty-triage.md` — Scope validation, attack surface mapping, vulnerability hypotheses, impact rating, false-positive checks.
* `skills/auth-idor-review.md` — Object-level authorization (IDOR/BOLA), privilege escalation, session/token handling, tenant isolation.
* `skills/code-audit-pr.md` — Diff review rules, injection sinks, unsafe deserialization, auth/crypto flaws, patch verification.
* `skills/poc-verification.md` — Minimal reproducible PoC steps, clean evidence capture, and concise remediation notes.

### Categorized Payload Folders (`payloads/`)
Store reference payloads by vulnerability class for authorized lab/scope testing only:
* `payloads/xxe/` — External entity, parameter entity, and out-of-band XML parser test templates.
* `payloads/xss/` — Context-aware probes (HTML body, attribute, JavaScript, DOM sinks) and encoding tests.
* `payloads/sql/` — Error-based, boolean/time-based, and UNION test probes by SQL dialect.
* `payloads/ssrf-auth/` — Internal/loopback lab probes and authentication/header test cases.

---

## 7. Complete Setup Guide

### Step 1: Create the Folder Structure & Starter Files
```bash
mkdir -p ~/localbot-ai/{config,harnesses,skills,payloads/{xxe,xss,sql,ssrf-auth},knowledge-base/{recon-playbooks,auth-idor-notes,web-vulns,code-review-checklists},training,scripts}
cd ~/localbot-ai

---
