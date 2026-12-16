import json

import pytest
from pydantic import ValidationError

from localbot.agents.skills import load_skills, select_skill
from localbot.evaluation.datasets import validate_files
from localbot.evaluation.metrics import precision_at_k, precision_recall, reciprocal_rank
from localbot.models.router import ModelRouter
from localbot.reporting.findings import Finding, render_report
from localbot.settings import load_yaml


def test_all_four_skills_load_and_route(root):
    skills = load_skills(root / "skills")
    assert set(skills) == {"bug-bounty", "penetration-testing", "code-review", "software-engineering"}
    assert select_skill("Is this IDOR eligible for the bounty?", skills).name == "bug-bounty"
    assert select_skill("Write rules of engagement for a pentest", skills).name == "penetration-testing"
    assert select_skill("hello there", skills).name == "software-engineering"


def test_router_uses_config_and_rejects_bad_routes(root):
    config = load_yaml("models.yaml", root)
    assert ModelRouter(config).spec_for("unknown-task") == config["models"]["general"]
    with pytest.raises(ValueError):
        ModelRouter({"models": {}, "routes": {"default": "missing"}})


def finding(**extra):
    base = dict(rule_id="X", title="T", severity="low", file="a.py", line=1, evidence="e",
                root_cause="r", impact="i", remediation="m")
    return Finding(**{**base, **extra})


def test_verified_requires_proof():
    with pytest.raises(ValidationError):
        finding(status="verified")
    assert finding(status="verified", verification_notes="reproduced in test").status.value == "verified"


def test_report_marks_unverified():
    report = render_report("R", [finding()])
    assert "**hypothesis**" in report and "a.py:1" in report and "0 verified" in report


def test_metrics():
    scores = precision_recall({"a", "b"}, {"a", "c"})
    assert (scores["precision"], scores["recall"], scores["fp"]) == (0.5, 0.5, 1)
    assert precision_at_k({"a"}, ["b", "a"], 2) == 0.5
    assert reciprocal_rank({"a"}, ["b", "a"]) == 0.5


def test_shipped_datasets_are_valid(root):
    files = sorted((root / "datasets" / "training").glob("*.jsonl"))
    files += sorted((root / "datasets" / "validation").glob("*.jsonl"))
    assert validate_files(files) == []


def test_validator_finds_leakage_secrets_and_bad_rows(tmp_path):
    fake_key = "AKIA" + "ABCDEFGHIJKLMNOP"
    row = {"meta": {"id": "1", "source": "s", "license": "MIT", "synthetic": True, "reviewed": True},
           "messages": [{"role": "user", "content": "q"}, {"role": "assistant", "content": fake_key}]}
    (tmp_path / "train").mkdir()
    (tmp_path / "eval").mkdir()
    (tmp_path / "train" / "a.jsonl").write_text(json.dumps(row) + "\n[1]\n")
    (tmp_path / "eval" / "b.jsonl").write_text(json.dumps(row) + "\n")
    problems = " | ".join(validate_files([tmp_path / "train" / "a.jsonl", tmp_path / "eval" / "b.jsonl"]))
    for expected in ("secret", "not a JSON object", "duplicate id", "leakage"):
        assert expected in problems
