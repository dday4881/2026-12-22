"""6교시: Excel 검수표를 읽어 후보 라벨 CSV를 생성합니다. 승인된 학습셋이 아님."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.runtime import *
from common.plotting import plt,save_plot
from openpyxl import load_workbook
from collections import Counter

CLASSES=CLASS_BY_ID

def read_review(path,known_names):
    wb=load_workbook(path,data_only=True,read_only=True)
    try:
        rows=list(wb.active.iter_rows(min_row=7,max_col=4,values_only=True))
        if not rows or tuple(rows[0])!=('파일','class_id / label','판단 근거','검수 상태'):raise ValueError('label_review.xlsx: 제공 양식의 7행 헤더를 보존하세요.')
        reviews={}
        for name,pair,reason,status in rows[1:]:
            if name is None:continue
            if name not in known_names:
                # 기존 양식의 설명 문구는 표 바깥에 있음. 나머지 잘못된 파일명은 중단.
                if str(name).startswith('Excel에서 이미지와'):continue
                raise ValueError(f'라벨 검수표에 등록되지 않은 파일: {name}')
            # ANSWER 20261222-A-06-01 · 같은 파일에 대한 중복 검수 차단하기 [필수]
            # [1. 목적] 한 파일의 서로 다른 판정이 마지막 행 하나로 조용히 덮이는 일을 막습니다.
            # [2. 입력] name은 검수표 현재 행의 원천 파일명이고 reviews에는 먼저 처리한 행의 판정이 들어
            #    있습니다.
            # [3. 처리] 사전에 값을 대입하기 전 키 포함 여부를 검사합니다. 여기서는 동일 파일명을, 이미지
            #    단계에서는 동일 콘텐츠 해시를 검사하므로 서로 다른 기준입니다.
            # [4. 확인] 검수표 복사본에서 같은 파일명 행을 두 번 넣으면 거부되어야 합니다. 원본에는 한 행만
            #    유지하세요.
            if name in reviews:
                raise ValueError('검수표 파일 중복')
            # END ANSWER 20261222-A-06-01
            state=str(status or '').split('·')[0].strip()
            if state in ('','[작성]'):state='not_reviewed'
            if state not in ('review_required','not_reviewed','reviewed','excluded'):raise ValueError(f'{name}: 검수 상태 확인 (review_required/reviewed/excluded)')
            if pair in (None,'','[작성]'):
                if state=='reviewed':raise ValueError('reviewed 상태에는 라벨 필요')
                reviews[name]={'class_id':None,'label':'','review_status':state if state=='excluded' else 'not_reviewed','reason':'' if reason in (None,'[작성]') else str(reason)};continue
            # ANSWER 20261222-A-06-02 · 검수표에서 번호와 이름 분리하기 [필수]
            # [1. 목적] 사람이 편하게 적은 값에서 구분자 주변 공백을 정리해야 표기 차이와 실제 분류 오류를 구별할
            #    수 있습니다.
            # [2. 입력] 5교시 이미지를 확인하고 검수표 B8에 2 / Cat, C8에 판단 근거, D8에
            #    review_required를 적은 뒤 저장하고 닫으세요. pair는 B열 값입니다.
            # [3. 처리] split으로 필드를 나눈 뒤 각각 strip을 적용합니다. 슬래시가 없거나 여러 개면
            #    이어지는 길이 검사에서 막습니다. 검수표를 비우면 수업용 실행은 셀 위치를 알려 주고
            #    중단합니다.
            # [4. 확인] 2 / Cat을 넣으면 두 항목은 문자열 2와 Cat입니다. labels.csv의
            #    class_id와 label이 따로 기록되는지 보세요.
            parts = [x.strip() for x in str(pair).split('/')]
            # END ANSWER 20261222-A-06-02
            if len(parts)!=2:raise ValueError(f'{name}: class_id / label 형식으로 작성하세요.')
            cid=int(parts[0]);label=parts[1]
            # ANSWER 20261222-A-06-03 · 분류 번호와 이름의 짝 확인하기 [필수]
            # [1. 목적] 번호와 이름이 각각 유효해도 짝이 틀리면 뒤에서 다른 클래스로 해석됩니다.
            # [2. 입력] cid는 정수로 변환된 분류 번호, label은 정리된 이름, CLASSES는 허용된 번호와
            #    이름의 사전입니다.
            # [3. 처리] 사전 get으로 조회하면 없는 번호는 None이 됩니다. 입력은 문자열이므로 등록되지 않은
            #    번호와 이름 불일치를 한 조건에서 거부할 수 있습니다. 이 검사는 이미지 자체의 의미를
            #    판정하지 않습니다.
            # [4. 확인] 2 / Cat은 통과하고 2 / Dog와 99 / Cat은 거부되어야 합니다. 라벨 이름만
            #    검사하지 마세요.
            if CLASSES.get(cid) != label:
                raise ValueError(f'{name}: 정의되지 않은 Class 또는 불일치')
            # END ANSWER 20261222-A-06-03
            if name == 'chelsea.png' and state != 'excluded' and cid != 2:
                raise ValueError('공통 이미지의 분류가 다릅니다. 5교시 원본과 검수표 B8을 대조하세요.')
            if state=='reviewed' and reason in (None,'','[작성]'):raise ValueError('reviewed 상태에는 판단 근거 필요')
            reviews[name]={'class_id':cid,'label':label,'review_status':state,'reason':'' if reason in (None,'[작성]') else str(reason)}
        return reviews
    finally:wb.close()

def run(ctx,out,previous):
    from common.course_checks import require_review
    require_review(ctx)
    images=read_json(previous[5]/'image_manifest.json');known={r['source_file'] for r in images}
    reviews=read_review(ctx['root']/'reports/label_review.xlsx',known|{'chelsea.png'})
    labels=[];digests=[]
    for r in images:
        path=safe_child(previous[5],r['path'])
        # ANSWER 20261222-A-06-04 · 출력 파일과 원천 중복 구분하기 [필수]
        # [1. 목적] 전처리로 픽셀이 바뀌면 원천 해시와 PNG 해시도 달라집니다. 손상과 중복은 다른 값으로
        #    검사합니다.
        # [2. 입력] path는 정제 이미지 경로, r은 이미지 기록, digests는 앞에서 본 원천 해시
        #    목록입니다.
        # [3. 처리] 파일 존재를 먼저 확인해 없는 파일을 읽지 않습니다. 출력 검증을 마친 뒤 원천 해시의 포함
        #    여부부터 판단합니다. 추가를 먼저 하면 첫 항목까지 중복으로 분류됩니다.
        # [4. 확인] 첫 등장에서는 duplicate가 거짓입니다. 가상 중복 자료를 넣으면 두 번째 항목에서
        #    참이어야 합니다.
        if not path.is_file() or sha256(path) != r['output_sha256']:
            raise ValueError('이미지 산출물 무결성 오류')
        duplicate = r['source_sha256'] in digests
        digests.append(r['source_sha256'])
        # END ANSWER 20261222-A-06-04
        review=reviews.get(r['source_file'],{'class_id':None,'label':'','review_status':'not_reviewed','reason':''})
        # 원천 Chelsea임이 해시로 확인된 경우에만 Cat 후보를 제공. 수강생 검수 완료와 구분.
        candidate='Cat' if r['source_sha256']==CAT_HASH else ''
        class_id=review['class_id'];label=review['label'];status=review['review_status']
        if class_id is None and candidate and status!='excluded':class_id=2;label=candidate;status='not_reviewed'
        if duplicate and status != 'excluded':
            status = 'review_required'
        labels.append({'path':r['path'],'class_id':class_id,'label':label,'source_sha256':r['source_sha256'],'review_status':status,'source_file':r['source_file'],'reason':review['reason'],'training_approved':False})
    keys=['path','class_id','label','source_sha256','review_status','source_file','reason','training_approved']
    write_csv(out/'labels.csv',keys,[[r[k] if r[k] is not None else '' for k in keys] for r in labels]);write_json(out/'label_manifest.json',labels)
    c=Counter(r['label'] or 'unlabeled' for r in labels if r['review_status']!='excluded')
    fig,ax=plt.subplots(figsize=(6,3.3));ax.bar(list(c),list(c.values()));ax.set(ylabel='Image count',title='Label candidates (not training-approved)');save_plot(fig,out/'figures/labels.png')
    return {'images':len(images),'label_candidates':sum(bool(r['label']) and r['review_status']!='excluded' for r in labels),'classes':len([k for k in c if k!='unlabeled']),'not_reviewed':sum(r['review_status']=='not_reviewed' for r in labels),'training_approved':False}
if __name__=='__main__':standalone(6)
