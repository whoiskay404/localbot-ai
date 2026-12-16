"""SQLite index: BM25 keyword search, plus optional dense vectors fused with RRF.

This keeps the first version dependency free. See docs/KNOWLEDGE_AND_RAG.md for
the planned Qdrant backend and reranker.
"""

from __future__ import annotations

import json
import math
import re
import sqlite3
from collections.abc import Callable
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

from localbot.knowledge.notes import Chunk, parse_note

Embedder = Callable[[list[str]], list[list[float]]]
_SKIP_DIRS = {"templates"}
_STOPWORDS = frozenset("""
a an and are as at be by can do does for from how i if in is it me my of on or should that the this to what when
where which why with you
""".split())


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    score: float


@dataclass(frozen=True)
class IngestReport:
    files: int
    chunks: int
    duplicates: int
    skipped: tuple[str, ...]


def iter_notes(root: Path) -> list[Path]:
    """Markdown files under ``root``; templates, READMEs and escaping symlinks are ignored."""
    base = root.resolve()
    return [
        p
        for p in sorted(root.rglob("*.md"))
        if p.name != "README.md"
        and not _SKIP_DIRS.intersection(p.relative_to(root).parts)
        and p.resolve().is_relative_to(base)
    ]


class KnowledgeIndex:
    def __init__(self, db_path: Path) -> None:
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.db_path = db_path

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def rebuild(self, root: Path, embed: Embedder | None = None) -> IngestReport:
        """Full rebuild, so deleted notes never linger in the index."""
        chunks: list[Chunk] = []
        seen: set[str] = set()
        skipped: list[str] = []
        duplicates = files = 0
        for path in iter_notes(root):
            try:
                parsed = parse_note(path, root)
            except Exception as exc:  # one malformed note must not stop ingestion
                skipped.append(f"{path.name}: {type(exc).__name__}")
                continue
            files += 1
            for chunk in parsed:
                if chunk.fingerprint in seen:
                    duplicates += 1
                    continue
                seen.add(chunk.fingerprint)
                chunks.append(chunk)
        vectors = embed([f"{c.heading}\n{c.text}" for c in chunks]) if embed and chunks else None
        with closing(self._connect()) as db, db:
            db.execute("DROP TABLE IF EXISTS chunks")
            db.execute("DROP TABLE IF EXISTS fts")
            db.execute(
                "CREATE TABLE chunks(id INTEGER PRIMARY KEY, source TEXT, heading TEXT, text TEXT,"
                " start_line INT, end_line INT, topic TEXT, confidence TEXT, category TEXT, vector TEXT)"
            )
            db.execute("CREATE VIRTUAL TABLE fts USING fts5(heading, topic, text, tokenize='porter unicode61')")
            for number, c in enumerate(chunks, start=1):
                vector = json.dumps(vectors[number - 1]) if vectors else None
                db.execute(
                    "INSERT INTO chunks VALUES(?,?,?,?,?,?,?,?,?,?)",
                    (number, c.source, c.heading, c.text, c.start_line, c.end_line,
                     c.topic, c.confidence, c.category, vector),
                )
                db.execute("INSERT INTO fts(rowid, heading, topic, text) VALUES(?,?,?,?)",
                           (number, c.heading, c.topic, c.text))
        return IngestReport(files, len(chunks), duplicates, tuple(skipped))

    def search(
        self, query: str, k: int = 5, category: str | None = None, embed: Embedder | None = None
    ) -> list[Hit]:
        if not self.db_path.is_file():
            return []
        words = [w for w in re.findall(r"\w+", query.lower()) if w not in _STOPWORDS]
        rankings: list[list[int]] = []
        with closing(self._connect()) as db:
            if words:
                match = " OR ".join(f'"{w}"' for w in dict.fromkeys(words))
                rows = db.execute(
                    "SELECT rowid FROM fts WHERE fts MATCH ? ORDER BY bm25(fts, 3.0, 2.0, 1.0) LIMIT 50",
                    (match,),
                ).fetchall()
                rankings.append([r[0] for r in rows])
            if embed:
                q = embed([query])[0]
                scored = [
                    (_cosine(q, json.loads(vector)), rowid)
                    for rowid, vector in db.execute("SELECT id, vector FROM chunks WHERE vector IS NOT NULL")
                ]
                rankings.append([rowid for _, rowid in sorted(scored, reverse=True)[:50]])
            fused: dict[int, float] = {}
            for ranking in rankings:  # reciprocal rank fusion
                for rank, rowid in enumerate(ranking, start=1):
                    fused[rowid] = fused.get(rowid, 0.0) + 1.0 / (60 + rank)
            hits: list[Hit] = []
            for rowid, score in sorted(fused.items(), key=lambda item: (-item[1], item[0])):
                row = db.execute(
                    "SELECT source, heading, text, start_line, end_line, topic, confidence, category"
                    " FROM chunks WHERE id=?", (rowid,),
                ).fetchone()
                chunk = Chunk(*row)
                if category is None or chunk.category == category:
                    hits.append(Hit(chunk, score))
                if len(hits) == k:
                    break
        return hits


def _cosine(a: list[float], b: list[float]) -> float:
    norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return sum(x * y for x, y in zip(a, b, strict=True)) / norm if norm else 0.0
