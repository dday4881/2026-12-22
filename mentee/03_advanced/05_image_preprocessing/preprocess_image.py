"""5교시: 모델 후보 이미지 규격을 정하고 실제 PNG로 저장합니다."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.runtime import *
from common.plotting import plt,save_plot
import numpy as np, cv2

def read_rgb(path):
    # 경로에 한글/공백이 있어도 bytes로 디코딩합니다.
    bgr=cv2.imdecode(np.frombuffer(Path(path).read_bytes(),dtype=np.uint8),cv2.IMREAD_COLOR)
    if bgr is None:raise ValueError('이미지 디코딩 실패')
    # TODO 20261222-A-05-01 · 디코딩 결과의 색상 순서 맞추기 [필수]
    # [입력] bgr은 OpenCV로 읽은 3채널 이미지입니다. 디코딩 성공 여부는 위에서 확인했습니다.
    # [할 일] BGR을 RGB로 변환한 배열을 rgb에 담으세요. 높이·너비와 픽셀 자료형은 유지하세요.
    # [확인] 공통 원본의 배열 모양은 300×451×3입니다. resize_comparison.png에서
    #    원본과 털 색상도 비교하세요.
    raise NotImplementedError("20261222-A-05-01: TODO 완성 후 다시 실행")
    # END TODO 20261222-A-05-01
    return rgb

def image_transform(rgb,size=224,mode='pad'):
    h,w=rgb.shape[:2]
    if size<=0 or min(h,w)<=0:raise ValueError('크기 오류')
    if mode=='resize':
        # TODO 20261222-A-05-02 · 지정 크기로 직접 변환해 반환하기 [필수]
        # [입력] 현재 resize 분기입니다. rgb의 높이는 h, 너비는 w이고 목표 정사각형 한 변은
        #    size픽셀입니다.
        # [할 일] 목표 크기를 너비·높이 순으로 지정하세요. size가 원본의 짧은 변보다 작으면 영역 보간,
        #    그 외에는 선형 보간을 선택하세요. 변환한 배열을 이 분기에서 즉시 반환하세요.
        # [확인] 공통 자료의 출력은 224×224×3입니다. 기본 모드가 pad여도 비교 그림을 만들 때 이
        #    분기가 실행됩니다.
        raise NotImplementedError("20261222-A-05-02: TODO 완성 후 다시 실행")
        # END TODO 20261222-A-05-02
    if mode=='crop':
        n=min(h,w);y=(h-n)//2;x=(w-n)//2
        # TODO 20261222-A-05-03 · 가운데 정사각형을 잘라 반환하기 [필수]
        # [입력] 짧은 변 n과 중앙 영역의 왼쪽 위 좌표 x, y가 계산되어 있습니다.
        # [할 일] rgb에서 세로는 y부터, 가로는 x부터 각각 n픽셀을 모든 채널에서 자르세요. 한 변
        #    size로 바꾸되 size가 n보다 작으면 영역 보간, 아니면 선형 보간을 써서 바로
        #    반환하세요.
        # [확인] resize_comparison.png에서 crop의 비율과 사라진 좌우 가장자리를 원본과
        #    비교하세요.
        raise NotImplementedError("20261222-A-05-03: TODO 완성 후 다시 실행")
        # END TODO 20261222-A-05-03
    if mode!='pad':raise ValueError('지원하지 않는 방식')
    # TODO 20261222-A-05-04 · 여백을 더할 이미지 크기 계산하기 [필수]
    # [입력] pad 분기입니다. 원본의 너비는 w, 높이는 h이고 캔버스의 한 변은 size입니다.
    # [할 일] 두 축 모두 캔버스 안에 들어오도록 허용 배율 중 작은 값을 scale로 정하세요. 같은
    #    배율로 새 너비 nw와 높이 nh를 계산하고 반올림한 정수를 각각 최소 1로 제한하세요.
    # [확인] 원본 너비 451, 높이 300을 한 변 224에 맞추면 내부는 너비 224, 높이
    #    149입니다. 세로 여백은 총 75픽셀입니다.
    raise NotImplementedError("20261222-A-05-04: TODO 완성 후 다시 실행")
    # END TODO 20261222-A-05-04
    resized=cv2.resize(rgb,(nw,nh),interpolation=cv2.INTER_AREA if scale<1 else cv2.INTER_LINEAR)
    canvas=np.zeros((size,size,3),dtype=np.uint8);x=(size-nw)//2;y=(size-nh)//2
    canvas[y:y+nh,x:x+nw]=resized
    return canvas

def save_rgb(path,rgb):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    ok,buf=cv2.imencode('.png',cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR))
    if not ok:raise ValueError('PNG 인코딩 실패')
    # TODO 20261222-A-05-05 · 인코딩된 PNG 기록하기 [필수]
    # [입력] buf는 인코딩이 끝난 PNG 버퍼이고 path는 대상 경로입니다. 상위 폴더와 인코딩
    #    성공은 이미 확인했습니다.
    # [할 일] buf를 바이트열로 바꿔 path에 이진 파일로 기록하세요. 원본 픽셀 배열을 그대로
    #    저장하지 마세요.
    # [확인] images/chelsea.png가 열리는지 확인하고 image_manifest.json의
    #    path와 비교하세요.
    raise NotImplementedError("20261222-A-05-05: TODO 완성 후 다시 실행")
    # END TODO 20261222-A-05-05

def compare(rgb,size,out,prefix):
    fig,axes=plt.subplots(1,4,figsize=(12,3.3))
    for ax,(key,a) in zip(axes,[('Original',rgb)]+[(m,image_transform(rgb,size,m)) for m in ('resize','pad','crop')]):
        ax.imshow(a);ax.set_title(f'{key}\n{a.shape[1]} x {a.shape[0]}');ax.axis('off')
    save_plot(fig,out/'figures'/f'{prefix}resize_comparison.png')
    fig,ax=plt.subplots(figsize=(9,3.6))
    for i,label in enumerate('RGB'):ax.hist(rgb[:,:,i].ravel(),bins=64,range=(0,256),histtype='step',label=label)
    ax.set(xlabel='Pixel intensity',ylabel='Pixel count',title='RGB intensity histogram');ax.legend();save_plot(fig,out/'figures'/f'{prefix}image_hist.png')

def run(ctx,out,previous):
    images=[];size=ctx['cfg']['image_size'];mode=ctx['cfg']['image_mode']
    for s in sources_of(ctx,'image'):
        rgb=read_rgb(s['path']);processed=image_transform(rgb,size,mode)
        name='chelsea.png' if s['sha256']==CAT_HASH else f'{s["id"]}_{s["sha256"][:12]}.png';dest=out/'images'/name;save_rgb(dest,processed)
        # TODO 20261222-A-05-06 · 저장 후 픽셀 손실 검사하기 [필수]
        # [입력] dest는 방금 쓴 PNG이고 processed는 저장 전 RGB 배열입니다.
        # [할 일] read_rgb로 dest를 다시 읽어 restored에 담으세요. 높이와 너비가
        #    size이고 채널이 3인지, dtype이 uint8인지, 모든 픽셀이 processed와
        #    같은지 검사하세요. 하나라도 다르면 ValueError로 중단하세요.
        # [확인] 정상 파일이면 image_manifest.json까지 생성됩니다. 별도 테스트에서 한 픽셀만
        #    다르게 복원해도 차단되어야 합니다.
        raise NotImplementedError("20261222-A-05-06: TODO 완성 후 다시 실행")
        # END TODO 20261222-A-05-06
        tensor=processed.astype('float32')/255.;chw=tensor.transpose(2,0,1)
        images.append({'source_file':s['path'].name,'source_sha256':s['sha256'],'path':dest.relative_to(out).as_posix(),'output_sha256':sha256(dest),'original_shape':list(rgb.shape),'shape':list(processed.shape),'dtype':str(processed.dtype),'color_space':'RGB after decode','mode':mode,'size':size,'tensor_preview_shape':list(chw.shape),'tensor_preview_range':[float(chw.min()),float(chw.max())]})
        compare(rgb,size,out,'' if len(sources_of(ctx,'image'))==1 else s['id']+'_')
    write_json(out/'image_manifest.json',images)
    return {'images':len(images),'size':size,'mode':mode}
if __name__=='__main__':standalone(5)
