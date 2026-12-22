import hashlib
import json
from pathlib import Path
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
INPUT_DIR = BASE_DIR / "data" / "input"
OUTPUT_DIR = BASE_DIR / "data" / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CHUNK_SIZE = 350
OVERLAP = 50


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def make_chunks(text: str, doc_id: str, source_sha: str, page_num, content_type: str, parser: str):
    chunks = []
    n = len(text)
    if n == 0:
        return chunks

    step = CHUNK_SIZE - OVERLAP
    start = 0
    while start < n:
        end = min(start + CHUNK_SIZE, n)
        piece = text[start:end]
        if piece.strip():
            raw_key = f"{source_sha}|{page_num}|{content_type}|{CHUNK_SIZE}|{OVERLAP}|{start}|{end}"
            chunks.append({
                "chunk_id": sha256_text(raw_key),
                "document_id": doc_id,
                "source_sha256": source_sha,
                "page_number": page_num,
                "content_type": content_type,
                "parser": parser,
                "start_char": start,
                "end_char": end,
                "chunk_size": CHUNK_SIZE,
                "overlap": OVERLAP,
                "text": piece,
            })
        if end == n:
            break
        start += step
    return chunks


def main():
    all_chunks = []
    doc_records = 0
    empty_pages = 0

    for json_file in sorted(OUTPUT_DIR.glob("*.json")):
        if json_file.name.startswith("_") or json_file.name in {"quality_report.json", "sheet_profile.json"}:
            continue

        data = json.loads(json_file.read_text(encoding="utf-8"))

        if isinstance(data, dict) and "pages" in data:
            doc_records += 1
            src_name = data.get("file_name", json_file.stem + ".pdf")
            src_path = INPUT_DIR / src_name
            src_sha = sha256_file(src_path) if src_path.exists() else sha256_text(src_name)

            for p in data["pages"]:
                p_num = p.get("page") or p.get("page_number")
                p_text = p.get("text", "")
                if not p_text.strip():
                    empty_pages += 1
                    continue
                all_chunks.extend(
                    make_chunks(p_text, src_name, src_sha, p_num, "page_text", "pymupdf")
                )

        elif isinstance(data, dict) and ("paragraphs" in data or "headings" in data):
            doc_records += 1
            src_name = data.get("file_name", json_file.stem + ".html")
            src_path = INPUT_DIR / src_name
            src_sha = sha256_file(src_path) if src_path.exists() else sha256_text(src_name)

            body_parts = [h.get("text", "") for h in data.get("headings", [])] + data.get("paragraphs", [])
            full_text = "\n".join(t for t in body_parts if t.strip())
            if full_text:
                all_chunks.extend(
                    make_chunks(full_text, src_name, src_sha, None, "html_body", "bs4")
                )

    chunks_path = OUTPUT_DIR / "chunks.jsonl"
    with open(chunks_path, "w", encoding="utf-8") as f:
        for c in all_chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")

    unique_ids = len({c["chunk_id"] for c in all_chunks})
    empty_chunks = sum(1 for c in all_chunks if not c["text"].strip())
    invalid_offsets = sum(1 for c in all_chunks if not (0 <= c["start_char"] < c["end_char"]))

    report = {
        "status": "review_required",
        "approved": False,
        "chunk_size": CHUNK_SIZE,
        "overlap": OVERLAP,
        "processed_documents": doc_records,
        "total_chunks": len(all_chunks),
        "unique_chunk_ids": unique_ids,
        "empty_pages": empty_pages,
        "empty_chunks": empty_chunks,
        "offset_errors": invalid_offsets,
        "checks": [
            {"rule_id": "DOC-001", "status": "pass" if empty_pages == 0 else "review_required"},
            {"rule_id": "DOC-002", "status": "review_required", "note": "표 구조 및 읽기 순서 수동 검토 필요"},
            {"rule_id": "CHK-001", "status": "pass" if empty_chunks == 0 else "failed"},
            {"rule_id": "CHK-002", "status": "pass" if unique_ids == len(all_chunks) and invalid_offsets == 0 else "failed"},
            {"rule_id": "IMG-001", "status": "review_required", "note": "학습용 라벨 승인 보류"},
            {"rule_id": "REC-001", "status": "pass"},
        ]
    }
    report_path = OUTPUT_DIR / "quality_report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    lengths = [len(c["text"]) for c in all_chunks]
    plt.figure(figsize=(8.4, 2.8), dpi=200)
    plt.hist(lengths, bins=26, range=(0, CHUNK_SIZE), color="#1B6CA8", edgecolor="white", linewidth=0.5)
    plt.title(f"Chunk size={CHUNK_SIZE}, overlap={OVERLAP} | n={len(lengths)}", fontsize=11, fontweight="bold")
    plt.xlabel("Chunk length (characters)", fontsize=9)
    plt.ylabel("Count", fontsize=9)
    plt.grid(axis="y", linestyle="-", alpha=0.25)
    plt.tight_layout()
    png_path = OUTPUT_DIR / "chunk_lengths.png"
    plt.savefig(png_path, dpi=200)
    plt.close()

    print(f"[완료] 총 문서: {doc_records}개 / 총 Chunk: {len(all_chunks)}개")
    print(f" - {chunks_path}")
    print(f" - {report_path}")
    print(f" - {png_path}")


if __name__ == "__main__":
    main()
