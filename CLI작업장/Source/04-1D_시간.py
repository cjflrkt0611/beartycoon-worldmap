"""04-1D 시간표: 04-1C_시간.py 와 같은 규칙(열 단위 걷기 그래프: 8방, 오름 ≤1, 내림 ≤3, 동굴은 3D 결과 연결)에
04-1C·04-1D 상자(활 모양 자리 + 새 C 다리 + 옛 C 다리 자리)를 저장된 월드에서 다시 읽어 덮는다. 걷기 4.3, 달리기 5.6 블록/초.
0018(05-0A2) 리전 9개는 작업장 월드에서 읽지 않는다: r.8.3 열은 백업/05-0시험/r.8.3.mca(04-1B 뒤·05-0A 전 사본)에서 읽음(지면 덮개만 다르고 걷기 높이는 같음).
출력: QA/04-1D_시간.json. 실행: python -I Source/04-1D_시간.py"""
import sys, json, math
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
import b41_vol
SKIP = {'r.1.4.mca', 'r.2.4.mca', 'r.3.4.mca', 'r.3.5.mca', 'r.7.2.mca', 'r.7.3.mca', 'r.8.3.mca', 'r.9.5.mca', 'r.10.5.mca'}
_raw0 = b41_vol.raw_of
def _guard(d, rn):
    if rn in SKIP and Path(d).resolve() == REGION.resolve(): raise SystemExit(f'금지 리전 {rn} 을 작업장 월드에서 읽으려 함 — 중단')
    return _raw0(d, rn)
b41_vol.raw_of = _guard
ALT = WS/'백업/05-0시험'
ED = WS/'Editing'; QA = WS/'QA'
OX, OZ, N = 4104, 1054, 1792
WALK, RUN = 4.3, 5.6
D = np.load(ED/'04-1A_판독.npz')
g = D['ws_g'].astype(np.int32).copy(); fl = D['ws_fl'].astype(np.int32).copy()
boxes = []
for p_ in ['E1', 'E3', 'E4', '동굴1', '동굴2', '다리5', '다리3', '다리6', 'C다리']:
    Z = np.load(ED/f'04-1B_편집_{p_}.npz', allow_pickle=True); boxes.append((list(map(int, Z['box'])), np.unique(Z['e'][:, [0, 2]], axis=0)))
for nm in ('04-1C', '04-1D'):
    Z = np.load(ED/f'{nm}_편집_C다리.npz', allow_pickle=True)
    bx = list(map(int, Z['box']))
    gz_, gx_ = np.mgrid[bx[1]:bx[3], bx[0]:bx[2]]
    boxes.append((bx, np.stack([gx_.ravel(), gz_.ravel()], 1)))     # 04-1C·04-1D 상자는 열 전부
for (x0, z0, x1, z1, y0, y1), cols in boxes:
    V = b41_vol.load_box(x0, z0, x1, z1, y0, y1, src=ALT, fallback=REGION) if x0 < 4608 else b41_vol.load_box(x0, z0, x1, z1, y0, y1, src=REGION, fallback=None)
    P = props()
    sol = (P['solid'][V] & ~P['plant'][V]) | P['water'][V]
    top = V.shape[0]-1-np.argmax(sol[::-1], axis=0)+y0
    for (x, z) in cols:
        zi, xi = z-OZ, x-OX
        if not (0 <= zi < N and 0 <= xi < N): continue
        t = int(top[z-z0, x-x0]); c = V[:, z-z0, x-x0]
        if not sol[:, z-z0, x-x0].any(): continue
        if P['water'][c[t-y0]]:
            fl[zi, xi] = t; col = P['solid'][c] & ~P['plant'][c]
            g[zi, xi] = int(np.nonzero(col)[0].max()+y0) if col.any() else t-3
        else:
            g[zi, xi] = t
            if fl[zi, xi] > g[zi, xi]: fl[zi, xi] = g[zi, xi]
def L(x, z): return (z-OZ)*N+(x-OX)
H, W = g.shape
idx = np.arange(H*W).reshape(H, W)
rows, cols_, data = [], [], []
water = fl > g
for dz, dx in ((0, 1), (1, 0), (1, 1), (1, -1), (0, -1), (-1, 0), (-1, -1), (-1, 1)):
    zs = slice(max(0, -dz), H-max(0, dz)); xs = slice(max(0, -dx), W-max(0, dx))
    zt = slice(max(0, dz), H+min(0, dz)); xt = slice(max(0, dx), W+min(0, dx))
    dh = g[zt, xt]-g[zs, xs]
    ok = (dh <= 1) & (dh >= -3)
    sp = np.where(water[zs, xs] | water[zt, xt], 2.0, WALK)
    rows.append(idx[zs, xs][ok]); cols_.append(idx[zt, xt][ok]); data.append((np.hypot(dz, dx)/sp)[ok])
C1 = json.loads((QA/'04-1B_동굴1_검사_저장후.json').read_text(encoding='utf8'))
C2 = json.loads((QA/'04-1B_동굴2_검사_저장후.json').read_text(encoding='utf8'))
M1 = json.loads((ED/'04-1B_동굴1_meta.json').read_text(encoding='utf8')); M2 = json.loads((ED/'04-1B_동굴2_meta.json').read_text(encoding='utf8'))
links = [((M1['mouth'][0]-4, M1['mouth'][2]), (M1['summit_goal'][0], M1['summit_goal'][2]+1), C1['시간']['걷기']['정상'], C1['하강_달리기'].get('입구', 30)*RUN/WALK),
         ((M2['mouth'][0], M2['mouth'][2]), (M2['summit_goal'][0]+1, M2['summit_goal'][2]), C2['시간']['걷기']['정상'], C2['하강_달리기'].get('입구', 30)*RUN/WALK)]
for (a, b_, up_s, dn) in links:
    rows += [np.array([L(*a)]), np.array([L(*b_)])]; cols_ += [np.array([L(*b_)]), np.array([L(*a)])]; data += [np.array([up_s]), np.array([dn])]
G = csr_matrix((np.concatenate(data), (np.concatenate(rows), np.concatenate(cols_))), shape=(H*W, H*W))
PTS = {'고원①정상': (4460, 1951), '고원②정상': (5426, 2204), '사원': (5039, 1749), 'NW중심': (4699, 1491), '중앙중심': (5045, 1791), 'R12끝(서쪽 저지)': (4303, 1977)}
keys = list(PTS); si = [L(*PTS[k]) for k in keys]
dist, pred = dijkstra(G, indices=si, return_predecessors=True)
def path(a, b_):
    p = []; v = si[b_]
    while v >= 0:
        p.append(v)
        if v == si[a]: break
        v = pred[a, v]
    return p[::-1]
T = {}; paths = {}
for ka, kb in [('고원①정상', '사원'), ('고원①정상', '중앙중심'), ('고원②정상', '사원'), ('고원①정상', 'NW중심'), ('R12끝(서쪽 저지)', '고원①정상'), ('고원①정상', '고원②정상')]:
    a, b_ = keys.index(ka), keys.index(kb)
    d = dist[a, si[b_]]
    if not np.isfinite(d): T[f'{ka} → {kb}'] = None; continue
    p = path(a, b_); zz, xx = np.divmod(np.array(p), N)
    paths[f'{ka}__{kb}'] = np.stack([xx+OX, zz+OZ, g[zz, xx]], 1)
    T[f'{ka} → {kb}'] = dict(걷기초=round(float(d), 1), 달리기초=round(float(d)*WALK/RUN, 1), 수평길이=int(np.hypot(np.diff(zz), np.diff(xx)).sum()))
M = json.loads((ED/'04-1D_다리_meta.json').read_text(encoding='utf8'))
_lo = M['XA']+int(np.argmin(M['tops']))
POI = {'C다리 서끝': (M['XA'], M['ZC']), 'C다리 가장 낮은 점': (_lo, M['ZC']), 'C다리 동끝': (M['XB'], M['ZC']), '사원': (5039, 1749), '광장': (5039, 1864),
       'W 위성 부지': (4489, 1944), '서쪽 주거 부지': (4919, 1784), '동굴① 균열': (4420, 1958)}
gaps = {}
for kk in ('고원①정상__사원',):
    pth = paths.get(kk)
    if pth is None: continue
    seg = np.r_[0, np.cumsum(np.hypot(np.diff(pth[:, 0]), np.diff(pth[:, 1])))]; tt = seg/RUN
    hit = []
    for nm_, (x, z) in POI.items():
        d2 = np.hypot(pth[:, 0]-x, pth[:, 1]-z)
        if d2.min() <= 12: hit.append((round(float(tt[int(np.argmin(d2))]), 1), nm_))
    hit.sort(); marks = [0.0]+[h[0] for h in hit]+[round(float(tt[-1]), 1)]
    on_c = [i for i in range(len(pth)) if bx[0] <= pth[i, 0] < bx[2] and bx[1] <= pth[i, 1] < bx[3]]
    gaps[kk] = dict(볼거리=hit, 최대간격_달리기초=round(float(np.max(np.diff(marks))), 1), C다리상자통과=bool(on_c),
                    C다리구간_점=[pth[on_c[0]].tolist(), pth[on_c[-1]].tolist()] if on_c else None)
R = dict(시간=T, 볼거리간격=gaps, 이전_04_1B=json.loads((QA/'04-1B_시간.json').read_text(encoding='utf8'))['시간'], 이전_04_1C=json.loads((QA/'04-1C_시간.json').read_text(encoding='utf8'))['시간'],
         r83_읽은곳='백업/05-0시험/r.8.3.mca')
(QA/'04-1D_시간.json').write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding='utf8')
for k, v in T.items(): print(k, v)
print(gaps)
