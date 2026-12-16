"""Tier 0 tools. All paths are confined to a workspace directory."""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from localbot.security.redaction import redact
from localbot.tools.analyzer import analyze_path

_HIDDEN = {".git", ".env", ".ssh", ".aws", ".gnupg", ".netrc", ".npmrc", ".pypirc"}
_SECRET_SUFFIXES = {".pem", ".key", ".p12", ".pfx"}
_MAX_BYTES = 200_000


class Args(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class ListFilesArgs(Args):
    path: str = "."


class ReadFileArgs(Args):
    path: str
    start_line: int = Field(default=1, ge=1)
    max_lines: int = Field(default=200, ge=1, le=500)


class SearchArgs(Args):
    text: str = Field(min_length=2, max_length=200)
    path: str = "."


class AnalyzeArgs(Args):
    path: str = "."


def _blocked(relative: Path) -> bool:
    return any(
        part in _HIDDEN or part.startswith(".env.") or Path(part).suffix in _SECRET_SUFFIXES
        for part in relative.parts
    )


def resolve_inside(workspace: Path, user_path: str) -> Path:
    base = workspace.resolve()
    target = (base / user_path).resolve()
    if not target.is_relative_to(base):
        raise PermissionError("path escapes the workspace")
    if _blocked(target.relative_to(base)):
        raise PermissionError("path is on the sensitive-file deny list")
    return target


def _visible_files(workspace: Path, start: Path) -> list[Path]:
    base = workspace.resolve()
    candidates = [start] if start.is_file() else sorted(start.rglob("*"))
    return [
        p for p in candidates
        if p.is_file() and p.resolve().is_relative_to(base) and not _blocked(p.resolve().relative_to(base))
    ]


def list_files(workspace: Path, args: ListFilesArgs) -> str:
    start = resolve_inside(workspace, args.path)
    names = [p.relative_to(workspace.resolve()).as_posix() for p in _visible_files(workspace, start)]
    return "\n".join(names[:500]) + ("\n[truncated]" if len(names) > 500 else "")


def read_file(workspace: Path, args: ReadFileArgs) -> str:
    target = resolve_inside(workspace, args.path)
    if target.stat().st_size > _MAX_BYTES:
        raise ValueError(f"file is larger than {_MAX_BYTES} bytes")
    lines = redact(target.read_text(encoding="utf-8", errors="replace")).split("\n")
    selected = lines[args.start_line - 1 : args.start_line - 1 + args.max_lines]
    return "\n".join(f"{n}: {line}" for n, line in enumerate(selected, start=args.start_line))


def search_code(workspace: Path, args: SearchArgs) -> str:
    start = resolve_inside(workspace, args.path)
    needle = args.text.lower()
    matches: list[str] = []
    for file in _visible_files(workspace, start):
        if file.stat().st_size > _MAX_BYTES:
            continue
        text = file.read_text(encoding="utf-8", errors="replace")
        for number, line in enumerate(text.split("\n"), start=1):
            if needle in line.lower():
                name = file.relative_to(workspace.resolve()).as_posix()
                matches.append(f"{name}:{number}: {redact(line.strip())[:240]}")
                if len(matches) >= 100:
                    return "\n".join(matches + ["[truncated]"])
    return "\n".join(matches) or "no matches"


def static_analysis(workspace: Path, args: AnalyzeArgs) -> str:
    findings, errors = analyze_path(resolve_inside(workspace, args.path), workspace)
    lines = [f"{f.file}:{f.line} {f.rule_id} {f.title} [{f.status.value}]" for f in findings]
    lines += [f"could not parse {e}" for e in errors]
    return "\n".join(lines) or "no findings from the implemented rules"
