"""16-0 늪 개선 B 젖은 숲 무리·물가 덮개·수련 쓰기.
python -I -X utf8 apply_늪숲.py 보기|쓰기
 - 칸 목록: 늪숲_칸.json (설계 k2_숲칸.py 가 정본을 읽어 칸마다 '전' 블록을 적음)
 - 쓰기 규칙은 _쓰기공용.py(16-0/나무섬흙 것 복사): 게임 꺼짐·잠금 줄(16-0_늪숲)·백업 CLI작업장/백업/16-0/16-0_늪숲_전/region
   (있으면 덮지 않음)·칸마다 지금 = 전 일 때만 씀(다르면 건너뛰고 셈)·바뀐 칸 블록 엔티티·틱 지움·다시 읽어 후 일치 셈·기록 QA/16-0/16-0_늪숲_write.json
 - 쓰기 앞: 같은 칸 두 번·자작·설치 상자(둘레 6칸)·흙길 칸에 닿는 칸이 하나라도 있으면 멈춤.
 - 순서: 늪물길(A)을 먼저 쓴 뒤 쓴다. 두 목록은 같은 열을 쓰지 않는다(A 열과 둘레 1칸 비움) → 겹침 검사도 함."""
import sys, json, gzip, importlib.util
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
mode = sys.argv[1]; assert mode in ('보기', '쓰기')
cells = json.load(open(HERE/'늪숲_칸.json', encoding='utf8'))['칸']
seen = set()
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후'], ('자작 금지', c)
other = {(c['x'], c['z']) for c in json.load(open(HERE/'늪물길_칸.json', encoding='utf8'))['칸']}
ov = sum(1 for c in cells if (c['x'], c['z']) in other)
print(f'늪물길(A) 열과 겹침 {ov}')
if ov: sys.exit('A 열과 겹쳐 멈춤')
io, L = w.io, w.L
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
box_hit = 0
xs = [c['x'] for c in cells]; zs = [c['z'] for c in cells]
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    bx = e['box'][1]; b = [io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2')]
    x0, x1, z0, z1 = min(b[0], b[2])-6, max(b[0], b[2])+6, min(b[1], b[3])-6, max(b[1], b[3])+6
    if x1 < min(xs) or x0 > max(xs) or z1 < min(zs) or z0 > max(zs): continue
    box_hit += sum(1 for c in cells if x0 <= c['x'] <= x1 and z0 <= c['z'] <= z1)
# 흙길: 칸 자리나 바로 밑이 흙길(128칸 창으로 나눠 읽음)
path_hit = 0
by = {}
for c in cells: by.setdefault((c['x']//128, c['z']//128), []).append(c)
for (tx, tz), cl in by.items():
    V, (X0, Z0) = L.read_box(tx*128, tz*128, tx*128+127, tz*128+127)
    path_hit += sum(1 for c in cl if any(io.REG.names[int(V[c['y']+64+dy, c['z']-Z0, c['x']-X0])] == 'dirt_path' for dy in (-1, 0) if 0 <= c['y']+64+dy < 384))
print(f'설치 상자(둘레 6) 칸 {box_hit}, 흙길 칸 {path_hit}')
if box_hit or path_hit: sys.exit('설치 상자·흙길에 닿는 칸이 있어 멈춤')
w.apply(cells, '16-0_늪숲', mode)
