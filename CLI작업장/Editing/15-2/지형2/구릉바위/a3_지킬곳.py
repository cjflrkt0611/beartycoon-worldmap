# 새 구릉 자리 둘레 지킬 곳(설계 PROT·길·설치상자) 무엇이 가까운지 보기(읽기만)
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
d2 = np.load(WS/'Editing/15-2/지형2/빈2_2판/설계.npz'); P = d2['PROT']; BX0, BZ0 = [int(v) for v in d2['origin']]
ROAD = np.load(WS/'Editing/15-2/길지도.npz')['SRC'][BZ0:BZ0+P.shape[0], BX0:BX0+P.shape[1]] > 0
x0, z0, x1, z1 = 2100, 2120, 2380, 2260
sl = (slice(z0-BZ0, z1-BZ0), slice(x0-BX0, x1-BX0))
lab, n = nd.label(P[sl])
for i in range(1, n+1):
    zz, xx = np.nonzero(lab == i)
    print('PROT 덩이', i, len(zz), 'x', xx.min()+x0, xx.max()+x0, 'z', zz.min()+z0, zz.max()+z0)
zz, xx = np.nonzero(ROAD[sl]); print('길칸', len(zz), (xx.min()+x0, xx.max()+x0, zz.min()+z0, zz.max()+z0) if len(zz) else '')
for b in json.load(open(WS/'Editing/15-2/나무2/설치상자_지금.json', encoding='utf8')):
    bx = b['box']
    if min(bx[0], bx[2]) < x1+40 and max(bx[0], bx[2]) > x0-40 and min(bx[1], bx[3]) < z1+40 and max(bx[1], bx[3]) > z0-40: print('설치상자', b)
d = np.load(WS/'Editing/16-0/설계시안/설계_가운데들길.npz'); R = d['ROAD']; ox, oz = [int(v) for v in d['origin']]
zz, xx = np.nonzero(R[z0-oz:z1-oz, x0-ox:x1-ox]); print('16-0 가운데들길 시안 칸(이 상자)', len(zz), (xx.min()+x0, xx.max()+x0, zz.min()+z0, zz.max()+z0) if len(zz) else '')
zz, xx = np.nonzero(R[2230-oz:2350-oz, 3290-ox:3440-ox]); print('16-0 시안 칸(바위 상자)', len(zz))
# 새 구릉 상자 행별 PROT 칸 x
for z in range(2150, 2240, 10):
    row = P[z-BZ0, 2120-BX0:2360-BX0]; xs = np.nonzero(row)[0]+2120
    print('z', z, 'PROT x', (xs.min(), xs.max(), len(xs)) if len(xs) else '-')
