"""14-0 길 옆 깎인 벽 다듬기: 길 칸 옆 땅이 길보다 2칸 넘게 높은 곳 → 길에서 1·2·3칸 떨어진 땅 높이를 길+1·+2·+3 이하로 깎아 비탈(윗면 잔디·풀).
건물 상자·나무 줄기·물·밭은 건드리지 않음. 실행: python -I CLI작업장/Source/14-0_길둑.py [plan|write]"""
import sys, subprocess, gzip, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
R = np.load(WS/'Editing/14-0/길.npz'); RX0, RZ0 = [int(v) for v in R['origin']]; ROAD, RH, G, BOXM, wet, farm = R['ROAD'], R['RH'], R['G'], R['BOXM'], R['wet'], R['farm']
nb = nd.grey_dilation(np.where(ROAD, -999, G), size=(3, 3))
WALL = ROAD & (nb - RH >= 2)
d, (iz, ix) = nd.distance_transform_edt(~ROAD, return_indices=True)
near = (d > 0) & (d <= 3.5) & nd.binary_dilation(WALL, iterations=4) & ~nd.binary_dilation(BOXM, iterations=1) & ~wet & ~farm
cap = RH[iz, ix] + np.ceil(d).astype(int)
CUT = near & (G > cap)
st = collections.Counter(); st['깎을열'] = int(CUT.sum())
zs, xs = np.nonzero(CUT)
if len(zs):
    x0, x1, z0, z1 = xs.min()+RX0, xs.max()+RX0, zs.min()+RZ0, zs.max()+RZ0
    for tz in range(z0, z1+1, 256):
        for tx in range(x0, x1+1, 256):
            V, (X0, Z0) = L.read_box(tx, tz, min(tx+255, x1), min(tz+255, z1)); V0 = V.copy(); N = io.REG.names
            lg = np.array([n.endswith(('_log', '_wood')) for n in N])
            GRASS, DIRT, SG = io.REG.get('grass_block', snowy='false'), io.REG.get('dirt'), io.REG.get('short_grass')
            for z, x in zip(zs.tolist(), xs.tolist()):
                wx, wz = x + RX0, z + RZ0
                if not (X0 <= wx < X0+V.shape[2] and Z0 <= wz < Z0+V.shape[1]): continue
                i, k = wx - X0, wz - Z0; col = V[:, k, i]
                c = int(cap[z, x]) + 64; g = int(G[z, x]) + 64
                if lg[col[c+1:g+6]].any(): continue                        # 나무 줄기 있음
                col[c+1:g+3] = np.where(np.array([N[v] in ('air', 'cave_air') for v in col[c+1:g+3]]), col[c+1:g+3], io.AIR)
                col[c] = GRASS; col[c-1] = DIRT if N[col[c-1]] in ('stone', 'andesite', 'air') else col[c-1]
                if (wx * 31 + wz * 17) % 5 < 2: col[c+1] = SG
                V[:, k, i] = col; st['깎은열'] += 1; st['깎은칸'] += g - c
            if MODE == 'write' and (V != V0).any(): L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
print(dict(st), MODE)
