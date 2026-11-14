# 베어타이쿤 W02

## 실행

Java Edition **26.2**에서 엽니다. `BearTycoon_W02_Play_6000.zip`을 풀어 그 안의 `BearTycoon_W02_6000` 폴더를 Minecraft의 `saves`에 복사하세요. 폴더 바로 아래에 `level.dat`, `dimensions`, `datapacks`가 있어야 합니다. 프로젝트에서는 `Minecraft/BearTycoon_W02_6000`이 같은 실행본입니다. 첫 위치는 로비 기존 길 X3076, Y170, Z3214입니다.

## 지도와 기록

- `Preview/W02_Actual_Plan.png`과 `W02_Actual_Overview_1x.png`는 실제 저장 청크에서 만든 전체 지도와 높이 1배 조감도입니다. 비교판은 왼쪽이 W01, 오른쪽이 W02입니다.
- `W02_제작_검수_보고서.md`에 입력 확인, 보행·수계·보호 검사와 미실행 검사를 구분해 적었습니다.
- `W02_접경_여백_배치표.csv`는 전역 XYZ, 범위, 재사용 여부와 선정 이유를 담고 있습니다. `W02_지역별_변환표.csv`는 원본→W01과 W01→W02 단계를 구분합니다.

## 편집 키트와 재현

`BearTycoon_W02_Editing.zip`은 별도 **빈 폴더**에 풉니다. 키트에는 W01 기준 실행본, 이번 작업에 쓰인 W01 배열·코덱·해시, W02 전역 편집 배열·소스, 지도와 보고서가 함께 들어 있습니다. 파일 이름이 같은 기존 프로젝트와 섞이지 않도록 키트는 `W02_편집키트`라는 상위 폴더를 사용합니다.

Windows와 Python 3.12에서 `W02_편집키트/통합월드_W02`를 현재 폴더로 잡고 실행합니다.

```powershell
python -m pip install -r requirements.txt
python -B Source/rebuild.py
```

기본 실행은 전달된 W02 편집 배열에서 MCA를 재출력하고, 전수 재판독·지도 렌더·정적 검사를 다시 수행합니다. 전체 월드 합성에는 W01 기준 실행본이 필요하며 키트에 포함되어 있습니다. 설계식부터 다시 계산하려면 `--redesign`을 추가합니다. 영역 중복의 가중치와 시드가 소스에 들어 있습니다. 해저 설계는 한 번의 전체 재설계 단계에서 마지막에 적용합니다.

`--engine`은 설치된 Java Edition 26.2와 해당 Java 25 JDK를 사용합니다. `MC_HOME`·`MC_JDK`로 설치 경로를 지정할 수 있습니다. `--survey`는 지역 원본 폴더 아홉 곳과 무확장 참고 이미지가 실제 프로젝트처럼 옆에 있을 때만 사용합니다. 단독 키트에서는 제작 시점의 입력 조사 기록을 사용합니다. 게임 JAR는 로컬 설치본에서 읽습니다.

편집 배열은 모두 행 Z, 열 X 순서입니다. `bed`는 설계 지반 Y, `surface`는 W01 팔레트 ID, `zone`은 설계 영역, `renew`는 지표 위 식생 교체 범위, `climate`는 바이옴 ID입니다. `trails.json`에는 여섯 곁길의 중심선과 바닥 높이, `trees_w02.npy`에는 전역 수목·관목 위치와 형태 시드가 있습니다. 보호 영역은 기준 W01의 `owner.npy`, 표면 관리 분류는 W02의 `management.npy`를 봅니다. 편집 단위는 W01 기반 블록 배열과 Python 소스입니다. B3의 손상된 WorldPainter 파일은 실행·재현에 사용하지 않습니다.

검수 자료 중 `QA/readback.json`은 최종 MCA 전수 재판독 합계, `quality.json`은 동선·경사·물길·군도 분석, `fixtures.json`은 원본 해시와 주요 시설 실측입니다. `engine_26_2.log`는 이 W02를 읽힌 게임 로더 원본 로그입니다. `QA/regions`에 기준·결과 리전 SHA-256과 변경 청크 슬롯이 있습니다.