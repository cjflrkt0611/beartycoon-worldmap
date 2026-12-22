"""22-8 7번: 길 조명 간격(읽기만). 맵 전체의 등·횃불을 읽어 건물 상자 밖 + 길 칸 6칸 안 것만 '길 조명'으로 보고, 지역별 가장 가까운 등까지 거리."""
import sys, json, collections; from pathlib import Path; from concurrent.futures import ProcessPoolExecutor
WS = Path(__file__).resolve().parents[2]
for p in ('Source', 'Editing/22-0'): sys.path.insert(0, str(WS/p))
import numpy as np, b31_io as io, b94_lib as L, 건물대조 as G
from scipy.spatial import cKDTree; from scipy.sparse.csgraph import connected_components
def is_l(n): return ('lantern' in n or n.endswith('torch')) and 'redstone' not in n and n != 'sea_lantern' or n == 'end_rod' or n.endswith('campfire')
def one(fn):
    raw = fn.read_bytes(); rx, rz = map(int, fn.name.split('.')[1:3]); Lt = []; Pt = []
    for i in range(1024):
        pl = io.payload(raw, i)
        if pl is None or not any(t in pl for t in (b'lantern', b'torch', b'dirt_path', b'end_rod', b'campfire')): continue
        v = io.chunk_volume(io.parse(pl)[1]); nm = io.REG.names; cx, cz = (rx*32+i % 32)*16, (rz*32+i//32)*16
        a = np.array([is_l(n) for n in nm]); b = np.array([n == 'dirt_path' for n in nm])
        Lt += [(int(cx+x), int(y-64), int(cz+z), nm[v[y, z, x]]) for y, z, x in np.argwhere(a[v])]; Pt += [(int(cx+x), int(y-64), int(cz+z)) for y, z, x in np.argwhere(b[v])]
    return Lt, Pt
if __name__ == '__main__':
    with ProcessPoolExecutor(6) as ex: R = list(ex.map(one, sorted(Path(L.AR).glob('r.*.mca'))))
    A = [l for r in R for l in r[0]]; P = np.array([p for r in R for p in r[1]]); X = np.array([a[:3] for a in A]); print('등', len(A), '길 칸', len(P))
    ins = np.zeros(len(X), bool)
    for d in G.log_entries():
        b = d['box']
        if d['label'] == '레아루카리아' or d['label'] == '오아시스 호수': continue
        ins |= (X[:, 0] >= b['x1']) & (X[:, 0] <= b['x2']) & (X[:, 2] >= b['z1']) & (X[:, 2] <= b['z2'])
    dp = cKDTree(P[:, [0, 2]]).query(X[:, [0, 2]])[0]; road = ~ins & (dp <= 6); Q = X[road]; nm = [A[i][3] for i in np.nonzero(road)[0]]; print('길 조명', len(Q), '건물 안', ins.sum(), '그 밖', (~ins & (dp > 6)).sum())
    # 같은 등기둥(2.5칸 안)은 하나로
    t = cKDTree(Q); pr = t.sparse_distance_matrix(t, 2.5).tocsr(); n, lb = connected_components(pr, directed=False); C = np.array([Q[lb == i].mean(0) for i in range(n)])
    t = cKDTree(C[:, [0, 2]]); near = t.query(C[:, [0, 2]], k=2)[0][:, 1]; n2, reg = connected_components(t.sparse_distance_matrix(t, 90).tocsr(), directed=False)
    pt = cKDTree(P[:, [0, 2]]); out = []
    for g in range(n2):
        m = reg == g
        if m.sum() < 4: continue
        c = C[m]; q = near[m]; lo, hi = c.min(0), c.max(0); pm = ((P[:, 0] > lo[0]-10) & (P[:, 0] < hi[0]+10) & (P[:, 2] > lo[2]-10) & (P[:, 2] < hi[2]+10)).sum()
        k = collections.Counter(nm[j] for j in range(len(Q)) if m[lb[j]]).most_common(3)
        w = c[np.argmin(q)]; out.append(dict(가운데=[int(v) for v in c.mean(0)], 범위=[int(lo[0]), int(hi[0]), int(lo[2]), int(hi[2])], 등자리=int(m.sum()), 가까운등_중앙=round(float(np.median(q)), 1), 간격6안=int((q < 6).sum()), 간격10안=int((q < 10).sum()), 길칸=int(pm), 갈래=k, 가장촘촘=[int(v) for v in w]))
    out.sort(key=lambda o: -o['등자리']); json.dump(out, open(WS/'QA/22-8/길조명.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    for o in out: print(json.dumps(o, ensure_ascii=False))
