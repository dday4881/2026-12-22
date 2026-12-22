"""7교시: 2·3교시의 실제 파싱 텍스트를 분할하고 원천 위치와 품질을 확인합니다."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.runtime import *
from common.plotting import plt,save_plot
import numpy as np

def chunk_id(record,size,overlap,start,end):
    value=f"{record['source_sha256']}|{record['page_number']}|{record['content_type']}|{size}|{overlap}|{start}|{end}"
    return hashlib.sha256(value.encode()).hexdigest()

def chunk_text(record,size=350,overlap=50):
    if type(size) is not int or type(overlap) is not int or size<=0 or not 0<=overlap<size:raise ValueError('0 <= overlap < size 필요')
    text=record['text'];rows=[];start=0
    while start<len(text):
        before = start
        # ANSWER 20261222-A-07-01 · 조각의 끝과 원문 범위 정하기 [필수]
        # [1. 목적] 나중에 검색 결과에서 같은 원문을 복원하려면 저장한 위치와 실제 본문이 일치해야 합니다.
        # [2. 입력] text는 현재 문서의 원문이고 start는 이번 조각의 첫 문자 위치입니다. size의
        #    단위는 글자입니다.
        # [3. 처리] 슬라이스는 문서 끝을 넘어도 조용히 잘립니다. end부터 실제 길이에 맞춰야 기록한 길이와
        #    문자열 길이가 일치합니다. 글자 수는 바이트 수나 토큰 수와 다릅니다.
        # [4. 확인] 마지막 조각의 end는 원문 길이 이하여야 합니다. 공통 설정에서 각 조각은 350글자
        #    이내입니다.
        end = min(start + size, len(text))
        value = text[start:end]
        # END ANSWER 20261222-A-07-01
        # ANSWER 20261222-A-07-02 · 공백만 있는 조각 제외하기 [필수]
        # [1. 목적] 공백뿐인 조각은 검색에 쓸 내용이 없습니다. 유효한 조각에서 여백까지 삭제하면 저장된 위치로
        #    본문을 복원할 수 없습니다.
        # [2. 입력] value는 방금 자른 원문이고 아래 조건문은 keep이라는 불리언을 사용합니다.
        # [3. 처리] strip은 판정용 새 문자열을 돌려줍니다. 빈 문자열은 bool로 바꾸면 거짓입니다.
        #    결과를 keep에 대입해야 다음 조건문이 실행되고 원문은 그대로 유지됩니다.
        # [4. 확인] 공백과 줄바꿈만 있으면 거짓, 공백 사이에 한 글자라도 있으면 참입니다.
        #    chunks.jsonl의 본문에는 원래 여백이 남아야 합니다.
        keep = bool(value.strip())
        # END ANSWER 20261222-A-07-02
        if keep:
            cid=chunk_id(record,size,overlap,start,end)
            rows.append({'chunk_id':cid,'document_id':record['document_id'],'source_file':record['source_file'],'source_sha256':record['source_sha256'],'page_number':record['page_number'],'content_type':record['content_type'],'parser':record['parser'],'start_char':start,'end_char':end,'chunk_size':size,'overlap':overlap,'text':value})
        if end==len(text):break
        # ANSWER 20261222-A-07-03 · 다음 조각의 시작점 이동하기 [필수]
        # [1. 목적] 문장이 조각 경계에서 끊겨도 다음 조각에 앞 문맥을 일부 남깁니다. 중첩을 늘리면 반복
        #    저장량도 늘어납니다.
        # [2. 입력] 마지막 조각에서는 앞의 break로 이미 종료했습니다. end는 현재 조각의 끝이며
        #    overlap은 공유할 글자 수입니다.
        # [3. 처리] 크기 350에서 50글자를 공유하면 300글자씩 전진합니다. 반복 전에 중첩 범위를 검사하고
        #    마지막에는 즉시 종료해야 같은 끝 구간을 무한히 반복하지 않습니다.
        # [4. 확인] 길이가 충분한 문서에서 기본 시작점은 0, 300, 600 순서입니다. overlap이
        #    0이면 바로 이어집니다.
        start = end - overlap
        # END ANSWER 20261222-A-07-03
        if start <= before or start > end:
            raise ValueError("20261222-A-07-03 · 다음 시작점이 전진하지 않거나 현재 끝을 넘습니다.")
    return rows

def key(r):return (r['document_id'],r['page_number'],r['content_type'])

def validate_chunks(documents,chunks,size=350,overlap=50):
    lookup={key(r):r for r in documents};ids=set();errors=[]
    if len(lookup)!=len(documents):errors.append('duplicate document key')
    covered={k:np.zeros(len(r['text']),dtype=bool) for k,r in lookup.items()}
    for c in chunks:
        k=key(c);r=lookup.get(k);a,b=c['start_char'],c['end_char'];t=c['text']
        # ANSWER 20261222-A-07-04 · 중복 ID와 내용 오류 모으기 [필수]
        # [1. 목적] 한 번의 검사로 중복과 본문 문제를 함께 모으면 처음 발견된 오류만 고치고 다시 실행하는
        #    일을 줄입니다.
        # [2. 입력] c는 현재 조각, t는 그 본문입니다. ids는 이미 본 ID 집합이고 errors는 오류
        #    목록입니다.
        # [3. 처리] 집합에 넣기 전 포함 여부를 확인해야 첫 항목을 중복으로 오인하지 않습니다. 길이 상한은
        #    원문 기준이고 공백 제거는 비어 있는지 판단할 때만 사용합니다.
        # [4. 확인] 크기가 정확히 size인 조각은 허용합니다. 같은 조각을 두 번 넣은 테스트와 공백
        #    테스트에서 오류 목록을 확인하세요.
        if c['chunk_id'] in ids:
            errors.append('duplicate chunk_id')
        ids.add(c['chunk_id'])
        if not t.strip() or len(t) > size:
            errors.append('empty or oversized chunk')
        # END ANSWER 20261222-A-07-04
        # ANSWER 20261222-A-07-05 · 조각을 원문으로 역추적하기 [필수]
        # [1. 목적] 본문만 비교하면 다른 원천의 같은 문장이거나 잘못된 끝 위치여도 통과할 수 있습니다.
        # [2. 입력] r은 조회한 원문 또는 None, a와 b는 시작과 끝, t는 저장된 조각입니다.
        # [3. 처리] 논리 연산의 단락 평가로 없는 원문에 접근하지 않게 합니다. bool은 int의 하위
        #    타입이므로 타입을 정확히 확인합니다. 범위를 확인한 다음 슬라이스를 대조합니다.
        # [4. 확인] 해시나 본문 한 글자를 바꾸거나 끝을 원문보다 크게 한 테스트에서 검사가 실패해야 합니다.
        valid = bool(
            r is not None
            and c["source_sha256"] == r["source_sha256"]
            and type(a) is int and type(b) is int
            and 0 <= a < b <= len(r["text"])
            and r["text"][a:b] == t
        )
        # END ANSWER 20261222-A-07-05
        if not valid:errors.append('source trace mismatch');continue
        # ANSWER 20261222-A-07-06 · 현재 설정으로 조각 ID 재검증하기 [필수]
        # [1. 목적] 본문이 같아도 다른 분할 설정으로 만든 결과가 섞이면 같은 검색 결과를 재현하기 어렵습니다.
        # [2. 입력] r은 추적 검사를 통과한 원문이고 a, b는 확인된 위치입니다. size와 overlap은
        #    이번 실행 설정입니다.
        # [3. 처리] 기록된 설정을 그대로 믿지 않고 실행 설정으로 ID를 재계산합니다. ID에는 원천 해시와
        #    쪽, 내용 유형, 분할 설정과 위치가 들어갑니다. 파일명과 파서는 별도로 비교합니다.
        # [4. 확인] 본문은 두고 parser만 바꾸는 테스트에서도 오류가 기록되는지 확인하세요.
        expected_id = chunk_id(r, size, overlap, a, b)
        if (c["chunk_id"] != expected_id
                or c["chunk_size"] != size
                or c["overlap"] != overlap
                or c["source_file"] != r["source_file"]
                or c["parser"] != r["parser"]):
            errors.append("metadata or id mismatch")
        # END ANSWER 20261222-A-07-06
        covered[k][a:b]=True
    for k,r in lookup.items():
        # ANSWER 20261222-A-07-07 · 한 번도 포함되지 않은 원문 문자 찾기 [필수]
        # [1. 목적] 중첩 때문에 전체 조각 길이의 합이 원문보다 커도 특정 위치가 누락될 수 있습니다.
        # [2. 입력] covered의 현재 키 k에는 원문 각 위치가 사용됐는지를 나타내는 불리언 배열이
        #    있습니다.
        # [3. 처리] zip으로 위치별 표시와 문자를 짝짓고 any로 첫 누락에서 멈춥니다. isspace는
        #    줄바꿈과 탭도 공백으로 처리하므로 20261222-A-07-02와 기준이 맞습니다.
        # [4. 확인] 첫 조각을 삭제한 테스트는 실패하고 공백만 남는 구간의 생략은 허용되어야 합니다.
        positions = zip(covered[k], r["text"])
        if any(not seen and not ch.isspace() for seen, ch in positions):
            errors.append("uncovered text")
        # END ANSWER 20261222-A-07-07
    return errors

def plot_lengths(chunks,path,size,overlap):
    fig,ax=plt.subplots(figsize=(9,3.6));ax.hist([len(c['text']) for c in chunks],bins=np.linspace(0,size,26),edgecolor='white');ax.set(xlabel='Chunk length (characters)',ylabel='Count',title=f'Chunk size={size}, overlap={overlap} | n={len(chunks)}');ax.grid(axis='y',alpha=.25);save_plot(fig,path)

def validate_all(ctx,docs,chunks,excel,images,labels,table_rows):
    cfg=ctx['cfg'];errors=validate_chunks(docs,chunks,cfg['chunk_size'],cfg['overlap']);sources={s['sha256']:s for s in ctx['sources'] if s['required']}
    if any(not r['text'].strip() for r in docs):errors.append('empty page: OCR/manual review required; not exported')
    expected_docs={s['sha256'] for s in sources.values() if s['kind'] in ('pdf','html')}
    if {r['source_sha256'] for r in docs}!=expected_docs:errors.append('missing/unknown document source')
    for r in docs:
        s=sources.get(r['source_sha256'])
        if not s or r['document_id']!=r['source_sha256'] or r['source_file']!=s['path'].name:errors.append('document metadata mismatch')
        elif s['kind']=='pdf' and (type(r['page_number']) is not int or r['page_number']<1):errors.append('invalid PDF page')
        elif s['kind']=='html' and r['page_number'] is not None:errors.append('invalid HTML page')
    # DOC-001: PDF 원천의 실제 페이지 수와 번호를 대조합니다.
    import pymupdf
    for s in sources_of(ctx,'pdf'):
        with pymupdf.open(s['path']) as d:
            if sorted(r['page_number'] for r in docs if r['source_sha256']==s['sha256'])!=list(range(1,len(d)+1)):errors.append('PDF page coverage mismatch')
    if expected_docs and not chunks:errors.append('no document chunks')
    if {r['source_sha256'] for r in excel}!={s['sha256'] for s in sources_of(ctx,'excel')}:errors.append('Excel source missing or unknown')
    if {r['source_sha256'] for r in images}!={s['sha256'] for s in sources_of(ctx,'image')}:errors.append('image source missing or unknown')
    if len(images)!=len(labels) or {r['path'] for r in images}!={r['path'] for r in labels}:errors.append('image-label mismatch')
    by_path={r['path']:r for r in images};classes=CLASS_BY_ID
    for r in labels:
        if r['path'] not in by_path or r['source_sha256']!=by_path[r['path']]['source_sha256'] or (r['class_id'] is not None and classes.get(r['class_id'])!=r['label']) or r['training_approved'] is not False:errors.append('invalid label contract')
    for r in images:
        if r['shape']!=[cfg['image_size']]*2+[3] or r['dtype']!='uint8':errors.append('invalid image shape or dtype')
    if any(s['sha256']==BIBER_HASH for s in sources_of(ctx,'pdf')) and table_rows!=41:errors.append('Biber table row count mismatch')
    assert_raw(ctx)
    reviews=['PDF 읽기 순서·표 의미 확인','원천 이용조건 및 활용 승인','라벨/데이터셋 충분성 확인','OCR·합성 신호·DICOM·영상은 별도 시연, 대표 통합 데이터 제외']
    result={'pdf_pages':sum(r['content_type']=='page_text' for r in docs),'html_documents':sum(r['content_type']=='html_body' for r in docs),'document_records':len(docs),'chunks':len(chunks),'table_rows':table_rows,'excel_rows':len(excel),'images':len(images),'classes':len({r['label'] for r in labels if r['label'] and r['review_status']!='excluded'}),'label_candidates':sum(bool(r['label']) and r['review_status']!='excluded' for r in labels),'empty_chunks':sum(not c['text'].strip() for c in chunks),'trace_errors':len(errors),'raw_unchanged':True,'status':'failed' if errors else 'review_required','training_approved':False,'chunk_size':cfg['chunk_size'],'overlap':cfg['overlap'],'errors':errors,'review':reviews}
    return result

def run(ctx,out,previous):
    docs=read_jsonl(previous[2]/'pdf_pages.jsonl')+read_jsonl(previous[3]/'html_documents.jsonl')
    excel=read_jsonl(previous[3]/'excel_records.jsonl');images=read_json(previous[5]/'image_manifest.json');labels=read_json(previous[6]/'label_manifest.json');table_rows=len(read_csv(previous[2]/'extracted_tables.csv'))
    size=ctx['cfg']['chunk_size'];overlap=ctx['cfg']['overlap'];chunks=[c for r in docs for c in chunk_text(r,size,overlap)]
    result=validate_all(ctx,docs,chunks,excel,images,labels,table_rows);result['ocr_demo_status']=read_json(previous[4]/'ocr.json')['status']
    write_json(out/'quality_report.json',result)
    checks=[('DOC-001','page/document coverage','pass' if not result['errors'] else 'review_failure_log'),('DOC-002','reading order / semantics','review_required'),('META-001','source metadata','pass' if not result['errors'] else 'review_failure_log'),('CHK-001/002','non-empty, offsets, coverage','pass' if not result['errors'] else 'review_failure_log'),('IMG-001/LAB-001','image/label contract','pass' if not result['errors'] else 'review_failure_log'),('REC-001','source integrity','pass'),('APPROVAL','data suitability & license','review_required')]
    write_csv(out/'validation_results.csv',['rule_id','check','status'],checks)
    if result['errors']:raise ValueError('; '.join(result['errors'][:8]))
    write_jsonl(out/'documents.jsonl',docs);write_jsonl(out/'chunks.jsonl',chunks);plot_lengths(chunks,out/'figures/chunk_lengths.png',size,overlap)
    if ctx['cfg']['level']!='basic':
        comparison=[]
        for sz,ov in [(200,50),(350,50),(500,50)]:
            cc=[c for r in docs for c in chunk_text(r,sz,ov)];err=validate_chunks(docs,cc,sz,ov)
            if err:raise ValueError('비교 Chunk 검증 오류')
            comparison.append([sz,ov,len(cc),min((len(c['text']) for c in cc),default=0),max((len(c['text']) for c in cc),default=0)])
        write_csv(out/'chunk_comparison.csv',['size','overlap','count','min_length','max_length'],comparison)
    return result
if __name__=='__main__':standalone(7)
