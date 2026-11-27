import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c12 import *
from scipy import ndimage as nd
X0, Z0, X1, Z1, Y0, Y1 = 1605, 3688, 1932, 4016, 55, 262
C = (1768.2, 3851.9); FLOOR = 67
def classify(keys):
    nm = np.array([k.split('[')[0].split(':')[-1] for k in keys])
    kind = np.array([kind_of(n) for n in nm])
    leafy = np.array([('leaves' in n) or is_trunk(n) for n in nm])
    solid = (kind == 3) | leafy
    for i, n in enumerate(nm):
        if n in ('snow',) or n.endswith('_wall') and False: solid[i] = False
    climb = np.array([n in ('ladder', 'vine') for n in nm])
    water = np.array([n in ('water', 'lava', 'bubble_column') for n in nm])
    return nm, solid, climb, water
def reach(solid, climb, water, seeds, box):
    """box=(x0,z0,x1,z1,y0,y1) 안에서만. 오르기 1칸, 내리기 3칸, 사다리. 반환: 닿는 설 자리(발 칸) bool [y,z,x] (box 좌표)"""
    bx0, bz0, bx1, bz1, by0, by1 = box
    sl = (slice(by0-Y0, by1-Y0), slice(bz0-Z0, bz1-Z0), slice(bx0-X0, bx1-X0))
    S = solid[sl]; P = ~S; Wt = water[sl]; L = climb[sl]
    st = np.zeros_like(S); st[1:-1] = P[1:-1] & P[2:] & S[:-2] & ~Wt[1:-1]
    node = st | L
    R = np.zeros_like(S)
    for x, y, z in seeds:
        if node[y-by0, z-bz0, x-bx0]: R[y-by0, z-bz0, x-bx0] = True
        else: print('씨앗이 설 자리가 아님', x, y, z)
    def sh(A, dy, dz, dx):
        B = np.zeros_like(A)
        ys = slice(max(0, dy), A.shape[0]+min(0, dy)); yd = slice(max(0, -dy), A.shape[0]+min(0, -dy))
        zs = slice(max(0, dz), A.shape[1]+min(0, dz)); zd = slice(max(0, -dz), A.shape[1]+min(0, -dz))
        xs = slice(max(0, dx), A.shape[2]+min(0, dx)); xd = slice(max(0, -dx), A.shape[2]+min(0, -dx))
        B[yd, zd, xd] = A[ys, zs, xs]; return B     # B[p] = A[p + d]
    head2 = sh(P, 2, 0, 0)   # 머리 위 한 칸 더 빔(뛰어오르기)
    n = 0
    while True:
        N = R.copy()
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            N |= sh(R, 0, dz, dx) & node                       # 같은 높이
            N |= sh(R & head2, -1, dz, dx) & node              # 1칸 오르기: 출발 p-(1,d) → 도착 p
            fall = sh(R, 0, dz, dx) & P & sh(P, 1, 0, 0)       # 옆 칸으로 나감(발·머리 빔)
            for k in (1, 2, 3):                                # 내리기
                fall = sh(fall, 1, 0, 0) & P
                N |= fall & node
        N |= sh(R & L, -1, 0, 0) & (L | st)                    # 사다리 위로
        N |= sh(R & L, 1, 0, 0) & (L | st)                     # 사다리 아래로
        N |= sh(R, 1, 0, 0) & L                                # 설 자리에서 바로 아래 사다리로
        N |= sh(R, -1, 0, 0) & L                               # 설 자리에서 머리 쪽 사다리 잡기(바닥에 붙은 사다리)
        n2 = int(N.sum())
        if n2 == n: break
        n = n2; R = N
    return R, st
def sightcheck(solid, eyes, fpts, chunk=200000):
    """eyes (n,3) → 바닥 점 fpts (m,3) 로 직선이 트이는가. 반환: eyes 마다 보이는 바닥 점 수"""
    occ = solid; edt = nd.distance_transform_edt(~occ).astype(np.float32)
    ny, nz, nx = occ.shape; out = np.zeros(len(eyes), np.int32)
    for i, e in enumerate(eyes):
        Dv = fpts-e[None]; Ln = np.linalg.norm(Dv, axis=1); U = Dv/Ln[:, None]
        t = np.full(len(fpts), 0.3, np.float32); alive = np.arange(len(fpts)); vis = np.zeros(len(fpts), bool)
        while len(alive):
            pos = e[None]+U[alive]*t[alive, None]
            ix = np.floor(pos[:, 0]-X0).astype(np.int32); iy = np.floor(pos[:, 1]-Y0).astype(np.int32); iz = np.floor(pos[:, 2]-Z0).astype(np.int32)
            inb = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny) & (iz >= 0) & (iz < nz)
            hit = np.zeros(len(alive), bool); hit[inb] = occ[iy[inb], iz[inb], ix[inb]]
            ee = np.ones(len(alive), np.float32); ee[inb] = edt[iy[inb], iz[inb], ix[inb]]
            tn = t[alive]+np.maximum(ee-0.9, 0.25)
            done = tn >= Ln[alive]-0.25
            vis[alive[done & ~hit]] = True; t[alive] = tn; alive = alive[~hit & ~done]
        out[i] = vis.sum()
    return out
def floor_points(V, nm, step=2):
    X, Z = np.meshgrid(np.arange(X0, X1), np.arange(Z0, Z1)); r = np.hypot(X+.5-C[0], Z+.5-C[1]); iy = FLOOR-Y0
    air = np.isin(nm, ['air', 'cave_air'])
    ok = ~np.isin(nm[V[iy]], ['air', 'cave_air', 'water']) & air[V[iy+1]] & air[V[iy+2]] & (r < 46)
    sel = ok & (X % step == 0) & (Z % step == 0); zz, xx = np.nonzero(sel)
    p = np.stack([xx+X0+.5, np.full(len(xx), FLOOR+1.0), zz+Z0+.5], 1)
    return np.concatenate([p+[0, 1.5, 0], p+[0, 3.0, 0]]).astype(np.float32), int(ok.sum())
