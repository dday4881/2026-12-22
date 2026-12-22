"""6교시 선택 시연: 합성 신호와 팬텀, 교육용 DICOM과 합성 영상."""
from pathlib import Path
import sys, argparse, gzip, tempfile, shutil
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.runtime import context,write_json
from common.plotting import plt,save_plot
import numpy as np,cv2

def inspect_media(ctx,out,kind='all'):
    paths={s['kind']:s['path'] for s in ctx['sources']};result={}
    for k in ['signal','phantom','dicom','video']:
        if kind not in ('all',k):continue
        try:
            p=paths.get(k)
            if p is None:raise FileNotFoundError(f'{k} 원천 미제공')
            if k=='signal':
                x=np.fromfile(p,dtype='<f8').reshape(-1,4)
                if x.shape!=(800,4):raise ValueError('제공 합성 신호 규격과 불일치')
                for ch in range(4):
                    fig,axes=plt.subplots(2,1,figsize=(9.5,4.8));axes[0].plot(np.arange(len(x)),x[:,ch]);axes[0].axvspan(100,300,alpha=.2);axes[0].set(title=f'Synthetic channel {ch+1}',xlabel='Sample index',ylabel='Stored value');axes[1].plot(np.arange(100,300),x[100:300,ch]);axes[1].set(title='Window [100:300]',xlabel='Sample index',ylabel='Stored value');save_plot(fig,out/f'signal_{ch}.png')
                result[k]={'status':'review_required','shape':list(x.shape),'unit':'unknown','sampling_rate':80,'note':'80 Hz, 10초 동안 생성한 합성 파형'}
            elif k=='phantom':
                a=np.frombuffer(gzip.decompress(p.read_bytes()),dtype='<u2').reshape(256,256)
                for center,width in [(27520,55040),(18000,18000),(35000,22000)]:
                    fig,ax=plt.subplots(figsize=(5.5,4.2));im=ax.imshow(a,cmap='gray',vmin=center-width/2,vmax=center+width/2);ax.set(title=f'Phantom display C={center}, W={width}',xlabel='Column',ylabel='Row');fig.colorbar(im,ax=ax,label='Stored value');save_plot(fig,out/f'phantom_{center}.png')
                result[k]={'status':'review_required','shape':list(a.shape),'dtype':str(a.dtype),'min':int(a.min()),'max':int(a.max()),'note':'표시 범위만 변경, 실제 CT HU 아님'}
            elif k=='dicom':
                try:import pydicom
                except ImportError:result[k]={'status':'not_run','reason':'선택 pydicom 미설치'};continue
                d=pydicom.dcmread(p);a=d.pixel_array
                raw=np.frombuffer(gzip.decompress(paths['phantom'].read_bytes()),dtype='<u2').reshape(256,256)
                if not np.array_equal(raw,a):raise ValueError('DICOM과 팬텀의 픽셀 불일치')
                fig,ax=plt.subplots();ax.imshow(a,cmap='gray');ax.set(title='Synthetic Phantom Secondary Capture');save_plot(fig,out/'dicom_sc.png')
                result[k]={'status':'review_required','modality':str(d.Modality),'rows':int(d.Rows),'columns':int(d.Columns),'dtype':str(a.dtype),'note':'교육용 변환본, 실제 임상 CT 아님'}
            else:
                # OpenCV VideoCapture의 Windows 비ASCII 경로 문제를 피하기 위해 임시 경로 재시도.
                with tempfile.TemporaryDirectory(prefix='day03video_') as t:
                    tmp=Path(t)/'input.mp4';shutil.copyfile(p,tmp);cap=cv2.VideoCapture(str(tmp));frames=[]
                    try:
                        if not cap.isOpened():raise ValueError('영상 디코더 열기 실패')
                        fps=cap.get(cv2.CAP_PROP_FPS);count=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                        if fps<=0 or count<=0:raise ValueError('FPS/Frame 메타정보 미확인')
                        for i in [0,count//2,count-1]:
                            cap.set(cv2.CAP_PROP_POS_FRAMES,i);ok,fr=cap.read()
                            if ok:frames.append((i,cv2.cvtColor(fr,cv2.COLOR_BGR2RGB)))
                    finally:cap.release()
                if not frames:raise ValueError('Frame 읽기 실패')
                fig,axes=plt.subplots(1,len(frames),figsize=(10,3.4),squeeze=False)
                for ax,(i,a) in zip(axes[0],frames):ax.imshow(a);ax.set_title(f'Frame {i}');ax.axis('off')
                save_plot(fig,out/'video_frames.png');result[k]={'status':'review_required','fps':fps,'frame_count':count,'decoded':[i for i,_ in frames],'note':'수업용 공 궤적 · 8초'}
        except Exception as e:result[k]={'status':'not_run','reason':f'{type(e).__name__}: {e}'}
    write_json(out/'media_profile.json',result);return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--kind',default='all',choices=['all','signal','phantom','dicom','video']);a=p.parse_args();out=Path(__file__).resolve().parent/'outputs/media_demo';print(inspect_media(context(),out,a.kind))
