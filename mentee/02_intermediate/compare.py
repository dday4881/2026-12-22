"""2~4교시 추가 예제. 각 교시 결과는 해당 폴더의 outputs/comparison에만 기록합니다."""
import json, sys
from pathlib import Path
import cv2, numpy as np, pymupdf
from bs4 import BeautifulSoup
from openpyxl import load_workbook
from common.runtime import ROOT, FOLDERS, load_stage
SOURCE = ROOT.parents[1] / 'practice_data' / 'documents'


def document_order():
    # 한 줄씩 저장한 표지에서 왼쪽 열을 먼저 읽도록 x, y 범위를 제한합니다.
    with pymupdf.open(SOURCE/'two_columns.pdf') as doc:
        page = doc[0]
        lines = page.get_text(clip=pymupdf.Rect(0,150,612,290)).strip().splitlines()
        columns = [page.get_text(clip=pymupdf.Rect(x,150,x+298,290)).strip().splitlines()
                   for x in (12,310)]
    with pymupdf.open(SOURCE/'scan.pdf') as doc:
        lengths = [len(p.get_text().strip()) for p in doc]
    # 글자가 보이지만 텍스트가 없는 예제입니다. 빈 페이지 판정 전에 이미지를 확인하세요.
    return dict(line_order=lines, column_order=columns, scan_text_lengths=lengths)


def structure():
    # data_only는 Excel이 마지막에 저장한 값만 읽습니다. 수식이 있어도 캐시는 비어 있을 수 있습니다.
    path = SOURCE/'review.xlsx'
    book = load_workbook(path, data_only=False)
    values = load_workbook(path, data_only=True)
    try:
        sheet = book.active
        cells = dict(merged=sorted(map(str,sheet.merged_cells.ranges)), formula=sheet["D5"].value,
                     cached=values.active["D5"].value, calculated=sheet["B5"].value-sheet["C5"].value)
    finally:
        book.close()
        values.close()
    soup = BeautifulSoup((SOURCE/'bulletin.html').read_text(encoding='utf8'), 'html.parser')
    # 바로 아래의 본문 문단만 고릅니다. 광고와 메뉴를 제외하고 표는 행별로 나눕니다.
    body = [p.get_text(strip=True) for p in soup.select("article#notice > p")]
    rows = [[c.get_text(strip=True) for c in r.select("td")] for r in soup.select("#notice tbody tr")]
    return dict(excel=cells, paragraphs=body, table=rows)


def ocr(out):
    engine = load_stage(4)
    ready = engine.check_tesseract()
    ref = (SOURCE/'ocr/reference.txt').read_text(encoding='utf8').strip()
    results = []
    for path in sorted((SOURCE/'ocr').glob('*.png')):
        gray = cv2.imdecode(np.frombuffer(path.read_bytes(), dtype=np.uint8), cv2.IMREAD_GRAYSCALE)
        # Otsu가 기준을 고릅니다. 255는 밝은 영역에 줄 출력값입니다.
        threshold, binary = cv2.threshold(gray,0,255,cv2.THRESH_BINARY | cv2.THRESH_OTSU)
        cv2.imencode('.png',binary)[1].tofile(out/(path.stem+'_otsu.png'))
        for method, image in [('gray',gray),('otsu',binary)]:
            row = dict(case=path.stem, method=method, threshold=threshold if method=='otsu' else None,
                       status='not_run', text=None, cer=None)
            if ready['available']:
                import pytesseract
                try:
                    # psm 7은 한 줄짜리 입력에 맞춘 옵션입니다. 다른 레이아웃에 그대로 적용하지 않습니다.
                    text = pytesseract.image_to_string(image,lang='eng',config='--psm 7',timeout=12)
                    text = ' '.join(text.split())
                    row.update(status='ok' if text else 'empty', text=text,
                               cer=round(engine.edit_distance(ref,text)/len(ref),4))
                except (RuntimeError,OSError) as exc:
                    row.update(status='error',reason=str(exc))
            results.append(row)
    return dict(engine=ready,reference=ref,results=results)


if __name__=='__main__':
    if sys.argv[1:] not in (['2'],['3'],['4']):
        raise SystemExit('예시 명령  python compare.py 2')
    hour = int(sys.argv[1])
    out = ROOT / FOLDERS[hour-1] / "outputs" / "comparison"
    out.mkdir(parents=True, exist_ok=True)
    result = document_order() if hour==2 else structure() if hour==3 else ocr(out)
    text = json.dumps(result, ensure_ascii=False, indent=2)
    (out / 'result.json').write_text(text,encoding='utf8')
    print(text)
    print(out / 'result.json')
