# Dry Bean 원본을 다음 수업까지 보존하기

콩 한 알의 측정 기록을 한 행으로 읽습니다. 면적과 둘레 등 수치 16개로 7개 품종 중 하나를 분류합니다. [원본 XLSX](01_structured/excel/dry_bean/Dry_Bean_Dataset.xlsx) · [출처와 이용 조건](licenses/Dry_Bean.md)

## 12/18에 확인할 내용

1. `semester_02_datasets` 폴더에서 `python tools/verify_datasets.py`를 실행합니다. `15/15`는 서로 다른 원천 파일 15개가 목록과 일치한다는 뜻입니다. 같은 표본의 다른 형식도 있으므로 모두 합쳐 학습하지 않습니다.
2. 선택한 난이도 폴더에서 1교시 필수 과제를 마치고 `python check.py 1`, `python 01_data_exploration/01_data_source.py`를 실행합니다. 이 명령은 인터넷 연결 없이 제공 원본을 읽습니다.
3. 터미널에 표시된 이번 실행의 `inspection.json`에서 `dry_bean`을 엽니다. `sheets`에는 시트가 두 개 있습니다. `Dry_Beans_Dataset`은 관측값이고 `Citation_Request`는 인용 안내입니다. `rows`는 머리글을 제외한 13,611행입니다. 17개 열 중 `Class`가 품종 정답입니다.
4. `reports/dataset_catalog.csv`에 파일 크기, 해시, 출처와 작업 사본의 위치를 기록합니다. `duplicate_candidates`는 같은 값의 묶음에 속하는 전체 행 수이고 `duplicate_excess`는 각 묶음에서 첫 행을 제외한 행 수입니다. 12/18에는 어느 행도 삭제하지 않습니다.
5. `data/raw/files/Dry_Bean_Dataset.xlsx`와 이번 실행의 `inspection.json`을 보관합니다. 원본을 Excel로 열었다면 다시 저장하지 않고 닫아야 해시가 유지됩니다. 오류가 나면 기존 사본을 별도로 보존하고 배포본을 새 폴더에 풀어 대조합니다.

## 후속 실습에서 사용할 기준

| 일자 | 사용할 자료 | 확인할 내용 |
|---|---|---|
| 12/21 정형 데이터 | 12/18 작업 사본과 출처 | 스키마, 결측, 중복 후보를 검토합니다. 원본 행을 추적할 `sample_id`를 붙입니다. |
| 12/23 ETL | 처리 결과와 원본 해시 | 측정값 16개, `Class`, `sample_id`를 매핑합니다. DB 적재와 파일 검사 상태를 구분합니다. |
| 12/28 DNN | 검토한 분류용 CSV | Wine으로 기본 동작을 확인한 뒤, Dry Bean에서 정답 열을 `target`으로 지정합니다. 식별자는 입력에서 제외합니다. |

실습 원본의 `AspectRation`은 통합 문서에 적힌 열 이름입니다. 전처리 규칙과 함께 변경하지 않는 한 원문 그대로 사용합니다. 12/22 비정형 데이터 실습은 별도 원천을 사용합니다. 12/18의 4교시 수집 이력은 날씨·지진·HTML·Iris를 대상으로 하며, Dry Bean 탐색 결과는 1교시에 따로 남깁니다.
