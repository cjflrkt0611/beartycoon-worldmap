"""D 검사 '길 땅+6칸 안 잎·줄기' 칸 자리와 '왜' 보기. python -I -X utf8 dbg_길.py <지역> <창>"""
import sys, json, collections, importlib.util
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sp = importlib.util.spec_from_file_location('s3', str(HERE/'s3_배정.py')); s3 = importlib.util.module_from_spec(sp); sp.loader.exec_module(s3)
nm, k = sys.argv[1], int(sys.argv[2])
WS_ = s3.windows(s3.SITES[nm]); x0, z0 = WS_[k]; M_ = 24; W = s3.WIN
V0, (X0, Z0) = s3.L.read_box(x0-M_, z0-M_, x0+W+M_-1, z0+W+M_-1)
HY, HZ, HX = V0.shape
V1 = V0.copy(); why = {}
for j in s3.nb(WS_, k):
    for e in json.load(open(HERE/f'plan_{nm}_{j:03d}.json', encoding='utf-8'))['칸']:
        lx, lz = e['x']-X0, e['z']-Z0
        if 0 <= lx < HX and 0 <= lz < HZ:
            V1[e['y']+64, lz, lx] = s3.pkey(e['후']); why[(e['x'], e['y'], e['z'])] = (j, e['왜'])
K = s3.luts()
Hg0 = s3.ground(V0, K); Hg1 = s3.ground(V1, K)
ROADn = s3.road_box(X0, Z0, HZ, HX)
pathid = [i for i, n in enumerate(s3.io.REG.names) if n == 'dirt_path']
P0 = np.isin(np.take_along_axis(V0, Hg0[None], 0)[0], pathid)
ROAD = ROADn | P0
core = np.zeros((HZ, HX), bool); core[z0-Z0:z0-Z0+W, x0-X0:x0-X0+W] = True
newTL = (V0 != V1) & (K['LOG'][V1] | K['LF'][V1])
yy = np.arange(HY)[:, None, None]
bad = newTL & ROAD[None] & (yy < Hg1[None]+7) & core[None]
ys, zs, xs = np.nonzero(bad)
c = collections.Counter()
for y, z, x in zip(ys, zs, xs):
    X, Y, Z = int(x+X0), int(y-64), int(z+Z0)
    w = why.get((X, Y, Z))
    print(X, Y, Z, s3.io.REG.names[V1[y, z, x]], 'Hg0', int(Hg0[z, x])-64, 'Hg1', int(Hg1[z, x])-64, '길npz', bool(ROADn[z, x]), '흙길', bool(P0[z, x]), w)
    c[w[1].split(' (')[0] if w else None] += 1
print(c)
