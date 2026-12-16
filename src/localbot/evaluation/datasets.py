"""Validation for chat-style SFT and preference (DPO) JSONL datasets."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from localbot.security.redaction import redact


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Message(_Strict):
    role: Literal["system", "user", "assistant", "tool"]
    content: str = Field(min_length=1)


class Meta(_Strict):
    id: str = Field(min_length=1)
    source: str = Field(min_length=1)
    license: str = Field(min_length=1)
    synthetic: bool
    reviewed: bool


class SftExample(_Strict):
    meta: Meta
    messages: list[Message] = Field(min_length=2)

    @model_validator(mode="after")
    def _ends_with_assistant(self) -> SftExample:
        if self.messages[-1].role != "assistant":
            raise ValueError("the last message must come from the assistant")
        return self


class DpoExample(_Strict):
    meta: Meta
    prompt: list[Message] = Field(min_length=1)
    chosen: str = Field(min_length=1)
    rejected: str = Field(min_length=1)

    @model_validator(mode="after")
    def _answers_differ(self) -> DpoExample:
        if self.chosen.strip() == self.rejected.strip():
            raise ValueError("chosen and rejected are identical")
        return self


def validate_files(paths: list[Path]) -> list[str]:
    """Return human-readable problems; an empty list means the files passed."""
    problems: list[str] = []
    seen_ids: dict[str, str] = {}
    seen_prompts: dict[str, tuple[str, Path]] = {}
    for path in paths:
        if not path.is_file():
            problems.append(f"{path}: file not found")
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if not line.strip():
                continue
            where = f"{path}:{number}"
            try:
                record = json.loads(line)
                if not isinstance(record, dict):
                    raise ValueError("record is not a JSON object")
                model = DpoExample if "chosen" in record else SftExample
                example = model.model_validate(record)
            except (json.JSONDecodeError, ValidationError, ValueError) as exc:
                detail = exc.errors()[0]["msg"] if isinstance(exc, ValidationError) else str(exc)
                problems.append(f"{where}: {detail}")
                continue
            if redact(line) != line:
                problems.append(f"{where}: possible secret or credential in example")
            if example.meta.id in seen_ids:
                problems.append(f"{where}: duplicate id '{example.meta.id}' (first at {seen_ids[example.meta.id]})")
            seen_ids.setdefault(example.meta.id, where)
            turns = example.prompt if isinstance(example, DpoExample) else example.messages[:-1]
            key = hashlib.sha256(" ".join(m.content for m in turns).lower().split().__repr__().encode()).hexdigest()
            if key in seen_prompts:
                first, first_path = seen_prompts[key]
                kind = "train/eval leakage" if first_path.parent != path.parent else "duplicate prompt"
                problems.append(f"{where}: {kind} with {first}")
            seen_prompts.setdefault(key, (where, path))
    return problems
