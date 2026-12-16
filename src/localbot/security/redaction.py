"""Best-effort secret redaction. Pattern based: it reduces leaks, it cannot prevent them all."""

from __future__ import annotations

import re

_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("private-key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(-----END [A-Z ]*PRIVATE KEY-----|\Z)", re.S)),
    ("aws-access-key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("github-token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b")),
    ("api-key", re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}\b")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}\b")),
    ("bearer", re.compile(r"(?i)\bbearer\s+[A-Za-z0-9_\-.=]{16,}")),
    ("url-credential", re.compile(r"(?<=://)[^/\s:@]+:[^/\s@]+(?=@)")),
]
_ASSIGNMENT = re.compile(
    r"""(?i)\b([\w\-]*(?:password|passwd|secret|token|api[_\-]?key)[\w\-]*)(["']?\s*[:=]\s*)(["'])([^"'\n]{4,})\3"""
)


def redact(text: str) -> str:
    for label, pattern in _PATTERNS:
        text = pattern.sub(f"[REDACTED:{label}]", text)
    return _ASSIGNMENT.sub(lambda m: f"{m[1]}{m[2]}{m[3]}[REDACTED:assignment]{m[3]}", text)
