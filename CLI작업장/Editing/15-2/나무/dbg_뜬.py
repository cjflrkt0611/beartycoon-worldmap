"""뜬 줄기 덩어리 하나 들여다보기. python -I -X utf8 dbg_뜬.py <지역> <창번호> x y z"""
import sys, json, collections, importlib.util
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent
sp = importlib.util.spec_from_file_location('s3', str(HERE/'s3_배정.py')); s3 = importlib.util.module_from_spec(sp); sp.loader.exec_module(s3)
nm, k = sys.argv[1], int(sys.argv[2]); px, py, pz = [int(v) for v in sys.argv[3:6]]
WS_ = s3.windows(s3.SITES[nm]); x0, z0 = WS_[k]; M_ = 24
V0, (X0, Z0) = s3.L.read_box(x0-M_, z0-M_, x0+128+M_-1, z0+128+M_-1)
V1 = V0.copy(); why = {}
for j in s3.nb(WS_, k):
    d = json.load(open(HERE/f'plan_{nm}_{j:03d}.json', encoding='utf-8'))['칸']
    for e in d:
        lx, lz = e['x']-X0, e['z']-Z0
        if 0 <= lx < V1.shape[2] and 0 <= lz < V1.shape[1]:
            V1[e['y']+64, lz, lx] = s3.pkey(e['후']); why[(e['x'], e['y'], e['z'])] = (j, e['왜'], e['전'], e['후'])
K = s3.luts()
LG = K['LOG'][V1]; lab, n = nd.label(LG, structure=np.ones((3, 3, 3)))
i = lab[py+64, pz-Z0, px-X0]; print('덩어리', i)
ys, zs, xs = np.nonzero(lab == i)
print('칸', len(ys), 'y', ys.min()-64, ys.max()-64, 'x', xs.min()+X0, xs.max()+X0, 'z', zs.min()+Z0, zs.max()+Z0)
print('블록', collections.Counter(s3.io.REG.keys[v] for v in V1[ys, zs, xs]).most_common(5))
bm = ys == ys.min()
for y_, z_, x_ in list(zip(ys[bm], zs[bm], xs[bm]))[:4]:
    print('밑 칸', (x_+X0, y_-64, z_+Z0), '아래', s3.io.REG.keys[V1[y_-1, z_, x_]], '원래 아래', s3.io.REG.keys[V0[y_-1, z_, x_]], '왜', why.get((x_+X0, y_-64, z_+Z0)))
w_ = collections.Counter(why[(x+X0, y-64, z+Z0)][1] for y, z, x in zip(ys, zs, xs) if (x+X0, y-64, z+Z0) in why)
print('왜', w_.most_common(5))
# 땅 높이
Hg = s3.ground(V1, K); print('밑 칸 땅 높이', Hg[zs[bm][0], xs[bm][0]]-64)
