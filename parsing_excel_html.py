import json
from pathlib import Path
import openpyxl
from bs4 import BeautifulSoup


def parse_excel_file(xlsx_path: Path) -> tuple[list[dict], dict]:
    """
    Excel 파일(.xlsx)의 시트 목록, 병합 셀, 헤더, 데이터 행을 검사하고 추출합니다.
    """
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    sheet_profiles = []
    all_records = []

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        merged_ranges = [str(rng) for rng in ws.merged_cells.ranges]

        rows = list(ws.iter_rows(values_only=True))
        non_empty_rows = [r for r in rows if any(cell is not None for cell in r)]

        if not non_empty_rows:
            sheet_profiles.append({
                "file_name": xlsx_path.name,
                "sheet_name": sheet_name,
                "max_row": ws.max_row,
                "max_col": ws.max_column,
                "merged_cells": merged_ranges,
                "merged_count": len(merged_ranges),
                "headers": [],
                "data_row_count": 0
            })
            continue

        # 첫 번째 비어있지 않은 행을 헤더로 인식
        raw_headers = non_empty_rows[0]
        headers = [
            str(h).strip() if h is not None else f"col_{idx+1}"
            for idx, h in enumerate(raw_headers)
        ]

        data_rows = non_empty_rows[1:]
        sheet_profiles.append({
            "file_name": xlsx_path.name,
            "sheet_name": sheet_name,
            "max_row": ws.max_row,
            "max_col": ws.max_column,
            "merged_cells": merged_ranges,
            "merged_count": len(merged_ranges),
            "headers": headers,
            "data_row_count": len(data_rows)
        })

        for row_idx, row_vals in enumerate(data_rows, start=2):
            record = {
                "_source_file": xlsx_path.name,
                "_sheet_name": sheet_name,
                "_excel_row": row_idx
            }
            for col_idx, header in enumerate(headers):
                val = row_vals[col_idx] if col_idx < len(row_vals) else None
                record[header] = val
            all_records.append(record)

    wb.close()
    profile_summary = {
        "file_name": xlsx_path.name,
        "sheet_count": len(wb.sheetnames),
        "sheets": sheet_profiles
    }
    return all_records, profile_summary


def parse_html_file(html_path: Path) -> dict:
    """
    HTML 파일(.html)에서 불필요 태그(script, style, nav 등)를 제외하고
    문서 제목, 본문 문단(p), 하이퍼링크(a)를 구조화하여 추출합니다.
    """
    raw_html = html_path.read_text(encoding="utf-8", errors="replace")
    soup = BeautifulSoup(raw_html, "html.parser")

    # 불필요 노이즈 태그 제거
    excluded_tags = ["script", "style", "noscript", "iframe"]
    for tag in soup(excluded_tags):
        tag.decompose()

    doc_title = soup.title.get_text(strip=True) if soup.title else ""
    headings = [
        {"tag": h.name, "text": h.get_text(" ", strip=True)}
        for h in soup.find_all(["h1", "h2", "h3"])
        if h.get_text(strip=True)
    ]
    paragraphs = [
        p.get_text(" ", strip=True)
        for p in soup.find_all("p")
        if p.get_text(strip=True)
    ]
    links = [
        {
            "text": a.get_text(" ", strip=True),
            "href": a.get("href", "").strip()
        }
        for a in soup.find_all("a")
        if a.get_text(strip=True) or a.get("href")
    ]

    return {
        "file_name": html_path.name,
        "title": doc_title,
        "headings": headings,
        "paragraphs": paragraphs,
        "links": links,
        "stats": {
            "heading_count": len(headings),
            "paragraph_count": len(paragraphs),
            "link_count": len(links)
        }
    }


def main():
    base_dir = Path(__file__).resolve().parent
    input_dir = base_dir / "data" / "input"
    output_dir = base_dir / "data" / "output"

    input_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    xlsx_files = sorted(input_dir.glob("*.xlsx"))
    html_files = sorted(list(input_dir.glob("*.html")) + list(input_dir.glob("*.htm")))

    if not xlsx_files and not html_files:
        print(f"[안내] 입력 폴더에 .xlsx 또는 .html 파일이 없습니다: {input_dir}")
        return

    # 1. Excel 파싱 -> excel_records.jsonl & sheet_profile.json
    combined_records = []
    combined_profiles = []
    for x_path in xlsx_files:
        try:
            records, profile = parse_excel_file(x_path)
            combined_records.extend(records)
            combined_profiles.append(profile)
            print(f"[Excel 완료] {x_path.name} -> 레코드 {len(records)}건 추출")
        except Exception as e:
            print(f"[Excel 오류] {x_path.name}: {e}")

    records_out = output_dir / "excel_records.jsonl"
    with open(records_out, "w", encoding="utf-8") as f:
        for rec in combined_records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    profile_out = output_dir / "sheet_profile.json"
    with open(profile_out, "w", encoding="utf-8") as f:
        json.dump(combined_profiles, f, ensure_ascii=False, indent=2)

    # 2. HTML 파싱 -> html_document.json
    html_docs = []
    for h_path in html_files:
        try:
            doc_data = parse_html_file(h_path)
            html_docs.append(doc_data)
            print(f"[HTML 완료] {h_path.name} -> 제목 {doc_data['stats']['heading_count']}개, 본문 {doc_data['stats']['paragraph_count']}개, 링크 {doc_data['stats']['link_count']}개")
        except Exception as e:
            print(f"[HTML 오류] {h_path.name}: {e}")

    html_out = output_dir / "html_document.json"
    with open(html_out, "w", encoding="utf-8") as f:
        json.dump(html_docs if len(html_docs) != 1 else html_docs[0], f, ensure_ascii=False, indent=2)

    print(f"\n[전체 저장 완료] {output_dir}")


if __name__ == "__main__":
    main()
