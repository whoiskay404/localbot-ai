"""Ollama provider using the native /api/chat endpoint (standard library only).

The native endpoint is used so that ``num_ctx`` can be set explicitly; a context
window that is silently too small drops instructions and evidence.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any
from urllib.parse import urlsplit

from localbot.models.base import ChatResult, ModelError, ToolCall
from localbot.settings import LOOPBACK_HOSTS


class OllamaProvider:
    def __init__(
        self,
        name: str,
        base_url: str | None = None,
        num_ctx: int = 16384,
        temperature: float = 0.2,
        timeout: float = 600.0,
    ) -> None:
        self.name = name
        self.base_url = (base_url or os.environ.get("OLLAMA_BASE_URL") or "http://127.0.0.1:11434").rstrip("/")
        parts = urlsplit(self.base_url)
        if parts.scheme not in {"http", "https"}:
            raise ModelError("model server URL must be http or https")
        if parts.hostname not in LOOPBACK_HOSTS and os.environ.get("LOCALBOT_ALLOW_REMOTE_MODEL") != "1":
            raise ModelError(
                f"refusing to send data to non-local host '{parts.hostname}'. "
                "Set LOCALBOT_ALLOW_REMOTE_MODEL=1 to permit this deliberately."
            )
        self.num_ctx = num_ctx
        self.temperature = temperature
        self.timeout = timeout

    def _post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        request = urllib.request.Request(
            self.base_url + path,
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
        )
        # Ignore proxy variables: local inference traffic must not leave the machine.
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        try:
            with opener.open(request, timeout=self.timeout) as response:
                data = json.load(response)
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode(errors="replace")[:500]
            raise ModelError(f"model server returned HTTP {exc.code}: {detail}") from exc
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise ModelError(f"cannot reach model server at {self.base_url}: {exc}") from exc
        if not isinstance(data, dict):
            raise ModelError("model server returned an unexpected payload")
        return data

    def chat(self, messages: list[dict[str, Any]], tools: list[dict[str, Any]] | None = None) -> ChatResult:
        payload: dict[str, Any] = {
            "model": self.name,
            "messages": messages,
            "stream": False,
            "options": {"num_ctx": self.num_ctx, "temperature": self.temperature},
        }
        if tools:
            payload["tools"] = tools
        data = self._post("/api/chat", payload)
        message = data.get("message")
        if not isinstance(message, dict):
            raise ModelError("response has no message")
        calls: list[ToolCall] = []
        for raw in message.get("tool_calls") or []:
            function = raw.get("function") or {}
            arguments = function.get("arguments")
            if isinstance(function.get("name"), str) and isinstance(arguments, dict):
                calls.append(ToolCall(function["name"], arguments))
        prompt_tokens = int(data.get("prompt_eval_count") or 0)
        return ChatResult(
            content=str(message.get("content") or ""),
            tool_calls=tuple(calls),
            prompt_tokens=prompt_tokens,
            output_tokens=int(data.get("eval_count") or 0),
            output_seconds=int(data.get("eval_duration") or 0) / 1e9,
            truncated=data.get("done_reason") == "length" or prompt_tokens >= self.num_ctx,
            raw=data,
        )

    def embed(self, texts: list[str]) -> list[list[float]]:
        data = self._post("/api/embed", {"model": self.name, "input": texts})
        vectors = data.get("embeddings")
        if not isinstance(vectors, list) or len(vectors) != len(texts):
            raise ModelError("embedding response did not match the request")
        return vectors
