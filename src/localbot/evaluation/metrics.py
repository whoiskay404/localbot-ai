"""Metrics. All functions are pure so they can be tested exactly."""

from __future__ import annotations

from collections.abc import Hashable, Iterable


def precision_recall(expected: Iterable[Hashable], actual: Iterable[Hashable]) -> dict[str, float]:
    want, got = set(expected), set(actual)
    true_positive = len(want & got)
    precision = true_positive / len(got) if got else (1.0 if not want else 0.0)
    recall = true_positive / len(want) if want else 1.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"tp": true_positive, "fp": len(got - want), "fn": len(want - got),
            "precision": precision, "recall": recall, "f1": f1}


def precision_at_k(relevant: set[str], ranked: list[str], k: int) -> float:
    top = ranked[:k]
    return sum(item in relevant for item in top) / len(top) if top else 0.0


def reciprocal_rank(relevant: set[str], ranked: list[str]) -> float:
    return next((1.0 / n for n, item in enumerate(ranked, start=1) if item in relevant), 0.0)
