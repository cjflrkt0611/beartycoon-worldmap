"""06-5 동굴 설계 진단(읽기만): 출구 계단 규칙 중 무엇이 막는지. 실행: python -I Source/06-5_동굴진단.py 1 x y z"""
import sys, math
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
g = F['g']; Y = b.Y[:, None, None]; openm = (g[None]-Y) <= 7
def pick(nm): w, c = F[nm]; return np.where(openm, c, w)
R = 3
c1 = pick('dsky') >= 11; c2 = pick('dwat') >= 6; c3 = pick('dlock') >= 4.5; c4 = pick('dcave') >= 8
for nm, c in (('하늘', c1), ('물', c2), ('잠금', c3), ('동굴', c4)):
    print(nm, '시작칸', bool(c[sy-b.y0, sz-b.z0, sx-b.x0]))
# 시작 둘레 층별 통과 비율, 지면 위 1칸(출구 높이) 통과 지도
gi = np.clip(g+1-b.y0, 0, b.ny-1)
zz, xx = np.meshgrid(np.arange(b.nz), np.arange(b.nx), indexing='ij')
for nm, c in (('하늘', c1), ('물', c2), ('잠금', c3), ('동굴', c4)):
    m = c[gi, zz, xx]
    print(nm, '지면+1 통과 비율', round(float(m.mean()), 3))
allc = c1 & c2 & c3
m = allc[gi, zz, xx]
# 출구 후보 (지면+1 통과) 중 시작에서 가까운 것
cand = np.argwhere(m)
d = np.hypot(cand[:, 1]+b.x0-sx, cand[:, 0]+b.z0-sz)
o = np.argsort(d)[:10]
print('지면+1 통과 가까운 열', [(int(cand[i, 1]+b.x0), int(cand[i, 0]+b.z0), int(g[cand[i, 0], cand[i, 1]])) for i in o])
from b65_img import panel, grid_of, shade
img = shade(g, 150, 235).copy()
img[~m] = (img[~m]*0.45).astype(np.uint8)
path_ = np.isin(b.V, [REG.get('dirt_path')]).any(0); art_ = P['art'][b.V].any(0) & ~path_
img[path_] = (255, 60, 60); img[art_ & (g > 200)] = (255, 160, 0)
panel(img, f'동굴{part}: 지면+1에서 하늘·물·잠금 통과(밝음), 길(빨강), 인공(주황)', 3, (b.x0, b.z0), [(sx, sz, '시작', (0, 0, 255))], 20).save(WS/f'Preview/06-5_조사_동굴{part}_출구후보.png')
for y in range(sy, sy+14, 2):
    iy = y-b.y0
    sub = slice(sz-b.z0-30, sz-b.z0+31), slice(sx-b.x0-45, sx-b.x0+16)
    print(y, ''.join('#' if v else '.' for v in (c1 & c2 & c3)[iy][sub][30, :]), ' 하늘', round(float(F['dsky'][0][iy, sz-b.z0, sx-b.x0]), 1), 'g', int(g[sz-b.z0, sx-b.x0]))
    for nm, c in (('하늘', c1), ('물', c2), ('잠금', c3)):
        print('   ', nm, ''.join('#' if v else '.' for v in c[iy][sub][30, :]))
print('잠금 dlock col 시작열', [round(float(F['dlock'][1][y-b.y0, sz-b.z0, sx-b.x0]), 1) for y in range(205, 219)])
print('잠금 칸 시작열 둘레', [(y, int(lock[y-b.y0, sz-b.z0-4:sz-b.z0+5, sx-b.x0-4:sx-b.x0+5].sum())) for y in range(205, 222)])
nm_ = np.array(REG.names)
yy, zz2, xx2 = np.nonzero(lock[205-b.y0:222-b.y0, sz-b.z0-6:sz-b.z0+7, sx-b.x0-6:sx-b.x0+7])
print(sorted(set(nm_[b.V[yy+205-b.y0, zz2+sz-b.z0-6, xx2+sx-b.x0-6]])))
