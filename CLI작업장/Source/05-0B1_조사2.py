"""05-0B1 조사2(읽기만): 다리 편집 위치, 쌍둥이산 눈·설계 바이옴, 늪 곧은 변, 진흙 덩어리, 세 재질 현황.
실행: python -I Source/05-0B1_조사2.py"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from b50_공통 import *
for f in sorted(ED.glob('04-1*_편집_*.npz')):
    Z = np.load(f); info = {}
    for k in Z.files:
        try: a = Z[k]
        except ValueError: info[k] = 'obj'; continue
        if a.ndim == 2 and a.shape[1] in (2, 3, 4) and a.shape[0] > 0:
            info[k] = [int(a[:, 0].min()), int(a[:, 0].max()), int(a[:, -1].min()), int(a[:, -1].max())]
        else:
            info[k] = list(a.shape)
    print(f.name, info)
for f in sorted(ED.glob('04-1*_meta.json')):
    t = f.read_text(encoding='utf8')[:300]; print(f.name, t.replace('\n', ' ')[:300])
S, names, bnames = load_read('05-0A3_적용후')
NN = np.array(names, dtype=object); BNOW = np.array(bnames, dtype=object)
X0, Z0, X1, Z1 = 0, 2048, 2048, 5120
sl = (slice(Z0, Z1), slice(X0, X1))
g = S['g'][sl].astype(np.int32); gid = NN[S['gid'][sl]]; cov = NN[S['cov'][sl]]; fl = S['fl'][sl]; bio = BNOW[S['bio'][sl]]
land = (g > -64) & (fl <= g)
RM = region_map()[0][sl]
BZ = np.load(ED/'05-0A_바이옴설계.npz'); BN = np.array(list(BZ['names']), dtype=object)
bnew = BN[BZ['new'][Z0//4:Z1//4, X0//4:X1//4]]
snow = (np.isin(gid, ['snow_block', 'powder_snow']) | (cov == 'snow')) & land
print('눈 칸', int(snow.sum()), '지역별', {RNAME.get(int(k)): int((snow & (RM == k)).sum()) for k in np.unique(RM[snow])})
lab, n = ndi.label(snow, structure=np.ones((3, 3))); sz = np.bincount(lab.ravel())
big = sorted([(int(sz[j]), j) for j in range(1, n+1)], reverse=True)[:8]
for s_, j in big:
    zz, xx = np.nonzero(lab == j)
    bb = bnew[zz//4, xx//4]; v, c = np.unique(bb, return_counts=True)
    print('  눈덩어리', s_, 'X', xx.min()+X0, xx.max()+X0, 'Z', zz.min()+Z0, zz.max()+Z0, 'Y', int(g[zz, xx].min()), int(g[zz, xx].max()), '설계바이옴', dict(zip(v, c.tolist())))
print('작은 눈 조각(<784칸) 수', int(((sz < 784) & (np.arange(len(sz)) > 0)).sum()), '칸', int(sz[1:][sz[1:] < 784].sum()))
# 바닥 재질 구성(지역별)
for k in (2, 12, 13, 107, 111, 101, 104, 110):
    m = land & (RM == k)
    if m.sum() == 0: continue
    v, c = np.unique(gid[m], return_counts=True); o = np.argsort(-c)[:9]
    vb, cb = np.unique(bnew[m[::4, ::4]], return_counts=True); ob = np.argsort(-cb)[:6]
    print(RNAME[k], int(m.sum()), {v[i]: round(100*c[i]/m.sum(), 1) for i in o}, '설계', {vb[i]: round(100*cb[i]/cb.sum(), 1) for i in ob})
# 늪 곧은 변 근처
zz0 = 3566-Z0
print('Z3566 근처 바이옴 X760-940:', ''.join('S' if b == 'swamp' else ('F' if b == 'forest' else '.') for b in bio[zz0-2, 760:940:4]))
print('                          :', ''.join('S' if b == 'swamp' else ('F' if b == 'forest' else '.') for b in bio[zz0+2, 760:940:4]))
mud = (gid == 'mud') & land
lab, n = ndi.label(mud); sz = np.bincount(lab.ravel())
print('진흙 덩어리', n, '큰 것', sorted(sz[1:].tolist())[-6:])
# 수관 종류
TI = NN[S['tid'][sl]]; top = S['top'][sl]
lv = np.array(['leaves' in t for t in TI.ravel()]).reshape(TI.shape) & (top > g+2)
v, c = np.unique(TI[lv], return_counts=True); o = np.argsort(-c)[:8]
print('수관', {v[i]: int(c[i]) for i in o})
