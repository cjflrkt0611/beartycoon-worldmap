"""04-1E 공용: 옛 동굴(04-1B) 메움, 벽 두께 잠금(바깥 절벽 수평 8칸·정상 지붕·부지·리전·길/인공 블록), 굽은 노이즈 굴 점, 좌표 배율.
Box(메모리)만 고친다. 월드 쓰기는 04-1E_적용.py 한 곳."""
import math
import numpy as np
from scipy import ndimage as nd
from b41_restore import *
from b41_cave import *

BKE = WS/'백업/04-1E'
NATURAL = {'stone', 'andesite', 'tuff', 'diorite', 'granite', 'deepslate', 'cobbled_deepslate', 'dirt', 'coarse_dirt', 'gravel', 'grass_block', 'podzol',
           'calcite', 'clay', 'cobblestone', 'mossy_cobblestone', 'moss_block', 'dripstone_block', 'snow_block', 'packed_ice', 'rooted_dirt', 'sand', 'sandstone',
           'smooth_basalt', 'basalt', 'blackstone', 'mud', 'terracotta', 'powder_snow', 'ice'}

def rock_noise(b, seed):
    """둘레 암반 재질 노이즈(3D): 돌 바탕 + 안산암·응회암·섬록암 덩어리(16·6칸)"""
    n1 = noise3(b.X, b.Y, b.Z, 9, seed, sy=7); n2 = noise3(b.X, b.Y, b.Z, 4, seed+1)
    M = np.full(b.V.shape, S('stone'), np.int32)
    M[n1 > 0.42] = S('andesite'); M[n1 < -0.48] = S('tuff'); M[(n2 > 0.7) & (np.abs(n1) < 0.3)] = S('diorite')
    return M

def fill_old_cave(b, part, seed):
    """04-1B 동굴 편집 칸(복구 tag 9 제외)을 되돌린다. 04-1B 전 값이 자연 고체면 그 값, 아니면 (04-1B 전 지면 아래) 암반 노이즈, (위) 04-1B 전 값."""
    e, old, Z = load_edits(ED/f'04-1B_편집_{part}.npz')
    tag = Z['tag']
    sel = tag != 9
    xs, ys, zs = e[sel, 0]-b.x0, e[sel, 1]-b.y0, e[sel, 2]-b.z0
    ov = old[sel]
    ok = (xs >= 0) & (xs < b.nx) & (ys >= 0) & (ys < b.ny) & (zs >= 0) & (zs < b.nz)
    if (~ok).any(): raise SystemExit(f'{part}: 옛 동굴 칸 {int((~ok).sum())}이 상자 밖 — 상자를 키울 것')
    xs, ys, zs, ov = xs[ok], ys[ok], zs[ok], ov[ok]
    nat = np.array([n in NATURAL for n in REG.names])
    W = b.V.copy(); W[ys, zs, xs] = ov
    g_old = ground(b, W)
    below = (ys+b.y0) <= g_old[zs, xs]
    M = rock_noise(b, seed)
    new = np.where(nat[ov], ov, np.where(below, M[ys, zs, xs], ov))
    b.V[ys, zs, xs] = new
    # 메운 바위 칸은 'tag 9 복구'와 구분: tag 14 = 옛 동굴 메움
    b.tag[ys, zs, xs] = 14
    m = np.zeros(b.V.shape, bool); m[ys, zs, xs] = True
    return dict(칸=int(len(xs)), 자연값되돌림=int(nat[ov].sum()), 암반노이즈=int((~nat[ov] & below).sum()), 공기그대로=int((~nat[ov] & ~below).sum())), m

def outside_air(b):
    P = props()
    emp = ~(P['solid'][b.V] & ~P['plant'][b.V])
    lab, n = nd.label(emp)
    border = set()
    for sl in (lab[-1], lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]): border |= set(np.unique(sl).tolist())
    border.discard(0)
    return np.isin(lab, list(border))

def shell(b, cliff=8.0, roof=5.0, seed=0):
    """잠금 껍질(3D bool): 같은 Y 단면 바깥 공기까지 수평 거리 < cliff(+0–2 노이즈) 또는 지면까지 < roof.
    반환: (lock3d, dcl(수평 거리), g)"""
    out = outside_air(b)
    dcl = np.zeros(b.V.shape, np.float32)
    for iy in range(b.ny):
        dcl[iy] = nd.distance_transform_edt(~out[iy])
    g = ground(b)
    Y = b.Y[:, None, None]
    jit = 1.0+1.0*noise3(b.X, b.Y, b.Z, 7, seed+5, sy=9)        # 잘린 벽이 곧지 않게 0–2칸 흔들림
    lock = (dcl < cliff+jit) | (Y > g[None]-roof)
    return lock, dcl, g

def protect_mask(b):
    """길 노면·인공 블록과 그 위 3칸, 다리·쉼터(인공) → 바꾸면 안 되는 칸"""
    nm = REG.names
    art = np.array([any(t in a for t in ('planks', 'fence', 'stairs', 'slab', 'door', 'lantern', 'torch', 'stone_brick', 'log', 'wood', 'bell', 'banner',
                                          'chain', 'wool', 'carpet')) for a in nm]) & ~np.array([a.endswith('_carpet') and a == 'moss_carpet' for a in nm])
    path = np.array([a in ('dirt_path',) for a in nm])
    m = art[b.V] | path[b.V]
    up = m.copy()
    for k in (1, 2, 3): up[k:] |= m[:-k]
    return up

def cleanup_old(b, oldm, carved, g, seed):
    """옛 동굴 칸 중 새 동굴(+2칸) 밖에 남은 공기·물·덩굴·사다리·빛·장식 → 암반(지면 아래)"""
    P = props()
    near = nd.binary_dilation(carved, iterations=2)
    Y = b.Y[:, None, None]
    bad = nd.binary_dilation(oldm, iterations=1) & ~near & (Y <= g[None]-1) & \
        (~P['solid'][b.V] | P['water'][b.V] | P['climb'][b.V] | np.isin(b.V, [S('shroomlight'), S('sea_lantern')])) & np.isin(b.tag, (0, 14)) & ~protect_mask(b)
    M = rock_noise(b, seed)
    b.V[bad] = M[bad]; b.tag[bad] = 14
    return int(bad.sum())

def fill_enclosed(b, carved, near, seed):
    """닫힌 빈틈(바깥·새 동굴과 이어지지 않은 공기 덩어리) 중 near 와 겹치는 것 → 암반"""
    P = props()
    emp = ~P['solid'][b.V] & ~P['water'][b.V]
    lab, n = nd.label(emp)
    if n == 0: return 0
    keep = np.zeros(n+1, bool)
    for sl in (lab[-1], lab[0], lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]): keep[np.unique(sl)] = True
    keep[np.unique(lab[carved & emp])] = True
    hit = np.zeros(n+1, bool); hit[np.unique(lab[near & emp])] = True
    m = (lab > 0) & ~keep[lab] & hit[lab] & ~b.lock
    M = rock_noise(b, seed)
    b.V[m] = M[m]; b.tag[m] = 14
    return int(m.sum())

def fit_inside(b, dcl, pts, need):
    """점이 절벽에 너무 가까우면(같은 높이 수평 거리 < need) 거리가 늘어나는 쪽(기울기)으로 옮긴다"""
    out = []
    for (x, z, h) in pts:
        iy = int(math.floor(h))-b.y0
        for _ in range(40):
            ix, iz = int(round(x))-b.x0, int(round(z))-b.z0
            if not (2 <= ix < b.nx-2 and 2 <= iz < b.nz-2): break
            if dcl[iy, iz, ix] >= need: break
            gx = dcl[iy, iz, ix+1]-dcl[iy, iz, ix-1]; gz = dcl[iy, iz+1, ix]-dcl[iy, iz-1, ix]
            n = math.hypot(gx, gz)
            if n < 1e-6: break
            x += gx/n; z += gz/n
        out.append((x, z, h))
    return out

def meander(pts, amp, seed, step=6.0):
    """[(x,z,h)] 꺾은선 → 옆으로 굽은 점(끝점 고정). amp: 최대 옆 흔들림(칸)"""
    P_ = []
    for a, c in zip(pts[:-1], pts[1:]):
        L = math.dist(a[:2], c[:2]); n = max(1, int(L/step))
        for i in range(n):
            t = i/n; P_.append([a[0]+(c[0]-a[0])*t, a[1]+(c[1]-a[1])*t, a[2]+(c[2]-a[2])*t])
    P_.append(list(pts[-1])); P_ = np.array(P_, float)
    s = np.r_[0, np.cumsum(np.hypot(np.diff(P_[:, 0]), np.diff(P_[:, 1])))]
    if s[-1] < 1: return [tuple(p) for p in P_]
    d = np.gradient(P_[:, :2], axis=0); d /= np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-6)[:, None]
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    off = amp*(0.7*noise2(s, [0.0], 22, seed)[0]+0.3*noise2(s, [0.0], 9, seed+1)[0])
    env = np.sin(np.pi*np.clip(s/s[-1], 0, 1))**0.7     # 끝점에서 0
    P_[:, :2] += nrm*(off*env)[:, None]
    return [tuple(p) for p in P_]
