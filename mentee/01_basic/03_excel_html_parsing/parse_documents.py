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
        # 제공 코드: 각 Sheet의 크기와 병합 범위를 조사합니다.
        return [{'sheet':s.title,'rows':s.max_row,'columns':s.max_column,'merged':[str(x) for x in s.merged_cells.ranges]} for s in wb.worksheets]
    finally:wb.close()

def excel_records(s):
    path=s['path'];wb=load_workbook(path,data_only=True,read_only=True)
    try:
        # 제공 코드: 설정된 Sheet가 존재하는지 먼저 검사합니다.
        if s['sheet'] not in wb.sheetnames:raise ValueError(f'Sheet 없음: {s["sheet"]}')
        rows=iter(wb[s['sheet']].iter_rows(min_row=s['header_row'],values_only=True))
        # TODO 20261222-B-03-01 · 설정한 헤더 행 읽기 [필수]
        # [입력] rows는 설정된 header_row에서 시작하는 반복자입니다. 아직 첫 항목을 꺼내지
        #    않았습니다.
        # [할 일] 반복자에서 한 행만 꺼내 headers에 담으세요. 비어 있으면 None을 넣어 이어지는
        #    헤더 검사가 처리하게 하세요.
        # [확인] 공통 자료는 제목이 5개이고 excel_records.jsonl의 첫 데이터는
        #    excel_row가 2입니다.
        raise NotImplementedError("20261222-B-03-01: TODO 완성 후 다시 실행")
        # END TODO 20261222-B-03-01
        expected=s['headers']
        if headers is None or list(headers)!=expected or not expected or len(set(expected))!=len(expected):raise ValueError('Excel Header 불일치. 설정/원천 확인')
        records=[]
        for i,r in enumerate(rows,s['header_row']+1):
            if all(v is None for v in r):continue
            # 제공 코드: Header와 데이터 길이를 확인하고 필드-값 dict로 연결합니다.
            if len(r)!=len(headers):raise ValueError('Excel 열 수 불일치')
            values=dict(zip(headers,r))
            records.append({'source_file':path.name,'source_sha256':s['sha256'],'sheet':s['sheet'],'excel_row':i,'values':values})
        if not records:raise ValueError('Excel 유효 레코드 없음')
        return records
    finally:wb.close()

def parse_html(path):
    soup=BeautifulSoup(Path(path).read_bytes(),'html.parser')
    for node in soup.select('script, style, nav, footer'):node.decompose()
    body=soup.find('main') or soup.find('article') or soup.body or soup
    # TODO 20261222-B-03-02 · HTML 본문 경계 보존하기 [필수]
    # [입력] script, style, nav, footer는 제거됐고 body에는 우선순위에 따라
    #    선택된 본문 요소가 있습니다.
    # [할 일] body의 텍스트 조각 양끝 공백을 정리하고 조각 사이를 줄바꿈으로 구분해 문자열 text에
    #    담으세요.
    # [확인] html_documents.jsonl의 text에 Welcome to nginx!가 남고
    #    CSS 속성은 섞이지 않았는지 확인하세요.
    raise NotImplementedError("20261222-B-03-02: TODO 완성 후 다시 실행")
    # END TODO 20261222-B-03-02
    # TODO 20261222-B-03-03 · 제목이 없는 HTML 처리하기 [필수]
    # [입력] soup는 문서 전체입니다. 본문 요소 밖에 제목이 있거나 제목이 아예 없을 수 있습니다.
    # [할 일] 제목 요소가 존재하면 공백을 정리한 제목 문자열을 title에 담으세요. 존재하지 않으면 빈
    #    문자열로 두세요.
    # [확인] 제목이 없는 테스트 문서에서 title은 빈 문자열이고 본문은 유지되어야 합니다.
    raise NotImplementedError("20261222-B-03-03: TODO 완성 후 다시 실행")
    # END TODO 20261222-B-03-03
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
