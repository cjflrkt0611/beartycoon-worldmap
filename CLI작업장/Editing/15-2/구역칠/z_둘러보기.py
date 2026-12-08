"""상자 안 바이옴·물·나무·구역 글자 지도(읽기만). python -I -X utf8 z_둘러보기.py 판 x0 z0 x1 z1 걸음"""
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
OUT = Path(__file__).parent
V, x0, z0, x1, z1, st = sys.argv[1], *[int(a) for a in sys.argv[2:7]]
D = np.load(OUT / '판독.npz'); E = np.load(OUT / f'설계_{V}.npz')
OX, OZ = [int(v) for v in D['origin']]; BX0, BZ0 = [int(v) for v in D['bio_origin']]
cur, zc = E['cur'], E['zone_c']; wet = D['wet']; tr = nd.gaussian_filter(D['tree3'].astype(np.float32), 14)
ab = {}
print('글자: 물=~, 구역=가나다(대문자 아님), 나머지=바이옴 앞 두 글자, 나무 밀도 0.25↑는 * 덧붙임')
print('      ' + ''.join(f'{x:>4d}'[-4:] for x in range(x0, x1, st)))
for z in range(z0, z1, st):
    row = []
    for x in range(x0, x1, st):
        i, j = (z - BZ0) // 4, (x - BX0) // 4
        if wet[z - OZ, x - OX]: s = '~~'
        elif zc[i, j]: s = zc[i, j]
        else: s = cur[i, j][:2]
        row.append(f'{s:>3s}' + ('*' if tr[z - OZ, x - OX] >= 0.25 else ' '))
    print(f'{z:5d} ' + ''.join(row))
