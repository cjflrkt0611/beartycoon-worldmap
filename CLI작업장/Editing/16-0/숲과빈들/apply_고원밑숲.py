"""16-0 19-5 바람 고원 밑 숲 무리 쓰기.
python -I -X utf8 apply_고원밑숲.py 보기|쓰기
 - 칸 목록: 고원밑숲_칸.json (설계 f1_숲무리.py → f2_심기.py 가 정본을 읽어 칸마다 '전' 블록을 적음). 원목·잎(persistent=true)만 놓음, 땅은 안 팜.
 - 쓰기 규칙은 _쓰기공용.py(16-0/나무섬흙 것 복사): 게임 꺼짐·잠금 줄(16-0_고원밑숲)·백업 CLI작업장/백업/16-0/16-0_고원밑숲_전/region
   (있으면 덮지 않음)·칸마다 지금 = 전 일 때만 씀(다르면 건너뛰고 셈)·바뀐 칸 블록 엔티티·틱 지움·다시 읽어 후 일치 셈·기록 QA/16-0/16-0_고원밑숲_write.json
 - 쓰기 앞: 자작, 설치 상자(둘레 8칸)·흙길 칸, 고원 밑 A–D 칸(둘레 8칸), Y175 이상에 닿는 칸이 하나라도 있으면 멈춤(지금 정본·파일에서 다시 읽음)."""
import sys, json, gzip, re, importlib.util
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
mode = sys.argv[1]; assert mode in ('보기', '쓰기')
cells = json.load(open(HERE/'고원밑숲_칸.json', encoding='utf8'))['칸']
seen = set()
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후'], ('자작 금지', c)
    assert c['y'] < 175, ('고원 윗면 높이', c)
io, L = w.io, w.L
xs = np.array([c['x'] for c in cells]); zs = np.array([c['z'] for c in cells])
# 설치 상자 둘레 8
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
box_hit = 0
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    bx = e['box'][1]; b = [io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2')]
    x0, x1, z0, z1 = min(b[0], b[2])-8, max(b[0], b[2])+8, min(b[1], b[3])-8, max(b[1], b[3])+8
    box_hit += int(((xs >= x0) & (xs <= x1) & (zs >= z0) & (zs <= z1)).sum())
# 고원 밑 A–D 칸 둘레 8(열 단위)
rx = re.compile(rb'"x":\s*(-?\d+),\s*"y":\s*-?\d+,\s*"z":\s*(-?\d+)')
ab = set()
for n in 'ABCD':
    for a, b in rx.findall((HERE.parent/f'설계시안/고원밑{n}_칸.json').read_bytes()): ab.add((int(a), int(b)))
cols = set(zip(xs.tolist(), zs.tolist()))
abcd_hit = sum(1 for (x, z) in cols if any((x+dx, z+dz) in ab for dx in range(-8, 9) for dz in range(-8, 9)))
# 흙길(지금 정본): 바꿀 칸 열의 땅 맨 위·바로 밑
path_hit = 0
for (rxx, rzz) in sorted({(x >> 7, z >> 7) for x, z in cols}):
    sel = [(x, z) for (x, z) in cols if x >> 7 == rxx and z >> 7 == rzz]
    V, (X0, Z0) = L.read_box(rxx*128, rzz*128, rxx*128+127, rzz*128+127)
    pid = [i for i, n in enumerate(io.REG.names) if n == 'dirt_path']
    P = np.isin(V, pid).any(0)
    path_hit += sum(1 for x, z in sel if P[z-Z0, x-X0])
print(f'설치 상자(둘레 8) 칸 {box_hit}, 고원 밑 A–D(둘레 8) 열 {abcd_hit}, 흙길 열 {path_hit}')
if box_hit or abcd_hit or path_hit: sys.exit('지킬 곳에 닿는 칸이 있어 멈춤')
w.apply(cells, '16-0_고원밑숲', mode)
