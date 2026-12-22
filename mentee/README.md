# 12월 22일 화요일　·　비정형 데이터 전처리 · 수강생 실습

**비정형 데이터가 두 경로로 전달되는 과정을 실습합니다.** PDF·HTML·Excel·고양이 한 장의 통합 결과는 12/23 ETL 입력입니다. 동물 사진 검수 결과는 12/29 CNN의 훈련 원천과 대조합니다. 실습 중 파일을 내려받거나 API 키를 발급받을 필요가 없습니다.

## 1. 난이도를 하나 선택합니다

| 경로 | 과제 | 6교시 별도 검수 |
|---|---:|---|
| [기본](01_basic/README.md) | 20 | Chelsea 1장과 검수표 |
| [중급](02_intermediate/README.md) | 30 | 10개 분류에서 10장씩, 총 100장 |
| [심화](03_advanced/README.md) | 40 | 10개 분류에서 120장씩, 총 1,200장 |

## 2. Git Bash와 가상환경을 준비합니다

Windows에서 압축을 짧은 경로에 풀고 이 안내서가 있는 폴더를 VS Code로 엽니다. 터미널 프로필은 Git Bash를 선택합니다. Python 3.11 또는 3.12(64비트)를 사용하세요. 처음에는 아래 명령을 실행합니다. 기존 환경은 다른 수업 패키지와 충돌할 수 있어 별도 가상환경을 권장합니다.

```bash
python --version
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
cd 01_basic
cp -n .env.example .env
python ../check_environment.py
```

중급은 `cd 02_intermediate`, 심화는 `cd 03_advanced`를 사용합니다. VS Code의 **Python: Select Interpreter**에서 방금 만든 .venv/Scripts/python.exe를 선택하세요. 다음에 터미널을 새로 열면 역할 폴더에서 가상환경을 활성화하고 선택한 난이도 폴더로 이동합니다. 불러오기에 실패하면 `python -c "import sys; print(sys.executable)"`로 인터프리터와 패키지 설치 위치를 대조하세요.

### .env 사용법

기본 설정은 변경할 필요가 없습니다. 각 난이도의 common/runtime.py가 python-dotenv로 해당 난이도 폴더의 .env를 읽습니다. 셸에 설정된 값이 우선합니다. 비공개 설정은 제출하지 마세요.

| 환경변수 | 언제 변경하나요? |
|---|---|
| DATASETS_ROOT | 공통 폴더를 옮겼을 때만 지정합니다. 기본은 압축 내 semester_02_datasets입니다. |
| SHOW_PLOTS | 0이면 그래프를 PNG로 저장합니다. 그래픽 창까지 보려면 지원 환경에서 1로 설정합니다. |
| TESSERACT_CMD | OCR 엔진을 설치했지만 PATH에서 찾지 못할 때 .env 예제의 #을 지우고 실제 실행 파일 위치를 적습니다. |

### 선택 실습 준비

난이도 폴더에서 `python -m pip install -r ../requirements_optional.txt`로 pydicom과 pytesseract를 준비합니다. 문자 인식까지 하려면 Tesseract 엔진과 영어 데이터 eng가 별도로 필요합니다. 터미널에서 `tesseract --list-langs`를 확인하거나 `python 04_ocr_processing/check_tesseract.py`로 .env에 지정한 엔진을 확인합니다. 기본 난이도의 통합 OCR은 기본값 off입니다. 보충 비교는 설치된 엔진을 직접 확인합니다. 미설치 시 전처리 결과는 저장하며 인식 상태는 not_run입니다.

## 3. 수업 중 실행 순서

난이도별 README의 1~8교시 표를 따라갑니다. 과제 번호의 예시 `20261222-I-06-01`은 12월 22일 중급 6교시 1번입니다. 각 번호 뒤의 지시에 따라 예외 줄을 구현으로 바꿉니다. 6교시 코드 실행 전에 Excel 검수표를 입력하고 닫습니다. 원천이나 설정을 바꾼 경우 1교시부터 다시 실행합니다.

| 교시 | 기존 단계 실행 후 추가로 실행할 명령 | 확인할 내용 |
|---|---|---|
| 2 | `python compare.py 2` | 2단 문서의 읽기 순서와 스캔 PDF 4쪽의 텍스트 길이 |
| 3 | `python compare.py 3` | 수식과 캐시, HTML 본문 2문단과 표 2행 |
| 4 | `python compare.py 4` | 선명·흐림·기울임·잡음 각각 Gray와 Otsu 결과 |
| 6 | `python 06_dataset_labeling/vision_review.py` | 난이도별 파일 검증과 사진 검수 화면 |
| 6 선택 | `python 06_dataset_labeling/inspect_media.py --kind all` | 합성 파형, 팬텀, 교육용 DICOM, 공의 이동 영상 |

비교 결과는 각 교시 outputs/comparison/result.json에서 확인합니다. 문서 예제는 [practice_data/documents](../practice_data/documents/README.md), 사진 출처는 [practice_data/vision](../practice_data/vision/README.md)에 있습니다. 공통 데이터 v4의 카탈로그 15종 중 8종을 조사하고 4종을 통합합니다. 다른 수업의 Dry Bean은 이 실습에 합치지 않습니다.

## 4. 결과 인계

- **12/23**　08_preprocessing_pipeline/outputs/latest.json의 run이 가리키는 폴더를 보존합니다. 12/23 수업에서 개인 결과를 사용할 때는 그 폴더 전체를 복사하고, 해당 난이도 project.json의 unstructured를 그 위치로 설정합니다. 기존 기본 입력은 보존합니다. 해시와 검수 상태가 묶여 있으므로 개별 CSV를 교체하지 마세요.
- **12/29**　06_dataset_labeling/outputs/vision_review/review.html을 열어 각 클래스의 표본을 확인하고 근거를 기록합니다. ‘검수 기록 저장’으로 받은 review_notes.json을 summary.json, vision_manifest.csv와 보관합니다. 자동 검사는 의미상 정답을 보증하지 않습니다. 이미지 출처는 sources.csv에 있습니다. 12/29에 받은 Day07_data와 대조하려면 중급·심화에서 `python 06_dataset_labeling/vision_review.py --day07 "C:/workspace/Day07_data"`를 실행합니다. 실제 경로를 사용하세요. 훈련 폴더만 대조하며 validation·test는 원래 위치에 둡니다.

먼저 `python 08_preprocessing_pipeline/verify_outputs.py`로 최신 결과를 검사합니다. 코드와 문서를 마치면 `python tests/test_pipeline.py`와 `python check_submission.py`를 실행합니다. 사진 근거와 추가 비교 결과는 해당 보고서에 기록하고 별도로 대조합니다. 검수표가 바뀌면 6~8교시를 재실행합니다. 데이터는 review_required 상태로 전달합니다.
