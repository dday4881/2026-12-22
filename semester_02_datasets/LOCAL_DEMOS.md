# 원천과 파생 파일을 직접 비교하기

난이도 한 곳에서만 실행합니다. 아래 명령은 별도 선택 실습이며 기본 실습의 필수 과제가 아닙니다. 선택 패키지를 준비한 다음 각 명령을 독립적으로 실행할 수 있습니다.

```bash
python -m pip install -r ../requirements_optional.txt
python 01_data_exploration/view_data.py signal
python 01_data_exploration/view_data.py phantom
python 01_data_exploration/view_data.py sc
python 01_data_exploration/view_data.py video
```

| 강의 | 관찰 순서 | 스스로 확인할 결과 |
|---|---|---|
| 14쪽 | `signal`에서 시간축과 첫 시점 4개 값을 봅니다. 80번째 인덱스를 찾아보세요. | 0번이 0초이므로 80번은 1초입니다. 800 × 4 × 8 = 25,600바이트입니다. |
| 15쪽 | `phantom`과 `sc`를 실행해 모양과 중앙 픽셀을 대조하세요. | 두 값은 47,000입니다. 태그가 늘어나도 픽셀 131,072바이트는 일치합니다. |
| 16쪽 | `video`에서 12번 프레임과 위치 CSV의 같은 번호를 대조하세요. | 12 / 24 = 0.5초입니다. 192장을 재생하면 8초가 걸리고 마지막 프레임은 약 7.958초에 시작합니다. |
| 16쪽 | 같은 명령의 마지막 인자를 `excel` 또는 `pdf`로 바꿔 실행하세요. | Iris 시트 이름 또는 PDF 페이지 수가 출력됩니다. |

### 로컬 패키지 추가 실습

추가 예제는 설치 패키지에 포함된 자료를 개인 PC에서만 사용합니다. 수업용 ZIP에 들어 있는 합성 신호나 패턴과 값이 달라도 정상입니다.

```bash
python 01_data_exploration/view_data.py diabetes
python 01_data_exploration/view_data.py eeg
python 01_data_exploration/view_data.py mri
python 01_data_exploration/view_data.py dicom
```

- `diabetes`는 `scaled=False`로 입력 10개와 연속형 정답을 442행 CSV에 기록합니다. 품종 분류용 Wine과 구분합니다.
- `eeg`는 설치된 Matplotlib 예제를 800시점과 4채널로 읽습니다. `mri`는 같은 패키지의 256 × 256 픽셀을 표시합니다. `dicom`은 그 픽셀로 매번 새로운 교육용 SC를 만들고 다시 읽어 비교합니다.
- 설치된 버전에 샘플이 없으면 `signal`, `phantom`, `sc`로 같은 구조를 확인하세요. 학생 PC의 의료 데이터나 임의의 인터넷 파일을 대신 넣지 않습니다.
- 결과는 `01_data_exploration/outputs/view_*/`에 매번 따로 저장됩니다. 개인 패키지에서 읽은 원천, 변환물과 해당 그림은 제출하지 마세요. [출처와 이용 범위](licenses/TEACHING.md)를 확인하세요.
