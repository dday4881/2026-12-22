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
    # TODO 20261222-A-01-01 · 원천 파일 크기 재기 [필수]
    # [입력] s는 원천 한 건의 등록 정보이고 p는 실제 파일을 가리키는 Path 객체입니다.
    # [할 일] p의 파일 정보에서 크기를 읽어 정수 size에 바이트 단위로 담으세요. KB로 환산하지
    #    마세요.
    # [확인] source_inventory.csv의 bytes 열에서 nginx_index.html이
    #    615인지 대조하세요.
    raise NotImplementedError("20261222-A-01-01: TODO 완성 후 다시 실행")
    # END TODO 20261222-A-01-01
    # TODO 20261222-A-01-02 · 원천 내용의 지문 기록하기 [필수]
    # [입력] p와 앞에서 구한 size가 있습니다. common.runtime에 파일 해시 함수가 준비돼
    #    있습니다.
    # [할 일] 경로 p를 공통 sha256 함수에 전달하고 반환된 문자열을 digest에 담으세요.
    #    파일명을 해싱하지 마세요.
    # [확인] file_profile.json의 sha256이 64자리 16진수이고 공통 데이터 목록의
    #    값과 같은지 확인하세요.
    raise NotImplementedError("20261222-A-01-02: TODO 완성 후 다시 실행")
    # END TODO 20261222-A-01-02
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
            # TODO 20261222-A-01-03 · 시트별 행과 열의 범위 기록하기 [필수]
            # [입력] wb는 읽기 전용으로 연 통합 문서이고 detail은 현재 파일의 세부 정보 사전입니다.
            # [할 일] 시트를 원래 순서로 순회하세요. 시트마다 name, rows, columns에 이름과 마지막
            #    행·열 번호를 담아 목록을 만들고 detail의 sheets 키에 넣으세요.
            # [확인] file_profile.json에서 Iris가 151행, 5열인지 보세요. 헤더 한 행이
            #    포함됩니다.
            raise NotImplementedError("20261222-A-01-03: TODO 완성 후 다시 실행")
            # END TODO 20261222-A-01-03
        finally: wb.close()
    elif kind=='signal':
        a=np.fromfile(p,dtype='<f8');detail.update(shape=[len(a)//4,4] if len(a)%4==0 else None,unit='arbitrary',sampling_rate=80)
    elif kind=='phantom':detail.update(pixel_bytes=len(gzip.decompress(p.read_bytes())),kind='synthetic_phantom')
    elif kind=='dicom':
        detail.update(part10=p.read_bytes()[128:132]==b'DICM',kind='educational_SC',pixel_parse='optional_pydicom')
    elif kind=='video':detail.update(decode='optional',origin='teaching_generated')
    # TODO 20261222-A-01-04 · 등록 해시와 다른 파일 거부하기 [필수]
    # [입력] digest는 현재 파일을 읽어 구한 값이고 s의 sha256은 실행 준비 시점의 값입니다.
    # [할 일] 두 해시를 비교해 다르면 원천 해시 불일치를 알리는 ValueError로 중단하세요.
    #    일치하면 아래의 반환문으로 진행하세요.
    # [확인] 정상 파일은 조사 결과가 남아야 합니다. 별도 테스트에서 등록값만 바꾸면 예외가 나야
    #    합니다.
    raise NotImplementedError("20261222-A-01-04: TODO 완성 후 다시 실행")
    # END TODO 20261222-A-01-04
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
