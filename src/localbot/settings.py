"""Configuration loading. YAML files in ``config/`` plus environment overrides."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml

LOOPBACK_HOSTS = {"localhost", "127.0.0.1", "::1"}


def project_root() -> Path:
    """Return the repository root (override with LOCALBOT_HOME)."""
    env = os.environ.get("LOCALBOT_HOME")
    return Path(env).resolve() if env else Path(__file__).resolve().parents[2]


def load_yaml(name: str, root: Path | None = None) -> dict[str, Any]:
    path = (root or project_root()) / "config" / name
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a mapping at the top level")
    return data


def load_dotenv(root: Path | None = None) -> None:
    """Minimal .env reader. Existing environment variables take precedence."""
    path = (root or project_root()) / ".env"
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip("'\""))
