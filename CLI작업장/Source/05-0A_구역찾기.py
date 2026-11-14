"""05-0A 시험 구역 후보 찾기(읽기만): 256×256 창(32칸 간격)마다 잠금 비율(물가 12·길·구조물·바람 진입로 16·03-1 핵심층·랜드마크)을 재고
유형별(①평지 초원 ②숲 가장자리 ③추운 사면 ④건조) 점수가 좋은 창을 고른다. 출력: QA/05-0A_구역후보.json"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as ndi
from b50_공통 import *
from b23_접경 import wind_entry_lock
S, names, bnames = load_read()
g = S['g'].astype(np.int32); gid = S['gid'].astype(np.int32); cov = S['cov']; fl = S['fl']; top = S['top'].astype(np.int32); tid = S['tid']
X = np.load(ED/'05-0A_실측.npz'); R = X['R']; wx = X['wx']
NN = np.array(names, dtype=object)
water = fl > g
EXCN = np.array([any(k in n for k in ('planks', 'slab', 'stairs', 'bricks', 'wall', 'glass', 'concrete', 'polished', 'chiseled', 'cut_', 'smooth_stone', 'hay', 'crafting',
                                      'bone_block', 'fence', 'lantern', 'torch', 'door', 'carpet', 'wool', 'bed', 'barrel', 'chest')) for n in names])
path = NN[gid] == 'dirt_path'
E16, _ = wind_entry_lock(ED)
core = np.load(ED/'03-2A_진단.npz')['core31']
nearw = ndi.distance_transform_edt(~water) <= 12
struct = ndi.binary_dilation(EXCN[gid] | EXCN[NN.searchsorted(NN[0]) * 0 + cov] if False else EXCN[gid] | EXCN[cov], iterations=6)
lock = nearw | ndi.binary_dilation(path, iterations=2) | struct | E16 | core | (g <= -64)
leaf = np.array(['leaves' in n for n in names])[tid] & (top > g+2)
gf = ndi.gaussian_filter(g.astype(np.float32), 2.5); gz, gx = np.gradient(gf); slope = np.hypot(gx, gz)
snow = np.isin(NN[gid], ['snow_block', 'powder_snow']) | (NN[cov] == 'snow')
def box(a):
    c = np.cumsum(np.cumsum(a.astype(np.float64), 0), 1); c = np.pad(c, ((1, 0), (1, 0)))
    zs = np.arange(0, 6000-256+1, 32); xs = zs
    return (c[zs[:, None]+256, xs[None, :]+256]-c[zs[:, None], xs[None, :]+256]-c[zs[:, None]+256, xs[None, :]]+c[zs[:, None], xs[None, :]])/65536, zs, xs
L, zs, xs = box(lock)
def frac(m): return box(m)[0]
out = {}
specs = {
 '①평지초원': dict(reg=frac(np.isin(R, [6, 104, 106])), extra=frac((slope < 0.25)) - frac(leaf)*0.5),
 '②숲가장자리': dict(reg=frac(np.isin(R, [2, 104, 107])), extra=1-np.abs(frac(leaf)-0.45)*2),
 '③추운사면': dict(reg=frac(np.isin(R, [103, 111, 4])), extra=frac(snow)*(1-frac(snow))*4 + frac(wx == 1)*20 + frac(slope > 0.4)),
 '④건조': dict(reg=frac(np.isin(R, [7, 106, 108])), extra=frac(np.isin(NN[gid], ['sand', 'terracotta', 'red_sand']))*(1-frac(np.isin(NN[gid], ['sand', 'terracotta', 'red_sand'])))*4),
}
for k, s in specs.items():
    sc = np.where((s['reg'] > 0.85) & (L < 0.35), s['extra'] - L, -9)
    best = []
    flat = np.argsort(-sc.ravel())
    for i in flat[:400]:
        zi, xi = divmod(int(i), len(xs))
        x0, z0 = int(xs[xi]), int(zs[zi])
        if sc[zi, xi] < -5: break
        if any(abs(x0-b['x'])< 256 and abs(z0-b['z']) < 256 for b in best): continue
        best.append(dict(x=x0, z=z0, 점수=round(float(sc[zi, xi]), 3), 잠금=round(float(L[zi, xi]), 3), 지역=RNAME.get(int(np.bincount(R[z0:z0+256, x0:x0+256].ravel().astype(np.int64)).argmax()))))
        if len(best) >= 6: break
    out[k] = best; print(k, best)
(QA/'05-0A_구역후보.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
