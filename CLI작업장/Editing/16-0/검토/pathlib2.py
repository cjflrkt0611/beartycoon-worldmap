"""길 검사 공용(2D): 유효 높이, 이어짐, 둑(B32), 곧은 선."""
import numpy as np
from scipy import ndimage as nd

def eff_height(H, TOPkeys):
    """H: 맨 위 땅 칸 y, TOPkeys: 그 칸 상태 문자열 배열 → 서는 높이(반블록 아래 = y+0.5, 계단 = y+0.5로 봄)."""
    E = H.astype(float)+1.0
    half = np.vectorize(lambda k: ('_slab' in k and 'type=bottom' in k) or '_stairs' in k)(TOPkeys)
    E[half] -= 0.5
    return E

def links(P, E, thr):
    """P: 길 마스크, 4이웃 중 |dh|<=thr 로 이은 덩어리 라벨."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    Z, X = P.shape
    idx = np.full((Z, X), -1, np.int64); n = int(P.sum()); idx[P] = np.arange(n)
    pairs = []
    for dz, dx in ((0, 1), (1, 0)):
        a = P[:Z-dz, :X-dx] & P[dz:, dx:]
        d = np.abs(E[:Z-dz, :X-dx]-E[dz:, dx:])
        ok = a & (d <= thr+1e-6)
        pairs.append(np.stack([idx[:Z-dz, :X-dx][ok], idx[dz:, dx:][ok]], 1))
    pairs = np.concatenate(pairs)
    g = coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(n, n))
    k, lab1 = connected_components(g, directed=False)
    lab = np.full((Z, X), -1, np.int64); lab[P] = lab1
    return lab

def bad_pairs(P, E, thr):
    out = []
    Z, X = P.shape
    for dz, dx in ((0, 1), (1, 0)):
        a = P[:Z-dz, :X-dx] & P[dz:, dx:]
        d = np.abs(E[:Z-dz, :X-dx]-E[dz:, dx:])
        zz, xx = np.nonzero(a & (d > thr+1e-6))
        for z, x in zip(zz, xx): out.append((int(z), int(x), int(z+dz), int(x+dx), float(d[z, x])))
    return out

def perp_dirs(P, r=5):
    """길 칸마다 둘레 r 안 길 칸 좌표의 주성분 → 길 방향 단위벡터(dz,dx)."""
    zz, xx = np.nonzero(P)
    D = {}
    S = set(zip(zz.tolist(), xx.tolist()))
    for z, x in zip(zz.tolist(), xx.tolist()):
        sub = P[max(0, z-r):z+r+1, max(0, x-r):x+r+1]
        a, b = np.nonzero(sub)
        if len(a) < 3: D[(z, x)] = (0.0, 1.0); continue
        c = np.cov(np.stack([a, b]).astype(float))
        w, v = np.linalg.eigh(c)
        D[(z, x)] = (v[0, 1], v[1, 1])     # 큰 고유값 방향
    return D

def b32(P, E, G, dist=6, need=2.0, run=16):
    """P 길 마스크, E 길 서는 높이, G 자연 땅 서는 높이(길 아닌 곳). 양옆 dist 칸(길이면 더 밖으로 최대 +4) 땅보다 need 이상 높은 길 칸 → 8이웃 덩어리 run 이상."""
    Z, X = P.shape
    D = perp_dirs(P)
    F = np.zeros_like(P); diff = np.full(P.shape, np.nan)
    for (z, x), (dz, dx) in D.items():
        nz, nx = -dx, dz      # 수직
        sides = []
        for sgn in (1, -1):
            g = None
            for k in range(dist, dist+5):
                zz = int(round(z+sgn*nz*k)); xx = int(round(x+sgn*nx*k))
                if not (0 <= zz < Z and 0 <= xx < X): break
                if P[zz, xx]: continue
                g = G[zz, xx]; break
            sides.append(g)
        if None in sides or any(np.isnan(s) for s in sides): continue
        d = E[z, x]-max(sides)
        diff[z, x] = d
        if d >= need: F[z, x] = True
    lab, n = nd.label(F, np.ones((3, 3)))
    sz = np.bincount(lab.ravel())[1:] if n else np.array([])
    big = [(int(i+1), int(s)) for i, s in enumerate(sz) if s >= run]
    return F, lab, big, diff

def straight_edges(P, minlen=16):
    """길 마스크 가장자리의 곧은 줄(축 방향·45°) 길이 목록 (길이, 시작 z,x, 방향)."""
    out = []
    Z, X = P.shape
    Pp = np.pad(P, 1)
    for d, ns in (((0, 1), ((1, 0), (-1, 0))), ((1, 0), ((0, 1), (0, -1))), ((1, 1), ((0, 1), (0, -1))), ((1, -1), ((0, 1), (0, -1)))):
        for n in ns:
            E = Pp[1:-1, 1:-1] & ~np.roll(np.roll(Pp, -n[0], 0), -n[1], 1)[1:-1, 1:-1]
            # d 방향 연속 길이
            L = np.zeros(E.shape, np.int32)
            rng_z = range(Z) if d[0] >= 0 else range(Z-1, -1, -1)
            if d == (0, 1):
                for x in range(X): L[:, x] = np.where(E[:, x], (L[:, x-1] if x else 0)+1, 0)
            elif d == (1, 0):
                for z in range(Z): L[z] = np.where(E[z], (L[z-1] if z else 0)+1, 0)
            elif d == (1, 1):
                for z in range(Z):
                    prev = np.zeros(X, np.int32)
                    if z: prev[1:] = L[z-1, :-1]
                    L[z] = np.where(E[z], prev+1, 0)
            else:
                for z in range(Z):
                    prev = np.zeros(X, np.int32)
                    if z: prev[:-1] = L[z-1, 1:]
                    L[z] = np.where(E[z], prev+1, 0)
            # 줄 끝에서 길이 기록
            zz, xx = np.nonzero(L >= minlen)
            for z, x in zip(zz, xx):
                nz_, nx_ = z+d[0], x+d[1]
                if 0 <= nz_ < Z and 0 <= nx_ < X and L[nz_, nx_] > L[z, x]: continue
                out.append((int(L[z, x]), int(z), int(x), d, n))
    return out
