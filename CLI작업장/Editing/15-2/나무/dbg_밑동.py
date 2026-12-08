"""도감 나무 아래 두 층 보기 + 정본 위 실제 밑동 주변 보기. python -I -X utf8 dbg_밑동.py <지역> <창> <x> <y> <z> <t번호>"""
import sys, json, collections, importlib.util
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sp = importlib.util.spec_from_file_location('s3', str(HERE/'s3_배정.py')); s3 = importlib.util.module_from_spec(sp); sp.loader.exec_module(s3)
nm, k = sys.argv[1], int(sys.argv[2]); px, py, pz = [int(v) for v in sys.argv[3:6]]; t = sys.argv[6]
s3.load_lib(); d = s3.LIB[t]
for L_ in (0, 1, 2):
    m = d['y'] == L_
    print('층', L_, collections.Counter(s3.io.REG.names[b] for b in d['b'][m]).most_common(4), 'x', sorted(set(d['x'][m].tolist()))[:8], 'z', sorted(set(d['z'][m].tolist()))[:8])
WS_ = s3.windows(s3.SITES[nm]); x0, z0 = WS_[k]
V0, (X0, Z0) = s3.L.read_box(px-8, pz-8, px+8, pz+8)
V1 = V0.copy()
for j in s3.nb(WS_, k):
    for e in json.load(open(HERE/f'plan_{nm}_{j:03d}.json', encoding='utf-8'))['칸']:
        lx, lz = e['x']-X0, e['z']-Z0
        if 0 <= lx < V1.shape[2] and 0 <= lz < V1.shape[1]: V1[e['y']+64, lz, lx] = s3.pkey(e['후'])
for yy in (py-2, py-1, py, py+1):
    print('y', yy)
    for zz in range(pz-3, pz+4):
        print(' '.join(f"{s3.io.REG.names[V1[yy+64, zz-Z0, xx-X0]][:9]:>9}" for xx in range(px-3, px+4)))
