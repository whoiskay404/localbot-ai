from pathlib import Path
import json


def chunk_markdown(text: str, source: str, max_chars: int = 1200) -> list[dict]:
    sections = text.split("\n## ")
    chunks: list[dict] = []
    for idx, raw in enumerate(sections):
        part = raw if idx == 0 else f"## {raw}"
        part = part.strip()
        if not part:
            continue
        for i in range(0, len(part), max_chars):
            piece = part[i : i + max_chars].strip()
            if piece:
                chunks.append(
                    {
                        "source": source,
                        "chunk_index": len(chunks),
                        "content": piece,
                    }
                )
    return chunks


def build_corpus(kb_dir: str = "knowledge-base", out_file: str = "chunks.jsonl") -> None:
    kb_path = Path(kb_dir)
    all_chunks: list[dict] = []
    for md_file in sorted(kb_path.rglob("*.md")):
        content = md_file.read_text(encoding="utf-8")
        all_chunks.extend(chunk_markdown(content, str(md_file)))

    Path(out_file).write_text(
        "\n".join(json.dumps(item) for item in all_chunks) + ("\n" if all_chunks else ""),
        encoding="utf-8",
    )
    print(f"Indexed {len(all_chunks)} chunks from {kb_dir} -> {out_file}")


if __name__ == "__main__":
    build_corpus()
