# 2교시 · PDF 페이지와 표 추출

- 강의자료 14~23p, 실습 안내 23p
- 심화 · ANSWER 5개 · [난이도별 실행 순서](../README.md) · [과제 목록](../TODO_목록.md)

텍스트는 페이지별로, 표는 행별로 보존합니다. 페이지의 원래 순서와 위치 정렬 결과를 비교한 뒤 5쪽의 표를 조사합니다.

## 1. 시작 전 확인

1교시의 최신 성공 결과와 제공된 biber.pdf가 필요합니다.

## 2. 구현 위치와 완료 기준

[parse_pdf.py](parse_pdf.py)에서 다음 번호를 찾으세요. 각 ANSWER의 목적·입력·처리·확인을 차례로 짚고 예제를 실행하세요.

| 번호 | 목표 | 확인 방법 |
|---|---|---|
| 20261222-A-02-01 | 페이지별 본문 추출하기 | pdf_pages.jsonl 첫 줄의 text를 원문과 대조하고 reading_order.json에서 정렬 전후의 차이를 살펴보세요. |
| 20261222-A-02-02 | 독자 기준 쪽 번호 만들기 | 공통 PDF의 첫 레코드와 마지막 레코드에 기록된 쪽 번호가 1과 58인지 확인하세요. |
| 20261222-A-02-03 | 텍스트 블록과 좌표 묶기 | text_blocks.json의 bbox 순서가 왼쪽·위·오른쪽·아래인지 보고 그림의 사각형과 대조하세요. |
| 20261222-A-02-04 | Biber 표의 행과 열 복원하기 | extracted_tables.csv에서 두 열의 헤더와 데이터 41행을 확인하세요. x가 320인 단어는 오른쪽입니다. |
| 20261222-A-02-05 | 페이지 기록을 JSONL로 저장하기 | 공통 PDF의 파일이 58줄이며 각 줄을 따로 JSON으로 읽을 수 있는지 확인하세요. |

## 3. 문서 작성

문서는 선택한 난이도의 `reports` 폴더에 있습니다. `preprocessing_design.docx`에 페이지 단위, 표 경계와 실패 기준을 먼저 적고 실행 뒤 5쪽의 읽기 순서와 추출 근거를 추가합니다.

## 4. 실행과 출력 해석

터미널에서 `03_advanced` 폴더를 열고 실행하세요. 아직 시작하지 않은 교시의 코드는 그대로 두세요.

```bash
python 02_pdf_parsing/parse_pdf.py
```

화면의 OUTPUT 경로 또는 `02_pdf_parsing/outputs/latest.json`의 run이 가리키는 성공 폴더를 엽니다.

`pdf_pages.jsonl` 58건과 `extracted_tables.csv` 데이터 41행을 확인합니다. `reading_order.json`과 `text_blocks.json`을 `figures/pdf_blocks.png`와 대조합니다. `header_footer_candidates.json`은 반복 문구 후보입니다.

## 5. 자주 틀리는 지점

쪽 번호가 어긋나면 0과 1 중 어디에서 시작하는지 확인하세요. 표 규칙은 제공 Biber 전용입니다. 글자가 비는 페이지가 있으면 원본을 확인하세요. OCR 결과가 자동 보충되지는 않습니다.

`python 02_pdf_parsing/reading_order_demo.py`로 두 열을 가진 가상 자료의 순서를 별도로 비교할 수 있습니다.


## 추가 비교 실습

난이도 폴더에서 아래 명령을 실행합니다.

~~~bash
python compare.py 2
~~~

두 단으로 나뉜 two_columns.pdf에서 두 번째로 읽을 문장을 먼저 적습니다. 읽기 순서를 비교하고 scan.pdf는 실제 화면과 텍스트 길이를 대조하세요. 글자 수가 0인 이유를 설계서에 적습니다.

결과 파일은 이 교시의 outputs/comparison/result.json입니다.

**해설**　좌표 상자에서 x 범위를 먼저 제한하면 같은 높이의 두 열을 분리할 수 있습니다. 스캔 4쪽은 모두 길이 0입니다. 픽셀에 있는 문자를 OCR로 읽습니다.
