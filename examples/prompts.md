# Example prompts

Run `localbot ingest examples/notes` first to try retrieval with the sample notes.

```bash
localbot ask "How do I test for IDOR with two accounts I own?" --skill bug-bounty
localbot ask "Review vulnerable_app.py and cite file and line" --skill code-review --workspace examples
localbot ask "Draft rules of engagement for an authorised internal web app pentest" --skill penetration-testing
localbot ask "Design a schema for tracking findings and retests" --skill software-engineering
localbot search "ssrf cloud metadata"
localbot review examples/vulnerable_app.py -o draft.md
```
