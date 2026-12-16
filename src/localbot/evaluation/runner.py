"""Offline evaluation of the analyzer and retrieval. No model server is needed."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path
from typing import Any

from localbot.evaluation.metrics import precision_recall, reciprocal_rank
from localbot.knowledge.index import KnowledgeIndex
from localbot.tools.analyzer import analyze_source


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def evaluate_analyzer(cases: list[dict[str, Any]]) -> dict[str, float]:
    expected: set[tuple[str, str]] = set()
    actual: set[tuple[str, str]] = set()
    for case in cases:
        expected |= {(case["id"], rule) for rule in case["expected_rules"]}
        actual |= {(case["id"], f.rule_id) for f in analyze_source(case["code"], f"{case['id']}.py")}
    return precision_recall(expected, actual)


def evaluate_retrieval(cases: list[dict[str, Any]], notes: Path, k: int = 3) -> dict[str, float]:
    with tempfile.TemporaryDirectory() as tmp:
        index = KnowledgeIndex(Path(tmp) / "eval.db")
        index.rebuild(notes)
        ranks, found = [], 0
        for case in cases:
            ranked = [h.chunk.source for h in index.search(case["query"], k=k)]
            relevant = set(case["relevant_sources"])
            ranks.append(reciprocal_rank(relevant, ranked))
            found += bool(relevant.intersection(ranked))
    count = len(cases) or 1
    return {"queries": len(cases), f"hit_rate_at_{k}": found / count, "mrr": sum(ranks) / count}


def run(root: Path) -> dict[str, Any]:
    data = root / "datasets" / "evaluation"
    return {
        "analyzer": evaluate_analyzer(load_jsonl(data / "code_review.jsonl")),
        "retrieval": evaluate_retrieval(load_jsonl(data / "retrieval.jsonl"), root / "examples" / "notes"),
    }
