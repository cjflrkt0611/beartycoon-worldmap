"""16-0 19-7 가운데 들 서쪽 빈3(젖은 들)·빈4(내려다보는 단) 지형 쓰기.
python -I -X utf8 apply_빈3빈4.py 보기|쓰기
 - 칸 목록: 빈3_칸.json, 빈4_칸.json (설계 t1_빈설계.py 칸 단계가 정본을 128칸 창으로 읽어 15-2 빈1·빈2와 같은 방법으로 얹고, 칸마다 '전' 블록을 적음)
 - 쓰기 규칙은 _쓰기공용.py(16-0/나무섬흙 것 복사): 게임 꺼짐·잠금 줄(16-0_빈3빈4)·백업 CLI작업장/백업/16-0/16-0_빈3빈4_전/region
   (있으면 덮지 않음)·칸마다 지금 = 전 일 때만 씀(다르면 건너뛰고 셈)·바뀐 칸 블록 엔티티·틱 지움·다시 읽어 후 일치 셈·기록 QA/16-0/16-0_빈3빈4_write.json
 - 쓰기 앞: 자작, 설치 상자(둘레 6칸)·흙길 칸, 엘프 폭포(1271–1350, 2791–2854)+24, 가운데 들 소재 18곳(반지름+12), 원래 물 칸에 닿는 칸이 하나라도 있으면 멈춤."""
import sys, json, gzip, importlib.util
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
mode = sys.argv[1]; assert mode in ('보기', '쓰기')
cells = json.load(open(HERE/'빈3_칸.json', encoding='utf8'))['칸']+json.load(open(HERE/'빈4_칸.json', encoding='utf8'))['칸']
seen = set()
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후'], ('자작 금지', c)
io, L = w.io, w.L
xs = np.array([c['x'] for c in cells]); zs = np.array([c['z'] for c in cells])
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
box_hit = 0
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    bx = e['box'][1]; b = [io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2')]
    x0, x1, z0, z1 = min(b[0], b[2])-6, max(b[0], b[2])+6, min(b[1], b[3])-6, max(b[1], b[3])+6
    box_hit += int(((xs >= x0) & (xs <= x1) & (zs >= z0) & (zs <= z1)).sum())
falls_hit = int(((xs >= 1271-24) & (xs <= 1350+24) & (zs >= 2791-24) & (zs <= 2854+24)).sum())
soj_hit = 0
for e in json.load(open(w.WS/'Editing/15-0/가운데들_자리2.json', encoding='utf8')):
    soj_hit += int((np.hypot(xs-e['x'], zs-e['z']) < (e.get('반지름') or 24)+12).sum())
water_hit = sum(1 for c in cells if c['전'].split('[')[0] in ('minecraft:water', 'minecraft:lava'))
path_hit = 0
for x0 in range(int(xs.min())//128*128, int(xs.max())+1, 128):
    for z0 in range(int(zs.min())//128*128, int(zs.max())+1, 128):
        sel = [c for c in cells if x0 <= c['x'] < x0+128 and z0 <= c['z'] < z0+128]
        if not sel: continue
        V, (X0, Z0) = L.read_box(x0, z0, x0+127, z0+127)
        pid = np.array([n == 'dirt_path' for n in io.REG.names])
        path_hit += sum(1 for c in sel if any(pid[V[c['y']+64+dy, c['z']-Z0, c['x']-X0]] for dy in (-1, 0) if 0 <= c['y']+64+dy < 384))
print(f'설치 상자(둘레 6) 칸 {box_hit}, 흙길 칸 {path_hit}, 엘프 폭포(+24) 칸 {falls_hit}, 소재 둘레 칸 {soj_hit}, 원래 물 칸 {water_hit}')
if box_hit or path_hit or falls_hit or soj_hit or water_hit: sys.exit('지킬 곳에 닿는 칸이 있어 멈춤')
w.apply(cells, '16-0_빈3빈4', mode)
