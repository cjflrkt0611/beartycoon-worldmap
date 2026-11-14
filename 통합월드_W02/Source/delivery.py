from base import *
import csv
def write_report():
    r=js(QA/'readback.json');q=js(QA/'quality.json');u=js(QA/'fixtures.json');e=js(QA/'engine.json')
    assert e['exit_code']==0 and e['region_set_sha256']==digest(''.join(js(p)['W02'] for p in sorted((QA/'regions').glob('*.json'))).encode())
    assert q['separate'] and all(a['continuous'] for a in q['routes'])
    for k in ['protected_changed_voxels','protected_changed_biome_cells','unplanned_changed_columns','marker_hash_errors','heightmap_errors','w01_preview_mismatches','orphan_fluid','lava_contacts','lava_chunk_face_contacts','sunflower_pair_errors','sunflower_support_errors','void_columns']:assert r[k]==0,(k,r[k])
    assert r['chunks']==140625 and r['garden_pairs']==8247
    assert u['original_region_count']==114 and not u['original_region_hash_changes'] and not u['W01_region_hash_changes']
    core=sum(int(t['core_columns']) for t in js(E/'transforms.json'))
    classes=np.load(EDIT/'management.npy',mmap_mode='r');opencount=int(np.count_nonzero(classes==5))
    survey=js(QA/'input_survey.json')
    versions={'A':'로비 A v11','B':'바람 B3','C':'엘프 C17','D':'화산 D9','E':'사막 E5','F':'바다 F7','T':'황혼 T08','TN':'툰드라 TN01','TM':'쌍둥이산·늪지대 04'}
    source_rows='\n'.join(f"| {versions[k]} | `{v['path']}` | {v['LevelName']} | {len(v['regions'])} |" for k,v in survey['sources'].items())
    trace_labels=js(BASE/'QA/collision_sample_labels.json')
    ruins='\n'.join(f"| {s['name']} | {', '.join(map(str,s['center_xyz']))} | {s['W01_upper_structure_blocks']:,} / {s['W02_identical_upper_structure_blocks']:,} |" for s in u['ruins'])
    islands='\n'.join(f"| {s['name']} | {s['nearest_mainland_blocks']:.1f} | {j[3]:.1f} |" for s,j in zip(q['islands'],q['landing_distance_to_common_boat_water']))
    gradient=q['gradient_checks']
    stat=lambda key:sum(i['new_steps_over_3'] for i in gradient if i['where']==key)
    pts=', '.join(f"{i['axis']} {i['example_xz']} (ΔY {i['largest_new_step']})" for i in gradient if i['where']=='접경 내부' and i['example_xz'])
    report=f"""# 베어타이쿤 W02 · 접경과 여백

2026-11-05 · Minecraft Java Edition 26.2 · 전역 X/Z 0–5999 · 북쪽 −Z · 기준 해수면 Y62

W01을 기준으로 대륙과 군도의 위치를 유지했다. **{r['changed_chunks']:,}개 청크에서 {r['changed_columns']:,}개 열, {r['changed_blocks']:,}개 블록 상태가 달라졌다.** 지하의 기존 지역과 고원 외벽은 보호하고 접경 산록, 저지강, 남서 하구, 남부 해안과 내해 바닥을 수정했다. 시작점은 로비 기존 길 (3076, 170, 3214)이다.

## 입력과 변환

지역별 실행 폴더에서 level.dat를 읽고 실제 리전 {u['original_region_count']}개의 SHA-256을 W01의 입력 기록과 대조했다. 작업 종료 시 지역 원본 리전과 W01 리전 144개를 다시 해시했다. 변경은 각각 0개였다.

| 입력 | 실제 실행 폴더 | level.dat 표시명 | 리전 수 |
|---|---|---|---:|
{source_rows}

F7의 표시명에는 F6가 남아 있다. F7 설명서와 꽃 수정 기록, 실행 리전 해시, 최종 화원의 해바라기를 함께 확인했다. 쌍둥이산은 03 폴더 안의 04 내보내기를 사용한 W01의 변환을 확인했다. B3 원본 .world는 gzip 종료 지점이 없어 해제에 실패했다. W02는 W01이 확보한 B3 실행 블록을 그대로 사용한다. B3·TN01은 제작 검토본이며 학원 건물은 기존 제안 상태다.

W01 실제 평면도와 높이 1배 조감도, 변환표, 보호 마스크, 지반·유체·바이옴·도로 배열을 대조했다. 무확장 01–04는 PNG로 판독해 여덟 경관, 초지–사막·엘프–늪, 툰드라–바람·로비 주변, 화산–숲·황혼–툰드라 순으로 확인했다. 첨부 월드맵과 이 네 이미지는 개념 참고자료다. 아래의 지도들은 저장된 Minecraft 청크를 색과 높이로 그린 실측 이미지다.

원본→W01에서 사막만 수평·수직 0.75배였고, 수직 기준은 Y62였다. W01→W02는 전 지역 수평·수직 1배, 추가 회전·이동 0이다. 04 로컬 Z−256의 원점과 섬별 회전을 지역별 변환표에 분리했다. 기존 점유 범위 밖에 접경 설계 공간이 충분해 재축소 없이 해결했다.

## 실제 제작 범위

| 공간 | W02 작업 |
|---|---|
| 화산–엘프·황혼 | 산록의 암반 노출과 재·거친 흙을 화산 쪽에 집중시키고, 골짜기 바깥에는 회복림과 황혼 바이옴 군락을 배치했다. 용암·온천·동굴은 원본 열에 남겼다. |
| 황혼–툰드라·바람 | 능선 축과 고개를 분리하고 보호 고원 아래로 사면을 내렸다. 고도·위치·북동 설원과의 거리에 따라 부분 적설을 배치했다. B3 계곡 분기부터 A·B 각 진입구까지 실제 블록에서 보행 경로를 찾았다. |
| 로비·중앙 | 서문 앞의 완만한 분지와 조망을 남기고, 가장자리에서 숲과 암반 밀도를 바꿨다. W02 관리도에서 육지의 열린 경관으로 분류한 범위는 {opencount:,}열이다. |
| 사막 북서·서벽 | 사막 보호 윤곽까지의 실제 거리, 바람 계곡과의 거리, 풍화암 노출로 건조도를 정했다. 기존 입구와 X축 석교를 사용하고 강안의 모래톱과 자갈톱을 조성했다. |
| 엘프 남쪽·늪 | 독립된 우각호, 마른 둔덕과 낮은 옛 물길을 두고 제분소 가까이에 본류의 굽이를 배치했다. 높은 늪 수면과 Y62 외부 물 사이에 새로 이웃한 열은 {u['new_elevated_native_fluid_to_exterior_water_neighbors']}쌍이다. |
| 남부·군도 | 강과 갯벌 사이의 직선 분기 수로를 굽은 수로로 바꿨다. 작은 만·짧은 절벽·자갈 해변을 교대시켰고 네 섬 사이의 깊은 바닥은 공통 사면과 골로 연결했다. 항로 아래에서만 해저를 조형했다. |

설계는 보호구역과 기존 입구를 먼저 고정한 뒤 지형, 하상·수면, 이동로, 유적 접근부, 수목·하층 식생 순서로 진행했다. 기존 주 이동로 19개를 재사용하고 여섯 유적에 폭 3–5블록의 곁길을 냈다. 새 유적이나 대형 구조물을 추가하지 않았다. 수목·관목·고사목의 전역 위치와 수관 시드는 편집 배열에 기록했다.

### 기존 탐험 요소

W01 실행본에서 각 시설 중심과 기단을 확인하고 설계 배열과 상부 구조 블록을 대조했다. 아래 수치는 원래 시설 사각 범위 안에서 기단보다 높은 비공기 설계 블록 표본이다. W02에서는 공터·식생·진입부를 보정했고, 원래 북쪽 개구부 바깥에 남아 있던 낮은 벽을 통과할 수 있게 했다.

| 시설 | 전역 X, Y, Z | W01 실재 확인 / W02 같은 상태 |
|---|---|---:|
{ruins}

기존 대륙 잔교의 육지 쪽 목재 일부가 지면 아래에 있었다. X3446–3454, Z4270–4360의 기존 Z축을 따라 길 Y75에서 갑판 Y67, 승선 끝 Y63으로 연결했다. 9블록 폭, 최대 단차 1블록이며 끝 바로 남쪽에 Y61–62 물 두 칸이 있다.

## 이번 W02 검증

| 검사 | 방법과 결과 |
|---|---|
| 실행 데이터 | 최종 리전 144개, 청크 {r['chunks']:,}개 전수 재판독. 설계 범위 밖 청크 슬롯, 좌표, 버전, 저장 높이맵을 검사했다. 높이맵 불일치 {r['heightmap_errors']}개. W01 기준 장면 해시 불일치 {r['marker_hash_errors']}개. |
| 보호 지형 | W01 원본 소유 열 {core:,}개. 기존 길·오브젝트까지 합친 보호 범위 {r['protected_columns']:,}열. 변경 청크에서는 W01과 W02의 384층 블록·보호 바이옴을 직접 비교했다. 동일 압축 레코드는 바이트 일치로 확인했다. 허용 범위 밖 불일치 {r['protected_changed_voxels']}블록, {r['protected_changed_biome_cells']}바이옴 셀. |
| 명시한 예외 | 문턱·머리 공간 {r['authorized_ruin_threshold_edits']}블록, 기존 잔교 접근과 계단 {r['authorized_pier_edits']}블록. 각 좌표의 목표 상태만 허용했다. 두 보정 모두 지역 원본 소유 열 바깥이다. |
| 틈·절단면 | 전체 청크 슬롯·상면 검사에서 누락 0. 전후 지반의 X·Z 이웃을 비교했을 때 설계 외곽에서 새로 3블록을 넘은 단차 {stat('작업 외곽')}개, 청크 경계에서는 {stat('청크 경계')}개다. 접경 내부의 해당 이웃 수는 {stat('접경 내부')}개다. 최대 사례는 {pts}. 좌표와 단면 CSV를 함께 제공한다. |
| 길·다리 | 기존 19개 및 새 곁길 6개의 시작·끝이 최대 1블록 단차 그래프에서 모두 연결된다. 중앙 석교의 9블록 통행 폭을 따라 바닥 누락 0, 머리 공간 장애물 0. 수면 위 중앙선 여유는 {u['stone_bridge']['clearance_above_water_range'][0]}–{u['stone_bridge']['clearance_above_water_range'][1]}블록이다. 양쪽 난간은 Y82에서 각 {u['stone_bridge']['north_south_parapet_columns_y82'][0]}열 확인했다. |
| 통나무 통로 | 04의 기존 속 빈 통나무 7개는 X축 3개·Z축 4개다. W02 로더에서 04 내부 {trace_labels.count('TM04 aligned hollow log interior')}개, 엘프 통나무 내부 {trace_labels.count('C17 hollow log bridge interior')}개 충돌 표본을 재검사했다. |
| 유체 | 전 청크에서 공급원 바로 아래 공기 {r['orphan_fluid']}개, 직접 물–용암 접촉은 청크 내부 {r['lava_contacts']}면, 이웃 청크 경계 {r['lava_chunk_face_contacts']}면. 중앙 본류 6단면, 남서 본류 8단면 모두 같은 바다 수면 성분 Y62와 연결. 우각호 표본은 별도 수면 성분이다. |
| 해바라기 | 하단·상단 각 {r['sunflower_lower']:,}개. 상하 쌍·지지 지반 오류 0. 멜레멜레 {r['garden_pairs']:,}송이, 로비 34송이. |
| Java Edition 26.2 로더 | 배포 월드를 복제해 실제 게임 레지스트리, 데이터팩, 청크 코덱과 충돌 형상을 로드했다. 팔레트 215종, 청크 코덱 156표본, 높이 필드 39,936개, 얼음 캡·하부 공급원 96쌍 검사. 게임 경계 (0,0)–(6000,6000). 충돌 {e['samples']:,}표본 실패 0. |
| 실제 클라이언트 이동·보트 운항 | 미실행. |
| 장시간 서버 유체 틱·재방문 | 미실행. |

기존 W01 검사 좌표 11,027개는 최종 W02 로더에서 다시 실행했다. 여기에 양쪽 B3 계곡 보행선, 유적 곁길과 문턱, 대륙 잔교 전폭을 추가했다. 첫 검사에서 옛 관문 쪽 길 끝이 실제 사막 접근로보다 낮았고 B3의 이상적인 중심선이 기존 울타리 두 곳을 통과했다. 전자는 곁길 바닥을 실제 길 높이에 맞추고 후자는 저장 블록에서 울타리 옆의 연속 보행선을 찾아 전체 검사를 다시 돌렸다.

### 네 섬

반원의 오목한 쪽은 대륙을 향한다. 대륙과 섬 네 곳의 육지 성분을 분리해 확인했다. 상륙 거리의 끝점은 기존 섬길이고, 보트 수역은 수심 두 블록·머리 공간 두 블록을 만족한 뒤 양쪽 가장자리 두 블록을 제외한 공통 수역이다.

| 섬 | 가장 가까운 대륙 육지까지 | 길 끝에서 공통 보트 수역까지 |
|---|---:|---:|
{islands}

## 결과물 읽기

- **실행** — `Minecraft/BearTycoon_W02_6000` 또는 `BearTycoon_W02_Play_6000.zip`.
- **편집** — `Editing`과 `Source`, 또는 W01 기준 실행본과 필수 입력까지 포함한 `BearTycoon_W02_Editing.zip`. 재현 명령은 `README_KO.md`에 있다.
- **실측 지도** — `Preview/W02_Actual_Plan.png`, `W02_Actual_Overview_1x.png`, `W02_보호구역_연결지대.png`.
- **전후 비교** — 전체 비교판, 접경·해안·군도 확대 10장, 여섯 유적 실측판과 여덟 방향 단면. 평면도는 2블록 간격, 조감도는 3블록 간격으로 저장 블록 상면을 읽었다. 지하 동굴·구조물의 내부는 상면 지도에 표시되지 않는다.
- **좌표·근거** — `W02_접경_여백_배치표.csv`, `W02_지역별_변환표.csv`, `QA/단면_실측.csv`, `QA/input_survey.json`, `QA/quality.json`, `QA/fixtures.json`, `QA/engine_26_2.log`.
"""
    (OUT/'W02_제작_검수_보고서.md').write_text(report,encoding='utf8')
if __name__=='__main__':write_report()
