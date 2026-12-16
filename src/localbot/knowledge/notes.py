"""Parse, clean, deduplicate and chunk Markdown research notes."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from localbot.security.redaction import redact

_FRONT_MATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*\n?(.*)\Z", re.S)
_HEADING = re.compile(r"^(#{1,6})\s+(.*)$")


@dataclass(frozen=True)
class Chunk:
    source: str
    heading: str
    text: str
    start_line: int
    end_line: int
    topic: str
    confidence: str
    category: str

    @property
    def citation(self) -> str:
        return f"{self.source}:{self.start_line}-{self.end_line}"

    @property
    def fingerprint(self) -> str:
        return hashlib.sha256(" ".join(self.text.split()).lower().encode()).hexdigest()


def parse_note(path: Path, root: Path, max_chars: int = 1800) -> list[Chunk]:
    """Split on headings, then on blank lines when a section is too long.

    Line numbers refer to the original file so citations can be checked by hand.
    """
    raw = path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    meta: dict[str, Any] = {}
    body, offset = raw, 0
    match = _FRONT_MATTER.match(raw)
    if match:
        loaded = yaml.safe_load(match[1])
        meta = loaded if isinstance(loaded, dict) else {}
        body = match[2]
        offset = raw[: match.start(2)].count("\n")
    relative = path.relative_to(root).as_posix()
    category = relative.split("/")[0] if "/" in relative else "general"
    topic = str(meta.get("topic") or path.stem)
    confidence = str(meta.get("confidence") or "unrated")

    chunks: list[Chunk] = []
    heading = topic
    buffer: list[tuple[int, str]] = []

    def flush() -> None:
        while buffer and not buffer[0][1].strip():
            buffer.pop(0)
        while buffer and not buffer[-1][1].strip():
            buffer.pop()
        if buffer:
            text = redact("\n".join(line for _, line in buffer))
            text = re.sub(r"<!--.*?-->", "", text, flags=re.S).strip()
            if text:
                chunks.append(
                    Chunk(relative, heading, text, buffer[0][0], buffer[-1][0], topic, confidence, category)
                )
        buffer.clear()

    in_fence = False
    for number, line in enumerate(body.split("\n"), start=offset + 1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        found = None if in_fence else _HEADING.match(line)
        if found:
            flush()
            heading = found[2].strip()
            continue
        size = sum(len(text) for _, text in buffer)
        if not in_fence and not line.strip() and size >= max_chars:
            flush()
            continue
        buffer.append((number, line))
    flush()
    return chunks
