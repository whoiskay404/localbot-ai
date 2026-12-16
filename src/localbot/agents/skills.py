"""Load ``skills/<name>/SKILL.md`` files (YAML front matter followed by instructions)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml

_FRONT_MATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*\n(.*)\Z", re.S)


@dataclass(frozen=True)
class Skill:
    name: str
    description: str
    triggers: tuple[str, ...]
    body: str
    path: Path


def load_skill(path: Path) -> Skill:
    match = _FRONT_MATTER.match(path.read_text(encoding="utf-8"))
    if not match:
        raise ValueError(f"{path}: missing YAML front matter")
    meta = yaml.safe_load(match[1]) or {}
    missing = [key for key in ("name", "description") if not meta.get(key)]
    if missing:
        raise ValueError(f"{path}: front matter is missing {missing}")
    triggers = tuple(str(t).lower() for t in meta.get("triggers") or ())
    return Skill(str(meta["name"]), str(meta["description"]), triggers, match[2].strip(), path)


def load_skills(directory: Path) -> dict[str, Skill]:
    skills: dict[str, Skill] = {}
    for path in sorted(directory.glob("*/SKILL.md")):
        skill = load_skill(path)
        if skill.name in skills:
            raise ValueError(f"duplicate skill name: {skill.name}")
        skills[skill.name] = skill
    return skills


def select_skill(task: str, skills: dict[str, Skill], default: str = "software-engineering") -> Skill:
    """Pick the skill whose trigger phrases occur most often; fall back to the default."""
    text = task.lower()
    scores = {
        name: sum(1 for t in skill.triggers if re.search(rf"(?<!\w){re.escape(t)}(?!\w)", text))
        for name, skill in skills.items()
    }
    best = max(sorted(scores), key=lambda name: scores[name], default=None)
    if best is None or scores[best] == 0:
        return skills[default]
    return skills[best]
