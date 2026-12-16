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
