"""교육용 가상 두 열 예제. 실제 원천/최종 데이터에 포함하지 않습니다."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.runtime import write_json
from common.plotting import plt,save_plot
import numpy as np,pymupdf
if __name__=='__main__':
    out=Path(__file__).resolve().parent/'outputs/reading_order_fixture'
    with pymupdf.open() as d:
        p=d.new_page(width=600,height=240)
        for pos,text in [((320,80),'Right column - step 3'),((320,108),'Right column - step 4'),((30,80),'Left column - step 1'),((30,108),'Left column - step 2')]:p.insert_text(pos,text,fontsize=14)
        p.insert_text((30,35),'Reading order fixture (not source PDF)',fontsize=16)
        pix=p.get_pixmap(colorspace=pymupdf.csRGB,alpha=False);a=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width,3)
        fig,ax=plt.subplots(figsize=(9,3.3));ax.imshow(a);ax.axis('off');save_plot(fig,out/'reading_fixture.png')
        write_json(out/'reading_order.json',{'origin':'synthetic_layout_fixture','stored':p.get_text(),'sort_true':p.get_text(sort=True),'column_order':'\n'.join(p.get_textbox(rect) for rect in [pymupdf.Rect(0,0,600,60),pymupdf.Rect(0,60,300,240),pymupdf.Rect(300,60,600,240)])})
    print(out)
