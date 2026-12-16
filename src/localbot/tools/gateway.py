"""The only path from a model request to code that runs.

Order: allowlist and tier check, argument validation, approval, execution,
output redaction and truncation, audit record.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ValidationError

from localbot.security.audit import AuditLog
from localbot.security.permissions import PermissionPolicy
from localbot.security.redaction import redact
from localbot.tools import readonly

log = logging.getLogger("localbot.gateway")
Approver = Callable[[str, dict[str, Any]], bool]


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    args_model: type[BaseModel]
    run: Callable[[Path, Any], str]


@dataclass(frozen=True)
class ToolResult:
    ok: bool
    output: str


def builtin_tools() -> list[Tool]:
    return [
        Tool("list_files", "List files in the workspace.", readonly.ListFilesArgs, readonly.list_files),
        Tool("read_file", "Read numbered lines from a file.", readonly.ReadFileArgs, readonly.read_file),
        Tool("search_code", "Case-insensitive text search.", readonly.SearchArgs, readonly.search_code),
        Tool("static_analysis", "Run the built-in Python security checks.", readonly.AnalyzeArgs,
             readonly.static_analysis),
    ]


class ToolGateway:
    def __init__(
        self,
        workspace: Path,
        policy: PermissionPolicy,
        audit: AuditLog,
        tools: list[Tool] | None = None,
        approver: Approver | None = None,
        max_output_chars: int = 12_000,
    ) -> None:
        self.workspace = workspace.resolve()
        self.policy = policy
        self.audit = audit
        self.tools = {t.name: t for t in (builtin_tools() if tools is None else tools)}
        self.approver = approver
        self.max_output_chars = max_output_chars

    def schemas(self) -> list[dict[str, Any]]:
        """Tool definitions for the model: only those the policy could permit."""
        return [
            {"type": "function", "function": {
                "name": t.name, "description": t.description,
                "parameters": t.args_model.model_json_schema()}}
            for t in self.tools.values() if self.policy.evaluate(t.name).allowed
        ]

    def call(self, name: str, arguments: dict[str, Any]) -> ToolResult:
        decision = self.policy.evaluate(name)
        tool = self.tools.get(name)
        if not decision.allowed or tool is None:
            return self._finish(name, arguments, False, f"denied: {decision.reason}")
        try:
            args = tool.args_model.model_validate(arguments)
        except ValidationError as exc:
            problems = "; ".join(f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors())
            return self._finish(name, arguments, False, f"invalid arguments: {problems}")
        if decision.needs_approval and not (self.approver and self.approver(name, arguments)):
            return self._finish(name, arguments, False, "denied: operator approval was not given")
        try:
            output = tool.run(self.workspace, args)
        except Exception as exc:  # return the failure to the agent; never crash the loop
            log.warning("tool %s failed: %s", name, exc)
            return self._finish(name, arguments, False, f"error: {type(exc).__name__}: {exc}")
        return self._finish(name, arguments, True, output)

    def _finish(self, name: str, arguments: dict[str, Any], ok: bool, output: str) -> ToolResult:
        output = redact(output)
        if len(output) > self.max_output_chars:
            output = output[: self.max_output_chars] + "\n[output truncated]"
        self.audit.record("tool_call", tool=name, arguments=arguments, ok=ok,
                          result="" if ok else output)
        return ToolResult(ok, output)
