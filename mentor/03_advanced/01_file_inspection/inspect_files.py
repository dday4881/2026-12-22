"""1교시: 원천의 구조와 해시를 조사합니다. 파일의 이용승인은 사람이 합니다."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.runtime import *
import pymupdf, cv2, numpy as np, gzip
from openpyxl import load_workbook
from bs4 import BeautifulSoup

def inspect_one(s):
    p=s['path']
    # ANSWER 20261222-A-01-01 · 원천 파일 크기 재기 [필수]
    # [1. 목적] 빈 파일과 예상보다 작은 파일을 먼저 찾기 위해 원천 크기를 남깁니다.
    # [2. 입력] s는 원천 한 건의 등록 정보이고 p는 실제 파일을 가리키는 Path 객체입니다.
    # [3. 처리] stat()은 파일의 메타데이터를 조회하고 st_size는 일반 파일의 바이트 수를
    #    나타냅니다. 같은 크기라도 내용은 다를 수 있어 다음 단계에서 해시를 구합니다.
    # [4. 확인] source_inventory.csv의 bytes 열에서 nginx_index.html이
    #    615인지 대조하세요.
    size = p.stat().st_size
    # END ANSWER 20261222-A-01-01
    # ANSWER 20261222-A-01-02 · 원천 내용의 지문 기록하기 [필수]
    # [1. 목적] 파일 이름이 같아도 내용이 달라진 경우를 구분하려면 내용 기준의 식별자가 필요합니다.
    # [2. 입력] p와 앞에서 구한 size가 있습니다. common.runtime에 파일 해시 함수가 준비돼
    #    있습니다.
    # [3. 처리] 공통 함수는 파일을 1 MiB씩 읽으며 같은 해시 객체를 갱신합니다. 마지막
    #    hexdigest()는 256비트를 64자리로 표현합니다. 파일 전체를 메모리에 올리지
    #    않아도 됩니다.
    # [4. 확인] file_profile.json의 sha256이 64자리 16진수이고 공통 데이터 목록의
    #    값과 같은지 확인하세요.
    digest = sha256(p)
    # END ANSWER 20261222-A-01-02
    r={'id':s['id'],'file':p.name,'kind':s['kind'],'bytes':size,'sha256':digest,'required':s['required'],'source_url':s['source_url'],'usage_review':s['usage_review'],'status':'review_required','detail':{}}
    kind=s['kind'];detail=r['detail']
    if kind=='pdf':
        with pymupdf.open(p) as doc:
            if doc.needs_pass: raise ValueError('암호화 PDF')
            detail.update(pages=len(doc))
    elif kind=='html':
        soup=BeautifulSoup(p.read_bytes(),'html.parser');detail.update(title=soup.title.get_text(strip=True) if soup.title else '',tags=len(soup.find_all(True)))
    elif kind=='image':
        a=cv2.imdecode(np.frombuffer(p.read_bytes(),np.uint8),cv2.IMREAD_COLOR)
        if a is None: raise ValueError('이미지 디코딩 실패')
        detail.update(shape=list(a.shape),dtype=str(a.dtype))
    elif kind=='excel':
        wb = load_workbook(p, read_only=True)
        try:
            # 제공 코드 · 일부 XLSX는 셀 범위를 파일에 적어 두지 않습니다.
            # 읽기 전용 모드에서 범위가 없을 때만 실제 셀을 한 번 읽어 계산합니다.
            for sheet in wb.worksheets:
                if sheet.max_row is None or sheet.max_column is None:
                    sheet.calculate_dimension(force=True)
            # ANSWER 20261222-A-01-03 · 시트별 행과 열의 범위 기록하기 [필수]
            # [1. 목적] 레코드를 읽기 전에 시트가 여러 개인지, 어느 범위까지 쓰였는지 파악합니다.
            # [2. 입력] wb는 읽기 전용으로 연 통합 문서이고 detail은 현재 파일의 세부 정보 사전입니다.
            # [3. 처리] sheetnames는 이름만 반환합니다. worksheets로 시트 객체를 받아 title과
            #    max_row, max_column을 읽습니다. 서식만 있는 셀도 범위에 들어갈 수 있으므로
            #    행 수가 곧 관측 수는 아닙니다.
            # [4. 확인] file_profile.json에서 Iris가 151행, 5열인지 보세요. 헤더 한 행이
            #    포함됩니다.
            detail["sheets"] = []
            for sheet in wb.worksheets:
                detail["sheets"].append({
                    "name": sheet.title,
                    "rows": sheet.max_row,
                    "columns": sheet.max_column,
                })
            # END ANSWER 20261222-A-01-03
        finally: wb.close()
    elif kind=='signal':
        a=np.fromfile(p,dtype='<f8');detail.update(shape=[len(a)//4,4] if len(a)%4==0 else None,unit='arbitrary',sampling_rate=80)
    elif kind=='phantom':detail.update(pixel_bytes=len(gzip.decompress(p.read_bytes())),kind='synthetic_phantom')
    elif kind=='dicom':
        detail.update(part10=p.read_bytes()[128:132]==b'DICM',kind='educational_SC',pixel_parse='optional_pydicom')
    elif kind=='video':detail.update(decode='optional',origin='teaching_generated')
    # ANSWER 20261222-A-01-04 · 등록 해시와 다른 파일 거부하기 [필수]
    # [1. 목적] 파일을 등록한 뒤 조사하는 사이에 원천이 바뀌면 같은 실행 기록에 두 버전의 정보가 섞일 수
    #    있습니다.
    # [2. 입력] digest는 현재 파일을 읽어 구한 값이고 s의 sha256은 실행 준비 시점의 값입니다.
    # [3. 처리] 원천 크기나 경로 대신 전체 해시를 비교합니다. 공통 원천은 context에서 카탈로그와도
    #    대조합니다. 해시 일치만으로 사용 권한까지 확인할 수는 없습니다.
    # [4. 확인] 정상 파일은 조사 결과가 남아야 합니다. 별도 테스트에서 등록값만 바꾸면 예외가 나야
    #    합니다.
    if digest != s['sha256']:
        raise ValueError('원천 해시 불일치')
    # END ANSWER 20261222-A-01-04
    return r

def run(ctx,out,previous):
    rows=[]
    for s in ctx['sources']:
        try: rows.append(inspect_one(s))
        except Exception as e:
            rows.append({'id':s['id'],'file':s['path'].name,'kind':s['kind'],'required':s['required'],'status':'failed','error':str(e)})
            if s['required']:
                write_json(out/'file_profile.json',rows);raise
    write_json(out/'file_profile.json',rows)
    keys=['id','file','kind','bytes','sha256','source_url','usage_review','required','status','error']
    write_csv(out/'source_inventory.csv',keys,[[r.get(k,'') for k in keys] for r in rows])
    return {'inspected':len(rows),'required':sum(r['required'] for r in rows),'failed_optional':sum(r['status']=='failed' for r in rows)}
if __name__=='__main__':standalone(1)
