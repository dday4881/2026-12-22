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
    # ANSWER 20261222-A-05-01 · 디코딩 결과의 색상 순서 맞추기 [필수]
    # [1. 목적] OpenCV와 Matplotlib이 세 채널의 순서를 다르게 해석합니다. 모양만 검사하면
    #    빨강과 파랑이 뒤바뀐 오류를 놓칩니다.
    # [2. 입력] bgr은 OpenCV로 읽은 3채널 이미지입니다. 디코딩 성공 여부는 위에서 확인했습니다.
    # [3. 처리] imdecode가 돌려준 BGR을 cvtColor로 한 번 변환합니다. 내부 계산과 표시에는
    #    RGB를 쓰고 저장 직전에만 BGR로 되돌립니다.
    # [4. 확인] 공통 원본의 배열 모양은 300×451×3입니다. resize_comparison.png에서
    #    원본과 털 색상도 비교하세요.
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    # END ANSWER 20261222-A-05-01
    return rgb

def image_transform(rgb,size=224,mode='pad'):
    h,w=rgb.shape[:2]
    if size<=0 or min(h,w)<=0:raise ValueError('크기 오류')
    if mode=='resize':
        # ANSWER 20261222-A-05-02 · 지정 크기로 직접 변환해 반환하기 [필수]
        # [1. 목적] 직접 크기 조정은 전체를 보존하지만 원본이 직사각형이면 가로세로 비율이 바뀝니다. 다른
        #    방식과 비교하는 기준입니다.
        # [2. 입력] 현재 resize 분기입니다. rgb의 높이는 h, 너비는 w이고 목표 정사각형 한 변은
        #    size픽셀입니다.
        # [3. 처리] resize는 크기를 너비·높이로 받습니다. 두 축이 모두 줄면 INTER_AREA가 픽셀
        #    영역을 반영하고, 나머지는 INTER_LINEAR로 보간합니다. 반환을 생략하면 아래의
        #    잘못된 모드 검사까지 내려갑니다.
        # [4. 확인] 공통 자료의 출력은 224×224×3입니다. 기본 모드가 pad여도 비교 그림을 만들 때 이
        #    분기가 실행됩니다.
        method = cv2.INTER_AREA if size < min(h, w) else cv2.INTER_LINEAR
        return cv2.resize(rgb, (size, size), interpolation=method)
        # END ANSWER 20261222-A-05-02
    if mode=='crop':
        n=min(h,w);y=(h-n)//2;x=(w-n)//2
        # ANSWER 20261222-A-05-03 · 가운데 정사각형을 잘라 반환하기 [필수]
        # [1. 목적] 채우기 없이 비율을 보존하되 가장자리 정보가 일부 사라지는 선택입니다.
        # [2. 입력] 짧은 변 n과 중앙 영역의 왼쪽 위 좌표 x, y가 계산되어 있습니다.
        # [3. 처리] 배열은 행 다음 열이므로 y 범위를 먼저 씁니다. 끝 인덱스는 포함되지 않습니다. 가로가 긴
        #    원본에서는 좌우가 잘리며, 홀수 차이의 여분 한 픽셀은 반대쪽에 남습니다.
        # [4. 확인] resize_comparison.png에서 crop의 비율과 사라진 좌우 가장자리를 원본과
        #    비교하세요.
        square = rgb[y:y + n, x:x + n]
        method = cv2.INTER_AREA if size < n else cv2.INTER_LINEAR
        return cv2.resize(square, (size, size), interpolation=method)
        # END ANSWER 20261222-A-05-03
    if mode!='pad':raise ValueError('지원하지 않는 방식')
    # ANSWER 20261222-A-05-04 · 여백을 더할 이미지 크기 계산하기 [필수]
    # [1. 목적] 비율을 유지한 채 전체 이미지를 넣으려면 더 엄격한 축의 제한을 따라야 합니다.
    # [2. 입력] pad 분기입니다. 원본의 너비는 w, 높이는 h이고 캔버스의 한 변은 size입니다.
    # [3. 처리] size를 각 변으로 나눈 두 비율 중 큰 비율을 쓰면 반대쪽이 넘칩니다. 극단적으로
    #    가느다란 이미지가 반올림으로 0픽셀이 되지 않도록 하한을 둡니다.
    # [4. 확인] 원본 너비 451, 높이 300을 한 변 224에 맞추면 내부는 너비 224, 높이
    #    149입니다. 세로 여백은 총 75픽셀입니다.
    scale = min(size / w, size / h)
    nw = max(1, round(w * scale))
    nh = max(1, round(h * scale))
    # END ANSWER 20261222-A-05-04
    resized=cv2.resize(rgb,(nw,nh),interpolation=cv2.INTER_AREA if scale<1 else cv2.INTER_LINEAR)
    canvas=np.zeros((size,size,3),dtype=np.uint8);x=(size-nw)//2;y=(size-nh)//2
    canvas[y:y+nh,x:x+nw]=resized
    return canvas

def save_rgb(path,rgb):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    ok,buf=cv2.imencode('.png',cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR))
    if not ok:raise ValueError('PNG 인코딩 실패')
    # ANSWER 20261222-A-05-05 · 인코딩된 PNG 기록하기 [필수]
    # [1. 목적] 원시 픽셀과 파일 형식을 구분해야 다른 프로그램에서도 PNG를 열 수 있습니다.
    # [2. 입력] buf는 인코딩이 끝난 PNG 버퍼이고 path는 대상 경로입니다. 상위 폴더와 인코딩
    #    성공은 이미 확인했습니다.
    # [3. 처리] imencode가 PNG 구조와 압축 데이터를 만들고 tobytes가 이를 바이트열로
    #    옮깁니다. 경로 쓰기를 Path에 맡기면 한글 경로도 같은 방식으로 처리할 수 있습니다.
    # [4. 확인] images/chelsea.png가 열리는지 확인하고 image_manifest.json의
    #    path와 비교하세요.
    path.write_bytes(buf.tobytes())
    # END ANSWER 20261222-A-05-05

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
        # ANSWER 20261222-A-05-06 · 저장 후 픽셀 손실 검사하기 [필수]
        # [1. 목적] 크기와 자료형만 맞아도 채널 순서나 픽셀이 잘못 저장될 수 있습니다. 파일을 다시 읽어 저장
        #    과정까지 검사합니다.
        # [2. 입력] dest는 방금 쓴 PNG이고 processed는 저장 전 RGB 배열입니다.
        # [3. 처리] PNG는 무손실이므로 같은 RGB 순서에서 array_equal로 완전 일치를 요구할 수
        #    있습니다. dtype은 별도로 검사합니다. 손실 압축 파일에는 다른 기준이 필요합니다.
        # [4. 확인] 정상 파일이면 image_manifest.json까지 생성됩니다. 별도 테스트에서 한 픽셀만
        #    다르게 복원해도 차단되어야 합니다.
        restored = read_rgb(dest)
        if (restored.shape != (size, size, 3)
                or restored.dtype != np.uint8
                or not np.array_equal(restored, processed)):
            raise ValueError("PNG 저장 규격/복원 오류")
        # END ANSWER 20261222-A-05-06
        tensor=processed.astype('float32')/255.;chw=tensor.transpose(2,0,1)
        images.append({'source_file':s['path'].name,'source_sha256':s['sha256'],'path':dest.relative_to(out).as_posix(),'output_sha256':sha256(dest),'original_shape':list(rgb.shape),'shape':list(processed.shape),'dtype':str(processed.dtype),'color_space':'RGB after decode','mode':mode,'size':size,'tensor_preview_shape':list(chw.shape),'tensor_preview_range':[float(chw.min()),float(chw.max())]})
        compare(rgb,size,out,'' if len(sources_of(ctx,'image'))==1 else s['id']+'_')
    write_json(out/'image_manifest.json',images)
    return {'images':len(images),'size':size,'mode':mode}
if __name__=='__main__':standalone(5)
