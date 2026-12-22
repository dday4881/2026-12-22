# 후속 공통 데이터 확보 안내 (강사용)
1. 학교/기관 네트워크 정책, 제공처 이용약관, 요청량·보안 검토를 먼저 마칩니다. 공개 열람과 재배포는 별개입니다.
2. 날씨·지진 API Snapshot은 아래 준비 명령으로 원본을 확보합니다. 30명이 같은 IP에서 반복 호출하지 않도록 수업 전 1회 캡처 후 공통 배포하고, 각 수강생은 한 번씩 실제 요청합니다.
   ```bash
   python -m pip install requests
   python tools/prepare_snapshots.py --confirm-reviewed
   ```
3. Open Images V7: https://storage.googleapis.com/openimages/web/download_v7.html
   별도 venv에서 `pip install fiftyone` 후 공식 Zoo 다운로드 예시를 이용합니다. 한 번에 모든 이미지를 받지 않습니다. `classes=["Dog"]`, `label_types=["detections","classifications"]`, `split="train"`, `max_samples=200`, `seed=42`, `shuffle=True` 등으로 클래스별 다운로드를 요청합니다. Cat, Lion, Bird, Frog, Tiger, Horse, Elephant, Monkey, Bear도 같은 방법으로 진행합니다. 반환 수량은 보장되지 않습니다. 이미지 ID, 원본 URL, 저작자, 라이선스, bbox, class label을 공식 메타데이터와 조인해 보존한 뒤 중복·복수 클래스·저작권을 검수합니다. 이미지 ID 단위로 train/valid/test가 겹치지 않게 분리합니다. 검수 전 `03_images/pending_review/`에 둡니다. 기본 수업용 requirements에는 FiftyOne을 넣지 않았습니다.
4. MIT-BIH: https://physionet.org/content/mitdb/1.0.0/ (Moody & Mark, ODC Attribution; 원문 인용). Record별 3개 파일을 함께 보존하고 `wfdb.rdrecord`, `wfdb.rdann`으로 점검합니다. 데이터 사용 시 공식 인용 요건 준수. 전체 다운로드는 명시적으로 `--all-records`를 사용합니다.
5. LIDC-IDRI: https://www.cancerimagingarchive.net/collection/lidc-idri/ 에서 라이선스, TCIA 데이터 이용정책, 접근 절차를 확인하고 NBIA Data Retriever를 통해 작은 CT Series를 선택합니다. 원본을 `05_medical_images/dicom_clinical/pending_review/`에 저장합니다. 담당자가 SeriesInstanceUID·InstanceNumber·이미지 개수, deidentification, 식별정보/번인 텍스트, Pixel Spacing 및 Annotation 매칭을 확인합니다. 승인 전 외부 재배포하지 않습니다. 메타데이터에 민감한 값은 출력하지 않습니다.
6. PDF/HTML/Excel/영상: https://pubs.usgs.gov/ , https://images.nasa.gov/ 등 공식 제공처에서 필요한 파일을 선택하고 각 파일의 권리·출처·수집시각·SHA-256을 기록합니다. NASA 자료라도 제3자 권리와 로고 등 제한이 있을 수 있습니다. 자동 웹 방문은 robots.txt, 약관 및 수집 범위를 검토한 뒤에만 수행합니다.
7. 추가 원본은 임의로 변형하거나 기존 제공 원본을 덮어쓰지 않습니다. 데이터 수집 결과보고서에 실제 확보 수량 및 부족한 수량을 기록합니다.

## 12/28 정형 분류 수업의 공통 원천

[Dry Bean](licenses/Dry_Bean.md)은 이번 배포본에 들어 있습니다. 별도 다운로드나 NYC 311 확보 없이 정형 분류 연계 실습을 준비할 수 있습니다. 12/18에는 13,611행을 그대로 보존합니다.
