# 1교시 · 원천 구조 분석과 품질 계획

- 강의자료 6~13p, 실습 안내 13p
- 중급 · TODO 3개 · [난이도별 실행 순서](../README.md) · [과제 목록](../TODO_목록.md)

8개 원천의 이름과 구조를 조사합니다. 다음 교시에서는 필수 4종을 중심으로 처리하고 나머지는 별도 시연에 사용합니다.

## 1. 시작 전 확인

개별 실행의 출발점입니다. 난이도 폴더에서 `python ../check_environment.py`로 공통 데이터 15개와 패키지를 확인합니다.

## 2. 구현 위치와 완료 기준

[inspect_files.py](inspect_files.py)에서 다음 번호를 찾으세요. 각 TODO 지시를 읽고 예외를 발생시키는 줄만 구현으로 바꾸세요. 주석과 그 밖의 제공 코드는 유지하세요.

| 번호 | 목표 | 확인 방법 |
|---|---|---|
| 20261222-I-01-01 | 원천 파일 크기 재기 | source_inventory.csv의 bytes 열에서 nginx_index.html이 615인지 대조하세요. |
| 20261222-I-01-02 | 원천 내용의 지문 기록하기 | file_profile.json의 sha256이 64자리 16진수이고 공통 데이터 목록의 값과 같은지 확인하세요. |
| 20261222-I-01-03 | 시트별 행과 열의 범위 기록하기 | file_profile.json에서 Iris가 151행, 5열인지 보세요. 헤더 한 행이 포함됩니다. |

## 3. 문서 작성

문서는 선택한 난이도의 `reports` 폴더에 있습니다. `reports/source_inventory.xlsx`의 C8~D15와 `data_quality_plan.docx`를 작성합니다. 양식에 별도 행이 없는 phantom.raw.gz는 필요하면 비고에 기록하세요. 품질 규칙별 목표와 실패 조치를 먼저 정합니다.

## 4. 실행과 출력 해석

터미널에서 `02_intermediate` 폴더를 열고 실행하세요. 아직 시작하지 않은 교시의 코드는 그대로 두세요.

```bash
python 01_file_inspection/inspect_files.py
```

화면의 OUTPUT 경로 또는 `01_file_inspection/outputs/latest.json`의 run이 가리키는 성공 폴더를 엽니다.

`source_inventory.csv`의 파일명·바이트·해시를 `file_profile.json`의 detail과 연결하세요. 기본값은 조사 8건, 필수 4건입니다. Iris 151행에는 제목 1행이 들어 있습니다.

## 5. 자주 틀리는 지점

공통 원천 해시가 다르면 원본을 복구하고 환경 점검부터 다시 진행하세요. 15개는 카탈로그 검증 대상 수이고 8개는 오늘 조사하는 원천 수입니다.
