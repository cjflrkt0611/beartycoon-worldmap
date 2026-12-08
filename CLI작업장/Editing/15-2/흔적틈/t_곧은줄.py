"""틈 하늘 트인 칸의 가운데선 ±1칸 곧은 구간 최대 길이(검토 T3, B1 기준 32칸 미만). 읽기만. python -I -X utf8 t_곧은줄.py 판"""
import sys, json, warnings
from pathlib import Path
import numpy as np
warnings.filterwarnings('ignore')
OUT = Path(__file__).parent; V = sys.argv[1]
D = np.load(OUT.parent / '구역칠' / '판독.npz'); g = D['g']; OX, OZ = [int(v) for v in D['origin']]
M = np.load(OUT / f'틈_{V}.npz'); O = M['origins']; P = json.load(open(OUT / f'자리_{V}.json', encoding='utf8'))['틈']
res = []
for k in range(len(O)):
    x0, y0, z0 = [int(v) for v in O[k]]; m3 = M[f'm{k}']; H = m3.shape[0]
    top = np.where(m3.any(0), y0 + H - 1 - np.argmax(m3[::-1], 0), -999)
    Z, X = np.mgrid[z0:z0 + m3.shape[1], x0:x0 + m3.shape[2]]
    m = top >= g[Z - OZ, X - OX]; zz, xx = np.nonzero(m); ci = P[k]
    a = np.radians(ci['각']); u = (xx - xx.mean()) * np.cos(a) + (zz - zz.mean()) * np.sin(a); v = -(xx - xx.mean()) * np.sin(a) + (zz - zz.mean()) * np.cos(a)
    ui = np.round(u).astype(int); cs = []
    for t in range(ui.min(), ui.max() + 1):
        s = v[ui == t]
        if len(s): cs.append((t, (s.min() + s.max()) / 2))
    cs = np.array(cs); best = 0
    for i in range(len(cs)):
        for j in range(i + best + 1, len(cs) + 1):
            seg = cs[i:j]; f = np.polyfit(seg[:, 0], seg[:, 1], 1)
            if np.abs(np.polyval(f, seg[:, 0]) - seg[:, 1]).max() <= 1: best = j - i
            else: break
    res.append(dict(이름=ci['이름'], 하늘트인칸=int(m.sum()), 굽이폭=round(float(cs[:, 1].max() - cs[:, 1].min()), 1), 곧은구간최대=best, 길이=len(cs)))
print(json.dumps(res, ensure_ascii=False))
