"""05-0B3 조사(읽기만): r.3.x 이어 칠할 마스크(B1·B2·B1b 남긴띠 합 − B2·B1b ZM) 리전별 칸 수·범위, B3 창 지역·바이옴 구성, r.4.0·r.5.0 육지.
출력: QA/05-0B3_조사.json. 실행: python -I Source/05-0B3_조사.py"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from b50_공통 import *
o = {}
LEFT = np.zeros((H, W), bool); PAINT = np.zeros((H, W), bool); REGD = np.zeros((H, W), bool)
for t in ('05-0B1', '05-0B2', '05-0B1b'):
    E = np.load(ED/f'{t}_경계.npz'); x0, z0, x1, z1 = map(int, E['창'])
    LEFT[z0:z1, x0:x1] |= E['남긴띠']
    if t != '05-0B1': PAINT[z0:z1, x0:x1] |= E['ZM']
    REGD[z0:z1, x0:x1] |= E['묶음리전']
    o[t] = dict(창=[x0, z0, x1, z1], 남긴띠=int(E['남긴띠'].sum()), ZM=int(E['ZM'].sum()))
M3 = LEFT & ~PAINT
r3 = {}
for z in range(10):
    m = M3[z*512:z*512+512, 1536:2048]
    if m.any():
        zz, xx = np.nonzero(m)
        r3[f'r.3.{z}'] = dict(칸=int(m.sum()), X=[int(xx.min())+1536, int(xx.max())+1536], Z=[int(zz.min())+z*512, int(zz.max())+z*512])
    else: r3[f'r.3.{z}'] = dict(칸=0)
o['r3마스크'] = r3
o['마스크_r3밖'] = {f'r.{x}.{z}': int(M3[z*512:z*512+512, x*512:x*512+512].sum()) for x in range(12) for z in range(12) if x != 3 and M3[z*512:z*512+512, x*512:x*512+512].any()}
S, names, bnames = load_read('05-0B1b_적용후')
g = S['g']; fl = S['fl']; land = (g > -64) & (fl <= g)
o['r40_r50_육지'] = {r: int(land[z*512:z*512+512, x*512:x*512+512].sum()) for r, (x, z) in (('r.4.0', (4, 0)), ('r.5.0', (5, 0)), ('r.6.0', (6, 0)), ('r.7.0', (7, 0)), ('r.7.1', (7, 1)), ('r.7.2', (7, 2)), ('r.7.7', (7, 7)))}
RM = region_map()[0]
bio = S['bio']
B3 = [(4, z) for z in range(1, 8)] + [(5, z) for z in range(1, 8)] + [(6, z) for z in range(1, 8)] + [(7, z) for z in range(3, 7)]
mB3 = np.zeros((H, W), bool)
for x, z in B3: mB3[z*512:z*512+512, x*512:x*512+512] = True
def comp(a, m, nm=None):
    v, c = np.unique(a[m], return_counts=True); s = c.sum()
    return {(nm[k] if nm else RNAME.get(int(k), str(k))): round(100*n/s, 2) for k, n in sorted(zip(v, c), key=lambda q: -q[1]) if n/s > 0.002}
o['B3_지역구성(육지)'] = comp(RM, mB3 & land)
o['B3_바이옴(육지)'] = comp(bio, mB3 & land, bnames)
for k in (3, 6):
    zz, xx = np.nonzero((RM == k))
    o[f'{RNAME[k]}_범위'] = [int(xx.min()), int(zz.min()), int(xx.max()), int(zz.max())]
    o[f'{RNAME[k]}_B3밖칸'] = int(((RM == k) & ~mB3 & land).sum())
    o[f'{RNAME[k]}_바이옴'] = comp(bio, (RM == k) & land, bnames)
for k in range(101, 112):
    m = (RM == k) & mB3 & land
    if m.sum() > 1000: o[f'{RNAME[k]}_B3안'] = dict(칸=int(m.sum()), 바이옴=comp(bio, m, bnames))
m = (RM == 0) & mB3 & land
o['연결지대미지정_B3안'] = dict(칸=int(m.sum()), 바이옴=comp(bio, m, bnames))
for k in (12, 13, 4, 5, 7, 2, 1):
    m = (RM == k) & mB3 & land
    if m.sum(): o[f'{RNAME[k]}_B3안'] = dict(칸=int(m.sum()), 바이옴=comp(bio, m, bnames))
BZ = np.load(ED/'05-0A_바이옴설계.npz'); o['05-0A설계키'] = BZ.files
(QA/'05-0B3_조사.json').write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(o, ensure_ascii=False, indent=1))
