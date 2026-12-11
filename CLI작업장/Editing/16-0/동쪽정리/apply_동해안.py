"""16-0 19-6 동쪽 해안선 깨기(만 3·곶 2) 쓰기.
python -I -X utf8 apply_동해안.py 보기|쓰기
 - 칸 목록: 동해안_칸.json (설계 c1_동해안설계.py 가 정본을 읽어 칸마다 '전' 블록을 적음, 약 34만 칸)
 - 만 A(z1344-1432)·만 B(z1970-2117)·만 C(z2511-2575): 땅을 파 바다 물(Y62까지)을 들임, 바닥 모래·자갈·점토, 입구 앞 바다 바닥을 30칸 안에서 서서히 깊게.
   만 둘레 땅은 물가부터 서서히 낮춰(모래사장 폭 1–12칸) 원래 땅으로 이음.
 - 곶 A(z1758-1821, 바위 곶)·곶 B(z2362-2410, 자갈 곶): 바다 바닥에서 돌로 채워 Y62–66 땅, 윗면 모래·자갈·돌·안산암, 낮은 바위 무리, 끝 앞 바다 바위.
 - 바이옴은 바꾸지 않음(둘레 것 그대로). 물 높이 Y62(바다와 같음).
 - 쓰기 규칙은 _쓰기공용.py(16-0/나무섬흙 것 복사): 게임 꺼짐·잠금 줄(16-0_동해안)·백업 CLI작업장/백업/16-0/16-0_동해안_전/region(있으면 덮지 않음)
   ·칸마다 지금 = 전 일 때만 씀(다르면 건너뛰고 셈)·바뀐 칸 블록 엔티티·틱 지움·다시 읽어 후 일치 셈·기록 QA/16-0/16-0_동해안_write.json
 - 쓰기 앞: 설치 상자(둘레 6칸)·흙길 칸에 닿는 칸이 하나라도 있으면 멈춤.
 - 쓰기 뒤: 게임에서 만 물이 바다와 같은 높이인지, 물 흐름(샘) 없는지 눈으로 확인(미실행)."""
import sys, json, gzip, importlib.util
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('w', HERE/'_쓰기공용.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
mode = sys.argv[1]; assert mode in ('보기', '쓰기')
cells = json.load(open(HERE/'동해안_칸.json', encoding='utf8'))['칸']
seen = set()
for c in cells:
    k = (c['x'], c['y'], c['z']); assert k not in seen, ('같은 칸 두 번', k); seen.add(k)
    assert 'birch' not in c['후'], ('자작 금지', c)
    assert not ('water' in c['후'] and c['y'] > 62), ('바다 높이 넘는 물', c)
io, L = w.io, w.L
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
box_hit = 0; xs = [c['x'] for c in cells]; zs = [c['z'] for c in cells]
for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1]:
    bx = e['box'][1]; b = [io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2')]
    x0, x1, z0, z1 = min(b[0], b[2])-6, max(b[0], b[2])+6, min(b[1], b[3])-6, max(b[1], b[3])+6
    if x1 < min(xs) or x0 > max(xs) or z1 < min(zs) or z0 > max(zs): continue
    box_hit += sum(1 for c in cells if x0 <= c['x'] <= x1 and z0 <= c['z'] <= z1)
# 흙길: 바뀌는 칸과 그 위아래에 흙길이 있는지(타일로 나눠 읽음)
path_hit = 0
cols = {}
for c in cells: cols.setdefault((c['x']//128, c['z']//128), []).append(c)
for (tx, tz), cl in cols.items():
    V, (X0, Z0) = L.read_box(tx*128, tz*128, tx*128+127, tz*128+127)
    dp = np.array([n == 'dirt_path' for n in io.REG.names])
    path_hit += sum(1 for c in cl if any(dp[int(V[c['y']+64+dy, c['z']-Z0, c['x']-X0])] for dy in (-1, 0, 1) if 0 <= c['y']+64+dy < 384))
print(f'설치 상자(둘레 6) 칸 {box_hit}, 흙길 칸 {path_hit}')
if box_hit or path_hit: sys.exit('설치 상자·흙길에 닿는 칸이 있어 멈춤')
w.apply(cells, '16-0_동해안', mode)
