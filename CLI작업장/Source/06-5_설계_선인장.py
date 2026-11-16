"""06-5 설계 ③: 사막 선인장 정리. 잠금(05-0B5 LOCK·WALL(외벽)·LMK(피라미드·아치·화석 등 랜드마크)·TZ(시험 구역)) 밖의 선인장을 모두 걷고
(밑 모래 1칸은 둘레 바닥 재질로), 모래가 주재질(7×7 60%↑, 9×9 55%↑)인 분지·모래언덕·넓은 모래 바닥에 불규칙 간격(무리 + 외톨이)으로 다시 둔다.
높이 1:2:3 ≈ 2:5:3, 옆 칸 공기, 밑 모래·붉은 모래. 월드 쓰기 없음 → Editing/06-5_편집_선인장.npz, QA/06-5_선인장_설계.json
실행: python -I Source/06-5_설계_선인장.py"""
import sys, json, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import REG, AIR
from b41_vol import load_box
ED = WS/'Editing'; QA = WS/'QA'; BK = WS/'백업/06-5'
rng = np.random.default_rng(6503)
J = json.loads((QA/'06-5_선인장_전.json').read_text(encoding='utf8'))
A = np.load(ED/'06-5_전판독_동.npz'); NM = json.loads((ED/'06-5_전이름_동.json').read_text(encoding='utf8'))
WX0, WZ0 = int(A['창'][0]), int(A['창'][1])
bl = np.array(NM['블록']); g = A['g'].astype(np.int32); GN = bl[A['gid']]; CN = bl[A['cov']]; top = A['top'].astype(np.int32); fl = A['fl'].astype(np.int32)
D5 = np.load(ED/'05-0B5_설계.npz'); X5, Z5 = 1456, 1968
def m5(k):
    a = D5[k]; out = np.zeros(g.shape, bool)
    zA, zB = max(WZ0, Z5), min(WZ0+g.shape[0], Z5+a.shape[0]); xA, xB = max(WX0, X5), min(WX0+g.shape[1], X5+a.shape[1])
    out[zA-WZ0:zB-WZ0, xA-WX0:xB-WX0] = a[zA-Z5:zB-Z5, xA-X5:xB-X5]
    return out
LOCKS = dict(잠금=m5('LOCK'), 외벽=m5('WALL'), 랜드마크=m5('LMK'), 시험구역=m5('TZ'))
ART_KW = ('brick', 'polished', 'smooth_stone', 'stairs', 'slab', 'chiseled', 'tiles', 'cut_', '_wall', 'dirt_path', 'planks', 'fence', 'glass', 'pillar', 'lantern', 'torch')
artn = [n for n in set(bl.tolist()) if any(k in n for k in ART_KW)]
ART = nd.binary_dilation(np.isin(GN, artn) | np.isin(bl[A['tid']], artn), iterations=3)
# 걷기 잠금(지시: 외벽·피라미드·아치·화석·진입로·시험 구역 블록) = 외벽 + 랜드마크 + 시험 구역 + 인공 블록(길·진입로·구조물) 3칸
# 05-0B5 랜드마크 중 '사막 북서 진입로'(X4146–4564 Z2696–3064 의 모래·사암 칸 전부를 넓게 잠근 것)는 길 블록만 지키고 그 둘레 선인장은 정리한다
HH_, WW_ = g.shape
ZZ_, XX_ = np.mgrid[0:HH_, 0:WW_]
ENTBOX = (XX_+WX0 >= 4146) & (XX_+WX0 <= 4564) & (ZZ_+WZ0 >= 2696) & (ZZ_+WZ0 <= 3064)
other_lmk = LOCKS['랜드마크'] & ~ENTBOX
LK = LOCKS['외벽'] | other_lmk | LOCKS['시험구역'] | ART
BASIN = m5('BASIN')
# 새로 둘 자리는 05-0B5 잠금 전부(물가 12칸 등) + 2칸 밖
LKd = nd.binary_dilation(LK | LOCKS['잠금'], iterations=2)
sand = np.isin(GN, ['sand', 'red_sand'])
s7 = nd.uniform_filter(sand.astype(float), 7); s9 = nd.uniform_filter(sand.astype(float), 9)
water = fl > g
REGION_X = (4054, 5875); REGION_Z = (2658, 4067)
E = []    # (x, y, z, 새 상태, 옛 상태)
def S(n, **p): return REG.get(n, **p)
CAC = S('cactus', age='0')
# ---------------------------------------------------------------- 걷기
rem = dict(걷음=0, 잠금이라둠=0, 밑바꿈={}, 칸=0)
kept = []
for c in J['기둥']:
    x, z, y, h = c['x'], c['z'], c['y'], c['높이']
    iz, ix = z-WZ0, x-WX0
    if LK[iz, ix]:
        rem['잠금이라둠'] += 1; kept.append((x, z)); continue
    V = load_box(x, z, x+1, z+1, y-1, y+h+1, src=BK)
    for k in range(h):
        E.append((x, y+k, z, AIR, int(V[1+k, 0, 0]))); rem['칸'] += 1
    # 꽃 등 위 칸
    if REG.names[V[h+1, 0, 0]] not in ('air', 'cave_air'):
        E.append((x, y+h, z, AIR, int(V[h+1, 0, 0])))
    # 밑 모래 → 둘레 바닥 재질(7×7 에서 모래 아닌 지면 중 가장 많은 것). 모래가 주재질이면 그대로
    below = REG.names[V[0, 0, 0]]
    if below in ('sand', 'red_sand') and s7[iz, ix] < (0.25 if (ENTBOX[iz, ix] and LOCKS['랜드마크'][iz, ix]) else 0.6):
        w = GN[iz-3:iz+4, ix-3:ix+4].ravel()
        w = [n for n in w if n not in ('sand', 'red_sand', 'cactus')]
        if w:
            vals, cnt = np.unique(w, return_counts=True); mat = str(vals[np.argmax(cnt)])
            st = S(mat, snowy='false') if mat in ('grass_block', 'podzol', 'mycelium') else S(mat)
            E.append((x, y-1, z, st, int(V[0, 0, 0])))
            rem['밑바꿈'][mat] = rem['밑바꿈'].get(mat, 0)+1
            # 둘레 판독 갱신(새 자리 고를 때 모래로 안 보이게)
            GN[iz, ix] = mat; sand[iz, ix] = False
    rem['걷음'] += 1
s7 = nd.uniform_filter(sand.astype(float), 7); s9 = nd.uniform_filter(sand.astype(float), 9)
# ---------------------------------------------------------------- 자리 후보
H, W = g.shape
ZZ, XX = np.mgrid[0:H, 0:W]
inreg = (XX+WX0 >= REGION_X[0]) & (XX+WX0 <= REGION_X[1]) & (ZZ+WZ0 >= REGION_Z[0]) & (ZZ+WZ0 <= REGION_Z[1])
gx = np.abs(np.diff(g, axis=1, prepend=g[:, :1])); gz = np.abs(np.diff(g, axis=0, prepend=g[:1]))
flat = nd.maximum_filter(np.maximum(gx, gz), 3) <= 1
freecov = np.isin(CN, ['air', 'short_grass', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'cave_air'])
nb_low = np.ones_like(sand)
for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
    gn = np.roll(np.roll(g, dz, 0), dx, 1); cn = np.roll(np.roll(freecov, dz, 0), dx, 1); tn = np.roll(np.roll(top, dz, 0), dx, 1)
    nb_low &= (gn <= g) & cn & (tn <= g+1)
noW = nd.binary_dilation(water, iterations=3)
cand = inreg & sand & (s7 >= 0.6) & (s9 >= 0.55) & flat & freecov & nb_low & ~LKd & ~noW & (top <= g+1)
OUT = dict(걷기=rem, 후보칸=int(cand.sum()), 후보_분지=int((cand & BASIN).sum()))
print('후보', OUT['후보칸'], '분지', OUT['후보_분지'])
cz_, cx_ = np.nonzero(cand)
CP = np.stack([cx_+WX0, cz_+WZ0], 1)
ctree = cKDTree(CP)
# ---------------------------------------------------------------- 배치: 무리 중심(서로 30↑, 굽은 분포) + 무리 2–7 + 외톨이
TARGET = int(rng.integers(215, 246))
placed = [tuple(p) for p in kept]
def ok_at(p, mind=3.0):
    if not placed: return True
    d, _ = cKDTree(np.array(placed, float)).query(p)
    return d >= mind
order = rng.permutation(len(CP))
centers = []
for i in order:
    p = CP[i]
    if all(math.hypot(p[0]-q[0], p[1]-q[1]) >= 34 for q in centers): centers.append(p)
    if len(centers) >= 60: break
rng.shuffle(centers)
new = []
ci = 0
while len(new) < TARGET*0.72 and ci < len(centers):
    c = centers[ci]; ci += 1
    n = int(rng.choice([2, 2, 3, 3, 3, 4, 4, 5, 6, 7]))
    rad = rng.uniform(5, 9)+2.5*math.sqrt(n)
    idx = ctree.query_ball_point(c, rad)
    rng.shuffle(idx)
    got = 0
    for j in idx:
        p = tuple(CP[j])
        if ok_at(p, 3.0+10.0*rng.random()**1.6):
            placed.append(p); new.append(p); got += 1
            if got >= n: break
# 외톨이: 기존 것에서 8–20칸
tries = 0
while len(new) < TARGET and tries < 20000:
    tries += 1
    j = int(rng.integers(len(CP))); p = tuple(CP[j])
    d, _ = cKDTree(np.array(placed, float)).query(p)
    want = rng.uniform(6, 20)
    if abs(d-want) < 0.8 and d >= 6: placed.append(p); new.append(p)
# 최근접 20 넘는 것(먼 외톨이) 정리: 20 안에 짝이 없으면 뺌
arr = np.array(new, float)
tr = cKDTree(np.array(placed, float))
dd, _ = tr.query(arr, k=2)
keepm = dd[:, 1] <= 20
new = [p for p, k in zip(new, keepm) if k]
# 높이 1:2:3 ≈ 2:5:3
hs = rng.choice([1, 2, 3], size=len(new), p=[0.2, 0.5, 0.3])
cells = []
# 먼저 자리 검사만 해서 통과한 것 중 최근접 20 넘는 외톨이를 뺀다
okp = []
for (x, z), h in zip(new, hs):
    iz, ix = z-WZ0, x-WX0
    y0 = int(g[iz, ix])+1
    V = load_box(x-1, z-1, x+2, z+2, y0-1, y0+h+1, src=BK)
    nm = REG.names
    if nm[V[0, 1, 1]] not in ('sand', 'red_sand'): continue
    bad = False
    for k in range(h+1):
        for dz, dx in ((0, 0), (0, 1), (0, -1), (1, 0), (-1, 0)):
            n_ = nm[V[1+k, 1+dz, 1+dx]]
            if n_ in ('air', 'cave_air', 'short_grass', 'dead_bush', 'short_dry_grass', 'tall_dry_grass'): continue
            if (dz, dx) == (0, 0) and k == h: continue
            bad = True
    if not bad: okp.append(((x, z), h))
for _ in range(3):
    pts_ = np.array([p for p, _ in okp]+[p for p in kept], float)
    dd_, _ = cKDTree(pts_).query(pts_, k=2)
    okp = [q for q, d_ in zip(okp, dd_[:len(okp), 1]) if d_ <= 20]
new = [p for p, _ in okp]; hs = [h for _, h in okp]
for (x, z), h in zip(new, hs):
    iz, ix = z-WZ0, x-WX0
    y0 = int(g[iz, ix])+1
    V = load_box(x-1, z-1, x+2, z+2, y0-1, y0+h+1, src=BK)
    nm = REG.names
    if nm[V[0, 1, 1]] not in ('sand', 'red_sand'): continue
    bad = False
    for k in range(h+1):
        for dz, dx in ((0, 0), (0, 1), (0, -1), (1, 0), (-1, 0)):
            n_ = nm[V[1+k, 1+dz, 1+dx]]
            if n_ in ('air', 'cave_air'): continue
            if n_ in ('short_grass', 'dead_bush', 'short_dry_grass', 'tall_dry_grass'): continue
            if (dz, dx) == (0, 0) and k == h: continue
            bad = True
    if bad: continue
    # 옆·자리 풀 걷기, 선인장
    for k in range(h+1):
        for dz, dx in ((0, 0), (0, 1), (0, -1), (1, 0), (-1, 0)):
            n_ = nm[V[1+k, 1+dz, 1+dx]]
            if n_ not in ('air', 'cave_air') and ((dz, dx) != (0, 0) or k < h):
                E.append((x+dx, y0+k, z+dz, AIR, int(V[1+k, 1+dz, 1+dx])))
    for k in range(h): E.append((x, y0+k, z, CAC, int(V[1+k, 1, 1])))
    cells.append(dict(x=int(x), z=int(z), y=y0, 높이=int(h), 분지=bool(BASIN[iz, ix])))
# 같은 칸 여러 편집 → 마지막 것(선인장이 공기를 이김)
ED_ = {}
for (x, y, z, s, o) in E:
    k = (x, y, z)
    if k in ED_ and ED_[k][0] == CAC: continue
    ED_[k] = (s, ED_[k][1] if k in ED_ else o)
e = np.array([(k[0], k[1], k[2], v[0]) for k, v in ED_.items()], np.int32); old = np.array([v[1] for v in ED_.values()], np.int32)
keep = e[:, 3] != old
e, old = e[keep], old[keep]
np.savez_compressed(ED/'06-5_편집_선인장.npz', e=e, old=old, tag=np.zeros(len(e), np.uint8), keys=np.array(REG.keys, dtype=object), box=np.array([4000, 2600, 5920, 4120, 0, 0]))
# 검수(설계): 최근접 분포, 5칸 봉우리, 높이
allp = np.array([(c['x'], c['z']) for c in cells]+[p for p in kept], float)
tr = cKDTree(allp); dd, _ = tr.query(allp, k=2); nn = dd[:, 1]
hist = {}
for v in nn: k = int(round(v)); hist[k] = hist.get(k, 0)+1
five = 0
for i, p in enumerate(allp):
    for j in tr.query_ball_point(p, 7.1):
        if j != i and (abs(allp[j, 0]-p[0]), abs(allp[j, 1]-p[1])) in ((5, 0), (0, 5), (5, 5)): five += 1; break
OUT.update(새선인장=len(cells), 남긴선인장_잠금=len(kept), 전체=len(cells)+len(kept), 높이={int(k): int((np.array([c['높이'] for c in cells]) == k).sum()) for k in (1, 2, 3)},
           분지안=sum(c['분지'] for c in cells), 최근접분포=dict(sorted(hist.items())), 최근접_최소최대=[round(float(nn.min()), 1), round(float(nn.max()), 1)],
           최근접_가장많은값비율=round(max(hist.values())/len(nn), 3), 정확히5칸이웃있음=five, 편집칸=int(len(e)), 새자리=cells, 무리중심수=ci)
(QA/'06-5_선인장_설계.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=int), encoding='utf8')
print({k: v for k, v in OUT.items() if k != '새자리'})
