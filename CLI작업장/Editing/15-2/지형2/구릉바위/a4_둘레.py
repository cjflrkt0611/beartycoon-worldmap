# 지킬 곳 덩이(2258–2301, 2151–2208)에 실제로 무엇이 있나 + 16-0 가운데들길 시안 칸이 새 구릉·바위 자리와 얼마나 가까운가(읽기만)
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
V, (X0, Z0) = L.read_box(2255, 2148, 2305, 2212)
nm = io.REG.names
c = collections.Counter(nm[i] for i in V.ravel())
print({k: v for k, v in c.most_common(40)})
NATS = {'grass_block', 'dirt', 'stone', 'andesite', 'air', 'cave_air', 'deepslate', 'tuff', 'gravel', 'coarse_dirt', 'short_grass', 'water', 'granite', 'diorite', 'bedrock', 'coal_ore', 'iron_ore', 'copper_ore'}
odd = np.array([n not in NATS for n in nm])[V]
yy, zz, xx = np.nonzero(odd & (np.arange(384)[:, None, None] > 120))
cc = collections.Counter((nm[V[y, z, x]]) for y, z, x in zip(yy, zz, xx))
print('Y56 위 드문 블록', cc.most_common(20))
if len(yy): print('범위', xx.min()+X0, xx.max()+X0, zz.min()+Z0, zz.max()+Z0, yy.min()-64, yy.max()-64)
d = np.load(WS/'Editing/16-0/설계시안/설계_가운데들길.npz'); R = d['ROAD']; ox, oz = [int(v) for v in d['origin']]; RID = d['RID']
for nmx, (x0, z0, x1, z1) in {'구릉상자': (2090, 2120, 2380, 2300), '바위상자': (3290, 2230, 3440, 2350)}.items():
    zz, xx = np.nonzero(R[z0-oz:z1-oz, x0-ox:x1-ox])
    ids = collections.Counter(int(RID[z+z0-oz, x+x0-ox]) for z, x in zip(zz, xx))
    print(nmx, '시안 길칸', len(zz), '노선', dict(ids))
    for z in range(z0, z1, 10):
        xs = np.nonzero(R[z-oz, x0-ox:x1-ox])[0]+x0
        if len(xs): print('  z', z, 'x', list(xs[[0, -1]]), len(xs))
