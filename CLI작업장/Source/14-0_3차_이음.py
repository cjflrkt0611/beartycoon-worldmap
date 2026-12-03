"""14-0 3차 보정: Y길 B 갈래와 탑 집 쪽 옛 길 사이 끊긴 한 줄(z3047) 잇기. 실행: python -I CLI작업장/Source/14-0_3차_이음.py [plan|write]"""
import sys, subprocess
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
R = dict(np.load(WS/'Editing/14-0/길.npz')); RX0, RZ0 = [int(v) for v in R['origin']]
ROAD, RH = R['ROAD'].copy(), R['RH'].astype(np.int32).copy()
V, (X0, Z0) = L.read_box(3130, 3040, 3150, 3056); V0 = V.copy(); N = io.REG.names
SB = io.REG.get('stone_bricks')
add = []
z = 3047
for x in range(3138, 3146):
    up, dn = ROAD[z-1-RZ0, x-RX0], ROAD[z+1-RZ0, x-RX0]
    if not ROAD[z-RZ0, x-RX0] and (up or dn):
        h = int(round(np.mean([RH[zz-RZ0, x-RX0] for zz, k in ((z-1, up), (z+1, dn)) if k])))
        ROAD[z-RZ0, x-RX0] = True; RH[z-RZ0, x-RX0] = h; add.append((x, h))
        col = V[:, z-Z0, x-X0]; y = h + 64
        for k in range(1, 5):
            n = N[col[y+k]]
            if n in ('short_grass', 'tall_grass', 'fern', 'grass_block', 'dirt', 'dandelion', 'poppy') or n.endswith(('tulip', '_stairs')): col[y+k] = io.AIR
        col[y] = SB
        V[:, z-Z0, x-X0] = col
lab, n = nd.label(ROAD, np.ones((3, 3)))
dz = np.abs(np.diff(RH, axis=0)) * (ROAD[1:] & ROAD[:-1]); dx = np.abs(np.diff(RH, axis=1)) * (ROAD[:, 1:] & ROAD[:, :-1])
print('이은칸', add, '덩어리', n, '차2↑', int((dz >= 2).sum() + (dx >= 2).sum()), MODE)
if MODE == 'write':
    L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
    R['ROAD'] = ROAD; R['RH'] = RH; np.savez_compressed(WS/'Editing/14-0/길.npz', **R)
# 계단을 걷어 드러난 길 칸의 흙 → 돌벽돌(Y길 상자 안)
R2 = np.load(WS/'Editing/14-0/길.npz'); K2, H2 = R2['ROAD'], R2['RH']
V, (X0, Z0) = L.read_box(3080, 3030, 3170, 3120); V0 = V.copy(); N = io.REG.names; nfix = 0
for z in range(3030, 3121):
    for x in range(3080, 3171):
        if not K2[z-RZ0, x-RX0]: continue
        y = int(H2[z-RZ0, x-RX0]) + 64
        if N[V[y, z-Z0, x-X0]] == 'dirt' and N[V[y+1, z-Z0, x-X0]] in ('air', 'short_grass', 'tall_grass'): V[y, z-Z0, x-X0] = SB; nfix += 1
print('드러난 흙 → 돌벽돌', nfix)
if MODE == 'write': L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
