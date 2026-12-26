"""서 있는 칸 그래프(배열판 0-1 최단거리)로 산 오르기 재기. 오르기.py <이름|지금>"""
import sys; from 걸음 import *; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra
def graph(V, z0i, z1i, x0i, x1i, down=3):
    H, K = feet(V); H = H[:, z0i:z1i, x0i:x1i]; K = K[:, z0i:z1i, x0i:x1i]; st = K == 3; idx = np.full(H.shape, -1, np.int32); ok = H >= 0; idx[ok] = np.arange(ok.sum()); pos = np.argwhere(ok); hv = H[ok]
    r, c, w = [], [], []; y, z, x = pos.T; hy = np.zeros(H.shape, bool); hy[:-3] = K[3:] == 0; head = hy[y, z, x]
    for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        a, b = z+dz, x+dx; m = (a >= 0) & (a < H.shape[1]) & (b >= 0) & (b < H.shape[2])
        for dy in range(-down, 2):
            n = y+dy; q = np.nonzero(m & (n >= 0) & (n < H.shape[0]))[0]; j = idx[n[q], a[q], b[q]]; g = j >= 0; q, j = q[g], j[g]; dh = hv[j]-hv[q]; g = (dh <= 2) & (dh >= -2*down) & ((dh <= 0) | head[q]); q, j, dh = q[g], j[g], dh[g]
            s = st[n[q], a[q], b[q]] | st[y[q], z[q], x[q]]; r.append(q); c.append(j); w.append(1+np.where((dh > 1) & ~s, 3., 0)+np.where(dh < -2, 1, 0))
    N = len(pos); return coo_matrix((np.concatenate(w), (np.concatenate(r), np.concatenate(c))), (N, N)).tocsr(), pos, idx, hv
def gentle(A, hv, a, b, pos):
    """연달아 뛰는 것을 가장 적게 하며 가는 길: (칸, 점프, 잇단 점프 최대, 가장 긴 잇단 자리)"""
    from scipy.sparse import bmat, csr_matrix
    C_ = A.tocoo(); j = hv[C_.col]-hv[C_.row] >= 2; N = A.shape[0]; f = lambda m, w: coo_matrix((w[m], (C_.row[m], C_.col[m])), (N, N))
    M_ = bmat([[f(~j, C_.data), f(j, C_.data)], [f(~j, C_.data), f(j, C_.data+25)]]).tocsr(); D, pr = dijkstra(M_, indices=a, return_predecessors=True); e = min((b, b+N), key=lambda q: D[q])
    if not np.isfinite(D[e]): return ('못 감',)*3
    p = [e]
    while pr[p[-1]] >= 0: p.append(pr[p[-1]])
    p = np.array(p[::-1]) % N; u = np.diff(hv[p]); run = mx = 0; at = 0
    for k, v in enumerate(u):
        run = run+1 if v >= 2 else 0
        if run > mx: mx, at = run, k
    y, z, x = pos[p[at]]; return len(p), int((u >= 2).sum()), mx, (int(x)+1500, int(y)-39, int(z)+3500)
if __name__ == '__main__':
    nm = sys.argv[1]; V = snap('쌍둥이') if nm == '지금' else load(nm)[0]; X0, Z0, Y0 = 1440, 3440, -40; G = ground(V)
    A, pos, idx, hv = graph(V, 60, 660, 60, 620); ox, oz = X0+60, Z0+60; top = lambda x, z: max((i for i in idx[:, z-oz, x-ox] if i >= 0), default=-1, key=lambda i: pos[i][0])
    src = {'북쪽 길': (1812, 3646), '남동 들': (1870, 4030), '서쪽': (1560, 3860)}; S = {k: top(*min(((x+a, z+b) for a in range(-25, 26) for b in range(-25, 26) if top(x+a, z+b) >= 0), key=lambda q: abs(q[0]-x)+abs(q[1]-z))) for k, (x, z) in src.items()}
    def peak(x0, x1, z0, z1): q = G[z0-Z0:z1-Z0, x0-X0:x1-X0]; k = np.unravel_index(q.argmax(), q.shape); return x0+k[1], z0+k[0]
    dst = {'벚나무 연못가': (1862, 3872), '서봉': peak(1620, 1790, 3700, 3830), '동봉': peak(1800, 1960, 3680, 3805)}
    for k, i in S.items():
        D, pr = dijkstra(A, indices=i, return_predecessors=True); 
        for d, (x, z) in dst.items():
            c = [j for a in range(-4, 5) for b in range(-4, 5) if (j := top(x+a, z+b)) >= 0 and np.isfinite(D[j])]; 
            if not c: print(nm, k, '→', d, (int(x), int(z)), '못 감'); continue
            j = min(c, key=lambda q: (-(hv[q]), D[q])) if '봉' in d else min(c, key=lambda q: D[q]); p = [j]
            while pr[p[-1]] >= 0: p.append(pr[p[-1]])
            p = p[::-1]; h = hv[p]/2; up = np.diff(h); run = mx = 0
            for u in up: run = run+1 if u >= 1 else 0; mx = max(mx, run)
            print(nm, k, '→', d, (int(x), int(z)), '거리', len(p), '오른 높이', int(up[up > 0].sum()), '점프', int((up >= 1).sum()), '연속 점프 최대', mx, '도착 Y', h[-1]+Y0)
        rc = np.isfinite(D)
        if len(sys.argv) > 2:
            for d, (x, z) in dst.items():
                c = [j for a in range(-4, 5) for b in range(-4, 5) if (j := top(x+a, z+b)) >= 0 and np.isfinite(D[j])]
                if c: print(nm, k, '→', d, '(칸, 점프, 잇단 최대, 자리)', gentle(A, hv, i, max(c, key=lambda q: hv[q]) if '봉' in d else c[0], pos))
        print('  닿는 칸 비율(Y0 위)', round(float(rc[pos[:, 0] > 40].mean()), 2))
