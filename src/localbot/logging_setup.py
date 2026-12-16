"""Structured JSON logging. Every record is redacted before it is written."""

from __future__ import annotations

import json
import logging
import sys
from datetime import UTC, datetime

from localbot.security.redaction import redact


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "ts": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": redact(record.getMessage()),
        }
        if record.exc_info:
            payload["exception"] = redact(self.formatException(record.exc_info))
        return json.dumps(payload)


def configure_logging(level: str = "WARNING") -> None:
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger("localbot")
    root.handlers = [handler]
    root.setLevel(level.upper())
    root.propagate = False
