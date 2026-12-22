# 7교시 · 원문 분할과 추적 검증

- 강의자료 59~68p, 실습 안내 68p
- 기본 · TODO 3개 · [난이도별 실행 순서](../README.md) · [과제 목록](../TODO_목록.md)

PDF와 HTML 원문을 문자 단위로 분할하고 각 구간을 원문에 다시 대입해 검증합니다. 표·이미지·라벨은 별도 결과로 유지합니다.

## 1. 시작 전 확인

2~6교시의 최신 결과가 모두 필요합니다. 검수표 수정 후에는 반드시 6교시부터 다시 실행합니다.

## 2. 구현 위치와 완료 기준

[create_chunks.py](create_chunks.py)에서 다음 번호를 찾으세요. 각 TODO 지시를 읽고 예외를 발생시키는 줄만 구현으로 바꾸세요. 주석과 그 밖의 제공 코드는 유지하세요.

| 번호 | 목표 | 확인 방법 |
|---|---|---|
| 20261222-B-07-01 | 조각의 끝과 원문 범위 정하기 | 마지막 조각의 end는 원문 길이 이하여야 합니다. 공통 설정에서 각 조각은 350글자 이내입니다. |
| 20261222-B-07-02 | 공백만 있는 조각 제외하기 | 공백과 줄바꿈만 있으면 거짓, 공백 사이에 한 글자라도 있으면 참입니다. chunks.jsonl의 본문에는 원래 여백이 남아야 합니다. |
| 20261222-B-07-03 | 다음 조각의 시작점 이동하기 | 길이가 충분한 문서에서 기본 시작점은 0, 300, 600 순서입니다. overlap이 0이면 바로 이어집니다. |

## 3. 문서 작성

문서는 선택한 난이도의 `reports` 폴더에 있습니다. `chunk_metadata_spec.xlsx` B8~D14에 필드·규칙·실행 근거를 적습니다. `preprocessing_design.docx`를 갱신하고 `quality_assessment_report.docx`에 검사 결과와 이번 실행 그래프를 삽입합니다.

## 4. 실행과 출력 해석

터미널에서 `01_basic` 폴더를 열고 실행하세요. 아직 시작하지 않은 교시의 코드는 그대로 두세요.

```bash
python 07_metadata_chunking/create_chunks.py
```

화면의 OUTPUT 경로 또는 `07_metadata_chunking/outputs/latest.json`의 run이 가리키는 성공 폴더를 엽니다.

기본값에서 `documents.jsonl` 59건, `chunks.jsonl` 427건입니다. `quality_report.json`에서 empty_chunks와 trace_errors가 0인지 살펴보고 `validation_results.csv`와 `figures/chunk_lengths.png`를 대조합니다.

## 5. 자주 틀리는 지점

여백을 삭제한 문자열을 저장하면 위치가 맞지 않습니다. 크기 350, 중첩 50일 때 충분히 긴 원문의 시작은 0, 300, 600입니다. 중첩은 0 이상이고 크기보다 작아야 합니다.
