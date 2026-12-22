# Day 01 · 공통 데이터 안내

공통 데이터 폴더에서 `python tools/verify_datasets.py`를 실행합니다. `15/15`는 15개 파일의 경로·크기·SHA-256이 일치한다는 뜻입니다. 한 관측을 여러 형식으로 제공하는 경우가 있습니다. [출처와 조건](licenses/README.md), [예제별 사용 범위](licenses/TEACHING.md)를 확인하세요.

| 구분 | 수업에서 여는 파일 | 확인할 내용 |
|---|---|---|
| 정형 5개 | Iris CSV·XLSX, Wine CSV, Dry Bean XLSX, 프레임 위치 CSV | Iris 두 형식은 같은 150행입니다. Wine은 178행, Dry Bean은 13,611행입니다. 프레임 위치 192행은 MP4와 비교합니다. |
| 반정형 4개 | 도시 GeoJSON, USGS JSON, OpenCV XML, nginx HTML | 도시 58개와 지진 사건을 구분합니다. |
| 이미지·영상 2개 | Chelsea PNG, 직접 제작한 MP4 | 색 채널과 물체의 프레임별 위치를 확인합니다. |
| 모의 신호·영상 3개 | 4채널 DAT, 테스트 패턴 GZIP, 교육용 DICOM SC | 시간축을 계산하고 압축 전후 및 포장 전후 픽셀을 대조합니다. |
| 문서 1개 | Biber PDF | 페이지와 추출 본문을 비교합니다. |

[Dry Bean 인수인계](Dry_Bean_연계안내.md) · [원본 출처와 변경 내역](licenses/Dry_Bean.md). 12/18에는 원본과 검사 기록을 보존합니다.

### 배포본과 로컬 예제의 구분

수업 화면 14~16쪽과 같은 파일은 `signal`, `phantom`, `sc`, `video` 모드로 확인합니다. `eeg`, `mri`, `dicom`, `diabetes`는 설치한 패키지에서만 읽는 선택 모드입니다. 실제 예제의 유무는 1교시 필수 검사에 영향을 주지 않습니다. [실습 방법](LOCAL_DEMOS.md)을 참고하세요.

## 별도로 확보할 수 있는 추가 후보
- 실제 API Snapshot: `python tools/prepare_snapshots.py --confirm-reviewed` (네트워크 필요). 응답 바이트, 시각, 파라미터, 해시를 저장합니다. 실패하면 미확보 기록을 남깁니다. 이미 내장된 USGS 관측 예시를 API 원본으로 사용하지 않습니다.
- NYC 311은 선택 확장용 10,000~50,000행: `python tools/acquire_datasets.py nyc --confirm-reviewed --limit 10000` (개인 주소/좌표 미수집).
- MIT-BIH ECG 48개 Record: `python tools/acquire_datasets.py ecg --confirm-reviewed --records 100 101` 먼저 검증; 전체는 `--all-records`. 각 .hea/.dat/.atr 원본 및 다운로드 이력 보존. 48 Record/47 Subjects이므로 이후 subject 단위 split 검토.
- UCI Iris 공식 원천 ZIP: `python tools/acquire_datasets.py iris --confirm-reviewed`.
- Open Images V7: `ACQUISITION_GUIDE.md`의 FiftyOne 절차로 10개 클래스 200~300장 목표. 샘플별 저작자/라이선스·클래스 중첩 및 중복 검수 후 배포.
- 실제 임상 CT DICOM: TCIA LIDC-IDRI의 공개 비식별 Series 3~5개를 NBIA Data Retriever로 선택 다운로드. 임상 원본을 교육용 SC와 분리하고 검토 완료 전 배포 금지.
- PDF·영상·Excel 추가: 공식 출처/이용조건 확인 후 문서 20~30개, 실제 촬영 영상 5~10개, XLSX 5~10개 목표. 현재는 형식 탐색용 starter이며 전체 목표량을 채운 패키지가 아닙니다.

추가 확보한 자료의 메타데이터는 `metadata/acquisition_manifest.jsonl`과 `metadata/downloaded_catalog.csv`에 별도 누적됩니다. 외부 다운로드 및 임상 파일의 개인정보 검수는 실제 강사 PC에서 확인해야 합니다.

## 사용 원칙
이 폴더는 강사가 제공하는 참조/대체 데이터입니다. 모든 실습에서 반드시 사용할 데이터는 아닙니다. 수강생이 확보한 승인 파일은 각 난이도 `data/raw/own/`에 등록하고, `reports/dataset_catalog.csv`에서 출처와 상태를 관리하세요. 각 난이도 README의 `register_data.py` 안내 참조. 제공 원본을 직접 수집한 데이터라고 기록하지 않습니다.
