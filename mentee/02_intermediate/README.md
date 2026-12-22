# Day03 · 중급 / 30개 과제

[환경 설정](../README.md) · [과제별 확인 기준](TODO_목록.md) · [자율 원천 안내](자율데이터_사용안내.md)

`02_intermediate`에서 아래 명령을 한 교시씩 실행합니다. 다른 난이도의 결과는 필요하지 않습니다. 해당 번호의 입력, 할 일, 확인 방법을 읽은 뒤 예외 줄을 구현으로 바꾸세요.
기본 설정은 한 변 224픽셀, pad 방식, 원문 350글자, 중첩 50글자입니다. 모든 수치 예시는 공통 원천 기준입니다.

| 교시 | 안내서 | 과제 수 | 실행 명령 |
|---|---|---:|---|
| 1 | [원천 구조 분석과 품질 계획](01_file_inspection/README.md) | 3 | `python 01_file_inspection/inspect_files.py` |
| 2 | [PDF 페이지와 표 추출](02_pdf_parsing/README.md) | 4 | `python 02_pdf_parsing/parse_pdf.py` |
| 3 | [Excel·HTML 파싱](03_excel_html_parsing/README.md) | 5 | `python 03_excel_html_parsing/parse_documents.py` |
| 4 | [OCR 전처리와 결과 비교](04_ocr_processing/README.md) | 3 | `python 04_ocr_processing/preprocess_ocr.py` |
| 5 | [이미지 변환과 저장](05_image_preprocessing/README.md) | 4 | `python 05_image_preprocessing/preprocess_image.py` |
| 6 | [라벨 검수와 데이터셋 구성](06_dataset_labeling/README.md) | 3 | `python 06_dataset_labeling/build_dataset.py` |
| 7 | [원문 분할과 추적 검증](07_metadata_chunking/README.md) | 5 | `python 07_metadata_chunking/create_chunks.py` |
| 8 | [전처리 통합과 결과 인계](08_preprocessing_pipeline/README.md) | 3 | `python 08_preprocessing_pipeline/main.py` |

6교시 명령 전에 `reports/label_review.xlsx`의 B8~D8을 실제 이미지에 맞게 작성하고 저장한 뒤 닫습니다. 8교시는 `08_preprocessing_pipeline/pipeline.py`에 구현한 뒤 `main.py`로 실행합니다.

## 실행 후 검증

1. `python 08_preprocessing_pipeline/verify_outputs.py`로 최신 결과의 해시, 원천·설정·코드, 교시별 증빙과 건수를 대조합니다.
2. `python tests/test_pipeline.py`로 기본 설정의 기능 테스트 44개를 실행합니다. 임시 통합 실행도 포함됩니다. 코드를 수정했다면 실제 8교시 결과도 새로 만드세요.
3. 9개 문서의 작성과 그래프 삽입을 마치고 `python check_submission.py`를 실행합니다. 수정한 검수표가 있다면 먼저 6~8교시를 다시 실행하세요.

## 제출 체크리스트

| 교시 | reports에 있는 문서 | 채울 항목 |
|---|---|---|
| 1 | source_inventory.xlsx · data_quality_plan.docx | 분석서 C8~D15, 품질 목표와 실패 조치 |
| 2~7 | preprocessing_design.docx | PDF·Excel·HTML·OCR·Image·Chunk 설계, 실패 처리 |
| 6 | labeling_guideline.docx · label_review.xlsx | 분류 기준과 실제 검수 B8~D8 |
| 7 | chunk_metadata_spec.xlsx · quality_assessment_report.docx | 명세 B8~D14, 검증 결과와 실행 그래프 |
| 8 | preprocessing_report.docx · dataset_specification.docx | 최종 수치와 그래프, 버전, 제한, 재현 방법 |

Excel 3종의 B3·B4와 Word 6종의 표에 프로젝트·버전, 작성자·날짜 등 필수 내용을 채우고 [작성] 표시를 지웁니다. 보고서 2종에는 실제 실행 그림을 문서에 삽입합니다.

제출 검사는 제공 양식의 빈칸·작성 표시, 두 보고서의 그림 삽입 여부와 최신 산출물을 확인합니다. 수치의 타당성, 근거의 충실성, 그림과 실행의 일치는 사람이 검토합니다. 통과 후에도 `review_required` 상태입니다.

## 공통 데이터와 보충 자료

[실행 순서와 인계 방법](../README.md)도 확인하세요. 2·3·4교시의 compare.py와 6교시의 vision_review.py는 기존 과제에 덧붙인 실행 예제입니다. 결과를 보고서에 기록하며 8교시 통합 건수에는 포함하지 않습니다.
