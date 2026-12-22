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
            # ANSWER 20261222-A-02-01 · 페이지별 본문 추출하기 [필수]
            # [1. 목적] 장문의 본문을 검색할 때 어느 페이지가 근거인지 알 수 있도록 한 쪽씩 추출합니다.
            # [2. 입력] doc 안을 순회 중이며 page는 현재 한 쪽입니다. 뒤쪽에서 이 페이지의 기록을
            #    만듭니다.
            # [3. 처리] get_text의 text 모드는 문자열을 반환합니다. sort=True는 위치를 고려해
            #    순서를 재구성합니다. 다단 편집이나 표에서는 읽기 순서가 달라질 수 있으므로 블록 그림과
            #    대조합니다.
            # [4. 확인] pdf_pages.jsonl 첫 줄의 text를 원문과 대조하고
            #    reading_order.json에서 정렬 전후의 차이를 살펴보세요.
            text = page.get_text('text', sort=True)
            # END ANSWER 20261222-A-02-01
            # ANSWER 20261222-A-02-02 · 독자 기준 쪽 번호 만들기 [필수]
            # [1. 목적] 원문을 찾아갈 때 한 페이지씩 어긋나는 오류를 방지합니다.
            # [2. 입력] page의 내부 번호는 첫 쪽이 0입니다. 보고서의 page_number는 첫 쪽이
            #    1입니다.
            # [3. 처리] page.number는 문서 안의 인덱스입니다. 기록할 때 한 번 더하고, 다시 doc에서
            #    찾을 때 한 번 뺍니다. 인쇄된 본문 쪽 번호와 PDF의 물리적 순서는 별개입니다.
            # [4. 확인] 공통 PDF의 첫 레코드와 마지막 레코드에 기록된 쪽 번호가 1과 58인지 확인하세요.
            number = page.number + 1
            # END ANSWER 20261222-A-02-02
            records.append({'document_id':digest,'source_file':Path(path).name,'source_sha256':digest,'page_number':number,'content_type':'page_text','parser':'PyMuPDF','parser_version':pymupdf.__version__,'text':text,'status':'review_required' if text.strip() else 'ocr_review_required'})
    if not records:raise ValueError('PDF 페이지 없음')
    return records

def pdf_blocks(path,page_number):
    with pymupdf.open(path) as doc:
        if not 1<=page_number<=len(doc):raise ValueError('페이지 범위 오류')
        # ANSWER 20261222-A-02-03 · 텍스트 블록과 좌표 묶기 [필수]
        # [1. 목적] 본문이 추출된 위치를 보여 주면 단락 분리와 표 인식의 문제를 눈으로 찾을 수 있습니다.
        # [2. 입력] page_number는 범위 검사를 마친 1부터 시작하는 번호입니다. 페이지의 blocks
        #    모드를 사용하세요.
        # [3. 처리] 쪽 번호에서 1을 빼서 페이지를 엽니다. 블록 튜플의 0~3번은 좌표(pt), 4번은 본문,
        #    5번은 번호, 6번은 유형입니다. 텍스트 유형 0만 남겨 그림을 뺍니다.
        # [4. 확인] text_blocks.json의 bbox 순서가 왼쪽·위·오른쪽·아래인지 보고 그림의
        #    사각형과 대조하세요.
        blocks = []
        page = doc[page_number - 1]
        for block in page.get_text("blocks"):
            if block[6] != 0:
                continue
            blocks.append({
                "block_index": int(block[5]),
                "bbox": [round(coord, 2) for coord in block[:4]],
                "text": block[4],
            })
        # END ANSWER 20261222-A-02-03
    return blocks

def version_table(path):
    if sha256(path)!=BIBER_HASH:raise ValueError('이 좌표 규칙은 제공 Biber 원천 전용')
    with pymupdf.open(path) as doc:
        words=doc[4].get_text('words',clip=pymupdf.Rect(250,100,401,615));groups={}
        for w in words:
            # ANSWER 20261222-A-02-04 · Biber 표의 행과 열 복원하기 [필수]
            # [1. 목적] PDF에는 표가 문자 좌표로만 저장될 수 있습니다. 제공 원천에서 비슷한 높이의 단어를 같은
            #    행으로 묶어 두 버전 열을 복원합니다.
            # [2. 입력] 제공 PDF 5쪽의 지정 영역에서 나온 단어 w를 순회 중입니다. w의 0·1·4번은 각각
            #    왼쪽 x, 위쪽 y, 단어입니다.
            # [3. 처리] setdefault로 기존 행을 보존합니다. 좌표를 함께 두면 뒤에서 열 안의 단어를
            #    x순으로 정렬할 수 있습니다. 경계 320pt와 자르기 영역은 이 원천에만 맞습니다.
            # [4. 확인] extracted_tables.csv에서 두 열의 헤더와 데이터 41행을 확인하세요. x가
            #    320인 단어는 오른쪽입니다.
            x, top, word = w[0], w[1], w[4]
            y = round(top, 1)
            cells = groups.setdefault(y, [[], []])
            column = 0 if x < 320 else 1
            cells[column].append((x, word))
            # END ANSWER 20261222-A-02-04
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
    # ANSWER 20261222-A-02-05 · 페이지 기록을 JSONL로 저장하기 [필수]
    # [1. 목적] 7교시에서 페이지 단위로 HTML 문서와 합치려면 고정된 경로와 레코드 형식이 필요합니다.
    # [2. 입력] records에는 처리한 PDF의 페이지별 사전이 순서대로 들어 있습니다. out은 이번
    #    실행 폴더입니다.
    # [3. 처리] write_jsonl은 경로를 먼저, 순회할 레코드를 다음에 받습니다. 본문의 줄바꿈은
    #    JSON 문자열 안에 보존되므로 파일의 물리적인 한 줄은 한 건입니다.
    # [4. 확인] 공통 PDF의 파일이 58줄이며 각 줄을 따로 JSON으로 읽을 수 있는지 확인하세요.
    write_jsonl(out / 'pdf_pages.jsonl', records)
    # END ANSWER 20261222-A-02-05
    write_json(out/'text_blocks.json',blocks);write_json(out/'reading_order.json',order);write_json(out/'header_footer_candidates.json',repeat)
    write_csv(out/'extracted_tables.csv',tables[0] if tables else ['Biber version','Biblatex version'],tables[1:] if tables else [])
    if records:
        fig,ax=plt.subplots(figsize=(10,3.5));ax.bar(range(1,len(records)+1),[len(r['text']) for r in records]);ax.set(xlabel='Page record index',ylabel='Extracted characters',title='PDF extracted text length');save_plot(fig,out/'figures/page_lengths.png')
    return {'pdf_pages':len(records),'table_rows':max(0,len(tables)-1),'empty_pages':sum(not r['text'].strip() for r in records),'table_rule':'Biber hash only','review':'reading order/meaning not approved'}
if __name__=='__main__':standalone(2)
