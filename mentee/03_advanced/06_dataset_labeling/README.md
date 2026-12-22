# 6교시 · 라벨 검수와 데이터셋 구성

- 강의자료 51~58p, 실습 안내 58p
- 심화 · TODO 4개 · [난이도별 실행 순서](../README.md) · [과제 목록](../TODO_목록.md)

`reports/label_review.xlsx`에서 A8 파일명을 유지하고 B8에 `2 / Cat`, C8에 이미지에서 관찰한 근거, D8에 `review_required`를 입력합니다. 저장하고 Excel을 닫은 뒤 실행하세요.

## 1. 시작 전 확인

5교시 결과가 있어야 합니다. 5교시의 `images/chelsea.png`를 실제로 열어 확인하고 먼저 검수표를 작성합니다.

## 2. 구현 위치와 완료 기준

[build_dataset.py](build_dataset.py)에서 다음 번호를 찾으세요. 각 TODO 지시를 읽고 예외를 발생시키는 줄만 구현으로 바꾸세요. 주석과 그 밖의 제공 코드는 유지하세요.

| 번호 | 목표 | 확인 방법 |
|---|---|---|
| 20261222-A-06-01 | 같은 파일에 대한 중복 검수 차단하기 | 검수표 복사본에서 같은 파일명 행을 두 번 넣으면 거부되어야 합니다. 원본에는 한 행만 유지하세요. |
| 20261222-A-06-02 | 검수표에서 번호와 이름 분리하기 | 2 / Cat을 넣으면 두 항목은 문자열 2와 Cat입니다. labels.csv의 class_id와 label이 따로 기록되는지 보세요. |
| 20261222-A-06-03 | 분류 번호와 이름의 짝 확인하기 | 2 / Cat은 통과하고 2 / Dog와 99 / Cat은 거부되어야 합니다. 라벨 이름만 검사하지 마세요. |
| 20261222-A-06-04 | 출력 파일과 원천 중복 구분하기 | 첫 등장에서는 duplicate가 거짓입니다. 가상 중복 자료를 넣으면 두 번째 항목에서 참이어야 합니다. |

## 3. 문서 작성

문서는 선택한 난이도의 `reports` 폴더에 있습니다. 검수 전 `labeling_guideline.docx`에 분류 기준과 모호한 이미지 처리 방식을 정의합니다. B8~D8 외에도 검수표 B3·B4에 프로젝트와 작성자를 기록합니다.

## 4. 실행과 출력 해석

터미널에서 `03_advanced` 폴더를 열고 실행하세요. 아직 시작하지 않은 교시의 코드는 그대로 두세요.

```bash
python 06_dataset_labeling/build_dataset.py
```

화면의 OUTPUT 경로 또는 `06_dataset_labeling/outputs/latest.json`의 run이 가리키는 성공 폴더를 엽니다.

`labels.csv`의 번호·이름·근거·상태를 입력과 대조합니다. `label_manifest.json`과 `figures/labels.png`도 확인합니다. 공통 실습은 후보 1건, 학습 승인 false입니다. excluded는 후보 수에서 빠집니다.

## 5. 자주 틀리는 지점

B8~D8의 공백이나 [작성]은 중단 사유입니다. 7행 제목과 A8을 보존하세요. 짝이 맞지 않으면 분류표 0=Bear, 1=Bird, 2=Cat, 3=Dog, 4=Elephant, 5=Frog, 6=Horse, 7=Lion, 8=Monkey, 9=Tiger를 대조합니다. 검수표를 다시 저장했다면 6~8교시를 재실행합니다.

선택 시연은 `python 06_dataset_labeling/inspect_media.py --kind all`입니다. 합성 신호·팬텀·DICOM·MP4의 형식만 확인합니다. DICOM과 동영상은 선택 패키지 및 디코더 상태에 따라 결과가 다릅니다.

## 동물 사진 검수

심화는 클래스마다 120장씩 총 1,200장의 원천 해시와 크기, 색상, 분포를 확인합니다.
    
~~~bash
python 06_dataset_labeling/vision_review.py
~~~

동물 분류 번호는 12/29와 같습니다.

0=Bear, 1=Bird, 2=Cat, 3=Dog, 4=Elephant, 5=Frog, 6=Horse, 7=Lion, 8=Monkey, 9=Tiger

1. 이 교시의 outputs/vision_review에서 summary.json을 열어 원본의 색상 모드별 수와 클래스별 수를 확인하세요. L은 회색조입니다. 원천을 보존하고 읽을 때만 RGB로 변환합니다.
2. review.html을 열어 각 분류에서 한 장 이상 골라 사진과 표시된 라벨을 대조합니다. 가려짐과 복수 대상은 보류하고 판단 근거를 남깁니다.
3. 검수 기록 저장을 누르고 내려받은 review_notes.json을 보관하세요. 미검수 항목과 보류 항목을 나누어 보고서에 기록합니다. 새로 고치면 화면 입력이 초기화됩니다.
4. 12/23에는 이 폴더를 합치지 않습니다. 검수 보류와 승인 여부를 유지합니다. 12/29 대조 방법은 역할 폴더 README에 있습니다.
