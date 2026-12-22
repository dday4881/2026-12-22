# 4교시 · OCR 전처리와 결과 비교

- 강의자료 33~41p, 실습 안내 41p
- 심화 · ANSWER 4개 · [난이도별 실행 순서](../README.md) · [과제 목록](../TODO_목록.md)

텍스트 PDF의 제목 부분을 이미지로 만든 뒤 회색 영상과 Otsu 이진 영상을 비교합니다. OCR 결과는 검색용 본문에 합치지 않습니다.

## 1. 시작 전 확인

1교시 결과와 Biber 첫 쪽 제목 영역을 사용합니다. `python 04_ocr_processing/check_tesseract.py`로 선택 엔진 상태를 확인할 수 있습니다. 인식 설정은 auto입니다. 엔진이 없어도 인식 함수 과제까지 작성합니다.

## 2. 구현 위치와 완료 기준

[preprocess_ocr.py](preprocess_ocr.py)에서 다음 번호를 찾으세요. 각 ANSWER의 목적·입력·처리·확인을 차례로 짚고 예제를 실행하세요.

| 번호 | 목표 | 확인 방법 |
|---|---|---|
| 20261222-A-04-01 | RGB 제목 영상을 밝기 영상으로 바꾸기 | gray의 높이와 너비가 원본과 같고 배열이 2차원인지 보세요. figures/ocr_images.png 가운데 그림과 대조하세요. |
| 20261222-A-04-02 | Otsu 방식으로 글자와 배경 나누기 | ocr.json의 threshold와 ocr_hist.png의 기준선을 대조하세요. 공통 영상의 binary에는 0과 255만 남습니다. |
| 20261222-A-04-03 | 영문 제목 인식하고 공백 정리하기 | ocr.json에서 gray와 otsu의 text를 reference와 비교하세요. 미설치는 not_run입니다. 실제 엔진이 없어도 코드 작성과 모의 테스트는 진행하세요. |
| 20261222-A-04-04 | 문자 오류율과 단어 오류율 구하기 | 같은 비어 있지 않은 문장은 두 값 모두 0입니다. 참조문이 비면 두 값 모두 None이어야 합니다. |

## 3. 문서 작성

문서는 선택한 난이도의 `reports` 폴더에 있습니다. `preprocessing_design.docx`에 자르기 영역, 밝기 변환과 임계값, 인식 상태를 기록합니다. 미실행은 사유만 쓰고 오류율을 0으로 기록하지 않습니다.

## 4. 실행과 출력 해석

터미널에서 `03_advanced` 폴더를 열고 실행하세요. 아직 시작하지 않은 교시의 코드는 그대로 두세요.

```bash
python 04_ocr_processing/preprocess_ocr.py
```

화면의 OUTPUT 경로 또는 `04_ocr_processing/outputs/latest.json`의 run이 가리키는 성공 폴더를 엽니다.

`figures/ocr_images.png`와 `figures/ocr_hist.png`에서 글자가 뭉개지는지 확인합니다. `ocr.json`의 threshold는 영상에 따라 달라집니다. 인식 시 reference와 두 방식의 text, cer, wer를 대조하세요.

## 5. 자주 틀리는 지점

`not_run`이면 reason에서 설정과 엔진·eng 언어팩을 확인하세요. `failed` 또는 `empty_result`이면 실행이 중단됩니다. 실패 폴더의 ocr.json에서 사유와 입력을 확인하고 4교시를 다시 실행합니다.




## 추가 비교 실습

난이도 폴더에서 아래 명령을 실행합니다.

~~~bash
python compare.py 4
~~~

ocr/reference.txt와 네 조건의 인식값을 비교합니다. 문자가 안 나와도 엔진 미설치와 인식 결과가 빈 경우를 구분하세요. CER는 편집거리÷기준 문자 수이며 낮을수록 기준과 비슷합니다. 실행하지 않은 경우 null입니다. 실제 결과로 전처리 방법을 선택합니다.

결과 파일은 이 교시의 outputs/comparison/result.json입니다.

**해설**　psm 7은 한 줄 인식 설정입니다. 같은 물체의 기준 문자열을 고정하고 밝기 변환만 달리합니다. 빈 문자열을 반환한 경우에는 기준 전체가 빠져 CER가 1입니다. 장비 및 엔진 버전에 따라 결과가 달라집니다.
