"""설계 npz 의 윗면으로 곧은 줄 자리 찾기(읽기만). python -I -X utf8 s1_곧음자리.py 현장 축 높이차 x0 x1 z0 z1 [0|1]"""
import sys, numpy as np
from pathlib import Path
HERE = Path(__file__).parent
site, ax, thr, xa, xb, za, zb = sys.argv[1], sys.argv[2], int(sys.argv[3]), *map(int, sys.argv[4:8])
which = sys.argv[8] if len(sys.argv) > 8 else '1'
d = np.load(HERE/'설계_검토2보정.npz', allow_pickle=True); X0, Z0 = d[site+'_o']
H = d[f'{site}_H{which}'].astype(int)
A = H if ax == 'z' else H.T
if ax == 'z': i0, i1, j0, j1 = za-Z0, zb-Z0, xa-X0, xb-X0; o_i, o_j = Z0, X0
else: i0, i1, j0, j1 = xa-X0, xb-X0, za-Z0, zb-Z0; o_i, o_j = X0, Z0
E = np.abs(A[1:]-A[:-1]) >= thr
res = []
for r in range(i0, i1):
    run = 0
    for c in range(j0, j1+2):
        if c <= j1 and E[r, c]: run += 1
        else:
            if run >= 12: res.append((run, '경계', r+o_i, '|', r+o_i+1, '구간', c-run+o_j, c-1+o_j))
            run = 0
for t in sorted(res, reverse=True)[:12]: print(t)
for r in range(i0, i1):
    B = E[max(0, r-1):r+2, j0:j1+1].any(0); run = 0; best = (0, 0)
    for c in range(len(B)):
        run = run+1 if B[c] else 0
        if run > best[0]: best = (run, c+j0+o_j)
    if best[0] >= 26: print('±1', r+o_i, best)
