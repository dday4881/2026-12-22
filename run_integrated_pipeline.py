import argparse
import csv
import hashlib
import json
import shutil
import uuid
from datetime import datetime
from pathlib import Path

import fitz  # PyMuPDF
import matplotlib.pyplot as plt
import openpyxl
from bs4 import BeautifulSoup
from PIL import Image, ImageOps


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


def find_source_file(base_dir: Path, filename: str, rel_subpath: str) -> Path:
    """semester_02_datasets 하위 경로 또는 data/input에서 실제 원천 파일을 탐색합니다."""
    candidates = [
        base_dir / "semester_02_datasets" / rel_subpath,
        base_dir / "data" / "input" / filename,
        base_dir / filename,
    ]
    for c in candidates:
        if c.is_file():
            return c
    # 재귀 탐색
    for p in base_dir.rglob(filename):
        if p.is_file() and "outputs" not in p.parts:
            return p
    raise FileNotFoundError(f"원천 파일을 찾을 수 없습니다: {filename}")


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


def process_pdf(pdf_path: Path):
    src_sha = sha256_file(pdf_path)
    doc = fitz.open(pdf_path)
    documents = []
    chunks = []
    extracted_tables = []
    empty_pages = 0

    for idx, page in enumerate(doc, start=1):
        text = page.get_text("text") or ""
        if not text.strip():
            empty_pages += 1

        documents.append({
            "document_id": pdf_path.name,
            "source_sha256": src_sha,
            "file_name": pdf_path.name,
            "content_type": "page_text",
            "page_number": idx,
            "page_count": len(doc),
            "parser": "pymupdf",
            "text": text,
        })

        chunks.extend(
            make_chunks(text, pdf_path.name, src_sha, idx, "page_text", "pymupdf")
        )

        # 표 탐지 (PyMuPDF find_tables 지원 시)
        if hasattr(page, "find_tables"):
            tabs = page.find_tables()
            for t_idx, tab in enumerate(tabs.tables, start=1):
                rows = tab.extract()
                for r_idx, row in enumerate(rows, start=1):
                    extracted_tables.append({
                        "source_file": pdf_path.name,
                        "page_number": idx,
                        "table_index": t_idx,
                        "row_index": r_idx,
                        "row_values": " | ".join(str(c or "").strip() for c in row),
                    })

    doc.close()
    return documents, chunks, extracted_tables, empty_pages, src_sha


def process_html(html_path: Path):
    src_sha = sha256_file(html_path)
    raw_html = html_path.read_text(encoding="utf-8", errors="replace")
    soup = BeautifulSoup(raw_html, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    parts = []
    if soup.title and soup.title.get_text(strip=True):
        parts.append(soup.title.get_text(strip=True))
    for el in soup.find_all(["h1", "h2", "h3", "p", "a"]):
        txt = el.get_text(" ", strip=True)
        if txt and txt not in parts:
            parts.append(txt)

    full_text = "\n".join(parts)
    doc_rec = {
        "document_id": html_path.name,
        "source_sha256": src_sha,
        "file_name": html_path.name,
        "content_type": "html_body",
        "page_number": None,
        "page_count": 1,
        "parser": "bs4",
        "text": full_text,
    }
    chunks = make_chunks(full_text, html_path.name, src_sha, None, "html_body", "bs4")
    return [doc_rec], chunks, src_sha


def process_excel(xlsx_path: Path):
    src_sha = sha256_file(xlsx_path)
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    ws = wb.active
    rows_iter = list(ws.iter_rows(values_only=True))
    wb.close()

    if not rows_iter:
        return [], src_sha

    headers = [
        str(h).strip() if h is not None else f"col_{i}"
        for i, h in enumerate(rows_iter[0], start=1)
    ]
    records = []
    for r_idx, row in enumerate(rows_iter[1:], start=2):
        if all(v is None or str(v).strip() == "" for v in row):
            continue
        rec = {
            "_source_file": xlsx_path.name,
            "_sheet_name": ws.title,
            "_excel_row": r_idx,
        }
        for col_name, val in zip(headers, row):
            rec[col_name] = val
        records.append(rec)

    return records, src_sha


def process_image(img_path: Path, out_images_dir: Path):
    src_sha = sha256_file(img_path)
    out_images_dir.mkdir(parents=True, exist_ok=True)
    dest_path = out_images_dir / img_path.name

    with Image.open(img_path) as raw_img:
        img = ImageOps.exif_transpose(raw_img).convert("RGB")
        orig_w, orig_h = img.size
        resized = img.resize((224, 224), Image.Resampling.LANCZOS)
        resized.save(dest_path, format="PNG")

    proc_sha = sha256_file(dest_path)
    label_row = {
        "file_name": img_path.name,
        "orig_width": orig_w,
        "orig_height": orig_h,
        "processed_size": "224x224",
        "mode": "RGB",
        "source_sha256": src_sha,
        "processed_sha256": proc_sha,
        "candidate_class_id": 2,
        "candidate_label": "Cat",
        "approved": False,
    }
    return label_row, src_sha


def save_chart(fig_path: Path, pdf_pages: int, html_docs: int, excel_rows: int, img_count: int, chunk_count: int):
    fig_path.parent.mkdir(parents=True, exist_ok=True)
    categories = ["PDF pages", "HTML docs", "Excel records", "Image files", "Chunks"]
    counts = [pdf_pages, html_docs, excel_rows, img_count, chunk_count]

    plt.figure(figsize=(8.4, 2.8), dpi=200)
    bars = plt.bar(categories, counts, color="#1B6CA8", width=0.58)
    plt.title("Day03 pipeline outputs", fontsize=11, fontweight="bold", pad=8)
    plt.ylabel("Count (different units)", fontsize=9)
    max_val = max(counts) if counts else 10
    plt.ylim(0, max_val * 1.15 + 2)
    plt.grid(axis="y", linestyle="-", alpha=0.25)
    plt.gca().set_axisbelow(True)

    for b, v in zip(bars, counts):
        plt.text(
            b.get_x() + b.get_width() / 2,
            v + max_val * 0.02,
            str(v),
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
        )

    plt.tight_layout()
    plt.savefig(fig_path, dpi=200)
    plt.close()


def run_pipeline(compare_previous: bool = False):
    base_dir = Path(__file__).resolve().parent
    outputs_root = base_dir / "outputs"
    outputs_root.mkdir(parents=True, exist_ok=True)

    prev_runs = sorted(
        [d for d in outputs_root.glob("preprocess_*") if d.is_dir()],
        key=lambda d: d.stat().st_mtime_ns,
    )

    run_id = f"preprocess_{uuid.uuid4().hex[:8]}"
    out_dir = outputs_root / run_id
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. 대표 원천 4종 탐색
    pdf_path = find_source_file(base_dir, "biber.pdf", "06_documents/pdf/biber.pdf")
    html_path = find_source_file(base_dir, "nginx_index.html", "02_semi_structured/html/nginx_index.html")
    xlsx_path = find_source_file(base_dir, "iris_measurements.xlsx", "01_structured/excel/iris_measurements.xlsx")
    img_path = find_source_file(base_dir, "chelsea.png", "03_images/cat/chelsea.png")

    # 2. 형식별 처리 실행
    pdf_docs, pdf_chunks, pdf_tables, empty_pages, pdf_sha = process_pdf(pdf_path)
    html_docs, html_chunks, html_sha = process_html(html_path)
    excel_records, xlsx_sha = process_excel(xlsx_path)
    label_row, img_sha = process_image(img_path, out_dir / "images")

    all_docs = pdf_docs + html_docs
    all_chunks = pdf_chunks + html_chunks

    # 3. 산출물 저장
    with open(out_dir / "documents.jsonl", "w", encoding="utf-8") as f:
        for d in all_docs:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")

    with open(out_dir / "chunks.jsonl", "w", encoding="utf-8") as f:
        for c in all_chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")

    with open(out_dir / "excel_records.jsonl", "w", encoding="utf-8") as f:
        for r in excel_records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    table_fields = ["source_file", "page_number", "table_index", "row_index", "row_values"]
    with open(out_dir / "extracted_tables.csv", "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=table_fields)
        writer.writeheader()
        writer.writerows(pdf_tables)

    with open(out_dir / "labels.csv", "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(label_row.keys()))
        writer.writeheader()
        writer.writerow(label_row)

    # 4. 품질 검증 (quality_report.json)
    unique_chunk_ids = len({c["chunk_id"] for c in all_chunks})
    empty_chunks = sum(1 for c in all_chunks if not c["text"].strip())
    offset_errors = sum(1 for c in all_chunks if not (0 <= c["start_char"] < c["end_char"]))

    quality_report = {
        "status": "review_required",
        "approved": False,
        "delivery": "review_only",
        "chunk_size": CHUNK_SIZE,
        "overlap": OVERLAP,
        "pdf_pages": len(pdf_docs),
        "html_docs": len(html_docs),
        "total_documents": len(all_docs),
        "total_chunks": len(all_chunks),
        "unique_chunk_ids": unique_chunk_ids,
        "empty_pages": empty_pages,
        "empty_chunks": empty_chunks,
        "offset_errors": offset_errors,
        "extracted_table_rows": len(pdf_tables),
        "excel_records": len(excel_records),
        "image_files": 1,
        "checks": [
            {"rule_id": "DOC-001", "status": "pass" if empty_pages == 0 else "review_required"},
            {"rule_id": "DOC-002", "status": "review_required", "note": "PDF 표 구조 및 읽기 순서 수동 검토 필요"},
            {"rule_id": "CHK-001", "status": "pass" if empty_chunks == 0 else "failed"},
            {"rule_id": "CHK-002", "status": "pass" if unique_chunk_ids == len(all_chunks) and offset_errors == 0 else "failed"},
            {"rule_id": "IMG-001", "status": "review_required", "note": "후보 라벨(Cat) 학습 승인 보류"},
            {"rule_id": "REC-001", "status": "pass"},
        ],
    }
    with open(out_dir / "quality_report.json", "w", encoding="utf-8") as f:
        json.dump(quality_report, f, ensure_ascii=False, indent=2)

    # 5. 실행 그래프 생성
    chart_path = out_dir / "figures" / "pipeline_outputs.png"
    save_chart(chart_path, len(pdf_docs), len(html_docs), len(excel_records), 1, len(all_chunks))

    # 6. 파일별 SHA-256 계산 및 Manifest 작성
    files_hash = {}
    for p in sorted(out_dir.rglob("*")):
        if p.is_file() and p.name != "preprocessing_manifest.json":
            rel = p.relative_to(out_dir).as_posix()
            files_hash[rel] = sha256_file(p)

    comparison_status = "not_requested"
    if compare_previous:
        if not prev_runs:
            comparison_status = "first_run_baseline"
        else:
            last_manifest_path = prev_runs[-1] / "preprocessing_manifest.json"
            if last_manifest_path.is_file():
                prev_m = json.loads(last_manifest_path.read_text(encoding="utf-8"))
                core_keys = ["documents.jsonl", "chunks.jsonl", "excel_records.jsonl", "extracted_tables.csv", "labels.csv", "quality_report.json"]
                is_same = all(files_hash.get(k) == prev_m.get("files", {}).get(k) for k in core_keys)
                comparison_status = "pass" if is_same else "diff_detected"

    manifest = {
        "run_id": run_id,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "stage": "completed",
        "status": "review_required",
        "approved": False,
        "delivery": "review_only",
        "previous_stage_comparison": comparison_status,
        "sources": {
            "biber.pdf": {"path": str(pdf_path), "sha256": pdf_sha},
            "nginx_index.html": {"path": str(html_path), "sha256": html_sha},
            "iris_measurements.xlsx": {"path": str(xlsx_path), "sha256": xlsx_sha},
            "chelsea.png": {"path": str(img_path), "sha256": img_sha},
        },
        "counts": {
            "pdf_pages": len(pdf_docs),
            "html_docs": len(html_docs),
            "total_documents": len(all_docs),
            "total_chunks": len(all_chunks),
            "extracted_table_rows": len(pdf_tables),
            "excel_records": len(excel_records),
            "image_files": 1,
        },
        "files": files_hash,
    }
    with open(out_dir / "preprocessing_manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print(f"[완료] 실행 폴더: {out_dir}")
    print(f" - stage: {manifest['stage']} | status: {manifest['status']} | comparison: {comparison_status}")
    print(f" - PDF {len(pdf_docs)}p, HTML {len(html_docs)}건, Excel {len(excel_records)}행, 표 {len(pdf_tables)}행, Chunk {len(all_chunks)}개")
    print(f" - chunks.jsonl SHA-256: {files_hash['chunks.jsonl']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--compare-previous", action="store_true")
    args = parser.parse_args()
    run_pipeline(compare_previous=args.compare_previous)
