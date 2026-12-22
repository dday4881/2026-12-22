"""TODO 수행 전 환경 점검. 설치를 자동으로 변경하지 않습니다."""
from pathlib import Path
import importlib, importlib.metadata, sys, os, hashlib, tempfile

def main():
    root=Path(__file__).resolve().parent
    levels = sorted(f.parent for f in root.glob("0*/project.json"))
    if not levels:
        print("FAIL: 난이도 폴더의 project.json을 확인하세요.")
        return 1
    current = Path.cwd().resolve()
    chosen = current if current in levels else levels[0]
    print("점검할 난이도", chosen.name)
    sys.path.insert(0, str(chosen))
    print('Python:',sys.version);print('Executable:',sys.executable)
    if sys.version_info<(3,11):print('FAIL: Python 3.11 이상 필요 (3.11/3.12 권장)');return 1
    checks={'pymupdf':'PyMuPDF','bs4':'beautifulsoup4','openpyxl':'openpyxl','cv2':'opencv-python 또는 opencv-python-headless','numpy':'numpy','matplotlib':'matplotlib'}
    failed=[]
    for module,name in checks.items():
        try:
            m=importlib.import_module(module);print('OK',name,getattr(m,'__version__',''))
        except Exception as e:failed.append(name);print('FAIL',name,str(e))
    if failed:print('python -m pip install -r ../requirements.txt 실행 후 다시 확인하세요.');return 1
    from common.runtime import context,sha256,datasets_root,REL
    try:
        ctx=context(chosen);data=datasets_root(chosen);lines=(data/'metadata/checksums.sha256').read_text().splitlines()
        for line in lines:
            digest,rel=line.split('  ',1)
            if sha256(data/rel)!=digest:raise ValueError(f'해시 오류: {rel}')
        print('OK 공통 데이터',len(lines),'개 SHA-256')
        import pymupdf,cv2,numpy as np
        with pymupdf.open(data/REL['pdf']) as d:print('OK PDF',len(d),'pages')
        a=cv2.imdecode(np.frombuffer((data/REL['image']).read_bytes(),np.uint8),cv2.IMREAD_COLOR)
        if a is None:raise ValueError('PNG decode fail')
        with tempfile.TemporaryDirectory(prefix='한글 공백 ') as t:
            p=Path(t)/'테스트.png';ok,b=cv2.imencode('.png',a)
            if not ok:raise ValueError('PNG encode fail')
            p.write_bytes(b.tobytes());assert np.array_equal(a,cv2.imdecode(np.frombuffer(p.read_bytes(),np.uint8),cv2.IMREAD_COLOR))
        print('OK PNG/한글 경로')
    except Exception as e:print('FAIL 원천/환경:',e);return 1
    from importlib import import_module
    # 각 난이도에 제공된 check_tesseract 함수는 TODO와 독립적입니다.
    ocr=import_module('04_ocr_processing.preprocess_ocr').check_tesseract();print('OPTIONAL Tesseract:',ocr)
    try:import pydicom;print('OPTIONAL pydicom:',pydicom.__version__)
    except ImportError:print('OPTIONAL pydicom: not installed (기본실습 영향 없음)')
    print('필수 환경 점검 통과. Word/Excel 편집은 직접 확인하세요.');return 0
if __name__=='__main__':raise SystemExit(main())
