# 12/18 자료를 사용하고 전달하는 방법

아래 고지와 함께 배포된 파일만 사용합니다. 원천 제공자와 처리 방법을 보고서에 기록합니다. 직접 수집한 자료는 별도로 확보 시각과 이용 범위를 검토합니다. 이 문서가 외부 원천에 새로운 권한을 부여하지는 않습니다.

## Wine 측정값 178행

Stefan Aeberhard & M. Forina (1992). *Wine* [Dataset]. UCI Machine Learning Repository. [DOI 10.24432/C5PC7J](https://doi.org/10.24432/C5PC7J) · [데이터와 원본 설명](https://archive.ics.uci.edu/dataset/109/wine) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

[scikit-learn의 표 형식](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_wine.html)을 통해 변환했습니다. 측정값 13개에 열 이름을 붙이고, 첫 열의 품종 번호 1·2·3을 0·1·2로 바꿔 마지막 `target`에 저장했습니다. 소수점 표기와 CSV 서식이 달라졌습니다. 원본과 측정값 전체를 대조했습니다. 자료를 공유할 때 저작자, 원천과 라이선스 링크, 기존 변경 내역을 유지하고 추가로 변경한 내용도 표시합니다. 제공자가 이 수업을 후원한다는 의미는 없습니다.

## 도시 지점 GeoJSON

Made with Natural Earth. [Natural Earth 이용 조건](https://www.naturalearthdata.com/about/terms-of-use/) · Public Domain. Tom Patterson, Nathaniel Vaughn Kelso 및 Natural Earth 기여자들이 제작한 [1:110m Populated Places Simple](https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_populated_places_simple.geojson)을 사용했습니다.

`scalerank`와 `ne_id` 오름차순으로 58개를 선택하고 서울을 첫 행으로 옮겼습니다. 이름과 지도 표시 등급, 식별자와 지점 좌표를 남겼습니다. 좌표 순서는 경도, 위도입니다. 여기서 등급은 인구 순위가 아닙니다.

## OpenCV 모델 XML

OpenCV 4.x · [OpenCV 공식 파일](https://raw.githubusercontent.com/opencv/opencv/master/data/lbpcascades/lbpcascade_frontalface.xml) · [OpenCV 라이선스 정책](https://opencv.org/license/) · [Apache License 2.0 전문](Apache-2.0.txt).

OpenCV 프로젝트 및 기여자의 LBP 분류기 설정입니다. 2026-12-16 확인한 공식 본문과 1,505줄을 대조했습니다. `featureParams` 태그를 사용하는 판본으로 맞추고 줄바꿈을 LF로 통일했습니다. 모델 수치는 바꾸지 않았습니다. 원본 파일 내 고지를 보존하고 이 설명과 라이선스 전문을 함께 전달합니다. 재수정할 때에는 수정 사실과 적용되는 고지도 보존합니다. 공식 링크의 최신 내용과 수업 고정본은 다를 수 있습니다.

수업 고정본 SHA-256 `529f217132809f287aaed5cd35dc00d9bc9b2afebe46dd1fe90ecb67f1daad0d`

## 이번 수업에서 만든 예제

| 파일 | 생성 방법 | 수업에서 확인할 값 |
|---|---|---|
| wave4.dat | 2·4·8·12 Hz 성분에 느린 파형을 더함 | 80 Hz로 10초, 800 × 4, little-endian float64 |
| phantom.raw.gz | 밝기가 다른 원과 간격이 다른 줄무늬를 수치로 생성 | 압축을 풀면 256 × 256 × 2바이트 |
| phantom_sc.dcm | 같은 합성 배열에 교육용 Secondary Capture 태그 추가 | OT, 16비트, 픽셀 일치 |
| motion.mp4 | 공의 움직임을 좌표로 계산하여 프레임마다 새로 그림 | 640 × 360, 24 fps, 192프레임, 8초 |
| frame_positions.csv | 같은 계산의 프레임 번호와 시간, 중심 좌표, 반지름 기록 | frame 0~191, 영상 왼쪽 위가 원점 |

신호와 패턴은 실제 환자 측정값이 아닙니다. 진단이나 실제 생체신호의 물리 단위 추정에 쓰지 않습니다. 영상은 외부 촬영본과 음원을 사용하지 않았습니다. 위 다섯 파일은 이 교재를 위해 제작했으며 교재와 함께 사용할 수 있습니다. 기계적으로 만든 파일의 `source_url`은 외부 주소 대신 이 설명의 공통 폴더 기준 상대 경로입니다.

## 설치된 패키지에서만 읽는 선택 자료

[scikit-learn Diabetes](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_diabetes.html)와 [Matplotlib MRI with EEG](https://matplotlib.org/stable/gallery/specialty_plots/mri_with_eeg.html)는 수강생 PC에 설치된 예제를 선택하여 확인합니다. 원천, 별도 변환 CSV, 파생 DICOM 및 시각화 결과는 배포본과 제출물에서 제외합니다. 출력 폴더 전체를 제출하지 않습니다. 로컬 파일을 읽을 수 있다는 사실만으로 재배포 권한을 판단하지 않습니다.
