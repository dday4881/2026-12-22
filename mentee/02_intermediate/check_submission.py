"""난이도 폴더에서 python check_submission.py로 제출 직전에 실행한다."""
from importlib import import_module
from pathlib import Path
import sys
from xml.etree import ElementTree
from zipfile import ZipFile

from openpyxl import load_workbook
from common.course_checks import blank, require_code, require_review
from common.runtime import ROOT, FOLDERS, context, read_json, safe_child


# 제공된 Word 양식에서 제목 행을 제외한 최소 항목 수
WORD = {
    "data_quality_plan": 10,
    "preprocessing_design": 10,
    "labeling_guideline": 9,
    "quality_assessment_report": 9,
    "preprocessing_report": 9,
    "dataset_specification": 9,
}
EXCEL = {
    "source_inventory": ("CD", 15),
    "label_review": ("BCD", 8),
    "chunk_metadata_spec": ("BCD", 14),
}


def check_word(path, minimum):
    with ZipFile(path) as archive:
        doc = ElementTree.fromstring(archive.read("word/document.xml"))
        rows = doc.findall(".//{*}tbl/{*}tr")[1:]
        missing = []
        if len(rows) < minimum:
            missing.append("제공 양식의 필수 표 행 확인")
        for num, row in enumerate(rows, 2):
            cells = ["".join(x.text or "" for x in cell.findall(".//{*}t"))
                     for cell in row.findall("{*}tc")]
            if len(cells) < 2 or blank(cells[0]) or blank(cells[1]):
                missing.append(f"{num}행 " + (cells[0] if cells else ""))
        if path.stem in ("quality_assessment_report", "preprocessing_report"):
            if not doc.findall(".//{*}blip") or not any(n.startswith("word/media/") for n in archive.namelist()):
                missing.append("실행 그래프 그림 삽입")
        return missing


def check_excel(path, columns, last):
    book = load_workbook(path, data_only=True)
    try:
        sheet = book.active
        cells = ["B3", "B4"] + [f"{col}{row}" for row in range(8, last + 1) for col in columns]
        return [address for address in cells if blank(sheet[address].value)]
    finally:
        book.close()


def document_issues(folder):
    problems = []
    for name, count in WORD.items():
        path = folder / (name + ".docx")
        try:
            fields = check_word(path, count)
        except Exception as exc:
            fields = [f"파일 또는 형식 확인 ({type(exc).__name__})"]
        if fields:
            problems.append(path.name + " · " + ", ".join(fields))
    for name, spec in EXCEL.items():
        path = folder / (name + ".xlsx")
        try:
            cells = check_excel(path, *spec)
        except Exception as exc:
            cells = [f"파일 또는 형식 확인 ({type(exc).__name__})"]
        if cells:
            problems.append(path.name + " · " + ", ".join(cells))
    return problems


def main():
    errors = []
    try:
        require_code()
        print("[코드] 남은 미완성 표시 없음")
    except Exception as exc:
        errors.append(str(exc))
    try:
        require_review(context())
    except Exception as exc:
        errors.append(str(exc))
    if not errors:
        try:
            outputs = ROOT / FOLDERS[7] / "outputs"
            current = safe_child(outputs, read_json(outputs / "latest.json")["run"])
            verifier = import_module(FOLDERS[7] + ".verify_outputs")
            summary = verifier.verify(current)
            print("[산출물]", summary["status"], current.name)
        except FileNotFoundError:
            errors.append("8교시 산출물 누락 · main.py를 완료한 뒤 다시 실행하세요.")
        except Exception as exc:
            errors.append(str(exc))
    docs = document_issues(ROOT / "reports")
    print(f"[문서] 필수 입력 확인 {9 - len(docs)}/9")
    errors.extend(docs)
    for problem in errors:
        print("•", problem, file=sys.stderr)
    if errors:
        return 1
    print("제출 형식 검사 통과 · 문서의 판단 근거와 실제 실행값, 그래프의 일치는 직접 대조하세요.")
    print("기능 테스트는 별도로 실행합니다. 최종 상태는 review_required이며 학습·운영 승인은 별도입니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
