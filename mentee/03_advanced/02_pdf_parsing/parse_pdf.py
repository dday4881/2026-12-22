"""2교시: 강의 17~22p의 PDF 페이지, Block, Biber 표 규칙을 구현합니다."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.runtime import *
from common.plotting import plt,save_plot
import pymupdf
import numpy as np
from matplotlib.patches import Rectangle
from collections import Counter

def pdf_pages(path):
    digest=sha256(path);records=[]
    with pymupdf.open(path) as doc:
        if doc.needs_pass:raise ValueError('암호화 PDF: 권한 확인 필요')
        for page in doc:
            # TODO 20261222-A-02-01 · 페이지별 본문 추출하기 [필수]
            # [입력] doc 안을 순회 중이며 page는 현재 한 쪽입니다. 뒤쪽에서 이 페이지의 기록을
            #    만듭니다.
            # [할 일] PyMuPDF의 페이지 텍스트 추출 기능으로 일반 문자열을 얻으세요. 위치 기반 정렬을 켜고
            #    결과를 text에 담아 페이지 구분을 유지하세요.
            # [확인] pdf_pages.jsonl 첫 줄의 text를 원문과 대조하고
            #    reading_order.json에서 정렬 전후의 차이를 살펴보세요.
            raise NotImplementedError("20261222-A-02-01: TODO 완성 후 다시 실행")
            # END TODO 20261222-A-02-01
            # TODO 20261222-A-02-02 · 독자 기준 쪽 번호 만들기 [필수]
            # [입력] page의 내부 번호는 첫 쪽이 0입니다. 보고서의 page_number는 첫 쪽이
            #    1입니다.
            # [할 일] 현재 페이지의 내부 번호를 독자 기준 정수 number로 변환하세요. 페이지 객체 자체는
            #    바꾸지 마세요.
            # [확인] 공통 PDF의 첫 레코드와 마지막 레코드에 기록된 쪽 번호가 1과 58인지 확인하세요.
            raise NotImplementedError("20261222-A-02-02: TODO 완성 후 다시 실행")
            # END TODO 20261222-A-02-02
            records.append({'document_id':digest,'source_file':Path(path).name,'source_sha256':digest,'page_number':number,'content_type':'page_text','parser':'PyMuPDF','parser_version':pymupdf.__version__,'text':text,'status':'review_required' if text.strip() else 'ocr_review_required'})
    if not records:raise ValueError('PDF 페이지 없음')
    return records

def pdf_blocks(path,page_number):
    with pymupdf.open(path) as doc:
        if not 1<=page_number<=len(doc):raise ValueError('페이지 범위 오류')
        # TODO 20261222-A-02-03 · 텍스트 블록과 좌표 묶기 [필수]
        # [입력] page_number는 범위 검사를 마친 1부터 시작하는 번호입니다. 페이지의 blocks
        #    모드를 사용하세요.
        # [할 일] 대상 페이지에서 유형 0인 블록만 골라 blocks 목록을 만드세요. 각 사전은 정수
        #    block_index, 좌표 네 개를 소수 둘째 자리로 반올림한 bbox 목록, 본문
        #    text를 가집니다.
        # [확인] text_blocks.json의 bbox 순서가 왼쪽·위·오른쪽·아래인지 보고 그림의
        #    사각형과 대조하세요.
        raise NotImplementedError("20261222-A-02-03: TODO 완성 후 다시 실행")
        # END TODO 20261222-A-02-03
    return blocks

def version_table(path):
    if sha256(path)!=BIBER_HASH:raise ValueError('이 좌표 규칙은 제공 Biber 원천 전용')
    with pymupdf.open(path) as doc:
        words=doc[4].get_text('words',clip=pymupdf.Rect(250,100,401,615));groups={}
        for w in words:
            # TODO 20261222-A-02-04 · Biber 표의 행과 열 복원하기 [필수]
            # [입력] 제공 PDF 5쪽의 지정 영역에서 나온 단어 w를 순회 중입니다. w의 0·1·4번은 각각
            #    왼쪽 x, 위쪽 y, 단어입니다.
            # [할 일] y를 소수 첫째 자리로 반올림한 값을 groups의 키로 사용하세요. 처음 보는 행에
            #    왼쪽·오른쪽 목록을 만들고 x가 320 미만이면 왼쪽, 그 외에는 오른쪽에 (x, 단어)를
            #    추가하세요.
            # [확인] extracted_tables.csv에서 두 열의 헤더와 데이터 41행을 확인하세요. x가
            #    320인 단어는 오른쪽입니다.
            raise NotImplementedError("20261222-A-02-04: TODO 완성 후 다시 실행")
            # END TODO 20261222-A-02-04
        rows=[[' '.join(t for _,t in sorted(cell)) for cell in groups[y]] for y in sorted(groups)]
        if not rows or rows[0]!=['Biber version','Biblatex version'] or any(not all(r) for r in rows):raise ValueError('Biber 표 구조 불일치')
        return rows

def draw_blocks(path,page_number,blocks,out):
    with pymupdf.open(path) as doc:
        page=doc[page_number-1];pix=page.get_pixmap(matrix=pymupdf.Matrix(1.3,1.3),colorspace=pymupdf.csRGB,alpha=False)
        a=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width,3)
        fig,ax=plt.subplots(figsize=(6,6.6));ax.imshow(a,extent=(0,page.rect.width,page.rect.height,0))
        for b in blocks:
            x0,y0,x1,y1=b['bbox'];ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fill=False,linewidth=1,color='tab:orange'))
        ax.set(title=f'Text blocks | page {page_number}',xlabel='x (pt)',ylabel='y (pt)');save_plot(fig,out)

def run(ctx,out,previous):
    records=[];blocks=[];tables=[];order=[];repeat=[]
    for s in sources_of(ctx,'pdf'):
        p=s['path'];rec=pdf_pages(p);records.extend(rec)
        number=min(5,len(rec));b=pdf_blocks(p,number);blocks.extend([dict(x,source_file=p.name,source_sha256=s['sha256'],page_number=number) for x in b]);draw_blocks(p,number,b,out/'figures'/f'{s["id"]}_blocks.png')
        if s['sha256']==BIBER_HASH:tables=version_table(p)
        with pymupdf.open(p) as doc:
            page=doc[number-1];order.append({'file':p.name,'page':number,'stored':page.get_text('text'),'sort_true':rec[number-1]['text'],'note':'좌표 정렬은 논리적 읽기 순서를 보장하지 않음'})
            counts=Counter()
            for page in doc:
                candidates=set()
                for block in page.get_text('blocks'):
                    if block[6]==0 and (block[1]<page.rect.height*.10 or block[3]>page.rect.height*.90):
                        t=' '.join(block[4].split());
                        if t:candidates.add(t)
                counts.update(candidates)
            repeat.extend({'file':p.name,'text':k,'pages':v,'status':'candidate_only'} for k,v in counts.items() if v>=3)
    # TODO 20261222-A-02-05 · 페이지 기록을 JSONL로 저장하기 [필수]
    # [입력] records에는 처리한 PDF의 페이지별 사전이 순서대로 들어 있습니다. out은 이번
    #    실행 폴더입니다.
    # [할 일] 공통 JSONL 저장 함수에 출력 경로와 records를 전달해 out 아래
    #    pdf_pages.jsonl을 만드세요. 한 줄에는 한 페이지의 사전이 들어가야 합니다.
    # [확인] 공통 PDF의 파일이 58줄이며 각 줄을 따로 JSON으로 읽을 수 있는지 확인하세요.
    raise NotImplementedError("20261222-A-02-05: TODO 완성 후 다시 실행")
    # END TODO 20261222-A-02-05
    write_json(out/'text_blocks.json',blocks);write_json(out/'reading_order.json',order);write_json(out/'header_footer_candidates.json',repeat)
    write_csv(out/'extracted_tables.csv',tables[0] if tables else ['Biber version','Biblatex version'],tables[1:] if tables else [])
    if records:
        fig,ax=plt.subplots(figsize=(10,3.5));ax.bar(range(1,len(records)+1),[len(r['text']) for r in records]);ax.set(xlabel='Page record index',ylabel='Extracted characters',title='PDF extracted text length');save_plot(fig,out/'figures/page_lengths.png')
    return {'pdf_pages':len(records),'table_rows':max(0,len(tables)-1),'empty_pages':sum(not r['text'].strip() for r in records),'table_rule':'Biber hash only','review':'reading order/meaning not approved'}
if __name__=='__main__':standalone(2)
