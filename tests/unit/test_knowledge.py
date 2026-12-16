from localbot.knowledge.index import KnowledgeIndex
from localbot.knowledge.notes import parse_note


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_citation_lines_match_the_original_file(tmp_path):
    note = tmp_path / "web" / "n.md"
    write(note, "---\ntopic: T\nconfidence: high\n---\n# Title\n\nfirst line\nsecond line\n")
    (chunk,) = parse_note(note, tmp_path)
    lines = note.read_text().split("\n")
    assert lines[chunk.start_line - 1 : chunk.end_line] == ["first line", "second line"]
    assert (chunk.category, chunk.confidence) == ("web", "high")


def test_hash_inside_code_fence_is_not_a_heading(tmp_path):
    write(tmp_path / "n.md", "# A\n```sh\n# comment\nls\n```\n")
    (chunk,) = parse_note(tmp_path / "n.md", tmp_path)
    assert "# comment" in chunk.text


def test_ingest_dedupes_skips_templates_and_redacts(tmp_path):
    notes = tmp_path / "notes"
    write(notes / "a.md", "# A\nssrf metadata " + "AKIA" + "ABCDEFGHIJKLMNOP\n")
    write(notes / "b.md", "# A\nssrf metadata " + "AKIA" + "ABCDEFGHIJKLMNOP\n")
    write(notes / "templates" / "t.md", "# T\ntemplate words\n")
    index = KnowledgeIndex(tmp_path / "db.sqlite")
    report = index.rebuild(notes)
    assert (report.files, report.chunks, report.duplicates) == (2, 1, 1)
    (hit,) = index.search("ssrf")
    assert "AKIA" not in hit.chunk.text
    assert index.search("template") == []


def test_rebuild_forgets_deleted_notes(tmp_path):
    notes = tmp_path / "notes"
    write(notes / "a.md", "# A\nalpha\n")
    index = KnowledgeIndex(tmp_path / "db.sqlite")
    index.rebuild(notes)
    (notes / "a.md").unlink()
    index.rebuild(notes)
    assert index.search("alpha") == []


def test_query_syntax_cannot_break_fts(tmp_path):
    write(tmp_path / "n" / "a.md", "# A\nalpha\n")
    index = KnowledgeIndex(tmp_path / "db.sqlite")
    index.rebuild(tmp_path / "n")
    assert index.search('alpha" OR NEAR( *')
    assert index.search('"*()') == []


def test_dense_ranking_is_fused(tmp_path):
    write(tmp_path / "n" / "a.md", "# A\nalpha\n")
    write(tmp_path / "n" / "b.md", "# B\nbravo\n")

    def embed(texts):
        return [[1.0, 0.0] if "bravo" in t or t == "zulu" else [0.0, 1.0] for t in texts]

    index = KnowledgeIndex(tmp_path / "db.sqlite")
    index.rebuild(tmp_path / "n", embed=embed)
    assert index.search("zulu", k=1, embed=embed)[0].chunk.source == "b.md"
