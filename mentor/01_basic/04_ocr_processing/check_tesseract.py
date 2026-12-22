from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from preprocess_ocr import check_tesseract
if __name__=='__main__': print(check_tesseract())
