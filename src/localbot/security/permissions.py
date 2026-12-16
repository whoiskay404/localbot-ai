"""Permission tiers and the policy that decides whether a tool call may run.

Deny by default: a tool must be listed in ``config/permissions.yaml`` to run at all.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
from typing import Any


class Tier(IntEnum):
    READ_ONLY = 0
    SANDBOXED_LOCAL = 1
    TARGET_INTERACTION = 2
    PROHIBITED = 3


@dataclass(frozen=True)
class Decision:
    allowed: bool
    needs_approval: bool
    reason: str


class PermissionPolicy:
    def __init__(self, config: dict[str, Any]) -> None:
        self._tools: dict[str, Tier] = {
            str(name): Tier(int(spec["tier"])) for name, spec in (config.get("tools") or {}).items()
        }
        self._max_tier = Tier(int(config.get("max_enabled_tier", 0)))

    def evaluate(self, tool: str, *, in_scope: bool | None = None) -> Decision:
        tier = self._tools.get(tool)
        if tier is None:
            return Decision(False, False, f"tool '{tool}' is not on the allowlist")
        if tier is Tier.PROHIBITED:
            return Decision(False, False, "tier 3 operations are denied")
        if tier > self._max_tier:
            return Decision(False, False, f"tier {int(tier)} is disabled (max_enabled_tier={int(self._max_tier)})")
        if tier is Tier.TARGET_INTERACTION and in_scope is not True:
            return Decision(False, False, "target is not verified as in scope")
        # Anything that can change state or touch a target requires a human.
        return Decision(True, tier >= Tier.SANDBOXED_LOCAL, f"tier {int(tier)} permitted")
