"""수업용 검사. 독립 실행은 해당 교시만, 통합 실행은 현재 난이도만 검사한다."""
import ast
import hashlib
import re
from pathlib import Path

from common.runtime import ROOT, FOLDERS, MODULES, sources_of


def practice_files(root=ROOT):
    return [Path(root) / f / (m + ".py") for f, m in zip(FOLDERS, MODULES)]


def code_signature(root=ROOT):
    """주석·줄바꿈만 바뀐 경우에는 기존 실행을 계속 사용할 수 있다."""
    digest = hashlib.sha256()
    for path in practice_files(root):
        syntax = ast.parse(path.read_text(encoding="utf-8-sig"))
        digest.update(ast.dump(syntax).encode("utf-8"))
    return digest.hexdigest()


def unfinished(source):
    """남아 있는 예외와 내용이 없는 학습 구간을 찾는다. 풀이의 타당성은 테스트에서 확인한다."""
    tree = ast.parse(source)
    pattern = r"(?ms)^[ \t]*# TODO (20261222-[BIA]-\d{2}-\d{2}) ·[^\n]*\n(.*?)^[ \t]*# END TODO \1[ \t]*$"
    missing = []
    for block in re.finditer(pattern, source):
        lines = (s.strip() for s in block[2].splitlines())
        if not any(s.partition("#")[0].strip() not in ("", "pass", "...") for s in lines):
            missing.append(block[1])
    for node in ast.walk(tree):
        if not isinstance(node, ast.Raise):
            continue
        exc = node.exc
        kind = exc.func if isinstance(exc, ast.Call) else exc
        if isinstance(kind, ast.Name) and kind.id == "NotImplementedError":
            tag = re.search(r"20261222-[BIA]-\d{2}-\d{2}", ast.unparse(exc))
            missing.append(tag[0] if tag else f"{node.lineno}행")
    return list(dict.fromkeys(missing))


def require_code(hour=None, root=ROOT):
    problems = []
    for n, path in enumerate(practice_files(root), 1):
        if hour is not None and n != hour:
            continue
        try:
            tags = unfinished(path.read_text(encoding="utf-8-sig"))
        except SyntaxError as error:
            raise ValueError(f"{path.name} {error.lineno}행 문법 오류 · {error.msg}") from error
        if tags:
            problems.append(f"{n}교시 {path.name} · {', '.join(tags)}")
    if problems:
        raise NotImplementedError("미완성 과제입니다. 안내에 따라 예외 줄을 구현으로 바꾸세요.\n" +
                                  "\n".join(problems))


def blank(value):
    text = str(value if value is not None else "").strip()
    return not text or "[작성" in text


def require_review(ctx):
    """공통 원천이 있는 실습에서만 6교시 고정 양식의 필수 입력을 검사한다."""
    if not any(s["provided"] for s in sources_of(ctx, "image")):
        return
    from openpyxl import load_workbook
    path = ctx["root"] / "reports" / "label_review.xlsx"
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        sheet = book.active
        if sheet["A8"].value != "chelsea.png":
            raise ValueError("label_review.xlsx A8의 공통 이미지 파일명을 복구하세요.")
        keys = {"B8": "분류 번호 / 이름", "C8": "이미지를 보고 판단한 근거", "D8": "검수 상태"}
        missing = [f"{cell}({name})" for cell, name in keys.items() if blank(sheet[cell].value)]
        if missing:
            raise ValueError("6교시 reports/label_review.xlsx에 " + ", ".join(missing)
                             + " 입력 후 저장하고 닫으세요.")
        if str(sheet["D8"].value).split("·")[0].strip() not in ("review_required", "reviewed", "excluded"):
            raise ValueError("label_review.xlsx D8에 검수 상태를 입력하세요. 공통 실습은 review_required입니다.")
    finally:
        book.close()


def check_ocr(result):
    """선택 엔진 부재와 엔진을 호출한 뒤의 실패를 구분한다."""
    if result.get("status") in ("failed", "empty_result"):
        detail = result.get("reason") or "인식된 글자가 없습니다."
        raise ValueError(f"4교시 OCR 오류 · {detail} · ocr.json과 04번 코드를 확인하세요.")
