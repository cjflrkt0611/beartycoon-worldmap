"""새로 생긴 줄기 없는 잎 덩어리 보기. python -I -X utf8 dbg_잎.py <지역> <창번호>"""
import sys, json, collections, importlib.util
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).resolve().parent
sp = importlib.util.spec_from_file_location('s3', str(HERE/'s3_배정.py')); s3 = importlib.util.module_from_spec(sp); sp.loader.exec_module(s3)
nm, k = sys.argv[1], int(sys.argv[2])
WS_ = s3.windows(s3.SITES[nm]); x0, z0 = WS_[k]; M_ = 24
V0, (X0, Z0) = s3.L.read_box(x0-M_, z0-M_, x0+128+M_-1, z0+128+M_-1)
V1 = V0.copy(); why = {}
for j in s3.nb(WS_, k):
    d = json.load(open(HERE/f'plan_{nm}_{j:03d}.json', encoding='utf-8'))['칸']
    for e in d:
        lx, lz = e['x']-X0, e['z']-Z0
        if 0 <= lx < V1.shape[2] and 0 <= lz < V1.shape[1]:
            V1[e['y']+64, lz, lx] = s3.pkey(e['후']); why[(e['x'], e['y'], e['z'])] = (j, e['왜'])
K = s3.luts()
o0 = s3.orphan_leaves(V0, K); o1 = s3.orphan_leaves(V1, K)
new = o1 & ~o0
new[:, :M_] = False; new[:, -M_:] = False; new[:, :, :M_] = False; new[:, :, -M_:] = False
lab, n = nd.label(new, structure=np.ones((3, 3, 3)))
print('덩어리', n)
for i, s in enumerate(nd.find_objects(lab)[:15]):
    ys, zs, xs = np.nonzero(lab[s] == i+1); ys += s[0].start; zs += s[1].start; xs += s[2].start
    ws = collections.Counter(why.get((x+X0, y-64, z+Z0), ('-', '안 바뀐 칸(옛 잎)'))[1] for y, z, x in zip(ys, zs, xs))
    print(len(ys), (int(xs[0]+X0), int(ys[0]-64), int(zs[0]+Z0)), ws.most_common(3))
