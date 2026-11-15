"""05-0B3 조사 2(읽기만): 로비 고원 구조물 묶음·광장(인공 바닥)·연못, 황혼 운석호·충돌구·사당 후보, 다리·쉼터(04-1D) 위치, 시험 구역 창 안 여부.
출력: QA/05-0B3_조사2.json, Preview/05-0B3_조사_구조물.png"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
from b50_공통 import *
X0, Z0, X1, Z1 = 1824, 400, 4176, 4176
sl = (slice(Z0, Z1), slice(X0, X1))
S, names, bn = load_read('05-0B3_전')
NN = np.array(names, dtype=object)
g = S['g'][sl].astype(np.int32); gid = S['gid'][sl]; cov = S['cov'][sl]; fl = S['fl'][sl]; top = S['top'][sl]; tid = S['tid'][sl]
water = fl > g; land = (g > -64) & ~water
def lut(fn): return np.array([bool(fn(n)) for n in names])
EXC = lut(lambda n: any(k in n for k in ('planks', 'slab', 'stairs', 'bricks', 'wall', 'glass', 'concrete', 'polished', 'chiseled', 'cut_', 'smooth_stone', 'hay', 'crafting',
                                         'bone_block', 'fence', 'lantern', 'torch', 'door', 'carpet', 'wool', 'bed', 'barrel', 'chest', 'rail', 'sign', 'campfire', 'bell', 'mossy_cobblestone',
                                         'iron_bars', 'chain')) and n != 'moss_carpet')
struct = EXC[gid] | EXC[cov]
o = {}
v, c = np.unique(NN[gid[struct]], return_counts=True); o['구조물_바닥블록'] = {a: int(b) for a, b in sorted(zip(v, c), key=lambda q: -q[1])[:25]}
v, c = np.unique(NN[cov[struct]], return_counts=True); o['구조물_덮개블록'] = {a: int(b) for a, b in sorted(zip(v, c), key=lambda q: -q[1])[:25]}
lab, n = ndi.label(ndi.binary_dilation(struct, iterations=8))
cl = []
for j, s_ in enumerate(ndi.find_objects(lab), 1):
    m = (lab[s_] == j) & struct[s_]
    if m.sum() < 30: continue
    cl.append(dict(X=[s_[1].start+X0, s_[1].stop+X0], Z=[s_[0].start+Z0, s_[0].stop+Z0], 칸=int(m.sum()), 블록=sorted(set(NN[gid[s_][m]]))[:6]))
o['구조물묶음'] = sorted(cl, key=lambda q: -q['칸'])[:40]
path = NN[gid] == 'dirt_path'; o['흙길칸'] = int(path.sum())
# 물 덩어리(호수·연못)
labw, nw = ndi.label(water); szw = np.bincount(labw.ravel())
ws = []
for j in np.nonzero(szw > 300)[0]:
    if j == 0: continue
    zz, xx = np.nonzero(labw == j)
    ws.append(dict(칸=int(szw[j]), 중심=[int(xx.mean())+X0, int(zz.mean())+Z0], X=[int(xx.min())+X0, int(xx.max())+X0], Z=[int(zz.min())+Z0, int(zz.max())+Z0], 수면=int(np.median(fl[zz, xx]))))
o['물덩어리'] = sorted(ws, key=lambda q: -q['칸'])[:30]
# 마른 충돌구 후보: 황혼 안 둥근 오목(둘레보다 8↑ 낮은 마른 땅)
RM = region_map()[0][sl]
gf = g.astype(np.float32); gf[water] = fl[water]
dep = ndi.gaussian_filter(gf, 30) - ndi.gaussian_filter(gf, 4)
cand = (dep > 8) & land & (RM == 3)
labc, nc = ndi.label(cand); szc = np.bincount(labc.ravel()); cr = []
for j in np.nonzero(szc > 400)[0]:
    if j == 0: continue
    zz, xx = np.nonzero(labc == j); cr.append(dict(칸=int(szc[j]), 중심=[int(xx.mean())+X0, int(zz.mean())+Z0], 깊이최대=round(float(dep[zz, xx].max()), 1)))
o['황혼_오목후보'] = sorted(cr, key=lambda q: -q['칸'])[:10]
# 운석 블록(검은 돌·흑요석·마그마 등 황혼 안 특이 블록)
odd = np.isin(NN[gid], ['obsidian', 'crying_obsidian', 'magma_block', 'blackstone', 'basalt', 'deepslate', 'cobbled_deepslate', 'ancient_debris', 'netherrack']) & (RM == 3)
labo, no = ndi.label(ndi.binary_dilation(odd, iterations=4)); ob = []
for j, s_ in enumerate(ndi.find_objects(labo), 1):
    m = (labo[s_] == j) & odd[s_]
    if m.sum() < 15: continue
    ob.append(dict(X=[s_[1].start+X0, s_[1].stop+X0], Z=[s_[0].start+Z0, s_[0].stop+Z0], 칸=int(m.sum()), 블록=sorted(set(NN[gid[s_][m]]))))
o['황혼_운석블록묶음'] = sorted(ob, key=lambda q: -q['칸'])[:15]
# 04-1D 다리·쉼터
for f in ('04-1D_설계.json',):
    p = QA/f
    if p.exists():
        J = json.loads(p.read_text(encoding='utf8')); o['04-1D_키'] = list(J)[:30]
(QA/'05-0B3_조사2.json').write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding='utf8')
img = np.zeros(g.shape+(3,), np.uint8); L_ = np.clip((g-60)*1.2, 0, 220).astype(np.uint8); img[..., 0] = L_; img[..., 1] = L_; img[..., 2] = L_
img[water] = (40, 70, 160); img[path] = (230, 200, 90); img[struct] = (255, 0, 0); img[odd] = (255, 0, 255)
Image.fromarray(img).resize((g.shape[1]//2, g.shape[0]//2), Image.Resampling.BOX).save(PV/'05-0B3_조사_구조물.png')
print(json.dumps(o, ensure_ascii=False)[:6000])
