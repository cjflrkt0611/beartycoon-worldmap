"""인공물이 서 있는데 고원과 걸어서 이어지지 않는 외딴 바위 기둥(전에는 이어짐)"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *
L = dict(가운데남쪽=(4880, 4990, 1910, 2020), 북동남쪽=(5420, 5510, 1560, 1650), 북서천막=(4610, 4745, 1320, 1430), 남서난간=(4900, 5000, 2240, 2330), 북동남2=(5320, 5400, 1590, 1680), 가운데동=(5300, 5400, 1740, 1880), 가운데서=(4740, 4850, 1750, 1870), 서고원서=(4330, 4400, 1960, 2030), 남동남=(5330, 5400, 2200, 2260))
for t, bx in L.items():
    V, A, ch, _, _ = two('바람벽', *bx, 60, 205); O = (bx[0], 60, bx[2]); g = {}
    for n, W in (('전', A), ('후', V)):
        so = ~(TT['air'] | TT['plant'] | TT['fluid'] | TT['tree'] | TT['art'])[W]; g[n] = np.where(so.any(0), len(W)-1-np.argmax(so[::-1], 0), 0)+O[1]
    h, ha = g['후'], g['전']; ar = TT['art'][V]; q = np.argwhere(ar[1:] & ~ar[:-1])  # 인공물 맨 아래
    P_ = {}
    for y, i, j in q:
        if abs(y+1+O[1]-1-h[i, j]) > 1: continue
        i0, i1, j0, j1 = max(i-3, 0), i+4, max(j-3, 0), j+4; lo = (h[i, j]-h[i0:i1, j0:j1] >= 4); lo0 = (ha[i, j]-ha[i0:i1, j0:j1] >= 4)
        if lo.mean() >= .4 and lo0.mean() < .2: P_[(int(j+O[0]), int(h[i, j]), int(i+O[2]))] = (nx(V[y+1, i, j]), round(float(lo.mean()), 2))
    print(t, '벼랑이 둘러싼 인공물 밑동', len(P_), list(P_.items())[:14])
