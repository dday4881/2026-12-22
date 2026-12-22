# 3교시 · Excel·HTML 파싱

- 강의자료 24~32p, 실습 안내 32p
- 심화 · ANSWER 6개 · [난이도별 실행 순서](../README.md) · [과제 목록](../TODO_목록.md)

시트 구조부터 확인하고 일반 표의 각 행을 사전으로 변환합니다. HTML에서는 탐색 메뉴와 스타일을 제거한 뒤 본문과 제목을 따로 보관합니다.

## 1. 시작 전 확인

1교시 결과가 필요합니다. Excel의 Iris 시트와 저장된 HTML을 사용합니다.

## 2. 구현 위치와 완료 기준

[parse_documents.py](parse_documents.py)에서 다음 번호를 찾으세요. 각 ANSWER의 목적·입력·처리·확인을 차례로 짚고 예제를 실행하세요.

| 번호 | 목표 | 확인 방법 |
|---|---|---|
| 20261222-A-03-01 | 일반 표와 병합 양식 구분하기 | sheet_profile.json과 report_layout_profile.json에서 merged의 차이를 대조하세요. |
| 20261222-A-03-02 | 설정한 워크시트 확인하기 | Iris 시트는 읽히고, 테스트에서 존재하지 않는 시트를 지정하면 중단되어야 합니다. |
| 20261222-A-03-03 | 설정한 헤더 행 읽기 | 공통 자료는 제목이 5개이고 excel_records.jsonl의 첫 데이터는 excel_row가 2입니다. |
| 20261222-A-03-04 | 제목과 행 값을 정확히 연결하기 | excel_records.jsonl에서 첫 행 values에 다섯 필드가 있고 species가 원본과 일치하는지 확인하세요. |
| 20261222-A-03-05 | HTML 본문 경계 보존하기 | html_documents.jsonl의 text에 Welcome to nginx!가 남고 CSS 속성은 섞이지 않았는지 확인하세요. |
| 20261222-A-03-06 | 제목이 없는 HTML 처리하기 | 제목이 없는 테스트 문서에서 title은 빈 문자열이고 본문은 유지되어야 합니다. |

## 3. 문서 작성

문서는 선택한 난이도의 `reports` 폴더에 있습니다. `preprocessing_design.docx`의 Excel·HTML 항목에 시트명, 제목 행, 제외한 요소와 원문 대조 결과를 기록합니다.

## 4. 실행과 출력 해석

터미널에서 `03_advanced` 폴더를 열고 실행하세요. 아직 시작하지 않은 교시의 코드는 그대로 두세요.

```bash
python 03_excel_html_parsing/parse_documents.py
```

화면의 OUTPUT 경로 또는 `03_excel_html_parsing/outputs/latest.json`의 run이 가리키는 성공 폴더를 엽니다.

`sheet_profile.json`과 `report_layout_profile.json`의 병합 범위를 비교하세요. `excel_records.jsonl`은 데이터 150행, `html_documents.jsonl`은 1건입니다. HTML 본문만 PDF와 함께 7교시 입력이 됩니다.

## 5. 자주 틀리는 지점

헤더 오류는 시트명, 제목 행 번호, 열 이름과 순서부터 확인하세요. 빈 제목은 허용되지만 빈 본문은 7교시 품질 검사에서 거부됩니다.


## 추가 비교 실습

난이도 폴더에서 아래 명령을 실행합니다.

~~~bash
python compare.py 3
~~~

review.xlsx의 D5 수식과 계산 캐시를 대조합니다. 캐시가 비어 있으면 B5−C5로 검산하세요. bulletin.html에서 메뉴와 광고가 제외됐는지 확인하고 문단과 표를 분리한 이유를 기록합니다.

결과 파일은 이 교시의 outputs/comparison/result.json입니다.

**해설**　data_only=True는 마지막 저장값을 요청합니다. 계산 전 사본에서는 D5가 None이며 B5−C5는 10입니다. 직접 자식 p만 선택하면 aside의 광고가 제외됩니다.
