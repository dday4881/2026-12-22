"""3교시: Excel 레코드와 HTML 본문은 서로 다른 출력으로 관리합니다."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.runtime import *
from openpyxl import load_workbook
from bs4 import BeautifulSoup

def inspect_excel(path):
    wb=load_workbook(path,data_only=False,read_only=False)
    try:
        # ANSWER 20261222-A-03-01 · 일반 표와 병합 양식 구분하기 [필수]
        # [1. 목적] 병합된 제목이 여러 줄인 보고서를 관측값이 한 줄씩 들어 있는 표처럼 읽으면 열 이름과 값이
        #    어긋납니다.
        # [2. 입력] wb를 일반 모드로 열었습니다. 아래 finally가 통합 문서를 닫습니다.
        # [3. 처리] merged_cells.ranges의 각 범위 객체를 문자열로 바꿔 JSON에 기록합니다.
        #    일반 모드에서 구조를 조사하고 데이터 행은 별도의 읽기 전용 함수로 가져옵니다.
        # [4. 확인] sheet_profile.json과 report_layout_profile.json에서
        #    merged의 차이를 대조하세요.
        sheets = []
        for sheet in wb.worksheets:
            sheets.append({
                "sheet": sheet.title,
                "rows": sheet.max_row,
                "columns": sheet.max_column,
                "merged": [str(region) for region in sheet.merged_cells.ranges],
            })
        return sheets
        # END ANSWER 20261222-A-03-01
    finally:wb.close()

def excel_records(s):
    path=s['path'];wb=load_workbook(path,data_only=True,read_only=True)
    try:
        # ANSWER 20261222-A-03-02 · 설정한 워크시트 확인하기 [필수]
        # [1. 목적] 활성 시트는 마지막으로 저장한 화면에 따라 달라집니다. 잘못된 시트가 정상 데이터로 섞이는
        #    것을 막습니다.
        # [2. 입력] s의 sheet가 읽어야 할 이름이고 wb는 방금 연 통합 문서입니다.
        # [3. 처리] wb.sheetnames에서 정확한 이름을 확인한 뒤 이름으로 접근합니다. 설정이 틀릴 때
        #    첫 시트로 대체하면 오류를 추적하기 어렵습니다.
        # [4. 확인] Iris 시트는 읽히고, 테스트에서 존재하지 않는 시트를 지정하면 중단되어야 합니다.
        if s['sheet'] not in wb.sheetnames:
            raise ValueError(f"Sheet 없음: {s['sheet']}")
        # END ANSWER 20261222-A-03-02
        rows=iter(wb[s['sheet']].iter_rows(min_row=s['header_row'],values_only=True))
        # ANSWER 20261222-A-03-03 · 설정한 헤더 행 읽기 [필수]
        # [1. 목적] 헤더를 일반 관측값에서 분리하고 실제 열 순서와 설정이 맞는지 확인합니다.
        # [2. 입력] rows는 설정된 header_row에서 시작하는 반복자입니다. 아직 첫 항목을 꺼내지
        #    않았습니다.
        # [3. 처리] next의 두 번째 인자는 반복자가 비었을 때의 기본값입니다. 헤더를 소비한 같은 반복자를
        #    이어 쓰면 첫 데이터 행을 건너뛰지 않습니다.
        # [4. 확인] 공통 자료는 제목이 5개이고 excel_records.jsonl의 첫 데이터는
        #    excel_row가 2입니다.
        headers = next(rows, None)
        # END ANSWER 20261222-A-03-03
        expected=s['headers']
        if headers is None or list(headers)!=expected or not expected or len(set(expected))!=len(expected):raise ValueError('Excel Header 불일치. 설정/원천 확인')
        records=[]
        for i,r in enumerate(rows,s['header_row']+1):
            if all(v is None for v in r):continue
            # ANSWER 20261222-A-03-04 · 제목과 행 값을 정확히 연결하기 [필수]
            # [1. 목적] 길이가 다른 두 열 목록을 바로 결합하면 초과 값이 사라져도 발견하기 어렵습니다.
            # [2. 입력] headers는 검증된 제목 묶음이고 r은 빈 행을 제외한 현재 데이터 행입니다.
            # [3. 처리] zip은 더 짧은 입력이 끝날 때 멈춥니다. 길이를 확인한 뒤 dict로 바꿉니다. 제목이
            #    중복되면 값이 덮어써지므로 앞에서도 헤더 중복을 검사합니다.
            # [4. 확인] excel_records.jsonl에서 첫 행 values에 다섯 필드가 있고
            #    species가 원본과 일치하는지 확인하세요.
            if len(r) != len(headers):
                raise ValueError('Excel 열 수 불일치')
            values = dict(zip(headers, r))
            # END ANSWER 20261222-A-03-04
            records.append({'source_file':path.name,'source_sha256':s['sha256'],'sheet':s['sheet'],'excel_row':i,'values':values})
        if not records:raise ValueError('Excel 유효 레코드 없음')
        return records
    finally:wb.close()

def parse_html(path):
    soup=BeautifulSoup(Path(path).read_bytes(),'html.parser')
    for node in soup.select('script, style, nav, footer'):node.decompose()
    body=soup.find('main') or soup.find('article') or soup.body or soup
    # ANSWER 20261222-A-03-05 · HTML 본문 경계 보존하기 [필수]
    # [1. 목적] 인접한 제목과 문장이 붙으면 검색어가 달라지고 문단의 경계가 사라집니다.
    # [2. 입력] script, style, nav, footer는 제거됐고 body에는 우선순위에 따라
    #    선택된 본문 요소가 있습니다.
    # [3. 처리] get_text의 구분자는 요소 사이에 들어가고 strip 옵션은 각 조각 양끝을
    #    정리합니다. 인라인 태그에서도 줄이 나뉠 수 있으므로 원문과 대조합니다.
    # [4. 확인] html_documents.jsonl의 text에 Welcome to nginx!가 남고
    #    CSS 속성은 섞이지 않았는지 확인하세요.
    text = body.get_text('\n', strip=True)
    # END ANSWER 20261222-A-03-05
    # ANSWER 20261222-A-03-06 · 제목이 없는 HTML 처리하기 [필수]
    # [1. 목적] 문서마다 선택 사항인 제목이 빠져도 후속 단계가 같은 자료형으로 처리할 수 있어야 합니다.
    # [2. 입력] soup는 문서 전체입니다. 본문 요소 밖에 제목이 있거나 제목이 아예 없을 수 있습니다.
    # [3. 처리] soup.title이 None인지 먼저 판단합니다. 요소가 있을 때만 get_text를
    #    호출해 없는 객체에서 메서드를 호출하는 오류를 막습니다.
    # [4. 확인] 제목이 없는 테스트 문서에서 title은 빈 문자열이고 본문은 유지되어야 합니다.
    title = soup.title.get_text(strip=True) if soup.title else ''
    # END ANSWER 20261222-A-03-06
    digest=sha256(path)
    return {'document_id':digest,'source_file':Path(path).name,'source_sha256':digest,'page_number':None,'content_type':'html_body','parser':'BeautifulSoup/html.parser','text':text,'status':'review_required','title':title,'links':[a.get('href') for a in body.select('a[href]')]}

def run(ctx,out,previous):
    records=[];profiles=[];html=[]
    for s in sources_of(ctx,'excel'):
        profiles.append({'source_file':s['path'].name,'sheets':inspect_excel(s['path'])});records.extend(excel_records(s))
    for s in sources_of(ctx,'html'):html.append(parse_html(s['path']))
    # 강의용 보고서형 Excel은 강의자료에서 추출한 양식 사본. 학습/정형 레코드에 혼합 금지.
    sample=ctx['root']/'data/examples/report_layout.xlsx'
    if sample.is_file():write_json(out/'report_layout_profile.json',inspect_excel(sample))
    write_json(out/'sheet_profile.json',profiles);write_jsonl(out/'excel_records.jsonl',records)
    write_json(out/'html_document.json',html[0] if len(html)==1 else html);write_jsonl(out/'html_documents.jsonl',html)
    return {'excel_rows':len(records),'html_documents':len(html),'note':'수식의 캐시값/병합 레이아웃은 별도 검토; 일반 표만 레코드화'}
if __name__=='__main__':standalone(3)
