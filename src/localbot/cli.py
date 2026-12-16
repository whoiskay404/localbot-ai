"""Command line entry point: ``localbot <command>``."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from localbot.agents.skills import load_skills, select_skill
from localbot.evaluation import runner
from localbot.knowledge.index import Embedder, KnowledgeIndex
from localbot.logging_setup import configure_logging
from localbot.models.base import ModelError
from localbot.models.ollama import OllamaProvider
from localbot.models.router import ModelRouter
from localbot.orchestrator.graph import build_agent
from localbot.reporting.findings import Finding, render_report
from localbot.security.audit import AuditLog
from localbot.security.permissions import PermissionPolicy
from localbot.settings import load_dotenv, load_yaml, project_root
from localbot.tools.analyzer import analyze_path
from localbot.tools.gateway import ToolGateway


def _index(root: Path) -> KnowledgeIndex:
    return KnowledgeIndex(root / load_yaml("rag.yaml", root)["index_path"])


def _embedder(root: Path, enabled: bool) -> Embedder | None:
    if not enabled:
        return None
    return OllamaProvider(load_yaml("rag.yaml", root)["embedding_model"]).embed


def cmd_ingest(args: argparse.Namespace, root: Path) -> int:
    source = Path(args.path) if args.path else root / load_yaml("rag.yaml", root)["notes_path"]
    if not source.is_dir():
        print(f"not a directory: {source}", file=sys.stderr)
        return 2
    report = _index(root).rebuild(source, embed=_embedder(root, args.dense))
    print(f"indexed {report.chunks} chunks from {report.files} files; {report.duplicates} duplicates dropped")
    for item in report.skipped:
        print(f"skipped {item}", file=sys.stderr)
    return 0


def cmd_search(args: argparse.Namespace, root: Path) -> int:
    hits = _index(root).search(args.query, k=args.k, embed=_embedder(root, args.dense))
    if not hits:
        print("no matching notes (have you run 'localbot ingest'?)")
    for n, hit in enumerate(hits, start=1):
        print(f"[K{n}] {hit.chunk.citation} | {hit.chunk.heading} | confidence={hit.chunk.confidence}")
        print("    " + hit.chunk.text[:300].replace("\n", "\n    "))
    return 0


def cmd_review(args: argparse.Namespace, root: Path) -> int:
    target = Path(args.path).resolve()
    if not target.exists():
        print(f"not found: {args.path}", file=sys.stderr)
        return 2
    base = target if target.is_dir() else target.parent
    findings, errors = analyze_path(target, base)
    if args.json:
        print(json.dumps([f.model_dump(mode="json") for f in findings], indent=2))
    else:
        report = render_report(f"Static review of {target.name}", findings)
        if args.output:
            Path(args.output).write_text(report, encoding="utf-8")
            print(f"wrote {args.output} ({len(findings)} findings)")
        else:
            print(report)
    for error in errors:
        print(f"could not parse {error}", file=sys.stderr)
    return 0


def cmd_report(args: argparse.Namespace, root: Path) -> int:
    data = json.loads(Path(args.findings).read_text(encoding="utf-8"))
    report = render_report(args.title, [Finding.model_validate(item) for item in data])
    if args.output:
        Path(args.output).write_text(report, encoding="utf-8")
    else:
        print(report)
    return 0


def cmd_ask(args: argparse.Namespace, root: Path) -> int:
    skills = load_skills(root / "skills")
    skill = skills[args.skill] if args.skill else select_skill(args.task, skills)
    settings = load_yaml("agents.yaml", root)["limits"]
    model = ModelRouter(load_yaml("models.yaml", root)).provider_for(skill.name)
    gateway = None
    if args.workspace:
        gateway = ToolGateway(
            Path(args.workspace),
            PermissionPolicy(load_yaml("permissions.yaml", root)),
            AuditLog(root / "var" / "audit.jsonl"),
        )
    agent = build_agent(model, skill, gateway, _index(root), top_k=settings["top_k"],
                        max_steps=settings["max_model_calls"], max_errors=settings["max_model_errors"])
    state = agent.invoke({"task": args.task})
    print(f"[skill: {skill.name} | model: {model.name}]\n")
    print(state["answer"])
    if state["hits"]:
        print("\nRetrieved sources:")
        for n, hit in enumerate(state["hits"], start=1):
            print(f"  [K{n}] {hit.chunk.citation}")
    for warning in state["warnings"]:
        print(f"warning: {warning}", file=sys.stderr)
    return 1 if state["errors"] > settings["max_model_errors"] else 0


def cmd_eval(args: argparse.Namespace, root: Path) -> int:
    print(json.dumps(runner.run(root), indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="localbot", description="Local security research assistant")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("ingest", help="index Markdown notes")
    p.add_argument("path", nargs="?")
    p.add_argument("--dense", action="store_true", help="also embed with the Ollama embedding model")
    p.set_defaults(func=cmd_ingest)

    p = sub.add_parser("search", help="search indexed notes")
    p.add_argument("query")
    p.add_argument("-k", type=int, default=5)
    p.add_argument("--dense", action="store_true")
    p.set_defaults(func=cmd_search)

    p = sub.add_parser("review", help="static security review of Python code")
    p.add_argument("path")
    p.add_argument("--json", action="store_true")
    p.add_argument("-o", "--output")
    p.set_defaults(func=cmd_review)

    p = sub.add_parser("report", help="draft a report from findings JSON")
    p.add_argument("findings")
    p.add_argument("--title", default="Security assessment draft")
    p.add_argument("-o", "--output")
    p.set_defaults(func=cmd_report)

    p = sub.add_parser("ask", help="ask the local model")
    p.add_argument("task")
    p.add_argument("--skill", choices=["bug-bounty", "penetration-testing", "code-review", "software-engineering"])
    p.add_argument("--workspace", help="directory the read-only tools may inspect")
    p.set_defaults(func=cmd_ask)

    p = sub.add_parser("eval", help="run the offline evaluation")
    p.set_defaults(func=cmd_eval)

    args = parser.parse_args(argv)
    root = project_root()
    load_dotenv(root)
    configure_logging(os.environ.get("LOCALBOT_LOG_LEVEL", "WARNING"))
    try:
        return int(args.func(args, root))
    except (ModelError, OSError, ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
