# -*- coding: utf-8 -*-
"""12-20 진단: 한 점에서 걷기(M0)로 닿는 범위, 가장자리까지 닿는지. 사용: 12-20_진단.py C1 x y z [mode]"""
import sys, collections
from pathlib import Path
import numpy as np
import importlib.util
sp = importlib.util.spec_from_file_location('w', str(Path(__file__).resolve().parent/'12-20_걷기.py')); W = importlib.util.module_from_spec(sp); sp.loader.exec_module(W)
name = sys.argv[1]; X, Y, Zc = int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]); mode = int(sys.argv[5]) if len(sys.argv) > 5 else 0
g = W.G(name); x0, z0, x1, z1, y0, y1 = g.box; NY, NZ, NX = g.V.shape
lx, lz = X-x0, Zc-z0
hs = g.st.get((lx, lz), [])
print('그 열 서는 높이', [h/2+y0 for h in hs])
h = min(hs, key=lambda h: abs(h/2+y0-Y))
f, dist, prev, kind, best = g.run([(0, lx, lz, h)], lambda n: False, mode)
pts = np.array([g.world(n) for n in dist])
print('닿은 칸', len(dist), 'X', pts[:, 0].min(), pts[:, 0].max(), 'Y', pts[:, 1].min(), pts[:, 1].max(), 'Z', pts[:, 2].min(), pts[:, 2].max())
e = [(n, g.world(n)) for n in dist if n[0] == 0 and (n[1] < 4 or n[2] < 4 or n[1] >= NX-4 or n[2] >= NZ-4)]
print('가장자리 닿음', len(e), e[:5])
# 높이 지도 줄: 그 점에서 서쪽으로 지면 높이
top = {}
for (x, z), hl in g.st.items():
    if z == lz: top[x] = max(hl)/2+y0
print('같은 Z 줄 서쪽 지면(가장 높은 서는 자리):', [(x+x0, top.get(x)) for x in range(0, min(NX, lx+5), 3)])
