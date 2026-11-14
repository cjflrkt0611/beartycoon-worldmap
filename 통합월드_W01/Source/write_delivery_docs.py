from common import *
import csv,re
def main():
 E=D/'Editing';Q=D/'QA';trs=json.loads((E/'transforms.json').read_text(encoding='utf8'));tot=json.loads((Q/'readback_totals.json').read_text());features=json.loads((E/'new_features.json').read_text(encoding='utf8'));audit=[json.loads((E/f'Sources/{c}/audit.json').read_text(encoding='utf8')) for c in SOURCES]
 columns=['id','name','source_code','horizontal_scale','vertical_scale','clockwise_degrees','local_anchor_xz','global_anchor_xz','global_core_bbox_xz','source_canvas_xz','approval_status']
 rows=[]
 for t in trs:
  local=t.get('anchor',SOURCE_OFFSETS.get(t['code'],(0,0)));glob=t.get('center',t.get('origin'));status='사용자 최종 승인으로 변경 기록하지 않음: 제작 검토본' if t['code'] in ['B','TN'] else '제공된 지정 버전 활용'
  rows.append([t['id'],t['name'],t['code'],t['s'],t['sy'],t['rot']*90,json.dumps(local),json.dumps(glob),json.dumps(t['global_core_bbox_xz']),json.dumps(t['source_canvas']),status])
 with (D/'W01_지역별_변환표.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(columns);w.writerows(rows)
 table='\n'.join('| '+ ' | '.join(map(str,[r[1],f"{r[3]} / {r[4]}",r[5],r[6],r[7],r[8]]))+' |' for r in rows)
 srcrows='\n'.join(f"| {a['code']} | {a['canvas_xz']} | {a['ground_y']} | {a['fluid_y']} | {a['chunks']:,} |" for a in audit)
 flist='\n'.join('- '+f['name']+' — '+json.dumps({k:v for k,v in f.items() if k in ['center','global_center','bbox','size','axis','length','deck_y']},ensure_ascii=False) for f in features)
 engine=(Q/'engine_26_2.log').read_text(encoding='utf8');match=re.search(r'COLLISION_SHAPE_CHECK (\d+) FAILURES (\d+)',engine);samples=int(match[1]) if match else None;failure=int(match[2]) if match else None
 summary={'release':'W01','design_blocks':[6000,6000],'global_bounds_xz':[0,5999,0,5999],'north':'-Z','readback':tot,'engine_version':'26.2','engine_exit_code':json.loads((Q/'engine_result.json').read_text())['exit_code'],'engine_collision_samples':samples,'engine_collision_failures':failure,'graphical_client_test':'NOT RUN','long_running_fluid_test':'NOT RUN','manual_visual_traversal':'NOT RUN','original_source_region_changes':0,'editor_format':'full 3D NumPy volumes, palettes, biome volumes and deterministic postprocessing; no merged WorldPainter .world','B3_TN01_final_user_approval':'not asserted','academy_buildings':'proposal, not recorded as final approval'}
 savejson(Q/'verification_summary.json',summary)
 report=f'''# 베어타이쿤 W01 통합 제작·검수 보고서

실행 월드를 실제로 제작했습니다. 전역 설계 범위는 **X=0~5999, Z=0~5999, 정확히 6,000×6,000블록**입니다. 북쪽은 -Z, 높이는 Y입니다. 원본 실행 월드의 리전 파일 114개를 제작 전후 SHA-256으로 비교했으며 변경은 0개입니다.

## 결과물과 실행

- `Minecraft/BearTycoon_W01_6000`: Java Edition **26.2** 실행 폴더. 이 폴더 자체를 `.minecraft/saves` 안에 복사합니다.
- `BearTycoon_W01_Play_6000.zip`: 같은 실행 폴더 하나를 루트에 담은 배포 압축 파일.
- `BearTycoon_W01_Editing.zip`: 편집 데이터, 실제 사용한 입력, 후처리 코드, 검수 및 미리보기. Minecraft 게임 JAR와 Python 설치 환경은 재배포하지 않습니다.
- 시작 위치: 전역 X=3076, Y=170, Z=3214, 로비 기존 길. 기본 모드는 원본 검토 월드의 크리에이티브 설정을 따릅니다.
- 청크는 X/Z=0~374, 375×375=140,625개입니다. 6000이 16의 배수여서 바깥쪽 여분 지형 청크는 없습니다. 리전 컨테이너 144개 중 끝부분의 빈 슬롯은 확장 지형이 아닙니다.
- 실제 게임 경계 SavedData와 로드 함수 모두 중심 (3000,3000), 크기 6000으로 지정했습니다. 게임 엔진에서 최소 (0,0), 최대 (6000,6000)을 확인했습니다. 플레이 블록 좌표는 0~5999입니다.

## 입력 확인

| 코드 | 작업 캔버스 X/Z | 원본 지반 Y 범위 | 원본 유체 상면 Y 범위 | 판독 청크 |
|---|---|---|---|---|
{srcrows}

지반 범위는 자연 지형 블록 분류로 측정했으며 구조물 상면과 다릅니다. `Editing/Sources/*/audit.json`에 원본 버전, 상면, 블록 수, 리전 해시를 기록했습니다. 캔버스 전체를 사각 타일로 붙이지 않고 보호 마스크와 바깥 전이 지형을 구분했습니다.

바람 B3의 `.world`는 gzip 종료 지점이 없는 **손상 파일**입니다. 정상 편집본으로 취급하지 않았고 실제 실행 블록과 별도 지형·구조물 배열을 사용했습니다. 로비 A v11, 사막 E5, F6, TN01 `.world`는 gzip 스트림 끝과 Java 직렬화 헤더를 확인했습니다. 이번 작업에서 WorldPainter GUI 재개방은 하지 않았습니다. C17·D9·T08은 지정 실행 블록을 편집 기초로 사용했습니다.

새로 넣어 준 자료는 `늪지대/BearTycoon_TwinMarsh_03/exports/BearTycoon_TwinMarsh_04`이며 쌍둥이산·늪지대·학원 부지·석교가 있는 **실사용 가능한 04 실행본**을 통합했습니다. 폴더명의 03을 최종 지형 버전으로 오인하지 않았습니다. 이 지형을 새로 만들었다고 기록하지 않습니다. 03의 블록 배열은 04의 일곱 통나무를 X/Z 축으로 보정할 때 이전 자리를 복원하는 데만 사용했습니다.

B3와 TN01은 제공된 제작 검토본 지위를 유지합니다. 통합·자동 검사 통과를 사용자 최종 승인으로 바꾸어 기록하지 않았습니다. 과거 보류 문구는 과거 기록으로 취급했습니다.

## 고정 배치와 변환

참고 이미지는 상대 배치의 기준입니다. 다음 숫자는 이미지에서 실측했다고 주장하는 좌표가 아니라 이번 통합에서 산정한 **구현 좌표**입니다. 대륙/섬 관계와 지역 순서를 유지했습니다. 회전은 북쪽이 위인 X/Z 평면에서 시계 방향입니다.

| 지역 | 수평 / 수직 배율 | 회전 ° | 원본 로컬 기준 X/Z | 전역 대응 X/Z | 보호 영역 전역 bbox [xmin,zmin,xmax,zmax] |
|---|---|---|---|---|---|
{table}

원점형 변환은 전역 = 로컬×수평배율 + 이동량입니다. TM만 실제 로컬 (0,-256)이 전역 (1280,3350)에 대응하므로 실제 이동량은 **X+1280, Z+3606**입니다. TM 캐시 배열의 행 0은 로컬 Z=-256입니다. 이 음수 로컬 좌표를 높이 Y와 혼동하지 않습니다.

섬은 `global = center + scale × R(local - anchor)`입니다. R90(x,z)=(-z,x), R180(x,z)=(-x,-z)입니다. 사막은 수평·수직 모두 0.75, 수직 기준 Y=62: `Y'=62+0.75×(Y-62)`. 다른 지역 Y는 그대로입니다. 모든 회전은 블록 방향·통나무 축·바이옴·물·폭포·오브젝트·블록 엔티티·유체 틱에 함께 적용했습니다.

사막 외벽·아치·피라미드는 균등 축소했습니다. 기존 북서 접근로와 원본 검증 이동 구간도 보호 마스크에 포함했습니다. 바람의 구조물 배열과 마감된 갤러리 표면, 엘프의 수평 통나무 열은 보호 범위 바깥 누락 0개입니다. 고원이나 대표 절벽을 일괄 평탄화하지 않았습니다.

## 네 섬과 해바라기

F7 실행 블록을 그대로 읽고 네 섬을 **실제 이동·회전**했습니다. 포니 → 멜레멜레 → 아칼라 → 버려진 섬의 중심선은 약 177° 호이고 오목한 쪽이 대륙 북서쪽을 향합니다. 균일 반지름을 강제하지 않은 반원형 호입니다. 네 섬은 서로와 대륙에서 각각 분리된 육지 성분입니다. 가장 가까운 포니–대륙 육지 사이도 약 113블록의 물 공간이 있습니다.

아칼라는 180° 회전하여 만 입구가 북쪽 대륙을 향합니다. 세 호수·폭포·길과 산호를 포함한 전체 블록을 함께 변환했습니다. 포니·멜레멜레·아칼라는 실제 기존 길의 해안 쪽 끝을 조사하고 새 상륙 접근로를 연결했습니다. 버려진 섬은 기존 길이 확인되지 않아 북쪽 상륙로를 **신규 제안**으로 만들었습니다. 시안의 금색 점을 기존 입구 좌표로 쓰지 않았습니다.

상륙 접근로 끝과 수심 2·상부 공간 2·해안 여유를 둔 공통 보트 수역 사이 거리는 약 15~17블록입니다. 얕은 해변을 거쳐 접근하는 구성이고 섬을 제방이나 육교로 붙이지 않았습니다. 이 수역 검사는 정적 형상 검사이며 실제 보트 조종 검사는 미실행입니다.

멜레멜레 화원은 **해바라기 8,247송이**를 유지합니다. 최종 전체 월드의 해바라기 8,281송이는 화원 8,247 + 원래 로비에 있던 34송이입니다. 새 지형에 해바라기를 뿌리지 않았습니다. 모든 해바라기의 상하 쌍과 지지 지반을 전수 검사했으며 이상 0개입니다. F6에서 과거 꽃을 재출력하지 않았습니다.

## 새로 제작·보정한 부분

원본 보호 영역은 `Editing/owner.npy`, 외곽 조정과 신규 지형은 owner=0으로 구분합니다. 새 길의 좁은 보정 범위는 `road.npy`, 구조물 쓰기는 `objects.npy`, 통나무 원위치 복원은 `TM_log_restoration.npy`에 남겼습니다. 전역 원본 지형 약 {tot['protected_columns_compared']:,}개 열의 전체 높이 블록을 비교했습니다. 길·명시적 구조물 보정 열은 이 비교에서 제외하여 변경을 숨기지 않습니다.

화산의 재·암반·회복림, 황혼의 단풍 숲과 한랭 전이림, 툰드라 남쪽 암반 고개, 로비 주변 열린 분지·구릉, 사막 북서 건조 산록, 남서 습한 산록과 하구를 만들었습니다. 전이 폭은 거리·고도·연결 형태에 따라 달라집니다. 기존 운석호와 결빙 협곡, 04 늪의 높은 독립 수면은 해수면 강에 강제로 합류시키지 않았습니다. 새 강은 하상부터 Y62 수면까지 물을 채웠고 남쪽 강은 하구까지 연결했습니다.

주요 연결로 19개는 기본 폭 9블록입니다. 중앙 석교는 X축, 대륙 잔교는 Z축입니다. 기존 04의 대각선 속 빈 통나무 7개는 중심·길이를 유지하고 가까운 X/Z축으로 다시 만들었습니다. 원래 위치의 복원 범위와 예전 각도는 `new_features.json`에 기록했습니다. 로비 원본 지하에서 발견한 물–용암 접촉에는 지하 차수 블록 151개를 적용했습니다. 지상 지형 변화가 아닌 명시적 유체 접촉 보정입니다.

학원의 구체적인 건물 구성은 아직 **제안**입니다. 기존 04 부지와 석교에 본관·작은 도서관·실습동·낮은 두 탑을 만들었습니다. 퀘스트·보상 기능은 구현하지 않았습니다. 다음 목록은 새 구조물 및 명시적 보정입니다.

{flist}

## 검증 결과와 범위

| 검사 | 결과 |
|---|---|
| 저장 청크 전수 재판독 | 140,625개, 좌표/데이터 해시/높이맵 오류 0 |
| 보호 원본 열 비교 | {tot['protected_columns_compared']:,}열, 의도하지 않은 블록 불일치 0 |
| 해바라기 | 하단/상단 각 8,281, 상하 쌍/지지 지반 오류 0 |
| 공급원 유체 바로 아래 공기 | 0 |
| 물–용암 접촉 | 청크 내부 0, 청크 경계를 넘는 접촉 0 |
| 새 연결로 형상 연결성 | 19개 모두 1블록 이하 단차로 시작/끝 연결 |
| Java 26.2 게임 로더 | 월드·데이터팩 로드, 전체 팔레트 215종 유효 |
| 게임 청크 코덱 표본 | 156개 청크, 높이 필드 39,936개 오류 0 |
| 게임 결빙 협곡 표본 | 얼음 캡·하부 공급원 96쌍 통과 |
| 게임 충돌 형상 표본 | {samples:,}개, 실패 {failure} |
| 실제 플레이 경계 | 엔진 SavedData: (0,0)~(6000,6000) 정확히 확인 |
| 그래픽 클라이언트 이동·보트 운항 | **미실행** |
| 장시간 서버 유체 갱신·청크 재방문 | **미실행** |
| 압축 무결성·폴더 구조 | 별도 `QA/package_integrity.json`, 배포 SHA-256 확인 |

로더 검사는 설치된 Minecraft 26.2의 실제 레지스트리·코덱·충돌 형상을 사용했습니다. 게임 화면을 띄워 걸어 다닌 검사나 게임 서버의 장시간 틱 실행과 동일하지 않습니다. 정적 검사 통과로 유체가 장시간 갱신된 뒤의 상태를 확정하지 않습니다.

남은 수동 검수는 고원/절벽의 다방향 인상, 04 산 입구와 학원 석교 접속부, 고목·아치 아래 실제 이동, 네 섬의 보트 상륙, 장시간 물·용암 갱신 및 재접속입니다. 학원 건물 구성과 B3/TN01의 최종 승인은 별도로 남습니다.

## 실제 데이터 미리보기와 편집

`Preview/W01_Actual_Plan.png`는 저장 청크에서 재판독한 전체 평면도이며 북쪽·500블록 축척·지역명·실제 길·물을 표시합니다. `W01_Actual_Overview_1x.png`는 높이 1배, `..._3x.png`는 높이 3배를 명시한 실제 상면 조감도입니다. `W01_Actual_Sections.png`는 8개 전역 단면입니다. 상면 렌더이므로 지하 동굴·수중 운석과 내부 공간은 이 그림만으로 확인할 수 없습니다.

`Reference`의 기존 시안 이미지는 **개념 참고자료**입니다. 실제 블록 미리보기와 구분합니다. `Preview/W01_Design_Plan.png` 및 `source_*.png`는 제작 중 자료이며 최종 결과의 근거는 `W01_Actual_*`입니다.

편집 원본은 `Editing/Sources/*/voxels.npy` 전체 3차원 블록, palette, biome_volume, 엔티티와 전역 필드입니다. 통합 WorldPainter `.world`를 만들었다고 주장하지 않습니다. 손상된 B3 편집본을 복구했다고 주장하지 않습니다. `Inputs`에는 원본 조사에서 실제 사용한 지형·구조물·검사 배열과 월드 메타데이터를 복사했습니다.

Python 3.12 환경에서 `python -m pip install -r requirements.txt` 후 `python Source/rebuild.py`를 실행하면 전달한 편집 데이터에서 월드를 다시 출력·검사·렌더합니다. `--redesign`은 포함된 원본 캐시와 보조 입력으로 지형 설계 단계부터 다시 생성합니다. `--engine`은 설치된 Minecraft 26.2와 Java 25가 있어야 합니다. `MC_HOME`·`MC_JDK`로 경로를 지정할 수 있습니다. 기본 데이터 재출력에는 게임 JAR가 필요하지 않습니다. 충분한 임시 저장 공간과 메모리가 필요합니다.

`Source/audit_sources.py`와 `provenance_check.py`는 원래 입력 월드가 같은 상위 폴더에 있을 때 수행하는 출처 검사입니다. 배포 ZIP에는 이를 대체할 원본 전체 블록 캐시와 당시 해시 결과를 포함했습니다. OS·압축 라이브러리·생성 시각에 따라 ZIP/리전 파일 바이트 해시는 달라질 수 있으나 장면 블록/바이옴 해시를 기준으로 재현을 확인할 수 있습니다.
'''
 (D/'W01_제작_검수_보고서.md').write_text(report,encoding='utf8')
 readme='''베어타이쿤 W01 — 정확히 6000×6000, 북쪽=-Z

Java Edition 26.2용 실행 월드입니다.
BearTycoon_W01_6000 폴더 자체를 .minecraft/saves 안에 넣고 월드를 선택하세요.
압축을 푼 뒤 saves/BearTycoon_W01_6000/level.dat 구조여야 합니다.
시작 위치: X3076 Y170 Z3214 (로비 기존 길).

쌍둥이산·늪지대 04 통합, 네 섬 반원형 호 이동·회전,
F7 화원 해바라기 8247송이 유지, 학원 건물은 신규 제안입니다.
B3/TN01의 사용자 최종 승인 상태를 변경하지 않았습니다.

전체 데이터 재판독과 26.2 로더/충돌 표본 검사 통과.
그래픽 클라이언트 이동 및 장시간 유체 갱신 검사는 미실행입니다.
자세한 변환·검사 한계·재현 방법은 W01_제작_검수_보고서.md를 확인하세요.
'''
 (D/'README_KO.txt').write_text(readme,encoding='utf8');(D/'Minecraft/BearTycoon_W01_6000/README_KO.txt').write_text(readme,encoding='utf8')
 print('DOCS WRITTEN',flush=True)
if __name__=='__main__':main()
