"""Append-only JSONL audit log with a hash chain so edits are detectable."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from localbot.security.redaction import redact

_GENESIS = "0" * 64


def _digest(entry: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()


class AuditLog:
    def __init__(self, path: Path) -> None:
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)

    def _last_hash(self) -> str:
        if not self.path.is_file():
            return _GENESIS
        lines = self.path.read_text(encoding="utf-8").splitlines()
        return json.loads(lines[-1])["hash"] if lines else _GENESIS

    def record(self, event: str, **fields: Any) -> None:
        entry: dict[str, Any] = {
            "ts": datetime.now(UTC).isoformat(),
            "event": event,
            "fields": json.loads(redact_json(fields)),
            "prev": self._last_hash(),
        }
        entry["hash"] = _digest(entry)
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry) + "\n")

    def verify(self) -> bool:
        """Detect modification or removal of earlier lines (not truncation of the tail)."""
        previous = _GENESIS
        if not self.path.is_file():
            return True
        for line in self.path.read_text(encoding="utf-8").splitlines():
            entry = json.loads(line)
            stored = entry.pop("hash")
            if entry["prev"] != previous or _digest(entry) != stored:
                return False
            previous = stored
        return True


def redact_json(value: Any) -> str:
    """Redact every string inside a structure, then serialise it."""

    def walk(item: Any) -> Any:
        if isinstance(item, str):
            return redact(item)
        if isinstance(item, dict):
            return {str(k): walk(v) for k, v in item.items()}
        if isinstance(item, (list, tuple)):
            return [walk(v) for v in item]
        return item if isinstance(item, (int, float, bool, type(None))) else redact(str(item))

    return json.dumps(walk(value))
