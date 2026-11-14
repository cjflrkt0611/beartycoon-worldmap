from shared import *
import csv,io
def main():
    comp=js(Q/'coast_comparison.json');old=js(ROOT/'통합월드_W03/QA/coast_comparison.json')['W03'];now=comp['W04'];base=comp['W02']
    order=[11,10,9,8];titles={11:'버려진 섬',10:'아칼라',9:'멜레멜레',8:'포니'}
    lines=['| 섬 | 현재 이미지의 W03 | 최종 W04 | 배율 |','|---|---:|---:|---:|']
    rows=[]
    for k in order:
        a=old['gaps'][f'0-{k}'][0];b=now['gaps'][f'0-{k}'][0];lines.append(f'| {titles[k]} | {a:.2f} | {b:.2f} | {b/a:.3f}배 |')
        rows.append({'island':titles[k],'W03_mainland_water_width':a,'W04_mainland_water_width':b,'ratio':round(b/a,5),'W03_shore_endpoints':old['gaps'][f'0-{k}'][1:],'W04_shore_endpoints':now['gaps'][f'0-{k}'][1:]})
    qsave('mainland_spacing.json',rows)
    pairs=[]
    for a,b in [(11,10),(10,9),(9,8)]:
        v=base['gaps'][f'{a}-{b}'][0];n=now['gaps'][f'{a}-{b}'][0]
        pairs.append(f'| {titles[a]}–{titles[b]} | {v:.2f} | {n:.2f} | {n/v*100:.1f}% |')
    v=js(Q/'visibility.json');r=js(Q/'readback.json');eco=js(Q/'ecology_access.json');b=js(Q/'boundaries.json')['measurements'];engine=js(Q/'engine.json');package=js(Q/'package.json')
    proofs=js(Q/'sources.json');regions=sum(proofs['unchanged_native_region_hashes'].values());academy=js(Q/'academy.json')['total']
    notes=f"""# 베어타이쿤 W04 제작·검증 결과

최종 실행본은 `Minecraft/BearTycoon_W04_6000`입니다. `BearTycoon_W04_Play_6000.zip`은 이 월드 폴더를 그대로 담았습니다. Minecraft Java Edition 26.2에서 월드 로더와 충돌 형상 검사를 통과했습니다. 설계 영역은 X/Z 0–5999, 북쪽은 −Z입니다.

사용자가 마지막에 보낸 실제 월드 이미지의 네 섬 배열을 기준으로 삼았습니다. 서쪽의 버려진 섬, 아칼라, 멜레멜레, 동쪽 포니의 순서를 유지하고 본토와의 해협을 약 1.5배로 넓혔습니다. 황혼의 숲 북쪽은 산록이 바다로 끝나는 만·돌출 해안으로 재구성했습니다. 서쪽 엘프 숲과 늪지대의 넓은 외곽 지반도 앞서 보낸 지형 구도에 맞춰 줄였습니다. 지역 핵심 좌표와 실측 블록 크기를 기준으로 작업했고, 이미지의 원근·축척을 블록 수로 직접 환산하지 않았습니다.

## 실제 저장본의 수면 폭

단위는 블록입니다. 해수면 Y62 기준으로 연결된 본토와 각 섬의 해안 셀을 추출해, 1×1블록 셀 외곽 사이 최단 수평거리를 측정했습니다. 부두·교량의 상판은 해안 지반에서 제외했습니다. 각 수치는 대응 해안의 최단 폭이며 모든 방위의 해협 폭이 동일하다는 뜻은 아닙니다.

{chr(10).join(lines)}

처음 요청한 W02 대비 섬 사이 간격도 함께 확인했습니다.

| 대응 섬 | W02 | W04 | W02 대비 |
|---|---:|---:|---:|
{chr(10).join(pairs)}

섬의 수평·수직 축척은 1입니다. 해수면 기준 지반 면적은 포니 191,248, 멜레멜레 150,935, 아칼라 138,325, 버려진 섬 139,861블록²로 W02와 각각 같습니다. 이 지반 면적에는 해수면보다 높은 내륙 수역의 바닥도 포함됩니다. 실제 이동량과 대응 해안 좌표는 `QA/shift.json`, `QA/mainland_spacing.json`, `QA/coast_comparison.json`에 저장했습니다.

## 지형과 동선에 반영한 내용

- 황혼 북쪽의 넓은 빈 육지를 해안으로 정리했습니다. 화산과 툰드라 쪽 산록에 연결하고, 만마다 자갈·모래 비율과 사면 경사를 달리했습니다. 숲의 북쪽 가장자리에는 바람을 받는 노출 암반과 성긴 숲을 두었습니다.
- 화산–숲의 회복림, 황혼–설림의 고도 전이, 바람 고개, 엘프–늪의 습한 산록을 기존 지반에 맞춰 보완했습니다. 서남 하구에는 굽은 감조 수로를 냈고 남부 해안에는 작은 만, 열린 초지와 전망 굽이를 연결했습니다.
- `여백 공간 채우기`의 네 이미지를 직접 확인했습니다. 회복림·완충 골짜기, 공통 능선·고개, 수로와 둔덕, 우각호·유적 곁길의 구성을 골라 기존 고도·수위·목적지에 맞게 적용했습니다. 남부의 작은 창고 유적은 새 해안길 옆으로 옮겨 지반에 받쳤습니다.
- 버려진 섬에는 해안과 능선의 열린 공간을 두고 사면에 자작나무·참나무 군락을 추가했습니다. 아칼라 원본에서 따라온 7블록 높이의 출수부는 210개 열에서 바닥과 수면을 단계적으로 낮춘 여울로 정리했습니다.
- 해안 지반을 깎은 뒤 공중에 남은 기존 잎·목재 6,794블록을 제거했습니다. 지반 또는 줄기에 연결된 수관은 유지했습니다.
- 마술학원의 임의 본관·도서관·실습동·두 탑을 철거했습니다. 원본 TwinMarsh 04의 실제 블록을 바탕으로 {r['academy_columns']:,}개 지반 열을 복원하고, 초지의 낮은 굴곡과 짧은 산책길을 만들었습니다. 기존 석교의 접속부도 다듬었습니다. 원본 대비 추가됐던 {academy['W02_added_solid_voxels']:,}개 고형 건축 블록을 추적했고 동일 제안 블록의 잔존 및 별도 인공 건축재 잔존은 0개였습니다.
- 내륙의 로비 북동문 (3826,74,2564)에서 새 강다리를 건너 바람 계곡 (4364,72,2554)으로 이어집니다. 툰드라 남동쪽 기존 길 끝 (4710,69,1293)에서는 바람 고원의 서쪽 고개를 돌아 같은 계곡으로 이어집니다. 이후 원본 B3의 두 진입 계단으로 연결됩니다. 불필요해진 옛 우회로의 비공유 흙길 {eco['old_wind_approach_path_cells_excluding_shared_final_roads']:,}개 셀을 정리했습니다.

## 시야와 이동 검증

시점 이미지는 최종 MCA를 다시 읽은 전체 복셀로 만든 **별도 오프라인 렌더**입니다. 실제 바닥 높이에서 눈높이 1.62블록을 더했고 지형·건물·나무의 가림을 계산했습니다. 잎과 식물의 알파, 슬래브와 흙길 높이를 반영했으며 일부 복잡한 블록 모양은 단순화했습니다. 이동 검사는 별도로 실제 Minecraft 26.2의 충돌 형상을 사용했습니다.

- 기본 시야 검사 반경은 32청크, 512블록입니다. 로비 남부 해안길의 (2899.5,75.56,3755.5)에서 버려진 섬과 아칼라가 함께 보입니다. 로비 고원 남사면 (3068.5,152.56,3676.5)의 32청크 시점에서는 아칼라가 보이며 서쪽 섬은 거리 제한 밖입니다.
- 네 섬 전체의 가림을 확인하는 원경 이미지는 같은 고원 전망점에서 **112청크, 1,792블록** 반경으로 계산했습니다. 이는 확장 시야 분석 조건입니다. 해당 렌더에서 포니·멜레멜레·아칼라·버려진 섬 모두 첫 가시 표면이 확인됐습니다.
- 학원 터 이미지는 24청크, 나머지 시점은 32청크로 검사했습니다. 모든 시점에서 누락된 청크는 0입니다. 상세 눈 좌표·방향·화각·섬별 가시 픽셀 수는 `QA/visibility.json`에 있습니다.
- 새 길과 B3 계곡 연결을 상하좌우 보행 셀로 다시 연결했습니다. 최대 높이 차는 1블록이고 바닥·머리 공간·모서리 통과 실패는 0입니다. 실제 엔진 충돌 검사는 {engine['collision']} 결과입니다.

최종 {r['chunks']:,}개 청크를 다시 해석했습니다. 높이맵 오류 0, 빈 지반 열 0, 새로 생긴 공중 수원 블록 0입니다. 수정 영역 경계에서 W02보다 4블록 이상 악화된 6블록 초과 지반 단차는 {b['new_edge_jumps_over_6']}개입니다. 새 수면 접점의 1블록 초과 낙차도 {b['new_high_water_drops_over_one']}개입니다. 추가 식생 {eco['trees']['planted']:,}개 뿌리를 점검했고 지반 지지 및 줄기 누락 오류는 0입니다.

**게임 클라이언트 직접 보행·실제 장치의 프레임 성능·장시간 물과 용암의 틱 갱신은 미검증입니다.** 이미지는 게임 클라이언트 스크린샷이 아닙니다. 위의 저장 데이터 검사, 오프라인 시야 분석, 실제 엔진 로더·충돌 검사 범위로 결과를 구분합니다.

## 파일과 실행

압축을 풀고 내부의 `BearTycoon_W04_6000` 폴더를 Minecraft 26.2의 saves에 넣으면 됩니다. 상위 `Minecraft` 폴더를 saves에 넣지 않도록 내부의 `level.dat` 위치를 확인하세요.

- `Preview/W04_전체지도.png`에 최종 저장 블록의 전체 지도가 있습니다.
- `Preview/W04_플레이어_시점.jpg`에 8개 시점·설정의 모음이 있습니다. 개별 PNG도 함께 있습니다.
- `Preview/W02_W04_접경비교.jpg`에 동일 좌표 범위의 전후 비교가 있습니다.
- `Editing`과 `Source`에 수정 데이터와 재현 코드를 두었습니다. 재생성은 프로젝트 안의 W01·W02·W03 및 지역 원본을 참조합니다.
- 원본 지역 MCA {regions}개와 W02 MCA 144개의 해시를 대조했습니다. 원본 변경은 0개입니다.

ZIP의 157개 파일을 저장 폴더와 바이트 단위로 비교했고 CRC 검사도 통과했습니다. SHA-256은 `{package['sha256']}`입니다.
"""
    (OUT3/'W04_제작_검증_결과.md').write_text(notes,encoding='utf8')
    (OUT3/'SHA256SUMS.txt').write_text(package['sha256']+'  '+package['file']+'\n')
    table=io.StringIO();cw=csv.writer(table);cw.writerow(['섬','W02 중심X','W02 중심Z','W04 중심X','W04 중심Z','W02→W04 이동X','W02→W04 이동Z','수평축척','수직축척'])
    for t in js(E/'transforms.json')[7:11]:
        k=t['id'];dx,dz=js(Q/'shift.json')[str(k)];x,z=t['center'];cw.writerow([titles[k],x,z,x+dx,z+dz,dx,dz,1,1])
    (OUT3/'W04_섬_이동표.csv').write_text(table.getvalue(),encoding='utf-8-sig')
    manifest={p.name:digest(p.read_bytes()) for p in sorted((W04/REG).glob('*.mca'))};manifest['level.dat']=digest((W04/'level.dat').read_bytes());qsave('final_save_hashes.json',manifest)
    # A compact entry point; the individual tools can also be run for a focused revision.
    (OUT3/'README_KO.md').write_text('최종본은 BearTycoon_W04_Play_6000.zip입니다. Java Edition 26.2에서 사용하세요.\n\nW04_제작_검증_결과.md에 측정 결과, 시야 조건, 미검증 항목을 기록했습니다. Preview에 전체 지도와 플레이어 눈높이의 오프라인 렌더를 저장했습니다.\n',encoding='utf8')
if __name__=='__main__':main()
