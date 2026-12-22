# 5교시 · 이미지 변환과 저장

- 강의자료 42~50p, 실습 안내 50p
- 중급 · TODO 4개 · [난이도별 실행 순서](../README.md) · [과제 목록](../TODO_목록.md)

RGB로 변환한 후 직접 조정, 중앙 자르기, 여백 채우기를 비교합니다. 설정한 방식의 출력만 데이터 후보로 저장합니다.

## 1. 시작 전 확인

1교시 결과와 chelsea.png를 사용합니다. 기본 모드는 pad이고 한 변은 224픽셀입니다.

## 2. 구현 위치와 완료 기준

[preprocess_image.py](preprocess_image.py)에서 다음 번호를 찾으세요. 각 TODO 지시를 읽고 예외를 발생시키는 줄만 구현으로 바꾸세요. 주석과 그 밖의 제공 코드는 유지하세요.

| 번호 | 목표 | 확인 방법 |
|---|---|---|
| 20261222-I-05-01 | 디코딩 결과의 색상 순서 맞추기 | 공통 원본의 배열 모양은 300×451×3입니다. resize_comparison.png에서 원본과 털 색상도 비교하세요. |
| 20261222-I-05-02 | 지정 크기로 직접 변환해 반환하기 | 공통 자료의 출력은 224×224×3입니다. 기본 모드가 pad여도 비교 그림을 만들 때 이 분기가 실행됩니다. |
| 20261222-I-05-03 | 가운데 정사각형을 잘라 반환하기 | resize_comparison.png에서 crop의 비율과 사라진 좌우 가장자리를 원본과 비교하세요. |
| 20261222-I-05-04 | 인코딩된 PNG 기록하기 | images/chelsea.png가 열리는지 확인하고 image_manifest.json의 path와 비교하세요. |

## 3. 문서 작성

문서는 선택한 난이도의 `reports` 폴더에 있습니다. `preprocessing_design.docx`에 입력·출력 모양, 선택 방식과 근거, 그래프 관찰 내용을 남깁니다.

## 4. 실행과 출력 해석

터미널에서 `02_intermediate` 폴더를 열고 실행하세요. 아직 시작하지 않은 교시의 코드는 그대로 두세요.

```bash
python 05_image_preprocessing/preprocess_image.py
```

화면의 OUTPUT 경로 또는 `05_image_preprocessing/outputs/latest.json`의 run이 가리키는 성공 폴더를 엽니다.

`figures/resize_comparison.png`에서 비율과 손실 영역을, `figures/image_hist.png`에서 색상 분포를 확인합니다. `image_manifest.json`의 shape는 [224, 224, 3], dtype은 uint8입니다. `images/chelsea.png`를 직접 엽니다.

## 5. 자주 틀리는 지점

지원하지 않는 방식 오류가 나면 resize와 crop이 배열을 즉시 반환하는지 확인하세요. 색이 바뀌면 입력·저장 시 채널 순서를, 크기가 바뀌면 너비와 높이의 순서를 확인하세요.
