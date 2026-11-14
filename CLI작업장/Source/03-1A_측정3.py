"""3차 수정용 측정: 후보 점의 바다거리·현황 높이, 3차 산맥길 칸, 고원 벽 가장자리. python -I Source/03-1A_측정3.py"""
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'
z = np.load(ED/'03-1A_현황.npz')
g = z['ground'].astype(int); d = z['dsea']; cls = z['cls']; pres = z['preserve']
pts = [(4865, 1045), (4950, 1020), (5025, 1000), (5105, 985), (5175, 995), (5235, 1040), (5300, 860), (5320, 780),
       (4990, 820), (5110, 830), (5420, 1050), (5480, 900), (5560, 1000), (5250, 1250), (4822, 1478), (5295, 1455), (5010, 1425),
       (5120, 1430), (560, 560), (950, 515), (1300, 568)]
for x, zz in pts:
    print((x, zz), 'dsea', round(float(d[zz, x])), 'g', g[zz, x], 'pres', bool(pres[zz, x]))
print('\nX별 3차 동사면 (Z1000..1200): 마스크 경계 동쪽 첫 칸의 X와 높이')
for zz in range(950, 1260, 30):
    row = pres[zz, 4700:5000]; xs = np.nonzero(row)[0]
    xe = 4700+xs.max()+1 if len(xs) else None
    print(zz, 'mask east edge X', xe, 'g at edge', g[zz, xe] if xe else None, 'g at X4800', g[zz, 4800])
print('\n산맥길(인공) 칸, X4740–4830, Z950–1260, Y>=200')
zz, xx = np.nonzero((cls[950:1260, 4740:4830] == 8) & (g[950:1260, 4740:4830] >= 200))
for i in range(0, len(zz), max(1, len(zz)//20)):
    print(4740+xx[i], 950+zz[i], g[950+zz[i], 4740+xx[i]])
print('\n고원 벽: Z마다 NW 동쪽 끝(Y>=225)·NE 서쪽 끝')
for zz in range(1380, 1560, 20):
    r = g[zz, 4600:4900]; a = np.nonzero(r >= 225)[0]
    r2 = g[zz, 5250:5600]; b = np.nonzero(r2 >= 222)[0]
    print(zz, 'NW east', 4600+a.max() if len(a) else None, 'NE west', 5250+b.min() if len(b) else None,
          'CENTRAL north at X5000', np.nonzero(g[1450:1700, 5000] >= 230)[0].min()+1450 if (g[1450:1700, 5000] >= 230).any() else None)
print('바닥 현황 Z1450..1540 X5000', g[1450:1545:10, 5000])
