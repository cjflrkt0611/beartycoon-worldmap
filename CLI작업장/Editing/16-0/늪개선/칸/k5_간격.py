"""B 밑동 간격 검사(읽기만): 무리마다 같은 볼록 껍질 안 무작위 점과 R 비교(가장자리 치우침 보정)."""
import json, math, collections
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree, ConvexHull, Delaunay
HERE = Path(__file__).resolve().parent
P = json.load(open(HERE/'늪숲_그루.json', encoding='utf8'))
XY = np.array([[p['x'], p['z']] for p in P], float)
par = list(range(len(XY)))
def f(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
for a, b in cKDTree(XY).query_pairs(12): par[f(a)] = f(b)
grp = collections.defaultdict(list)
for i in range(len(XY)): grp[f(i)].append(i)
rng = np.random.default_rng(0); out = []
def R(pp, ar):
    d, _ = cKDTree(pp).query(pp, 2); return d[:, 1].mean()/(0.5/math.sqrt(len(pp)/ar))
for g in grp.values():
    if len(g) < 8: continue
    pp = XY[g]; h = ConvexHull(pp); ar = h.volume; tri = Delaunay(pp[h.vertices])
    lo, hi = pp.min(0), pp.max(0); sims = []
    for _ in range(40):
        q = []
        while len(q) < len(pp):
            c = rng.uniform(lo, hi, (200, 2)); q += list(c[tri.find_simplex(c) >= 0])
        sims.append(R(np.array(q[:len(pp)]), ar))
    out.append((len(g), round(R(pp, ar), 2), round(float(np.mean(sims)), 2), round(R(pp, ar)/float(np.mean(sims)), 2)))
rat = [o[3] for o in out]
print('무리', len(out), '실제/무작위 R 비 중앙', np.median(rat), '범위', min(rat), max(rat))
print(sorted(out)[-8:])
json.dump(dict(무리=len(out), R비_중앙=float(np.median(rat)), R비_최소=min(rat), R비_최대=max(rat), 무리별=out), open(HERE/'늪숲_간격.json', 'w', encoding='utf8'), ensure_ascii=False)
# 같은 간격 곧은 줄: 4그루 이상이 한 줄로 같은 간격(±1칸, 간격 3–12)
tr = cKDTree(XY); S = set(map(tuple, XY.astype(int).tolist())); rows = 0
for i, p in enumerate(XY):
    for j in tr.query_ball_point(p, 12):
        if j <= i: continue
        dv = XY[j]-p
        if np.hypot(*dv) < 3: continue
        q3 = XY[j]+dv; q4 = q3+dv
        if tr.query_ball_point(q3, 1.0) and tr.query_ball_point(q4, 1.0): rows += 1
print('같은 간격 곧은 줄(4그루↑)', rows)
d = json.load(open(HERE/'늪숲_간격.json', encoding='utf8')); d['같은간격곧은줄4그루'] = rows
json.dump(d, open(HERE/'늪숲_간격.json', 'w', encoding='utf8'), ensure_ascii=False)
