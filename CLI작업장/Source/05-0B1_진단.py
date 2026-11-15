"""05-0B1 진단(읽기만): 팔레트 미달 창의 재질 구성, 평지 점 섞임 재질별, 바이옴 동심 띠 위치.
실행: python -I Source/05-0B1_진단.py"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from b50_공통 import *
import b5a2_측정 as MS
J = json.loads((ED/'05-0B1_설계.json').read_text(encoding='utf8')); Z = np.load(ED/'05-0B1_설계.npz')
w = J['창']; WX0, WZ0, WX1, WZ1 = w['x0'], w['z0'], w['x1'], w['z1']; sl = (slice(WZ0, WZ1), slice(WX0, WX1)); HH, WW = WZ1-WZ0, WX1-WX0
A, na, ba = load_read('05-0B1_전'); B, nb, bb = load_read('05-0B1_적용후')
NB = np.array(nb, dtype=object)
g = B['g'][sl].astype(np.int32); gid = B['gid'][sl].astype(np.int32); fl = B['fl'][sl]; tid = B['tid'][sl]; top = B['top'][sl]
land = (g > -64) & (fl <= g); water = fl > g; path = NB[gid] == 'dirt_path'
gf = g.astype(np.float32); a_, b_ = np.gradient(ndi.gaussian_filter(gf, 1.5)); slope = np.hypot(a_, b_)
can = np.array(['leaves' in n for n in nb])[tid] & (top > g+2); cdS = ndi.gaussian_filter(can.astype(np.float32), 7.0)
RM = region_map()[0][sl]; ZM = Z['ZM']; EDIT = Z['EDIT']
flat = land & ~path & (slope < 0.3) & (cdS <= 0.12) & ZM
GR = nb.index('grass_block')
# 점 섞임(10칸 미만 덩어리) 재질별 · 편집/잠금
dots = {}
for k in np.unique(gid[flat]):
    if k == GR: continue
    lab, n = ndi.label((gid == k) & flat)
    if n == 0: continue
    sz = np.bincount(lab.ravel()); small = (sz < 10); small[0] = False; m = small[lab]
    dots[nb[k]] = dict(칸=int(m.sum()), 편집칸=int((m & EDIT).sum()))
print('점섞임', json.dumps(dict(sorted(dots.items(), key=lambda q: -q[1]['칸'])[:12]), ensure_ascii=False))
# 팔레트 미달 창(편집 80%↑) 재질 구성
fails = {}
for z in range(0, HH-64, 32):
    for x in range(0, WW-64, 32):
        f = flat[z:z+64, x:x+64]; n = f.sum()
        if n < 2048 or (f & EDIT[z:z+64, x:x+64]).sum() < 0.8*n: continue
        v, c = np.unique(gid[z:z+64, x:x+64][f], return_counts=True); o = np.argsort(-c)
        if c[o[0]]/n >= 0.85: continue
        key = RNAME.get(int(np.bincount(RM[z:z+64, x:x+64][f].ravel()).argmax()))
        fails.setdefault(key, []).append(dict(x=x+WX0+32, z=z+WZ0+32, 구성={nb[v[i]]: round(c[i]/n, 2) for i in o[:4]}))
for k, v in fails.items(): print('팔레트미달', k, len(v), json.dumps(v[:6], ensure_ascii=False))
# 바이옴 동심 띠 위치
bA = A['bio'][sl][2::4, 2::4].astype(np.int32); bBn = np.array([ba.index(n) if n in ba else 900+i for i, n in enumerate(bb)])[B['bio'][sl][2::4, 2::4]]
def blk(c): return np.repeat(np.repeat(c, 4, 0), 4, 1)
dW = ndi.distance_transform_edt(~water)
rbd = np.zeros((HH, WW), bool); rbd[:, 1:] |= RM[:, 1:] != RM[:, :-1]; rbd[1:, :] |= RM[1:, :] != RM[:-1, :]
refs = {'해안·물가': dW, '지역경계': ndi.distance_transform_edt(~rbd)}
hits = MS.concentric(blk(bA), blk(bBn), land, refs)
BN = list(ba) + [n for n in bb if n not in ba]
for h in hits:
    x, z = h['x'], h['z']
    print('바이옴동심', h['기준'], h['거리'], h['길이'], x+WX0, z+WZ0, RNAME.get(int(RM[z, x])), ba[bA[z//4, x//4]] if bA[z//4, x//4] < len(ba) else '?', '→', bb[B['bio'][sl][z, x]])
