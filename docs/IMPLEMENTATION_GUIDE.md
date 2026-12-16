# Implementation guide

## Set up
```bash
python3 -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest
localbot eval
```

## Connect a model
1. Install [Ollama](https://github.com/ollama/ollama).
2. Pull a model that fits your hardware. Confirm the exact tag in the Ollama library first, then for example `ollama pull gpt-oss:20b`.
3. Put that tag in `config/models.yaml`, or set `LOCALBOT_MODEL` in `.env`.
4. `localbot ask "Explain parameterised queries"`

## Add knowledge
```bash
localbot ingest examples/notes      # sample notes
localbot ingest                     # your notes in knowledge/ (replaces the index)
localbot search "ssrf"
```
For hybrid search, pull an embedding model (`ollama pull bge-m3`) and add `--dense` to both `ingest` and `search`. `localbot ask` currently uses keyword search only.

## Review code
```bash
localbot review path/to/project -o draft.md
localbot ask "Review the authentication code" --skill code-review --workspace path/to/project
```
Workspace files are sent to your local model. Point it only at code you are allowed to process.

## Add a skill
Create `skills/<name>/SKILL.md` with `name`, `description`, `triggers` and instructions. Add the name to the `--skill` choices in `cli.py` and a route in `models.yaml`.

## Add a tool
Write a strict Pydantic argument model and a function, register a `Tool` in `tools/gateway.py`, list it with a tier in `config/permissions.yaml`, and add abuse tests.
