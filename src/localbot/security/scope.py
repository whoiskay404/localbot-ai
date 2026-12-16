"""Target scope validation for authorised engagements (used by Tier 2 tools)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any
from urllib.parse import urlsplit


@dataclass(frozen=True)
class Scope:
    engagement: str
    authorization_reference: str
    expires: date
    in_scope: tuple[str, ...]
    out_of_scope: tuple[str, ...] = ()

    @classmethod
    def from_mapping(cls, data: dict[str, Any]) -> Scope:
        expires = data["expires"]
        return cls(
            engagement=str(data["engagement"]),
            authorization_reference=str(data["authorization_reference"]).strip(),
            expires=expires if isinstance(expires, date) else date.fromisoformat(str(expires)),
            in_scope=tuple(str(h).lower() for h in data.get("in_scope") or ()),
            out_of_scope=tuple(str(h).lower() for h in data.get("out_of_scope") or ()),
        )

    def check(self, target: str, today: date | None = None) -> tuple[bool, str]:
        """Return (allowed, reason). Anything ambiguous is refused."""
        if not self.authorization_reference:
            return False, "no authorization reference recorded"
        if (today or date.today()) > self.expires:
            return False, "authorization has expired"
        try:
            parts = urlsplit(target if "://" in target else f"//{target}")
            host = (parts.hostname or "").rstrip(".")
        except ValueError:
            return False, "target could not be parsed"
        if not host:
            return False, "target has no host"
        if parts.username or parts.password:
            return False, "targets with embedded credentials are refused"
        if any(_matches(host, rule) for rule in self.out_of_scope):
            return False, f"{host} is explicitly out of scope"
        if any(_matches(host, rule) for rule in self.in_scope):
            return True, f"{host} is in scope for {self.engagement}"
        return False, f"{host} is not listed in scope"


def _matches(host: str, rule: str) -> bool:
    """Exact host match, or ``*.example.com`` for subdomains only (not the apex)."""
    if rule.startswith("*."):
        return host.endswith(rule[1:]) and len(host) > len(rule) - 1
    return host == rule
