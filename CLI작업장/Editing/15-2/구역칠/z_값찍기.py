"""z3 안 값을 칸마다 찍기(읽기만): z3를 그대로 불러 S·나무·바이옴·거리를 본다. python -I -X utf8 z_값찍기.py 판 구역 x z0 z1 걸음"""
import sys, runpy
from pathlib import Path
V, ZN, X, Z0, Z1, ST = sys.argv[1], sys.argv[2], *[int(a) for a in sys.argv[3:7]]
sys.argv = ['z3', V]
import io, contextlib
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    G = runpy.run_path(str(Path(__file__).parent / 'z3_설계.py'))
import numpy as np
OX, OZ, BX0, BZ0 = G['OX'], G['OZ'], G['BX0'], G['BZ0']
S = G['S'][ZN]; treed = G['treed']; cur = G['cur']; zc = G['zone_c']
for z in range(Z0, Z1, ST):
    i, j = (z - BZ0) // 4, (X - BX0) // 4
    print(z, 'S', round(float(S[z - OZ, X - OX]), 3), '나무', round(float(treed[z - OZ, X - OX]), 2), '바이옴', cur[i, j], '구역', repr(zc[i, j]),
          ' '.join(f'{n}={s[i, j]!r}' for n, s in G.get('SNAP', [])))
