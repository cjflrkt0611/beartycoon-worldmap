"""22-8 7번(2판): 마을별 바깥 등(하늘 트임 또는 지면 +1~8, 건물 벽에서 3칸 넘게 떨어짐) 간격. 길 재료와 상관없이 잰다. 읽기만."""
import sys, json, collections; from pathlib import Path; from concurrent.futures import ProcessPoolExecutor
WS = Path(__file__).resolve().parents[2]
for p in ('Source', 'Editing/22-0', 'Editing/22-8'): sys.path.insert(0, str(WS/p))
import numpy as np, b94_lib as L, 건물대조 as G; from 길조명 import one
from scipy.spatial import cKDTree; from scipy.sparse.csgraph import connected_components
VIL = {'로비': [*range(2, 12), 20, 25], '스팀': [21, 22, 23, 24, 26, *range(120, 145)], '엘프': [*range(30, 38), 44], '사막': [*range(45, 56)], '화산': [*range(67, 86)], '바람': [*range(86, 120)], '바다_어촌': [145, 146, 147], '바다_오두막': [*range(149, 156)], '도적': [*range(56, 67), *range(156, 162)]}
if __name__ == '__main__':
    with ProcessPoolExecutor(6) as ex: R = list(ex.map(one, sorted(Path(L.AR).glob('r.*.mca'))))
    A = [l for r in R for l in r[0]]; X = np.array([a[:3] for a in A]); E = G.log_entries(); hg = np.load(WS/'Editing/15-1/모자이크_1218.npz')['hg']
    # 모자이크 원점은 낮춤 전일 수 있어 등 높이와 지면 차의 중앙값으로 맞춘다
    ok = (X[:, 0] >= 0) & (X[:, 2] >= 0) & (X[:, 0] < hg.shape[1]) & (X[:, 2] < hg.shape[0]); g = np.full(len(X), -999); g[ok] = hg[X[ok, 2], X[ok, 0]]; dy = X[:, 1]-g
    print('등-지면 높이차 흔한 값', collections.Counter(dy.tolist()).most_common(8)); out = {}
    for v, ids in VIL.items():
        B = [E[i]['box'] for i in ids if i < len(E)]; near = np.zeros(len(X), bool); ins = near.copy()
        for b in B:
            x1, x2 = sorted((b['x1'], b['x2'])); z1, z2 = sorted((b['z1'], b['z2'])); dx = np.maximum(np.maximum(x1-X[:, 0], X[:, 0]-x2), 0); dz = np.maximum(np.maximum(z1-X[:, 2], X[:, 2]-z2), 0); d = np.hypot(dx, dz); near |= d <= 70; ins |= (d == 0)
        m = near & (dy >= 0) & (dy <= 9); q = X[m & ~ins]; bi = int((m & ins).sum())
        if len(q) < 3: print(v, '바깥 등', len(q)); continue
        t = cKDTree(q); n, lb = connected_components(t.sparse_distance_matrix(t, 2.5).tocsr(), directed=False); C = np.array([q[lb == i].mean(0) for i in range(n)]); nn = cKDTree(C[:, [0, 2]]).query(C[:, [0, 2]], k=2)[0][:, 1]; kinds = collections.Counter(A[j][3] for j in np.nonzero(m & ~ins)[0]).most_common(3)
        w = [[int(k) for k in C[j]] for j in np.argsort(nn)[:4]]; h = [int((nn < 6).sum()), int(((nn >= 6) & (nn < 9)).sum()), int(((nn >= 9) & (nn < 13)).sum()), int((nn >= 13).sum())]
        out[v] = dict(길등=n, 상자안지면등=bi, 중앙=round(float(np.median(nn)), 1), 구간_6미만_9미만_13미만_13이상=h, 갈래=kinds, 촘촘=w); print(v, json.dumps(out[v], ensure_ascii=False))
    json.dump(out, open(WS/'QA/22-8/마을조명.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
