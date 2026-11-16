"""06-5 진단(읽기만): 출구 A*가 시작에서 닿는 범위(층별 최대·가장 높은 칸)와 막는 규칙. 실행: python -I Source/06-5_동굴진단2.py 2 x y z"""
import sys, math
from collections import deque
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41e import protect_mask
from b41_restore import ground, rect
from b65_ramp import fields, valid_mask
part = sys.argv[1]; sx, sy, sz = map(int, sys.argv[2:5])
BOX = {'1': (4280, 1860, 4540, 2070, 60, 250), '2': (5280, 2060, 5640, 2320, 60, 250)}[part]
SITE = {'1': (4465, 1920, 4513, 1968), '2': (5405, 2105, 5453, 2153)}[part]
b = Box('d', *BOX, src=WS/'백업/06-5'); P = props()
lock = protect_mask(b); g0 = ground(b)
s2 = rect(b, SITE[0]-2, SITE[1]-2, SITE[2]+2, SITE[3]+2); lock |= s2[None] & (b.Y[:, None, None] > g0[None]-12)
lock |= nd.binary_dilation(P['water'][b.V], iterations=1)
F = fields(b, lock)
valid, openm = valid_mask(b, F, 3.0, 8.0, 5.0, (sx, sy, sz), None)
# 2D 반칸 BFS (오름 0/+1)
seen = set(); q = deque([(2*sy, sz-b.z0, sx-b.x0)]); seen.add(q[0])
while q:
    h2, z, x = q.popleft()
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if dx == dz == 0: continue
            for dh in (0, 1):
                k = (h2+dh, z+dz, x+dx); iy = k[0]//2-b.y0
                if k in seen or not (0 <= k[1] < b.nz and 0 <= k[2] < b.nx and 0 <= iy < b.ny) or not valid[iy, k[1], k[2]]: continue
                seen.add(k); q.append(k)
A = np.array(list(seen))
print('닿는 상태', len(A), '최고 발높이', A[:, 0].max()/2)
for hh in range(sy, int(A[:, 0].max()//2)+1, 2):
    m = A[A[:, 0]//2 == hh]
    print(hh, len(m), 'x', m[:, 2].min()+b.x0, m[:, 2].max()+b.x0, 'z', m[:, 1].min()+b.z0, m[:, 1].max()+b.z0)
g = F['g']
surf = A[A[:, 0]//2 >= g[A[:, 1], A[:, 2]]+1]
print('지면 도착 상태', len(surf))
if len(sys.argv) > 6:
    tx, tz = int(sys.argv[5]), int(sys.argv[6])
    d = np.hypot(surf[:, 2]+b.x0-tx, surf[:, 1]+b.z0-tz); o = np.argsort(d)[:8]
    print('목표 가까운 지면 도착', [(int(surf[i, 2]+b.x0), surf[i, 0]/2, int(surf[i, 1]+b.z0), round(float(d[i]), 1)) for i in o])
    near = A[np.hypot(A[:, 2]+b.x0-tx, A[:, 1]+b.z0-tz) <= 5]
    print('목표 5칸 안 닿는 상태 높이', sorted(set((near[:, 0]//2).tolist()))[-5:] if len(near) else None, 'g', int(g[tz-b.z0, tx-b.x0]))
top = A[A[:, 0] == A[:, 0].max()]
z, x = top[0, 1], top[0, 2]; iy = top[0, 0]//2+1-b.y0
g = F['g']
print('가장 높은 칸', x+b.x0, top[0, 0]/2, z+b.z0, 'g', g[z, x])
Y = b.Y[:, None, None]
for nm in ('dsky', 'dcave', 'dwat', 'dlock'):
    w, c = F[nm]
    vals = []
    for dx, dz in ((3, 0), (-3, 0), (0, 3), (0, -3)):
        vals.append(round(float(np.where(openm, c, w)[iy, z+dz, x+dx]), 1))
    print(nm, vals)
