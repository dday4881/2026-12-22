"""4교시: Biber 제목을 래스터화한 교육용 사본. 통합 문서 본문에는 추가하지 않음."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.runtime import *
from common.plotting import plt,save_plot
import cv2, numpy as np, pymupdf

def check_tesseract():
    """선택 패키지/엔진 미설치가 기본 실습을 중단시키지 않습니다."""
    try:
        import pytesseract
        # Tesseract의 과도한 병렬 CPU 사용을 줄입니다(Windows에서도 유효한 환경변수).
        os.environ.setdefault('OMP_THREAD_LIMIT','1')
        pytesseract.pytesseract.tesseract_cmd=os.getenv('TESSERACT_CMD') or 'tesseract'
        version=str(pytesseract.get_tesseract_version())
        languages=pytesseract.get_languages(config='')
        if 'eng' not in languages:return {'available':False,'reason':'eng 언어팩 없음','engine':version}
        return {'available':True,'engine':version,'language':'eng'}
    except Exception as e:return {'available':False,'reason':f'{type(e).__name__}: {e}'}

def edit_distance(a,b):
    prev=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        cur=[i]
        for j,y in enumerate(b,1):cur.append(min(cur[-1]+1,prev[j]+1,prev[j-1]+(x!=y)))
        prev=cur
    return prev[-1]

def prepare(path):
    clip=pymupdf.Rect(175,83,478,128)
    with pymupdf.open(path) as doc:
        page=doc[0];ref=' '.join(page.get_textbox(clip).split())
        pix=page.get_pixmap(matrix=pymupdf.Matrix(2.5,2.5),clip=clip,colorspace=pymupdf.csRGB,alpha=False)
        rgb=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width,3)
    # TODO 20261222-A-04-01 · RGB 제목 영상을 밝기 영상으로 바꾸기 [필수]
    # [입력] rgb는 PDF 첫 쪽의 제목 영역을 그린 높이×너비×3 배열입니다. 채널 순서는
    #    RGB입니다.
    # [할 일] OpenCV에서 이 순서에 맞는 변환을 선택해 단일 채널 밝기 배열 gray를 만드세요.
    # [확인] gray의 높이와 너비가 원본과 같고 배열이 2차원인지 보세요.
    #    figures/ocr_images.png 가운데 그림과 대조하세요.
    raise NotImplementedError("20261222-A-04-01: TODO 완성 후 다시 실행")
    # END TODO 20261222-A-04-01
    # TODO 20261222-A-04-02 · Otsu 방식으로 글자와 배경 나누기 [필수]
    # [입력] gray는 8비트 밝기 영상입니다. 어떤 밝기에서 글자와 배경을 나눌지는 아직 결정되지
    #    않았습니다.
    # [할 일] 이진화와 Otsu 자동 선택을 함께 쓰세요. 초기 임계값은 0, 최대 출력은 255로 두고
    #    반환 순서대로 선택된 임계값을 value에, 이진 배열을 binary에 담으세요.
    # [확인] ocr.json의 threshold와 ocr_hist.png의 기준선을 대조하세요. 공통
    #    영상의 binary에는 0과 255만 남습니다.
    raise NotImplementedError("20261222-A-04-02: TODO 완성 후 다시 실행")
    # END TODO 20261222-A-04-02
    return ref,rgb,gray,value,binary

def recognize(ref,arr,method):
    import pytesseract
    # TODO 20261222-A-04-03 · 영문 제목 인식하고 공백 정리하기 [필수]
    # [입력] arr에는 회색 또는 이진 영상 한 장이 들어옵니다. 실제 인식은 Tesseract와 eng
    #    언어팩이 있을 때만 호출됩니다.
    # [할 일] pytesseract로 영문 단일 블록을 인식하세요. 언어 eng, 페이지 분할 모드 6,
    #    제한 시간 30초를 쓰고 연속 공백과 줄바꿈을 공백 한 칸으로 정리해 text에 담으세요.
    # [확인] ocr.json에서 gray와 otsu의 text를 reference와 비교하세요. 미설치는
    #    not_run입니다. 실제 엔진이 없어도 코드 작성과 모의 테스트는 진행하세요.
    raise NotImplementedError("20261222-A-04-03: TODO 완성 후 다시 실행")
    # END TODO 20261222-A-04-03
    # TODO 20261222-A-04-04 · 문자 오류율과 단어 오류율 구하기 [필수]
    # [입력] ref는 참조문, text는 정리한 인식문입니다. 공통 edit_distance는 두
    #    시퀀스의 편집 횟수를 줍니다.
    # [할 일] 문자열끼리의 거리와 공백으로 나눈 단어 목록끼리의 거리를 각각 참조 문자 수와 참조 단어
    #    수로 나눠 cer, wer에 담으세요. 분모가 0인 지표만 None으로 두세요.
    # [확인] 같은 비어 있지 않은 문장은 두 값 모두 0입니다. 참조문이 비면 두 값 모두 None이어야
    #    합니다.
    raise NotImplementedError("20261222-A-04-04: TODO 완성 후 다시 실행")
    # END TODO 20261222-A-04-04
    return {'method':method,'text':text,'cer':cer,'wer':wer,'status':'recognized_review_required' if text else 'empty_result'}

def run(ctx,out,previous):
    s=next((s for s in sources_of(ctx,'pdf') if s['sha256']==BIBER_HASH),None)
    if s is None:
        result={'status':'not_run','reason':'Biber 전용 제목 영역 없음','pipeline_included':False}
        write_json(out/'ocr.json',result);return result
    ref,rgb,gray,value,binary=prepare(s['path'])
    fig,axes=plt.subplots(3,1,figsize=(9,5.4))
    for ax,arr,title in zip(axes,[rgb,gray,binary],['Rasterized PDF title','Grayscale',f'Otsu binary | threshold={value:.0f}']):
        ax.imshow(arr,cmap='gray',vmin=0,vmax=255);ax.set_title(title);ax.axis('off')
    save_plot(fig,out/'figures/ocr_images.png')
    fig,ax=plt.subplots(figsize=(9,3.4));bins=np.arange(257);ax.hist(gray.ravel(),bins=bins,alpha=.7,label='Gray');ax.hist(binary.ravel(),bins=bins,alpha=.55,label='Binary');ax.axvline(value,ls='--',label=f'Otsu={value:.0f}');ax.set(xlabel='Intensity (0-255)',ylabel='Pixel count',title='Brightness distribution');ax.legend();save_plot(fig,out/'figures/ocr_hist.png')
    result={'status':'not_run','reference':ref,'threshold':float(value),'source_sha256':s['sha256'],'page_number':1,'crop_pt':[175,83,478,128],'origin':'rasterized_from_text_pdf_not_scan','pipeline_included':False,'results':[]}
    # 실제 본문 파싱과 분리. Basic 기본값 off, 중급/심화 auto.
    if ctx['cfg']['ocr_mode']=='off':result['reason']='OCR off (Basic 전처리만 필수)'
    else:
        env=check_tesseract();result['environment']=env
        if not env['available']:result['reason']=env['reason']
        else:
            try:
                result['results']=[recognize(ref,a,key) for key,a in [('gray',gray),('otsu',binary)]];result['status']='review_required' if all(r['text'] for r in result['results']) else 'empty_result'
            except NotImplementedError:raise  # TODO를 미완성으로 숨기지 않음
            except Exception as e:result.update(status='failed',reason=f'{type(e).__name__}: {e}')
    write_json(out/'ocr.json', result)
    from common.course_checks import check_ocr
    check_ocr(result)
    return {'status':result['status'],'threshold':float(value),'note':'OCR 시연만 수행; 문서 Chunk에 합치지 않음','reason':result.get('reason','')}
if __name__=='__main__':standalone(4)
