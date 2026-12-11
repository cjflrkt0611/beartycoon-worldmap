"""16-0 고원 밑 C '흰 석회 계단 샘' 쓰기.
python -I -X utf8 apply_고원밑C.py 보기|쓰기
 - 칸 목록: 고원밑C_칸.json (설계 c1_고원밑C.py 가 정본을 읽어 칸마다 '전' 블록을 적음)
 - 방해석 계단 웅덩이(웅덩이마다 물 높이 하나, 물 샘 0 검사), 가장자리 석회 비탈, 벼랑 샘(근원 2·흘러나옴 2·떨어지는 줄기 46), 벼랑 밑동 메움 8
 - 쓰기 규칙은 _쓰기공용.py(16-0/나무섬흙 것 복사): 게임 꺼짐·잠금 줄(16-0_고원밑C)·백업 CLI작업장/백업/16-0/16-0_고원밑C_전/region
   (있으면 덮지 않음)·칸마다 지금 = 전 일 때만 씀(다르면 건너뛰고 셈)·바뀐 칸 블록 엔티티·틱 지움·다시 읽어 후 일치 셈·기록 QA/16-0/16-0_고원밑C_write.json
 - 쓰기 앞: 설치 상자(둘레 6칸)·흙길 칸에 닿는 칸이 하나라도 있으면 멈춤.
 - 물 칸은 근원(level=0)·흘러나옴(level=1)·떨어짐(level=8)을 게임 규칙대로 미리 놓음(바뀐 칸 틱은 공용이 지움)."""
import sys, json, gzip, importlib.util
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
mode = sys.argv[1]; assert mode in ('보기', '쓰기')
cells = json.load(open(HERE/'고원밑C_칸.json', encoding='utf8'))['칸']
seen = set()
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후'], ('자작 금지', c)
# 설치 상자·흙길 대조(지금 정본에서 다시 읽음)
io, L = w.io, w.L
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
box_hit = 0
xs = [c['x'] for c in cells]; zs = [c['z'] for c in cells]
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    bx = e['box'][1]; b = [io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2')]
    x0, x1, z0, z1 = min(b[0], b[2])-6, max(b[0], b[2])+6, min(b[1], b[3])-6, max(b[1], b[3])+6
    if x1 < min(xs) or x0 > max(xs) or z1 < min(zs) or z0 > max(zs): continue
    box_hit += sum(1 for c in cells if x0 <= c['x'] <= x1 and z0 <= c['z'] <= z1)
V, (X0, Z0) = L.read_box(min(xs), min(zs), max(xs), max(zs))
path_hit = sum(1 for c in cells if any(io.REG.names[int(V[c['y']+64+dy, c['z']-Z0, c['x']-X0])] == 'dirt_path' for dy in (-1, 0) if 0 <= c['y']+64+dy < 384))
print(f'설치 상자(둘레 6) 칸 {box_hit}, 흙길 칸 {path_hit}')
if box_hit or path_hit: sys.exit('설치 상자·흙길에 닿는 칸이 있어 멈춤')
w.apply(cells, '16-0_고원밑C', mode)
