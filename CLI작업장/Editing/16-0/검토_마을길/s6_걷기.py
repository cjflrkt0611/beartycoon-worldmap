"""걷기 검사(읽기만): python -I -X utf8 s6_걷기.py <마을>
모임 자리에서 모든 칸까지 가장 싼 걸음(길·다리·포장 칸 1, 그 밖 걸을 수 있는 땅 25, 이웃 높이차 1칸 넘으면 못 감, 머리 위 2칸 비어야 함)을 구하고,
집 문(또는 문 없는 건물의 입구 틈) 밖 칸마다 그 걸음을 따라가며 길 밖 칸 수·가장 긴 길 밖 구간·문 앞에서 첫 길 칸까지 걸음을 잰다.
결과: s6_<마을>.json, s6_<마을>.npz(ROUTE: 문→모임 걸음 칸, GAP: 길 밖으로 걷는 칸)"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
HERE = Path(__file__).resolve().parent; WS = HERE.parents[2]
VIL = sys.argv[1]
D = np.load(HERE/f's2_{VIL}.npz'); O = json.load(open(HERE/f's2_{VIL}.json', encoding='utf8'))
X0, Z0 = int(D['X0']), int(D['Z0']); P = D['P']; CONN = D['CONN']; WALK = D['WALK'] | P
HN = np.where(P, D['H'], D['SURF']).astype(np.float32)
NZ, NX = P.shape
GATHER = {'로비': [('분수 광장', 3117, 3219, 34), ('나무 둘레 고리', 3067, 3219, 18)],
          '엘프': [('고목 입구 앞', 1021, 2909, 7)],
          '사막': [('사당 북쪽 빈터', 5208, 3117, 11)],
          '바람': [('북 원판', 5063, 1603, 22), ('남 원판', 5063, 1948, 22), ('서 원판', 4855, 1780, 22), ('동 원판', 5308, 1780, 22)]}[VIL]
HOUSES = {'로비': [2, 3, 4, 6, 7, 8, 9, 10, 11, 24], '사막': list(range(50, 61)), '엘프': [35, 36, 37, 38, 39, 40, 41, 42, 49],
          '바람': [91, 92, 94, 95, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 123, 124]}[VIL]
idx = -np.ones((NZ, NX), np.int64); nz_ = np.nonzero(WALK); idx[nz_] = np.arange(len(nz_[0])); N = len(nz_[0])
cost = np.where(P | CONN, 1.0, 25.0).astype(np.float32)
rows, cols, ws = [], [], []
for dz, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
    a = WALK[max(0, -dz):NZ-max(0, dz), max(0, -dx):NX-max(0, dx)]
    b = WALK[max(0, dz):NZ-max(0, -dz) or None, max(0, dx):NX-max(0, -dx) or None]
    ha = HN[max(0, -dz):NZ-max(0, dz), max(0, -dx):NX-max(0, dx)]
    hb = HN[max(0, dz):NZ-max(0, -dz) or None, max(0, dx):NX-max(0, -dx) or None]
    m = a & b & (np.abs(ha-hb) <= 1.01)
    zi, xi = np.nonzero(m); zi = zi+max(0, -dz); xi = xi+max(0, -dx)
    rows.append(idx[zi, xi]); cols.append(idx[zi+dz, xi+dx]); ws.append(cost[zi+dz, xi+dx])
# 길 칸끼리 대각(두 옆 칸 중 하나가 걸을 수 있고 높이차 1 안)도 이음
for dz, dx in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
    zi, xi = np.nonzero(P)
    zn, xn = zi+dz, xi+dx
    ok = (zn >= 0) & (zn < NZ) & (xn >= 0) & (xn < NX); zi, xi, zn, xn = zi[ok], xi[ok], zn[ok], xn[ok]
    ok = P[zn, xn] & (np.abs(HN[zi, xi]-HN[zn, xn]) <= 1.01)
    side = (WALK[zi, xn] & (np.abs(HN[zi, xn]-HN[zi, xi]) <= 1.01)) | (WALK[zn, xi] & (np.abs(HN[zn, xi]-HN[zi, xi]) <= 1.01))
    ok &= side; zi, xi, zn, xn = zi[ok], xi[ok], zn[ok], xn[ok]
    rows.append(idx[zi, xi]); cols.append(idx[zn, xn]); ws.append(np.full(len(zi), 1.4, np.float32))
G = csr_matrix((np.concatenate(ws), (np.concatenate(rows), np.concatenate(cols))), shape=(N, N))
Zg, Xg = np.ogrid[:NZ, :NX]
src = np.zeros((NZ, NX), bool)
for _, gx, gz, r in GATHER: src |= (np.hypot(Xg+X0-gx, Zg+Z0-gz) <= r) & WALK & (P | CONN)
srcs = idx[src]
# 모임 자리에서 거꾸로(무향 아님: 비용이 들어가는 칸 기준이라 뒤집은 그래프)
dist, pred, srcof = dijkstra(G.T.tocsr(), directed=True, indices=srcs, min_only=True, return_predecessors=True)
recs = {}
for line in open(WS/'Editing/15-1/설치기록_목록.txt', encoding='utf8'):
    t = line.split()
    if len(t) >= 8: recs[int(t[0])] = dict(이름=' '.join(t[1:-7]), b=[int(v) for v in t[-6:]])
FACE = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
starts = []   # (건물 번호, 이름, 문/입구 좌표, 밖 칸 z,x)
for dr in O['문목록']:
    x, y, z = dr['문']; dx, dz = FACE[dr['방향']]
    for sg in (1, -1):
        for dd in range(1, 6):     # 처마·현관 지붕 밑이면 지붕 밖 칸까지 문 방향으로 나감
            xo, zo = x+sg*dd*dx-X0, z+sg*dd*dz-Z0
            if not (0 <= xo < NX and 0 <= zo < NZ): break
            if WALK[zo, xo] and abs(HN[zo, xo]-y) <= 1.01:
                starts.append((dr['건물'], [x, y, z], zo, xo)); break
            if abs(HN[zo, xo]-y) <= 1.01 or HN[zo, xo] > y+2: continue
            break
if VIL == '사막' or VIL == '바람':
    ent = json.load(open(WS/f'Editing/16-0/마을길/입구_{VIL}.json', encoding='utf8'))
    for e in ent:
        for fr in e['입구']:
            xo, zo = fr['x']-X0, fr['z']-Z0
            if 0 <= xo < NX and 0 <= zo < NZ and WALK[zo, xo]:
                starts.append((f"{e.get('i')} {e['이름']}", [fr['x'], fr.get('y'), fr['z']], zo, xo))
ROUTE = np.zeros((NZ, NX), bool); GAP = np.zeros((NZ, NX), bool)
per = collections.defaultdict(list)
for bname, door, zo, xo in starts:
    k = idx[zo, xo]
    if not np.isfinite(dist[k]):
        per[bname].append(dict(문=door, 갈수있음=False)); continue
    path = []; c = k
    while c >= 0 and len(path) < 20000:
        path.append(c); c = pred[c]
    zz = nz_[0][path]; xx = nz_[1][path]
    onp = (P | CONN)[zz, xx]
    first = int(np.argmax(onp)) if onp.any() else len(path)
    rest = ~onp[first:]
    runs = []; cur = 0; st = None
    for i, v in enumerate(rest):
        if v:
            if cur == 0: st = i+first
            cur += 1
        else:
            if cur: runs.append((cur, st)); cur = 0
    if cur: runs.append((cur, st))
    lr = max(runs, default=(0, None))
    per[bname].append(dict(문=door, 갈수있음=True, 걸음=len(path), 문앞에서첫길칸=first, 길밖칸=int(rest.sum()), 가장긴길밖=lr[0],
                           길밖자리=None if lr[1] is None else [int(xx[lr[1]]+X0), float(HN[zz[lr[1]], xx[lr[1]]]), int(zz[lr[1]]+Z0)],
                           길밖끝=None if lr[1] is None else [int(xx[lr[1]+lr[0]-1]+X0), float(HN[zz[lr[1]+lr[0]-1], xx[lr[1]+lr[0]-1]]), int(zz[lr[1]+lr[0]-1]+Z0)]))
    ROUTE[zz, xx] = True; GAP[zz[first:][rest], xx[first:][rest]] = True
res = {}
for h in HOUSES:
    nm = f"{h} {recs[h]['이름']}" if h in recs else str(h)
    L_ = [v for k_, vs in per.items() if k_.split(' ')[0] == str(h) for v in vs]
    ok = [v for v in L_ if v['갈수있음']]
    best = min(ok, key=lambda v: (v['가장긴길밖'], v['문앞에서첫길칸'], v['걸음'])) if ok else None
    res[nm] = dict(문입구수=len(L_), 이어진수=len(ok), 가장나은=best)
others = {k_: min([v for v in vs if v['갈수있음']], key=lambda v: (v['가장긴길밖'], v['문앞에서첫길칸']), default=None) for k_, vs in per.items() if k_.split(' ')[0] not in {str(h) for h in HOUSES}}
out = dict(마을=VIL, 집=res, 집밖문=others, 기준='길·다리·포장 칸 비용 1, 그 밖 땅 25. 가장긴길밖 = 문 앞 첫 길 칸 뒤 길을 벗어나 걷는 가장 긴 연속 칸')
json.dump(out, open(HERE/f's6_{VIL}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
np.savez_compressed(HERE/f's6_{VIL}.npz', ROUTE=ROUTE, GAP=GAP)
for k_, v in res.items():
    b = v['가장나은']
    print(k_, v['문입구수'], v['이어진수'], None if b is None else (b['문'], b['문앞에서첫길칸'], b['길밖칸'], b['가장긴길밖'], b['길밖자리'], b['길밖끝']))
