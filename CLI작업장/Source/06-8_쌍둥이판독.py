"""06-8 쌍둥이산 판독(읽기만): 보스 바닥 둘레 열 맨 위 블록·높이 분포, 물·길 칸.
실행: python -I Source/06-8_쌍둥이판독.py [백업폴더이름]"""
import sys
from pathlib import Path
from collections import Counter
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_vol import load_box
from b31_io import REG
src = WS/'백업'/(sys.argv[1] if len(sys.argv) > 1 else '06-8')
C = (1768.2, 3851.9)
x0, z0, x1, z1, y0, y1 = 1700, 3780, 1840, 3925, 55, 120
V = load_box(x0, z0, x1, z1, y0, y1, src=src)
nm = np.array(REG.names)
N = nm[V]
X, Z = np.meshgrid(np.arange(x0, x1), np.arange(z0, z1))
r = np.hypot(X-C[0], Z-C[1])
nonair = ~np.isin(N, ['air', 'cave_air'])
top = V.shape[0]-1-np.argmax(nonair[::-1], 0)
tn = np.take_along_axis(N, top[None], 0)[0]
for lo, hi in ((0, 30), (30, 42), (42, 46), (46, 50), (50, 54), (54, 58), (58, 64)):
    m = (r >= lo) & (r < hi)
    print(f'r {lo}-{hi}', Counter(tn[m]).most_common(6), '높이', Counter((top[m]+y0).tolist()).most_common(5))
w = np.isin(N, ['water'])
print('물 칸 Y', Counter((np.nonzero(w)[0]+y0).tolist()))
wy, wz, wx = np.nonzero(w)
rr = r[wz, wx]
print('물 반지름', np.percentile(rr, [0, 5, 50, 95, 100]))
p = np.isin(N, ['dirt_path'])
py, pz, px = np.nonzero(p)
print('흙길 칸', len(py), 'Y', Counter((py+y0).tolist()).most_common(5))
for zz in range(z0, z1, 10):
    sel = pz+z0 == zz
    if sel.any(): print('  Z', zz, 'X', sorted(set((px[sel]+x0).tolist()))[:3], '…', sorted(set((px[sel]+x0).tolist()))[-3:])
