"""14-0 수정 4번(12/03 사용자 "④ 약간 큰 나무", 번호 지정 없음 → 기본 t026: 참나무 대 둥근형 높이 17·수관 21·굵은 줄기):
 t367(0.7배) 걷기: 모형 칸 중 세계 블록이 모형과 같은 칸 → 공기, 뿌리 밑에 메운 흙은 그대로(땅), 땅 윗칸 잔디
 t026 심기: 밑동 3070,3219, 돌림 0, 잎 persistent, 줄기 밑 뜨면 짙은… 아니고 참나무 나무 블록으로 땅까지
실행: python -I CLI작업장/Source/14-0_중앙나무.py [plan|write]"""
import sys, subprocess, collections
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
CX, CZ, GY = 3070, 3219, 169
V, (X0, Z0) = L.read_box(CX-60, CZ-60, CX+60, CZ+60); V0 = V.copy()
st = collections.Counter()
# t367 걷기
T = np.load(WS/'Editing/14-0/t367_07.npz'); keys = [str(k) for k in T['keys']]
ROTN = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
def rk(k):
    n = k.split('[')[0]; p = dict(kv.split('=', 1) for kv in k[:-1].split('[', 1)[1].split(',')) if '[' in k else {}
    for _ in range(3):
        q = dict(p)
        if p.get('axis') in ('x', 'z'): q['axis'] = 'z' if p['axis'] == 'x' else 'x'
        if p.get('facing') in ROTN: q['facing'] = ROTN[p['facing']]
        p = q
    if n.endswith('_leaves'): p['persistent'] = 'true'
    return io.REG.get(n, **p)
ids = {i: rk(k) for i, k in enumerate(keys)}
dx, dz = T['dx'].astype(int), T['dz'].astype(int); rx, rz = dz, -dx
for a, b, c, p in zip(rx + CX - X0, T['dy'].astype(int) + GY + 1 + 64, rz + CZ - Z0, T['p'].astype(int)):
    if not p: continue
    if V[b, c, a] == ids[int(p)] or io.REG.names[V[b, c, a]].endswith(('_leaves', 'dark_oak_wood', 'dark_oak_log')) or io.REG.names[V[b, c, a]] in ('pink_wool', 'pink_terracotta', 'pink_stained_glass', 'white_terracotta', 'green_terracotta', 'glowstone', 'shroomlight'):
        V[b, c, a] = io.AIR; st['t367_걷은칸'] += 1
# 남은 t367 칸(모형과 다른 상태로 남은 잎 등) 검사: 반지름 40 안 짙은참나무 나무 블록·분홍 장식
N = io.REG.names
left = np.array([n in ('dark_oak_wood', 'pink_wool', 'pink_terracotta', 'pink_stained_glass') for n in N])[V]
st['남은_t367재질'] = int(left.sum())
# 밑동 자리 땅 윗칸 잔디
for k_ in range(-9, 10):
    for j_ in range(-9, 10):
        z, x = CZ - Z0 + k_, CX - X0 + j_
        if N[V[GY + 64, z, x]] == 'dirt' and N[V[GY + 65, z, x]] in ('air',): V[GY + 64, z, x] = io.REG.get('grass_block', snowy='false'); st['잔디로'] += 1
# t026 심기
src = (WS/'Source/09-5_자작바꾸기.py').read_text(encoding='utf8')
nsT = {'__file__': str(WS/'Source/09-5_자작바꾸기.py')}
exec(compile(src[:src.index('OAKS = [load_tree')], 'tz', 'exec'), nsT)
tr = nsT['load_tree']('t026')
i, k = CX - X0, CZ - Z0; y0 = GY + 1 + 64
for (ddx, dy, ddz, s, p) in tr['cells']:
    cur = N[V[y0 + dy, k + ddz, i + ddx]]
    if s.endswith(('_log', '_wood')) or cur in ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'bush', 'dandelion', 'poppy'):
        V[y0 + dy, k + ddz, i + ddx] = io.REG.get(s.replace('birch_', 'oak_'), **p); st['t026_칸'] += 1
for (bx, bz) in tr['base']:
    yy = y0 - 1
    while io.REG.names[V[yy, k + bz, i + bx]] in ('air', 'cave_air', 'short_grass') and yy > y0 - 4: V[yy, k + bz, i + bx] = io.REG.get('oak_wood', axis='y'); yy -= 1
st['t026_높이'] = tr['h']
print(dict(st), MODE)
if MODE == 'write': L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
