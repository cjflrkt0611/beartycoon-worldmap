"""06-8 공용: 쌍둥이산 보스 공간 딜각 검사(시선 직선 검사).
- 상자: 보스 바닥 중심 (1768.2,3851.9) 반지름 163, Y55–262
- 시선을 막는 칸 = 지나갈 수 없는 고체(잎·통나무 포함). 물·풀·눈층 등은 통과.
- 바닥 점 F: 해자 안쪽 마른 바닥(맨 위 Y67 고체, 물 아님, 반지름 < 46) 칸의 발 높이(Y68) +1.5 / +3
- 바깥 점 P: 보스 공간 밖(반지름 ≥ 58 이거나 발 높이 > Y80)에서 설 수 있는 칸, 수평 반지름 160 안, 눈 = 발 + 1.62
- 직선 검사: 고체까지 거리장(EDT)으로 건너뛰는 구 추적(최소 걸음 0.25) → 막히지 않으면 보임
"""
import sys, os, json, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
C = (1768.2, 3851.9); FLOOR = 67; FEET = 68
X0, Z0, X1, Z1, Y0, Y1 = 1605, 3688, 1932, 4016, 55, 262
RMAX = 160.0
HIGH = FEET+12          # 발 높이가 이보다 높으면(> Y80) '높은 바깥 칸'

def occ_from_V(V):
    from b41_lib import props
    P = props()
    sol = P['solid'][V] & ~P['water'][V]
    return sol

def stand_from_V(V):
    from b41_lib import props
    P = props()
    pas = P['passable'][V] & ~P['water'][V] & ~P['climb'][V]
    sup = P['solid'][V] & ~P['water'][V]
    st = np.zeros_like(pas)
    st[1:-1] = pas[1:-1] & sup[:-2] & pas[2:]
    return st

def floor_points(V, step=2):
    from b31_io import REG
    nm = np.array(REG.names)
    ny = V.shape[0]
    X, Z = np.meshgrid(np.arange(X0, X1), np.arange(Z0, Z1))
    r = np.hypot(X+0.5-C[0], Z+0.5-C[1])
    iy = FLOOR-Y0
    top_ok = ~np.isin(nm[V[iy]], ['air', 'cave_air', 'water']) & np.isin(nm[V[iy+1]], ['air', 'cave_air']) & np.isin(nm[V[iy+2]], ['air', 'cave_air'])
    fm = top_ok & (r < 46)
    sel = fm & ((X % step) == 0) & ((Z % step) == 0)
    zz, xx = np.nonzero(sel)
    return fm, np.stack([xx+X0+0.5, zz+Z0+0.5], 1)

def outside_points(st, Hmask=None):
    yy, zz, xx = np.nonzero(st)
    x = xx+X0+0.5; z = zz+Z0+0.5; feet = yy+Y0
    r = np.hypot(x-C[0], z-C[1])
    m = (r <= RMAX) & ((r >= 58) | (feet > HIGH))
    return np.stack([x[m], feet[m]+1.62, z[m]], 1), feet[m], r[m]

# ---------------------------------------------------------------- 병렬 직선 검사
_G = {}
def _init(path):
    Z = np.load(path)
    _G['occ'] = Z['occ']; _G['edt'] = Z['edt']; _G['P'] = Z['P']

def _vis_one(args):
    fx, fy, fz = args
    occ = _G['occ']; edt = _G['edt']; P = _G['P']
    ny, nz, nx = occ.shape
    F = np.array([fx, fy, fz])
    D = P-F
    L = np.linalg.norm(D, axis=1)
    U = D/L[:, None]
    t = np.full(len(P), 0.3)
    alive = np.arange(len(P))
    vis = np.zeros(len(P), bool)
    while len(alive):
        pos = F+U[alive]*t[alive, None]
        ix = np.floor(pos[:, 0]-X0).astype(np.int32); iy = np.floor(pos[:, 1]-Y0).astype(np.int32); iz = np.floor(pos[:, 2]-Z0).astype(np.int32)
        inb = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny) & (iz >= 0) & (iz < nz)
        hit = np.zeros(len(alive), bool)
        hit[inb] = occ[iy[inb], iz[inb], ix[inb]]
        e = np.full(len(alive), 1.0, np.float32)
        e[inb] = edt[iy[inb], iz[inb], ix[inb]]
        adv = np.maximum(e-0.9, 0.25)
        tn = t[alive]+adv
        done = tn >= L[alive]-0.25
        vis[alive[done & ~hit]] = True
        t[alive] = tn
        alive = alive[~hit & ~done]
    return vis

def visibility(occ, Fpts_xyz, P, tmp, procs=11):
    """occ: 시선 막는 칸 bool, Fpts_xyz: (n,3), P: (m,3) → vis (n, m) bool(압축 위해 패킹)"""
    from multiprocessing import Pool
    edt = nd.distance_transform_edt(~occ).astype(np.float32)
    np.savez(tmp, occ=occ, edt=edt, P=P)
    with Pool(procs, initializer=_init, initargs=(str(tmp),)) as pool:
        res = pool.map(_vis_one, [tuple(f) for f in Fpts_xyz], chunksize=4)
    return np.array(res)
