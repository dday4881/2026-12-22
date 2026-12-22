"""실제 Matplotlib PNG 출력; GUI는 선택이며 기본은 headless."""
import os
from pathlib import Path
import matplotlib
if os.environ.get('SHOW_PLOTS')!='1':matplotlib.use('Agg')
import matplotlib.pyplot as plt

def save_plot(fig,path):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    fig.tight_layout();fig.savefig(path,dpi=130,facecolor='white')
    if os.environ.get('SHOW_PLOTS')=='1':plt.show()
    plt.close(fig)
