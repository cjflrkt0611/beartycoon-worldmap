"""8판 다: 꽃이 가장 몰린 64칸 창 가운데와, 그 창 동쪽 60–120칸의 나무 없고 높은 자리(읽기만). python -I -X utf8 z_꽃자리.py 판"""
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
OUT = Path(__file__).parent; V = sys.argv[1]
D = np.load(OUT / '판독.npz'); E = np.load(OUT / f'설계_{V}.npz'); OX, OZ = [int(v) for v in D['origin']]
NU = E['NU']; zd = E['zone_dec']; g = D['g']; tree = D['tree3']
fl = np.isin(NU, ['dandelion', 'poppy', 'red_tulip', 'orange_tulip', 'wildflowers', 'cornflower']).astype(np.float32)
den = nd.uniform_filter(fl, 40); den[zd != '다'] = 0
z, x = np.unravel_index(np.argmax(den), den.shape); print('꽃 가장 몰린 곳', x + OX, g[z, x], z + OZ, '밀도', round(float(den[z, x]), 3))
tr = nd.uniform_filter(tree.astype(np.float32), 9)
best = None
for dx in range(50, 130, 5):
    for dz in range(-60, 61, 10):
        zz, xx = z + dz, x + dx
        if not (0 <= zz < g.shape[0] and 0 <= xx < g.shape[1]): continue
        if tr[zz, xx] > 0.02: continue
        sc = g[zz, xx] - g[z, x]
        if best is None or sc > best[0]: best = (sc, xx + OX, g[zz, xx], zz + OZ)
print('동쪽 높은 관찰 자리', best)
cz, cx = np.argwhere(zd == '다').mean(0).astype(int); print('다 가운데', cx + OX, g[cz, cx], cz + OZ)
