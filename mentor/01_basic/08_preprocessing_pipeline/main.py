"""통합 프로젝트 실행. 경로는 파일 위치 기준으로 찾습니다."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.runtime import load_stage
if __name__=='__main__':
    try:load_stage(8).run_pipeline()
    except Exception as e:
        print(f'{type(e).__name__}: {e}',file=sys.stderr);raise SystemExit(1)
