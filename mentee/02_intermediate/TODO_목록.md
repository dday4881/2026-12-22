# 중급 · TODO 30개

해당 번호의 입력, 할 일, 확인 방법을 읽은 뒤 예외 줄을 구현으로 바꾸세요.

## 1교시 · [원천 구조 분석과 품질 계획](01_file_inspection/README.md)

[실습 코드](01_file_inspection/inspect_files.py)

| 번호 | 목표 | 완료 확인 |
|---|---|---|
| 20261222-I-01-01 | 원천 파일 크기 재기 | source_inventory.csv의 bytes 열에서 nginx_index.html이 615인지 대조하세요. |
| 20261222-I-01-02 | 원천 내용의 지문 기록하기 | file_profile.json의 sha256이 64자리 16진수이고 공통 데이터 목록의 값과 같은지 확인하세요. |
| 20261222-I-01-03 | 시트별 행과 열의 범위 기록하기 | file_profile.json에서 Iris가 151행, 5열인지 보세요. 헤더 한 행이 포함됩니다. |

## 2교시 · [PDF 페이지와 표 추출](02_pdf_parsing/README.md)

[실습 코드](02_pdf_parsing/parse_pdf.py)

| 번호 | 목표 | 완료 확인 |
|---|---|---|
| 20261222-I-02-01 | 페이지별 본문 추출하기 | pdf_pages.jsonl 첫 줄의 text를 원문과 대조하고 reading_order.json에서 정렬 전후의 차이를 살펴보세요. |
| 20261222-I-02-02 | 독자 기준 쪽 번호 만들기 | 공통 PDF의 첫 레코드와 마지막 레코드에 기록된 쪽 번호가 1과 58인지 확인하세요. |
| 20261222-I-02-03 | 텍스트 블록과 좌표 묶기 | text_blocks.json의 bbox 순서가 왼쪽·위·오른쪽·아래인지 보고 그림의 사각형과 대조하세요. |
| 20261222-I-02-04 | 페이지 기록을 JSONL로 저장하기 | 공통 PDF의 파일이 58줄이며 각 줄을 따로 JSON으로 읽을 수 있는지 확인하세요. |

## 3교시 · [Excel·HTML 파싱](03_excel_html_parsing/README.md)

[실습 코드](03_excel_html_parsing/parse_documents.py)

| 번호 | 목표 | 완료 확인 |
|---|---|---|
| 20261222-I-03-01 | 일반 표와 병합 양식 구분하기 | sheet_profile.json과 report_layout_profile.json에서 merged의 차이를 대조하세요. |
| 20261222-I-03-02 | 설정한 헤더 행 읽기 | 공통 자료는 제목이 5개이고 excel_records.jsonl의 첫 데이터는 excel_row가 2입니다. |
| 20261222-I-03-03 | 제목과 행 값을 정확히 연결하기 | excel_records.jsonl에서 첫 행 values에 다섯 필드가 있고 species가 원본과 일치하는지 확인하세요. |
| 20261222-I-03-04 | HTML 본문 경계 보존하기 | html_documents.jsonl의 text에 Welcome to nginx!가 남고 CSS 속성은 섞이지 않았는지 확인하세요. |
| 20261222-I-03-05 | 제목이 없는 HTML 처리하기 | 제목이 없는 테스트 문서에서 title은 빈 문자열이고 본문은 유지되어야 합니다. |

## 4교시 · [OCR 전처리와 결과 비교](04_ocr_processing/README.md)

[실습 코드](04_ocr_processing/preprocess_ocr.py)

| 번호 | 목표 | 완료 확인 |
|---|---|---|
| 20261222-I-04-01 | RGB 제목 영상을 밝기 영상으로 바꾸기 | gray의 높이와 너비가 원본과 같고 배열이 2차원인지 보세요. figures/ocr_images.png 가운데 그림과 대조하세요. |
| 20261222-I-04-02 | Otsu 방식으로 글자와 배경 나누기 | ocr.json의 threshold와 ocr_hist.png의 기준선을 대조하세요. 공통 영상의 binary에는 0과 255만 남습니다. |
| 20261222-I-04-03 | 영문 제목 인식하고 공백 정리하기 | ocr.json에서 gray와 otsu의 text를 reference와 비교하세요. 미설치는 not_run입니다. 실제 엔진이 없어도 코드 작성과 모의 테스트는 진행하세요. |

## 5교시 · [이미지 변환과 저장](05_image_preprocessing/README.md)

[실습 코드](05_image_preprocessing/preprocess_image.py)

| 번호 | 목표 | 완료 확인 |
|---|---|---|
| 20261222-I-05-01 | 디코딩 결과의 색상 순서 맞추기 | 공통 원본의 배열 모양은 300×451×3입니다. resize_comparison.png에서 원본과 털 색상도 비교하세요. |
| 20261222-I-05-02 | 지정 크기로 직접 변환해 반환하기 | 공통 자료의 출력은 224×224×3입니다. 기본 모드가 pad여도 비교 그림을 만들 때 이 분기가 실행됩니다. |
| 20261222-I-05-03 | 가운데 정사각형을 잘라 반환하기 | resize_comparison.png에서 crop의 비율과 사라진 좌우 가장자리를 원본과 비교하세요. |
| 20261222-I-05-04 | 인코딩된 PNG 기록하기 | images/chelsea.png가 열리는지 확인하고 image_manifest.json의 path와 비교하세요. |

## 6교시 · [라벨 검수와 데이터셋 구성](06_dataset_labeling/README.md)

[실습 코드](06_dataset_labeling/build_dataset.py)

| 번호 | 목표 | 완료 확인 |
|---|---|---|
| 20261222-I-06-01 | 같은 파일에 대한 중복 검수 차단하기 | 검수표 복사본에서 같은 파일명 행을 두 번 넣으면 거부되어야 합니다. 원본에는 한 행만 유지하세요. |
| 20261222-I-06-02 | 검수표에서 번호와 이름 분리하기 | 2 / Cat을 넣으면 두 항목은 문자열 2와 Cat입니다. labels.csv의 class_id와 label이 따로 기록되는지 보세요. |
| 20261222-I-06-03 | 분류 번호와 이름의 짝 확인하기 | 2 / Cat은 통과하고 2 / Dog와 99 / Cat은 거부되어야 합니다. 라벨 이름만 검사하지 마세요. |

## 7교시 · [원문 분할과 추적 검증](07_metadata_chunking/README.md)

[실습 코드](07_metadata_chunking/create_chunks.py)

| 번호 | 목표 | 완료 확인 |
|---|---|---|
| 20261222-I-07-01 | 조각의 끝과 원문 범위 정하기 | 마지막 조각의 end는 원문 길이 이하여야 합니다. 공통 설정에서 각 조각은 350글자 이내입니다. |
| 20261222-I-07-02 | 공백만 있는 조각 제외하기 | 공백과 줄바꿈만 있으면 거짓, 공백 사이에 한 글자라도 있으면 참입니다. chunks.jsonl의 본문에는 원래 여백이 남아야 합니다. |
| 20261222-I-07-03 | 다음 조각의 시작점 이동하기 | 길이가 충분한 문서에서 기본 시작점은 0, 300, 600 순서입니다. overlap이 0이면 바로 이어집니다. |
| 20261222-I-07-04 | 중복 ID와 내용 오류 모으기 | 크기가 정확히 size인 조각은 허용합니다. 같은 조각을 두 번 넣은 테스트와 공백 테스트에서 오류 목록을 확인하세요. |
| 20261222-I-07-05 | 조각을 원문으로 역추적하기 | 해시나 본문 한 글자를 바꾸거나 끝을 원문보다 크게 한 테스트에서 검사가 실패해야 합니다. |

## 8교시 · [전처리 통합과 결과 인계](08_preprocessing_pipeline/README.md)

[실습 코드](08_preprocessing_pipeline/pipeline.py)

| 번호 | 목표 | 완료 확인 |
|---|---|---|
| 20261222-I-08-01 | 최종 파일과 이미지 폴더 내보내기 | 최종 폴더에 images/chelsea.png와 documents.jsonl이 모두 있고 stages에도 대응 파일이 남아야 합니다. |
| 20261222-I-08-02 | 앞 교시 함수를 같은 조건으로 다시 실행하기 | 새 통합 폴더의 stages에 7개 폴더가 있고 각 stage_manifest.json의 status가 completed인지 보세요. |
| 20261222-I-08-03 | 품질 조건을 만족할 때만 내보내기 | 허용되지 않은 상태와 오류가 있는 경우 모두 최종 복사가 시작되지 않아야 합니다. 정상 결과에서도 training_approved는 거짓입니다. |
