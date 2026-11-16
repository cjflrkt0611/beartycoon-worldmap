"""06-5 선인장 조사(읽기만): X4054–5875 Z2658–4067(+여유) 선인장 기둥 — 밑 블록, 높이, 둘레 7×7 모래 비율, 옆 칸, 최근접 거리, 같은 간격 무리.
실행: python -I Source/06-5_선인장조사.py 전|후   (전 = 백업/06-5, 후 = 작업장 월드) → QA/06-5_선인장_{전|후}.json, Editing/06-5_선인장_{전|후}.npy"""
import sys, json, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import REG, AIR, payload, parse, chunk_volume
tag = sys.argv[1]
SRC = WS/'백업/06-5' if tag == '전' else WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
X0, Z0, X1, Z1 = 4000, 2600, 5920, 4120
cols = []   # (x, z, ybase, h, below, side_bad, side_sand)
for rx in range(X0//512, (X1-1)//512+1):
    for rz in range(Z0//512, (Z1-1)//512+1):
        p = SRC/f'r.{rx}.{rz}.mca'
        if not p.exists(): continue
        raw = p.read_bytes()
        for i in range(1024):
            pl = payload(raw, i)
            if pl is None: continue
            cx, cz = rx*32+i % 32, rz*32+i//32
            if not (X0 <= cx*16+15 and cx*16 < X1 and Z0 <= cz*16+15 and cz*16 < Z1): continue
            _, root = parse(pl)
            v = chunk_volume(root)
            nm = REG.names
            cac = np.array([n == 'cactus' for n in nm])
            if not cac[v].any(): continue
            m = cac[v]
            yy, zz, xx = np.nonzero(m)
            for (lz, lx) in set(zip(zz.tolist(), xx.tolist())):
                ys = np.nonzero(m[:, lz, lx])[0]
                # 기둥별(연속 구간)
                segs = np.split(ys, np.nonzero(np.diff(ys) != 1)[0]+1)
                for s in segs:
                    yb = int(s[0]); h = len(s)
                    below = nm[v[yb-1, lz, lx]]
                    cols.append([cx*16+lx, cz*16+lz, yb-64, h, below, cx, cz])
print('기둥', len(cols))
# 옆 칸 검사는 월드 좌표로 다시(청크 경계 넘어감) — 작은 이웃 상자 읽기
from b41_vol import load_box
side = []
for c in cols:
    x, z, yb, h = c[0], c[2-1+1-1+1], c[2], c[3]
for c in cols:
    x, z, yb, h = c[0], c[1], c[2], c[3]
    V = load_box(x-1, z-1, x+2, z+2, yb-1, yb+h, src=SRC)
    nm = REG.names
    bad = []; sand_side = 0
    for k in range(h):
        for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            n_ = nm[V[1+k, 1+dz, 1+dx]]
            if n_ not in ('air', 'cave_air', 'void_air'): bad.append(n_)
            if n_ in ('sand', 'red_sand'): sand_side += 1
    c += [bad, sand_side]
# 2D 둘레 재질
A = np.load(WS/'Editing/06-5_전판독_동.npz' if tag == '전' else WS/'Editing/06-5_후판독_동.npz'); NM = json.loads((WS/f'Editing/06-5_{"전" if tag == "전" else "후"}이름_동.json').read_text(encoding='utf8'))
WX0, WZ0 = int(A['창'][0]), int(A['창'][1])
bl = np.array(NM['블록']); GN = bl[A['gid']]
sand = np.isin(GN, ['sand', 'red_sand'])
out = []
for c in cols:
    x, z = c[0], c[1]
    w = sand[z-3-WZ0:z+4-WZ0, x-3-WX0:x+4-WX0]
    out.append(dict(x=x, z=z, y=c[2], 높이=c[3], 밑=c[4], 옆고체=c[7], 옆모래=c[8], 모래7=round(float(w.mean()), 3)))
P = np.array([[o['x'], o['z']] for o in out], float)
if len(P) > 1:
    tr = cKDTree(P); d, idx = tr.query(P, k=2); nn = d[:, 1]
    for o, v in zip(out, nn): o['최근접'] = round(float(v), 2)
else: nn = np.array([])
S = dict(기둥=len(out), 모래섬위_모래7_25미만=sum(o['모래7'] < 0.25 for o in out), 모래주재질_60이상=sum(o['모래7'] >= 0.6 for o in out),
         밑블록={}, 높이분포={}, 옆고체있음=sum(1 for o in out if o['옆고체']), 최근접분포={})
for o in out:
    S['밑블록'][o['밑']] = S['밑블록'].get(o['밑'], 0)+1; S['높이분포'][o['높이']] = S['높이분포'].get(o['높이'], 0)+1
for v in nn:
    k = int(round(v)); k = k if k <= 25 else 26
    S['최근접분포'][k] = S['최근접분포'].get(k, 0)+1
S['최근접분포'] = dict(sorted(S['최근접분포'].items()))
# 정확히 5칸 간격(가로·세로 5 또는 대각 (5,5)) 이웃을 가진 기둥 수
pairs5 = 0; has5 = set()
for i, (x, z) in enumerate(P):
    for j in tr.query_ball_point((x, z), 7.1) if len(P) > 1 else []:
        if j == i: continue
        dx, dz = abs(P[j, 0]-x), abs(P[j, 1]-z)
        if (dx, dz) in ((5, 0), (0, 5), (5, 5)): has5.add(i)
S['5칸간격이웃있음'] = len(has5)
lab_ = list(range(len(P)))
def find(a):
    while lab_[a] != a: lab_[a] = lab_[lab_[a]]; a = lab_[a]
    return a
for i in has5:
    for j in tr.query_ball_point(P[i], 7.1):
        dx, dz = abs(P[j, 0]-P[i, 0]), abs(P[j, 1]-P[i, 1])
        if (dx, dz) in ((5, 0), (0, 5), (5, 5)): lab_[find(i)] = find(j)
grp = {}
for i in has5: grp.setdefault(find(i), []).append(i)
S['5칸간격무리'] = sorted([len(v) for v in grp.values()], reverse=True)
(WS/f'QA/06-5_선인장_{tag}.json').write_text(json.dumps(dict(요약=S, 기둥=out), ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(S, ensure_ascii=False))
