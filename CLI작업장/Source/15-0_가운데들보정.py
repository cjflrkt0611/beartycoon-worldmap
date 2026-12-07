"""15-0 가운데 들 설치 보정(12/07): 큰 구멍 바닥 못을 한 칸 낮춤(바닥과 같은 높이라 옆으로 흐를 수 있던 것), 구멍 위에 떠 있는 풀 걷기, 영묘 큰 묘실 등 천장 밑으로.
실행: python -I -X utf8 CLI작업장/Source/15-0_가운데들보정.py plan|write"""
import sys, json, subprocess
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
cx, cz = 3230, 2324
V, (X0, Z0) = L.read_box(cx - 30, cz - 30, cx + 30, cz + 30); V0 = V.copy()
nm = [n.split('[')[0].split(':')[-1] for n in io.REG.names]
WATER = io.REG.get('water'); CLAY = io.REG.get('clay'); AIR = io.AIR
isw = np.array([n == 'water' for n in nm]); isair = np.array([n in ('air', 'cave_air') for n in nm])
thin = np.array([n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'leaf_litter', 'wildflowers', 'dandelion', 'poppy', 'bush', 'oxeye_daisy', 'cornflower', 'azure_bluet') for n in nm])
pool = 0
for y in range(0, 120):
    m = isw[V[y]]
    if not m.any(): continue
    zz, xx = np.nonzero(m)
    for z, x in zip(zz, xx):
        if np.hypot(X0 + x - cx, Z0 + z - cz) <= 8.5:
            V[y, z, x] = AIR; V[y - 1, z, x] = WATER; V[y - 2, z, x] = CLAY; pool += 1
grass = 0
for y in range(1, 383):
    m = thin[V[y]] & isair[V[y - 1]]
    for z, x in zip(*np.nonzero(m)): V[y, z, x] = AIR; grass += 1
# 영묘 큰 묘실 등: 천장에서 2칸 떨어져 매달려 있던 것을 천장 바로 밑으로
W2, (A0, B0) = L.read_box(2170, 2710, 2200, 2730); W20 = W2.copy()
lid = W2[63 + 64, 2722 - B0, 2184 - A0]; nm = [n.split("[")[0].split(":")[-1] for n in io.REG.names]
moved = 0
if nm[lid] == 'soul_lantern' and nm[W2[66 + 64, 2722 - B0, 2184 - A0]] != 'cave_air':
    W2[63 + 64, 2722 - B0, 2184 - A0] = io.REG.get('cave_air'); W2[65 + 64, 2722 - B0, 2184 - A0] = lid; moved = 1
st = dict(등옮김=moved, 못칸=pool, 뜬풀=grass, 바뀐칸=int((V != V0).sum()))
print(json.dumps(st, ensure_ascii=False))
if MODE == 'write':
    L.write_box(V, V0, (X0, Z0), log=lambda *a: None); L.write_box(W2, W20, (A0, B0), log=lambda *a: None); print('씀')
