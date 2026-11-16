"""06-5 계단 굴 도구: 벽 두께 규칙 안에서 길(경사 1:2–1:3)을 A*로 찾고, 굽은 노이즈 단면 계단 굴 / 위가 열린 협곡형 경사로를 판다.
Box(메모리)만 고친다. 높이 단위: 발 높이 h(반칸 단위, h2 = 2h).
규칙: 하늘 공기(바깥 절벽·균열·운석 구멍)까지 같은 높이 수평 ≥ cliff+R, 다른 동굴 공기까지 3D ≥ room+R(시작·끝 구역 제외), 물까지 ≥ 3+R, 잠금 칸 ≥ R+1.
     덮인 굴은 지붕 ≥ 4칸(g-n ≥ 8), 지붕이 얇아지는 곳(g-n ≤ 7)부터는 위를 하늘까지 연 협곡형."""
import math, heapq
import numpy as np
from scipy import ndimage as nd
from b41_lib import *
from b41_restore import ground
from b41_cave import ST, st as _st
_st()

def near_stand(V, b, p, r=6, dy=3, avoid=None):
    """p=(x,y,z) 둘레에서 설 수 있는 칸(꽉 찬 블록 위) 중 가장 가까운 것 → (x, y, z)"""
    sf, ss = stand_cells(V)
    x, y, z = p; best = None
    for yy in range(y-dy, y+dy+1):
        iy = yy-b.y0
        if not (0 <= iy < b.ny): continue
        for zz in range(z-r, z+r+1):
            for xx in range(x-r, x+r+1):
                iz, ix = zz-b.z0, xx-b.x0
                if not (0 <= iz < b.nz and 0 <= ix < b.nx) or not sf[iy, iz, ix]: continue
                if avoid is not None and math.hypot(xx-avoid[0], zz-avoid[1]) < 1.5: continue
                d = math.hypot(xx-x, zz-z)+0.7*abs(yy-y)
                if best is None or d < best[0]: best = (d, (xx, yy, zz))
    return None if best is None else best[1]

def fields(b, lock, cliff=8.0, room=5.0, R=3.0):
    P = props()
    sol = P['solid'][b.V] & ~P['plant'][b.V]
    wat = P['water'][b.V]
    g = ground(b)
    Y = b.Y[:, None, None]
    emp = ~sol & ~wat
    sky = emp & (Y > g[None]+6)         # 바깥 절벽·균열·구멍(그 열 지면이 6칸 넘게 아래) — 정상 윗면의 얕은 굴곡은 절벽이 아님
    cave = emp & (Y <= g[None])
    dsky = np.empty(b.V.shape, np.float32)
    dlock = np.empty(b.V.shape, np.float32)
    for iy in range(b.ny):
        dsky[iy] = nd.distance_transform_edt(~sky[iy]) if sky[iy].any() else 999
        dlock[iy] = nd.distance_transform_edt(~lock[iy]) if lock[iy].any() else 999
    dcave = nd.distance_transform_edt(~cave).astype(np.float32)
    dwat = nd.distance_transform_edt(~wat).astype(np.float32) if wat.any() else np.full(b.V.shape, 999, np.float32)
    above = Y > g[None]
    out = {}
    for nm, a in (('dsky', dsky), ('dcave', dcave), ('dwat', dwat), ('dlock', dlock)):
        e = np.where(above, np.float32(999), a)
        # 창 최소(n-1 .. n+5): win[iy] = min(e[iy-1 .. iy+5])
        win = e.copy()
        for k in range(-1, 6):
            if k == 0: continue
            sh = np.full_like(e, 999)
            if k > 0: sh[:-k] = e[k:]
            else: sh[-k:] = e[:k]
            win = np.minimum(win, sh)
        col = e.copy()
        for iy in range(b.ny-2, -1, -1): col[iy] = np.minimum(col[iy], col[iy+1])
        col[1:] = np.minimum(col[1:], e[:-1])
        out[nm] = (win, col)
    return dict(g=g, cave=cave, sky=sky, wat=wat, **out)

def valid_mask(b, F, R, cliff, room, start, goalpt, zone_r=11, open_d=7):
    """valid[iy, z, x]: 발 칸 n = y0+iy 에 굴 중심을 둘 수 있나. start/goalpt = (x, y, z): 그 둘레 zone_r 안은 동굴 공기 거리 규칙 제외(이어지는 곳)."""
    g = F['g']; Y = b.Y[:, None, None]
    openm = (g[None]-Y) <= open_d
    def pick(nm): w, c = F[nm]; return np.where(openm, c, w)
    ok = (pick('dsky') >= cliff+R) & (pick('dwat') >= 3+R) & (pick('dlock') >= R+1.5)
    dc = pick('dcave') >= room+R
    Zg, Xg = np.meshgrid(b.Z, b.X, indexing='ij')
    zone = np.zeros(b.V.shape, bool)
    for p in (start, goalpt):
        if p is None: continue
        near2 = np.hypot(Xg-p[0], Zg-p[2]) <= zone_r
        zone |= near2[None] & (np.abs(Y-p[1]) <= 6)
    ok &= dc | zone
    ok &= (Y <= g[None]+1)
    # 방 바닥 밑 금지: 굴 단면(반지름 R) 위 1–12칸에 동굴 공기가 있는데 중심 칸 자체는 방 공기가 아니면 안 됨(방 바닥을 뚫지 않게)
    cav = F['cave']
    under = np.zeros_like(cav)
    for k in range(1, 13): under[:-k] |= cav[k:]
    cut = under & ~cav & ~F['wat']          # 방·선반 바닥 바위(바로 위 12칸 안에 동굴 공기)
    for iy in range(b.ny):
        if cut[iy].any(): cut[iy] = nd.distance_transform_edt(~cut[iy]) <= R+0.5
    cw = cut.copy()
    for k in range(1, 5): cw[:-k] |= cut[k:]          # 굴이 파는 높이 n..n+4
    ok &= ~cw
    # 방 안을 가로지르지 않음: 중심이 원래 동굴 공기인 칸은 시작·끝 4칸 안에서만
    inroom = cav.copy(); inroom[:-1] |= cav[1:]
    z4 = np.zeros(b.V.shape, bool)
    for p in (start, goalpt):
        if p is None: continue
        z4 |= (np.hypot(Xg-p[0], Zg-p[2]) <= 6)[None] & (np.abs(Y-p[1]) <= 3)
    ok &= ~inroom | z4
    return ok, openm

def astar(b, valid, start, goal, goal_r=5, goal_surface=False, g=None, max_rise=1, nodrop=True, max_nodes=6_000_000, goal_dirs=None):
    """start/goal = (x, h, z) 발 높이(정수). 상태 (h2, z, x), 이웃 8방향, 오름 0 또는 +1 반칸.
    goal_surface: goal 둘레 goal_r 안의 열에서 h == g+1 이면 도착."""
    nx, nz = b.nx, b.nz
    U = 5; MS = 2                      # 높이 단위 1/5칸, 한 칸에 최대 2/5칸 오름(곧게 1:2.5, 대각 1:3.5)
    sx, sz = start[0]-b.x0, start[2]-b.z0; s2 = U*start[1]
    gx, gz = goal[0]-b.x0, goal[2]-b.z0; g2 = U*goal[1]
    D8 = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
    def H(h2, z, x):
        d = math.hypot(x-gx, z-gz)
        need = (g2-h2)/MS if not goal_surface else 0
        return max(max(d-goal_r, 0), need*1.0)
    def ok(h2, z, x):
        iy = h2//U-b.y0
        return 0 <= iy < b.ny and 0 <= z < nz and 0 <= x < nx and valid[iy, z, x]
    # 방향 상태: 8방향 원 순서, 방향을 45°씩만, 곧게 3칸 간 뒤에만 꺾는다(제자리 맴돌기·급회전 금지)
    RING = [(1, 0, 1.0), (1, 1, 1.414), (0, 1, 1.0), (-1, 1, 1.414), (-1, 0, 1.0), (-1, -1, 1.414), (0, -1, 1.0), (1, -1, 1.414)]
    RUN = 3
    st = (s2, sz, sx, -1, RUN)
    dist = {st: 0.0}; prev = {}
    pq = [(H(s2, sz, sx), 0.0, st)]
    n = 0; found = None
    while pq:
        f, d, k = heapq.heappop(pq)
        if d > dist.get(k, 1e18): continue
        h2, z, x, di, run = k
        n += 1
        if n > max_nodes: break
        if goal_surface:
            if math.hypot(x-gx, z-gz) <= goal_r and h2//U >= g[z, x]+1 and (goal_dirs is None or (di in goal_dirs and run >= RUN)): found = k; break
        elif math.hypot(x-gx, z-gz) <= goal_r and h2 == g2: found = k; break
        if di < 0: cand = [(j, RUN) for j in range(8)]
        else:
            cand = [(di, min(run+1, RUN))]
            if run >= RUN: cand += [((di+1) % 8, 1), ((di-1) % 8, 1)]
        for j, run2 in cand:
            dx, dz, c = RING[j]
            x2, z2 = x+dx, z+dz
            for dh in range(MS, -1, -1):
                if not ok(h2+dh, z2, x2): continue
                if c > 1.1 and not (ok(h2, z, x2) or ok(h2, z2, x)): continue
                k2 = (h2+dh, z2, x2, j, run2)
                nd_ = d+c+0.8*(MS-dh)+(0.3 if (di >= 0 and j != di) else 0)
                if nd_ < dist.get(k2, 1e18):
                    dist[k2] = nd_; prev[k2] = k; heapq.heappush(pq, (nd_+H(h2+dh, z2, x2), nd_, k2))
    if found is None: return None, n
    path = [found]
    while path[-1] in prev: path.append(prev[path[-1]])
    path = path[::-1]
    return [(k_[2]+b.x0+0.5, k_[1]+b.z0+0.5, k_[0]/U) for k_ in path], n

def smooth_path(pts, win=7, keep_ends=3):
    P_ = np.array(pts, float)
    if len(P_) < win+2: return [tuple(p) for p in P_]
    s = np.r_[0, np.cumsum(np.hypot(np.diff(P_[:, 0]), np.diff(P_[:, 1])))]
    k = np.ones(win)/win
    Q = P_.copy()
    for c in (0, 1):
        pad = np.r_[np.full(win//2, P_[0, c]), P_[:, c], np.full(win//2, P_[-1, c])]
        Q[:, c] = np.convolve(pad, k, 'valid')
    Q[:keep_ends] = P_[:keep_ends]; Q[-keep_ends:] = P_[-keep_ends:]
    # 높이: 원래 경로 길이 비율로 다시 배분(단조 증가)
    s2 = np.r_[0, np.cumsum(np.hypot(np.diff(Q[:, 0]), np.diff(Q[:, 1])))]
    Q[:, 2] = np.interp(s2/s2[-1]*s[-1], s, P_[:, 2])
    Q[:, 2] = np.maximum.accumulate(Q[:, 2])
    # 짧아져 가팔라지면(3칸 창 경사 > 0.45) 덜 매끈하게
    for i in range(len(Q)):
        j = i
        while j < len(Q)-1 and s2[j]-s2[i] < 3: j += 1
        if s2[j]-s2[i] >= 2.5 and (Q[j, 2]-Q[i, 2])/(s2[j]-s2[i]) > 0.45:
            return smooth_path(pts, win-2, keep_ends) if win > 3 else [tuple(p) for p in P_]
    return [tuple(p) for p in Q]

def densify(pts, step=0.33):
    P_ = []
    for a, c in zip(pts[:-1], pts[1:]):
        n = max(1, int(math.dist(a[:2], c[:2])/step))
        for t in np.linspace(0, 1, n, endpoint=False):
            P_.append([a[0]+(c[0]-a[0])*t, a[1]+(c[1]-a[1])*t, a[2]+(c[2]-a[2])*t])
    P_.append(list(pts[-1]))
    return np.array(P_, float)

FACE = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}

def carve_ramp(b, cv, pts, F, R=3.0, hh=5.0, seed=0, open_d=7, name='계단', donor_top=None, stairs_mat=('stone', 'cobblestone', 'andesite', 'mossy_cobblestone')):
    """pts: 중심선 [(x, z, h)]. 칸마다 가장 가까운 점의 발 높이(반칸 맞춤). 덮인 곳은 노이즈 아치(높이 hh), 열린 곳(g-n ≤ open_d)은 하늘까지 벌어지는 협곡.
    반칸 칸은 오르막 쪽을 보는 계단 블록. 반환: feet dict, 통계"""
    P = props(); g = F['g']
    Q = densify(pts)
    s = np.r_[0, np.cumsum(np.hypot(np.diff(Q[:, 0]), np.diff(Q[:, 1])))]
    tan = np.gradient(Q[:, :2], axis=0); tan /= np.maximum(np.hypot(tan[:, 0], tan[:, 1]), 1e-6)[:, None]
    nw = noise2(s, [0.0], 7, seed)[0]; nh = noise2(s, [0.0], 5, seed+1)[0]
    best = {}
    for i, ((x, z, h), a1) in enumerate(zip(Q, nw)):
        r = R*(1+0.15*a1)
        for zz in range(int(math.floor(z-r-1)), int(math.ceil(z+r+1))+1):
            for xx in range(int(math.floor(x-r-1)), int(math.ceil(x+r+1))+1):
                d = math.hypot(xx+0.5-x, zz+0.5-z)
                if d <= r and d < best.get((xx, zz), (9e9,))[0]: best[(xx, zz)] = (d, i, r)
    stt = {}
    def stair(nm, f):
        k = (nm, f)
        if k not in stt: stt[k] = S(nm+'_stairs', facing=f, half='bottom', shape='straight', waterlogged='false')
        return stt[k]
    feet = {}; st = dict(칸=0, 열린칸=0, 덮인칸=0, 계단블록=0, 반블록=0, 파낸칸=0, 바닥채움=0, 잠금건너뜀=0)
    Zr = noise3(b.X, b.Y, b.Z, 4, seed+7)
    for (xx, zz), (d, i, r) in best.items():
        if not (b.x0 <= xx < b.x1 and b.z0 <= zz < b.z1): continue
        H = round(Q[i, 2]*2)/2; n = int(math.floor(H)); half = H-n > 0.25
        iz, ix = zz-b.z0, xx-b.x0
        gz = int(g[iz, ix])
        is_open = (gz-n) <= open_d
        if is_open:
            ytop = gz+3
        else:
            hhh = hh*(1+0.18*nh[i])
            ytop = int(round(H+hhh*math.sqrt(max(0.0, 1-(d/(r+0.5))**2))+0.5))
            ytop = max(ytop, n+3)
        for y in range(n, ytop+1):
            iy = y-b.y0
            if not (0 <= iy < b.ny): continue
            c = b.V[iy, iz, ix]
            if b.lock[iy, iz, ix]: st['잠금건너뜀'] += 1; continue
            if P['water'][c]: continue
            if P['solid'][c] or P['plant'][c] or P['climb'][c]:
                b.V[iy, iz, ix] = ST['air'] if y > gz else ST['cave_air']
                if y > gz: b.V[iy, iz, ix] = AIR
                b.tag[iy, iz, ix] = 1; cv.carved[iy, iz, ix] = True; st['파낸칸'] += 1
        # 바닥
        iy = n-1-b.y0
        if not b.lock[iy, iz, ix]:
            if not P['full'][b.V[iy, iz, ix]]: st['바닥채움'] += 1
            top_mat = ST['stone']
            if donor_top is not None and n-1 >= gz-1: top_mat = donor_top[iz, ix]
            elif Zr[iy, iz, ix] > 0.45: top_mat = ST['andesite']
            elif Zr[iy, iz, ix] < -0.5: top_mat = ST['mcobble']
            b.V[iy, iz, ix] = top_mat; b.tag[iy, iz, ix] = 5
            k = 1
            while k < 6 and not P['full'][b.V[iy-k, iz, ix]] and not P['water'][b.V[iy-k, iz, ix]] and not b.lock[iy-k, iz, ix]:
                b.V[iy-k, iz, ix] = ST['stone']; b.tag[iy-k, iz, ix] = 6; k += 1
        if half:
            tx, tz = tan[i]
            if abs(tx) < 1e-6 and abs(tz) < 1e-6: tx = 1.0
            f = FACE[(int(np.sign(tx)), 0)] if abs(tx) >= abs(tz) else FACE[(0, int(np.sign(tz)))]
            mat = stairs_mat[(xx*7+zz*13) % len(stairs_mat)]
            b.V[n-b.y0, iz, ix] = stair(mat, f); b.tag[n-b.y0, iz, ix] = 5; st['계단블록'] += 1
        st['칸'] += 1; st['열린칸' if is_open else '덮인칸'] += 1
        feet[(xx, zz)] = H
        if d <= r-1.0: cv.walk.append((xx, n, zz, name))
    return feet, st

def flare_ravine(b, cv, feet, F, seed=0, open_d=7, amp=2.5):
    """열린 칸 둘레를 위로 갈수록 넓게(협곡 벽이 비스듬히 벌어지게) 깎는다: 바닥 위 k칸 높이에서 바깥으로 k*0.35(+노이즈) 칸."""
    P = props(); g = F['g']
    opn = {(x, z): H for (x, z), H in feet.items() if g[z-b.z0, x-b.x0]-int(math.floor(H)) <= open_d}
    if not opn: return 0
    m2 = np.zeros((b.nz, b.nx), bool); H2 = np.full((b.nz, b.nx), np.nan)
    for (x, z), H in opn.items(): m2[z-b.z0, x-b.x0] = True; H2[z-b.z0, x-b.x0] = H
    dist, ind = nd.distance_transform_edt(~m2, return_indices=True)
    Hn = H2[ind[0], ind[1]]
    nz2 = noise2(b.X, b.Z, 6, seed)
    n = 0
    zz, xx = np.nonzero((dist > 0) & (dist <= amp+2))
    for z, x in zip(zz, xx):
        base = int(math.floor(Hn[z, x])); gz = int(g[z, x])
        need = (dist[z, x]-0.5*nz2[z, x])/0.35       # 이 칸이 열리기 시작하는 바닥 위 높이
        y0 = base+int(math.ceil(need))
        for y in range(max(y0, base+2), gz+3):
            iy = y-b.y0
            if not (0 <= iy < b.ny) or b.lock[iy, z, x]: continue
            c = b.V[iy, z, x]
            if P['water'][c]: continue
            if P['solid'][c] or P['plant'][c]:
                b.V[iy, z, x] = AIR; b.tag[iy, z, x] = 1; cv.carved[iy, z, x] = True; n += 1
    return n
