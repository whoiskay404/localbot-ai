"""Deterministic task-to-model routing driven by ``config/models.yaml``."""

from __future__ import annotations

import os
from typing import Any

from localbot.models.ollama import OllamaProvider


class ModelRouter:
    def __init__(self, config: dict[str, Any]) -> None:
        self.models: dict[str, dict[str, Any]] = config.get("models") or {}
        self.routes: dict[str, str] = config.get("routes") or {}
        unknown = sorted(set(self.routes.values()) - set(self.models))
        if unknown:
            raise ValueError(f"routes reference undefined models: {unknown}")
        if "default" not in self.routes:
            raise ValueError("models.yaml needs a 'default' route")

    def spec_for(self, task: str) -> dict[str, Any]:
        return self.models[self.routes.get(task, self.routes["default"])]

    def provider_for(self, task: str) -> OllamaProvider:
        spec = self.spec_for(task)
        if spec.get("provider", "ollama") != "ollama":
            raise ValueError(f"provider '{spec['provider']}' is not implemented yet")
        return OllamaProvider(
            name=os.environ.get("LOCALBOT_MODEL") or spec["name"],
            num_ctx=int(spec.get("num_ctx", 16384)),
            temperature=float(spec.get("temperature", 0.2)),
        )
