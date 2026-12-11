import sys, json, collections, heapq
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from scipy import ndimage as nd
import pathlib2 as PL
D = np.load('v1_판독.npz'); OX, OZ = 128, 128
K = np.array(json.load(open('v1_keys.json', encoding='utf8')))
Q = np.load('v3d.npz'); M = Q['M']
STOPN = np.vectorize(lambda k: k.split('[')[0][10:])(K[D['STOP_now']])
E = PL.eff_height(D['H_now'], K[D['TOP_now']])
C = nd.binary_dilation(M, iterations=3) & ~np.isin(STOPN, ('water', 'lava'))
# 온천3 가지 둘레만
x0, x1, z0, z1 = 900, 1200, 1440, 1700
sub = np.zeros_like(C); sub[z0-OZ:z1-OZ, x0-OX:x1-OX] = True
C &= sub
wl = PL.links(C, E, 1.0)
sz = collections.Counter(wl[wl >= 0].tolist())
print('덩어리', [(l, s) for l, s in sz.most_common(8)])
edge = {}
Z, X = wl.shape
for dz, dx in ((0, 1), (1, 0)):
    a = wl[:Z-dz, :X-dx]; b = wl[dz:, dx:]
    zz, xx = np.nonzero((a >= 0) & (b >= 0) & (a != b))
    for z, x in zip(zz, xx):
        k = tuple(sorted((int(a[z, x]), int(b[z, x])))); d = abs(E[z, x]-E[z+dz, x+dx])
        if k not in edge or d < edge[k][0]: edge[k] = (float(d), int(x+OX), int(E[z, x]), int(z+OZ), sz[k[0]], sz[k[1]])
for k, v in sorted(edge.items(), key=lambda kv: -min(kv[1][4], kv[1][5]))[:12]: print(k, v)
for nm_, (x, z) in {'온천3끝': (927, 1471), '갈림(1049,1541)': (1049, 1541), '마을시작': (1092, 1586), '마을시작2': (1095,1581), '1103,1581': (1103,1581)}.items():
    print(nm_, wl[z-OZ, x-OX], sz.get(int(wl[z-OZ, x-OX])), 'E', E[z-OZ, x-OX], STOPN[z-OZ, x-OX])
