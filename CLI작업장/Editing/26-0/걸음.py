"""서 있을 수 있는 칸(위 2칸 빔)의 걸음 그래프. 반칸 단위 발높이로 0.6 이하는 걸음, 1.25 이하는 점프."""
from 공통 import *
import heapq
def feet(V):
    """칸별 (y,z,x) 발높이(반칸 단위): 서 있을 수 있으면 2*y_feet, 아니면 -1. 계단은 앞(높은 쪽)·뒤 구분 없이 걸을 수 있는 0.5단으로 봄."""
    T = C.tables(); nm = io.REG.names; pr = io.REG.props; n = len(nm)
    kind = np.zeros(n+1, np.int8)       # 0 빔, 1 꽉참, 2 아래 반칸, 3 계단(아래), 4 못 밟음(벽·울타리), 5 물
    for i, a in enumerate(nm):
        if T['air'][i] or T['plant'][i]: k = 0
        elif T['fluid'][i]: k = 5
        elif a.endswith('_slab'): k = 2 if pr[i].get('type') == 'bottom' else 1
        elif a.endswith('_stairs'): k = 3 if pr[i].get('half') == 'bottom' else 1
        elif a.endswith(('_wall', '_fence', '_bars')) or a in ('iron_chain', 'lantern', 'end_rod', 'soul_lantern', 'lightning_rod'): k = 4
        else: k = 1
        kind[i] = k
    K = kind[V]; H = np.full(V.shape, -1, np.int16); Y = np.arange(V.shape[0])[:, None, None]
    e = (K == 0); e1 = np.zeros_like(e); e1[:-1] = e[1:]; e2 = np.zeros_like(e); e2[:-2] = e[2:]
    H = np.where((K == 1) & e1 & e2, 2*(Y+1), H); H = np.where((K == 2) & e1 & e2, 2*Y+1, H); H = np.where((K == 3) & e1 & e2, 2*(Y+1), H)
    return H, K
def dist(H, K, src, jump=True):
    """src=(y,z,x) 목록에서 걸음 거리. 점프 한 번은 +1.5로 셈. 반환 dist 배열, prev"""
    D = {}; P = {}; q = []
    st = K == 3
    for s in src: D[s] = 0; heapq.heappush(q, (0, s))
    Ny, Nz, Nx = H.shape
    while q:
        d, u = heapq.heappop(q)
        if d > D[u]: continue
        y, z, x = u; h = H[u]
        for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            a, b = z+dz, x+dx
            if not (0 <= a < Nz and 0 <= b < Nx): continue
            for ny in range(max(0, y-3), min(Ny, y+2)):
                g = H[ny, a, b]
                if g < 0: continue
                dh = g-h
                if dh > 2 or dh < -6: continue
                if dh > 0 and (y+3 < Ny) and K[y+3 if K[u] in (1, 3) else y+2, z, x] not in (0,): continue
                stair = st[ny, a, b] or st[u]
                c = 1 + (0 if dh <= 1 or stair else .5) + (0 if dh >= -2 else 1)
                if dh == 2 and not stair and not jump: continue
                v = (ny, a, b); w = d+c
                if w < D.get(v, 1e9): D[v] = w; P[v] = u; heapq.heappush(q, (w, v))
    return D, P
