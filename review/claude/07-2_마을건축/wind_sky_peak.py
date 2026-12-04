"""바람 하늘 신전 샘플 2차 3종 — 산 위 제단(12/04 사용자).

사용자: "일륜·월륜의 제단은 산 위에 존재하는 제단의 **형태**를 참고하라는 것이지 해·달·음양·대칭 컨셉이 아니었다."
그래서 해·달 짝, 동서 대칭 배치, 반쪽 무늬를 모두 뺐다. 가져온 것은 형태 하나: 계단밭 성역 위로 솟은 봉우리를
긴 오름길로 올라가면 꼭대기에 둥근 돌 제단 마당이 있다. 봉우리는 성역 가운데를 비껴 놓아 비대칭이다.
마을과 같은 재료(회색 돌·흰 띠·초가)에 자연 바위(돌·안산암·이끼 조약돌)를 더함. 창기둥은 제단 둘레 부러진 돌기둥 형태로만.

  A 뾰족 봉우리 제단 : 성역 북동쪽에 솟은 바위 봉우리, 둘레를 두 바퀴 감아 오르는 오름길, 꼭대기 제단.
  B 바위 기둥 제단   : 성역 서쪽의 깎아지른 바위 기둥(하늘기둥 형태), 절벽 벽면을 파고 도는 벼랑길, 꼭대기 제단.
  C 산마루 제단     : 성역을 가로질러 남서→북동으로 점점 높아지는 산마루, 비탈은 작은 계단밭, 마루 길을 따라 오름, 끝 봉우리 제단.
"""
import math
import numpy as np
from scipy import ndimage as ndi
from kit2 import Build, stairs, slab, st
from wind_sky import SY
import wind_sky_alt as A

ROCK = {'stone': 5, 'andesite': 4, 'cobblestone': 1, 'mossy_cobblestone': 1, 'tuff': 1}
GROUND = SY - 1                                          # 꼭대기 단 풀 윗면(설계 y)
DIRS = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}


def _noise(shape, seed, sigma):
    r = np.random.default_rng(seed).standard_normal(shape)
    n = ndi.gaussian_filter(r, sigma)
    return n / (n.std() + 1e-9)


_D = None


def summit_cap(X0, Z0, H):
    """꼭대기 단 가장자리에서 4칸 안쪽부터만 솟게(가장자리 쪽은 높이를 눌러 아래 단 위로 내밀지 않음)."""
    global _D
    import wind_sky as W
    if _D is None:
        lvl, moat, ox, oz, dF = W._footprint()
        _D = (ndi.distance_transform_edt(lvl == 3), ox, oz)
    D, ox, oz = _D
    nz, nx = H.shape
    zz, xx = np.mgrid[0:nz, 0:nx]
    d = D[zz + Z0 + oz, xx + X0 + ox]
    return np.minimum(H, GROUND + np.maximum(d - 4, 0) * 1.5).astype(int)


def put_hill(b, X0, Z0, H):
    """H[z, x] = 윗면 설계 y(GROUND 이하면 없음). 속은 돌, 겉은 기울기에 따라 풀·이끼·바위."""
    H = summit_cap(X0, Z0, H)
    b.hill = (X0, Z0, H)
    B = b.b
    pick = b.pick
    Hz, Hx = H.shape
    for z in range(Hz):
        for x in range(Hx):
            t = int(H[z, x])
            if t <= GROUND:
                continue
            nb = [H[min(Hz - 1, max(0, z + dz)), min(Hx - 1, max(0, x + dx))] for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            drop = t - min(nb)
            X, Z = X0 + x, Z0 + z
            for y in range(GROUND, t):
                B[(X, y, Z)] = 'stone' if t - y > 3 else pick(ROCK)
            if drop <= 1:
                B[(X, t, Z)] = 'moss_block' if (X * 13 + Z * 7) % 17 == 0 else 'grass_block[snowy=false]'
                if (X * 31 + Z * 17) % 9 == 0:
                    B[(X, t + 1, Z)] = 'short_grass'
                B[(X, t - 1, Z)] = 'dirt'
            elif drop <= 2:
                B[(X, t, Z)] = 'mossy_cobblestone' if (X + Z) % 3 == 0 else 'grass_block[snowy=false]'
            else:
                B[(X, t, Z)] = pick(ROCK)


def hill_at(b, x, z):
    X0, Z0, H = b.hill
    zi, xi = z - Z0, x - X0
    if 0 <= zi < H.shape[0] and 0 <= xi < H.shape[1]:
        return int(H[zi, xi])
    return GROUND


def raster(pts):
    """굽은 선(실수 점들) → 4방향으로 이어진 칸 줄."""
    cells = []
    for (x, z) in pts:
        c = (int(round(x)), int(round(z)))
        if cells and c == cells[-1]:
            continue
        if cells:
            px, pz = cells[-1]
            while abs(c[0] - px) + abs(c[1] - pz) > 1:                # 대각·건너뜀 메움
                if abs(c[0] - px) >= abs(c[1] - pz):
                    px += 1 if c[0] > px else -1
                else:
                    pz += 1 if c[1] > pz else -1
                cells.append((px, pz))
        cells.append(c)
    out = []
    seen = set()
    for c in cells:                                                    # 되돌아 겹친 칸 빼기
        if c not in seen:
            out.append(c); seen.add(c)
    return out


def trail(b, cells, y0, y1, half=1, wall_out=None, target=None):
    """오름길: 칸 줄을 따라 높이를 y0 → y1 로(한 칸에 최대 1) 올림. 오르는 칸은 돌계단, 평탄 칸은 돌 포장.
    길 칸 아래는 돌로 받치고, 위 4칸은 비움(봉우리를 파고 지나감). wall_out(x,z)->True 인 바깥 가장자리에 낮은 돌담."""
    B = b.b
    n = len(cells)
    rise = y1 - y0
    assert n - 1 >= rise, (n, rise)
    if target is None:
        hp = [y0 + (rise * i) // (n - 1) for i in range(n)]
    else:                                                              # 산 비탈 높이를 따르되 한 칸에 1까지, 끝은 y1
        hp = [y0]
        for i in range(1, n):
            hp.append(min(hp[-1] + 1, max(hp[-1], int(target[i]))))
        hp[-1] = y1
        for i in range(n - 2, -1, -1):
            hp[i] = min(max(hp[i], hp[i + 1] - 1), hp[i + 1])
    owner = {c: i for i, c in enumerate(cells)}                          # 가운데 줄이 먼저(옆 칸이 덮어 2칸 턱이 생기지 않게)
    center = set(cells)
    for i, (x, z) in enumerate(cells):
        j = min(i + 1, n - 1); k = max(i - 1, 0)
        dx, dz = cells[j][0] - cells[k][0], cells[j][1] - cells[k][1]
        dx, dz = (int(np.sign(dx)), 0) if abs(dx) >= abs(dz) else (0, int(np.sign(dz)))
        px, pz = -dz, dx
        for w in range(-half, half + 1):
            X, Z = x + px * w, z + pz * w
            if (X, Z) in center or ((X, Z) in owner and hp[owner[(X, Z)]] >= hp[i]):
                continue
            owner[(X, Z)] = i
    b.trail_cols = getattr(b, 'trail_cols', set()) | set(owner)
    for (X, Z), i in owner.items():
        h = hp[i]
        up = i > 0 and hp[i] > hp[i - 1]
        x, z = cells[i]
        j = min(i + 1, n - 1); k = max(i - 1, 0)
        dx, dz = cells[j][0] - cells[k][0], cells[j][1] - cells[k][1]
        f = DIRS[(int(np.sign(dx)), 0) if abs(dx) >= abs(dz) else (0, int(np.sign(dz)))]
        for y in range(GROUND, h):
            if (X, y, Z) not in B or 'grass' in B[(X, y, Z)] or B[(X, y, Z)] in ('dirt', 'short_grass'):
                B[(X, y, Z)] = 'stone' if y < h - 1 else 'stone_bricks'
        B[(X, h, Z)] = stairs('stone_brick', f) if up else ('polished_andesite' if (X + Z) % 3 else 'smooth_stone')
        for y in range(h + 1, h + 5):
            B.pop((X, y, Z), None)
    if wall_out:
        for (X, Z), i in owner.items():
            h = hp[i]
            for ddx, ddz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (X + ddx, Z + ddz)
                if q in owner or not wall_out(*q):
                    continue
                tq = max([y for y in range(GROUND, h + 6) if (q[0], y, q[1]) in B] or [GROUND])
                if tq <= h - 2 and (X * 5 + Z * 3) % 4 != 0:
                    B[(q[0], h, q[1])] = b.pick(ROCK)
                    B[(q[0], h + 1, q[1])] = 'stone_brick_wall'
                    for y in range(tq + 1, h):
                        B[(q[0], y, q[1])] = b.pick(ROCK)
    return hp


def summit_altar(b, cx, cz, y, R=10, arrive=(0, 1), seed=0):
    """꼭대기 제단 마당: 둥근 돌 마당(흰 테) → 가운데 2단 제단(계단 넷) → 제단 위 깎은 돌 받침과 등.
    둘레에 높이가 제각각인 부러진 창 모양 돌기둥(창기둥 형태), 오름길이 닿는 쪽은 사다리꼴 돌문."""
    B = b.b
    rng = np.random.default_rng(seed)
    for X in range(-R - 1, R + 2):
        for Z in range(-R - 1, R + 2):
            r = math.hypot(X, Z)
            if r <= R + 0.5:
                for yy in range(GROUND, y):
                    if (cx + X, yy, cz + Z) not in B:
                        B[(cx + X, yy, cz + Z)] = 'stone'
                B[(cx + X, y, cz + Z)] = 'calcite' if r > R - 0.6 else ('smooth_stone' if int(r) % 3 == 0 else 'polished_andesite')
                for yy in range(y + 1, y + 6):
                    B.pop((cx + X, yy, cz + Z), None)
    for (hw, dy) in ((3, 1), (2, 2)):                                      # 가운데 2단 제단
        for X in range(-hw, hw + 1):
            for Z in range(-hw, hw + 1):
                B[(cx + X, y + dy, cz + Z)] = 'chiseled_stone_bricks' if max(abs(X), abs(Z)) == hw else 'polished_andesite'
        for (ax, az) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Z = ax * (hw + 1), az * (hw + 1)
            B[(cx + X, y + dy, cz + Z)] = stairs('stone_brick', DIRS[(-ax, -az)])
    B[(cx, y + 3, cz)] = 'chiseled_stone_bricks'; B[(cx, y + 4, cz)] = 'calcite'
    B[(cx, y + 5, cz)] = st('lantern', hanging=False, waterlogged=False)
    ang0 = math.atan2(arrive[1], arrive[0])
    k = 0
    for i in range(7):                                                     # 둘레 돌기둥(문 쪽 비움, 간격 들쭉날쭉)
        a = ang0 + math.radians(40 + i * 40 + rng.uniform(-8, 8))
        px, pz = cx + round((R - 2.5) * math.cos(a)), cz + round((R - 2.5) * math.sin(a))
        H = int(rng.integers(3, 6)) if i % 3 == 1 else int(rng.integers(5, 9))     # 세계 상한 Y319 안
        A.spear(b, px, pz, y + 1, H, broken=(i % 3 == 1))
        k += 1
    gx, gz = cx + round((R - 0.5) * math.cos(ang0)), cz + round((R - 0.5) * math.sin(ang0))   # 사다리꼴 돌문
    ax, az = (1, 0) if abs(arrive[0]) >= abs(arrive[1]) else (0, 1)
    px_, pz_ = az, ax
    for w in range(-4, 5):
        X, Z = gx + px_ * w, gz + pz_ * w
        for yy in range(y + 1, y + 8):
            hy = yy - y
            if (hy <= 4 and abs(w) <= 2) or (hy == 5 and abs(w) <= 1):
                continue
            if abs(w) == 4 and hy > 5:
                continue
            B[(X, yy, Z)] = 'chiseled_stone_bricks' if hy == 6 and abs(w) <= 2 else ('polished_andesite' if (w + yy) % 3 else 'andesite')
        B[(X, y + 8, Z)] = slab('polished_andesite') if abs(w) <= 3 else None


def plaza(b, cx, cz, R, y=GROUND):
    for X in range(-R, R + 1):
        for Z in range(-R, R + 1):
            if math.hypot(X, Z) <= R and (cx + X, y + 1, cz + Z) not in b.b:
                b.b[(cx + X, y, cz + Z)] = 'polished_andesite' if (X * 3 + Z) % 5 else 'smooth_stone'
                b.b.pop((cx + X, y + 1, cz + Z), None)


def _finish(b, name, lvl, ox, oz, dF, keep):
    n = A.houses(b, lvl, ox, oz, dF, keep, n=18)
    b.b = {k: v for k, v in b.b.items() if v is not None}
    b.meta = {'houses': n}
    b.name = name
    return b


# ---------------- A 뾰족 봉우리 ----------------
def peak_a(seed=1461):
    b = Build('바람 산 위 제단 샘플 A 뾰족 봉우리', seed)
    lvl, ox, oz, dF = A.base(b)
    PX, PZ, RB, TOP, RT = 30, -24, 50, 64, 11
    X0, Z0 = PX - RB - 12, PZ - RB - 12
    n = 2 * (RB + 12) + 1
    zz, xx = np.mgrid[0:n, 0:n]
    dx, dz = xx + X0 - PX, zz + Z0 - PZ
    ang = np.arctan2(dz, dx)
    fac = lambda a: 1 + 0.17 * np.cos(2 * a - 0.7) + 0.08 * np.sin(3 * a + 1.3)     # 둥글지 않은 밑동
    r = np.hypot(dx, dz) * fac(ang)
    t = np.clip((RB - r) / (RB - RT - 1), 0, 1)                        # 비탈 = 오름길이 도는 기울기(길이 비탈 위에 얹힘)
    h = GROUND + (TOP - GROUND) * t + 1.0 * _noise((n, n), seed, 3) * (t > 0.03) * (t < 0.97)
    H = np.where(r <= RT, TOP, np.maximum(h, GROUND)).astype(int)
    put_hill(b, X0, Z0, H)
    a0 = math.atan2(0 - PZ, 0 - PX)                                    # 성역 가운데 쪽에서 시작, 두 바퀴 감아 오름
    pts = []
    turns = 2.1
    for k in range(5000):
        u = k / 4999
        a = a0 - 2 * math.pi * turns * u
        rr = (RB + 1 - (RB - RT - 1) * u) / fac(a)
        pts.append((PX + rr * math.cos(a), PZ + rr * math.sin(a)))
    cells = raster(pts)
    trail(b, cells, GROUND, TOP, half=1, target=[hill_at(b, x, z) for x, z in cells])
    end = cells[-1]
    summit_altar(b, PX, PZ, TOP, R=RT, arrive=(end[0] - PX, end[1] - PZ), seed=seed)
    sx, sz = cells[0]
    plaza(b, sx - 6, sz + 6, 9)
    A.pavilion(b, sx - 10, sz + 10, SY, hw=3, h=4)
    return _finish(b, '바람 산 위 제단 샘플 A — 뾰족 봉우리(비탈을 감아 오르는 오름길·꼭대기 돌 제단)', lvl, ox, oz, dF,
                   [(PX - RB - 8, PZ - RB - 8, PX + RB + 8, PZ + RB + 8), (sx - 22, sz - 6, sx + 4, sz + 24)])


# ---------------- B 바위 기둥 ----------------
def peak_b(seed=1462):
    b = Build('바람 산 위 제단 샘플 B 바위 기둥', seed)
    lvl, ox, oz, dF = A.base(b)
    PX, PZ, RT, TOP = -62, 20, 10, 64
    k_slope = 2.6
    RB = RT + (TOP - GROUND) / k_slope + 8
    X0, Z0 = int(PX - RB - 6), int(PZ - RB - 6)
    n = int(2 * (RB + 6)) + 1
    zz, xx = np.mgrid[0:n, 0:n]
    dx, dz = xx + X0 - PX, zz + Z0 - PZ
    ang = np.arctan2(dz, dx)
    r = np.hypot(dx, dz) * (1 + 0.12 * np.cos(3 * ang + 0.4) + 0.07 * np.sin(5 * ang))
    cliff = TOP - (r - RT) * k_slope
    skirt = GROUND + 7 * np.clip(1 - (r - RT - (TOP - GROUND - 7) / k_slope) / 8, 0, 1)        # 밑동 바위 비탈
    h = np.maximum(cliff, skirt) + 1.5 * _noise((n, n), seed, 2) * (np.maximum(cliff, skirt) > GROUND + 1)
    H = np.clip(h, GROUND, TOP).astype(int)
    H[r <= RT] = TOP
    put_hill(b, X0, Z0, H)
    # 벼랑길: 성역 가운데 쪽 벼랑면 하나를 지그재그(세 굽이)로 올라 꼭대기로. 길 높이는 그 자리 벼랑 높이를 따름
    a0 = math.atan2(-6 - PZ, 0 - PX)
    rs, re = RT + (TOP - GROUND) / k_slope + 1, RT + 1.5
    legs, S = 3, 1.0
    pts = [(PX + (rs + 10 - 10 * u) * math.cos(a0 - S), PZ + (rs + 10 - 10 * u) * math.sin(a0 - S)) for u in np.linspace(0, 1, 40)]
    for k in range(legs):
        for u in np.linspace(0, 1, 900):
            a = a0 + ((-S + 2 * S * u) if k % 2 == 0 else (S - 2 * S * u))
            rr = rs + (re - rs) * (k + u) / legs
            pts.append((PX + rr * math.cos(a), PZ + rr * math.sin(a)))
    cells = raster(pts)
    trail(b, cells, GROUND, TOP, half=1, wall_out=lambda x, z: True, target=[hill_at(b, x, z) for x, z in cells])
    end = cells[-1]
    summit_altar(b, PX, PZ, TOP, R=RT, arrive=(end[0] - PX, end[1] - PZ), seed=seed)
    sx, sz = cells[0]
    plaza(b, sx, sz, 8)
    return _finish(b, '바람 산 위 제단 샘플 B — 바위 기둥(절벽을 파고 도는 벼랑길·꼭대기 돌 제단)', lvl, ox, oz, dF,
                   [(int(PX - RB - 4), int(PZ - RB - 4), int(PX + RB + 4), int(PZ + RB + 4)), (sx - 12, sz - 12, sx + 12, sz + 12)])


# ---------------- C 산마루 ----------------
def peak_c(seed=1463):
    b = Build('바람 산 위 제단 샘플 C 산마루', seed)
    lvl, ox, oz, dF = A.base(b)
    ctrl = [(-95, 50), (-60, 40), (-22, 32), (12, 10), (40, -12), (58, -26)]   # 남서 → 북동으로 굽은 마루
    spine = []
    for i in range(len(ctrl) - 1):
        (x1, z1), (x2, z2) = ctrl[i], ctrl[i + 1]
        for u in np.linspace(0, 1, 80, endpoint=False):
            spine.append((x1 + (x2 - x1) * u, z1 + (z2 - z1) * u))
    spine.append(ctrl[-1])
    sp = np.array(spine)
    sp = ndi.gaussian_filter1d(sp, 12, axis=0, mode='nearest')            # 부드럽게 굽힘
    L = len(sp)
    TOP = 63
    hs = GROUND + 2 + (TOP - GROUND - 2) * (np.arange(L) / (L - 1)) ** 1.5   # 끝으로 갈수록 가파름
    X0, Z0 = int(sp[:, 0].min()) - 40, int(sp[:, 1].min()) - 40
    nx, nz = int(sp[:, 0].max()) + 40 - X0, int(sp[:, 1].max()) + 40 - Z0
    zz, xx = np.mgrid[0:nz, 0:nx]
    from scipy.spatial import cKDTree
    tree = cKDTree(sp)
    d, idx = tree.query(np.stack([xx.ravel() + X0, zz.ravel() + Z0], 1))
    d = d.reshape(nz, nx); idx = idx.reshape(nz, nx)
    width = 12 + 12 * (idx / (L - 1))                                     # 높은 쪽이 넓음
    crest = hs[idx]
    fall = (crest - GROUND) * np.clip(d / width, 0, 1) ** 1.2
    h = crest - fall + 1.2 * _noise((nz, nx), seed, 4) * (d < width * 0.85)     # 마루 밖 평지엔 잡음 없음
    ex, ez = sp[-1]
    dend = np.hypot(xx + X0 - ex, zz + Z0 - ez)
    cone = TOP - np.maximum(dend - 11, 0) * 1.1
    in_cone = cone > h + 1                                                # 끝 봉우리가 마루보다 높은 곳
    h = np.maximum(h, cone)                                               # 끝 봉우리: 제단 마당 둘레가 비탈로 이어짐(돌 원통 없게)
    H = np.maximum(h, GROUND)
    flank = (d > 3) & (H > GROUND + 1) & ~in_cone                         # 봉우리는 계단밭 없이(동심 고리 띠 방지)                                    # 비탈은 작은 계단밭(높이 3씩)
    Hq = np.where(flank, GROUND + np.floor((H - GROUND) / 3) * 3, H).astype(int)
    put_hill(b, X0, Z0, Hq)
    for z in range(nz):                                                   # 계단밭 석축 겉(풀 아래 돌쌓기)
        for x in range(nx):
            t = Hq[z, x]
            if t <= GROUND:
                continue
            for dx_, dz_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                zq, xq = z + dz_, x + dx_
                if 0 <= zq < nz and 0 <= xq < nx and Hq[zq, xq] <= t - 3 and flank[z, x]:
                    for y in range(Hq[zq, xq] + 1, t):
                        b.b[(x + X0, y, z + Z0)] = b.pick(A.GRAY)
                    break
    PX, PZ = int(sp[-1][0]), int(sp[-1][1])
    cells = [c for c in raster([tuple(p) for p in sp]) if math.hypot(c[0] - PX, c[1] - PZ) > 11.5]   # 제단 마당 바로 앞에서 끝
    tgt = [int(hs[tree.query((x, z))[1]]) for x, z in cells]
    hp = trail(b, cells, GROUND, TOP, half=2, target=tgt)
    for i in range(0, len(cells), 34):                                    # 마루 길 옆 돌기둥(높이·쪽 들쭉날쭉)
        if 10 < i < len(cells) - 30:
            x, z = cells[i]
            s = 1 if (i // 34) % 2 else -1
            j = min(i + 1, len(cells) - 1)
            ddx, ddz = cells[j][0] - x, cells[j][1] - z
            qx, qz = x - ddz * 5 * s, z + ddx * 5 * s
            if any((qx + a, qz + c) in b.trail_cols for a in range(-2, 3) for c in range(-2, 3)):
                continue
            A.spear(b, qx, qz, hp[i] + 1, 8 + (i * 7) % 6, broken=(i % 3 == 0))
    mid = len(cells) // 2                                                 # 중턱 쉼터 정자
    x, z = cells[mid]
    j = min(mid + 1, len(cells) - 1)
    ddx, ddz = cells[j][0] - x, cells[j][1] - z
    qx, qz = x + ddz * 11, z - ddx * 11
    for X in range(-4, 5):
        for Z in range(-4, 5):
            if any((qx + X + a, qz + Z + c) in b.trail_cols for a in (-1, 0, 1) for c in (-1, 0, 1)):
                continue
            for y in range(GROUND, hp[mid]):
                b.b.setdefault((qx + X, y, qz + Z), 'stone')
            b.b[(qx + X, hp[mid], qz + Z)] = 'polished_andesite'
            for y in range(hp[mid] + 1, hp[mid] + 6):
                b.b.pop((qx + X, y, qz + Z), None)
    A.pavilion(b, qx, qz, hp[mid] + 1, hw=3, h=4)
    summit_altar(b, PX, PZ, TOP, R=10, arrive=(cells[-1][0] - PX, cells[-1][1] - PZ), seed=seed)
    sx, sz = cells[0]
    plaza(b, sx - 4, sz + 4, 9)
    keep = []
    for i in range(0, len(cells), 6):
        x, z = cells[i]
        w = int(12 + 12 * i / max(1, len(cells) - 1)) + 4
        keep.append((x - w, z - w, x + w, z + w))
    keep.append((sx - 16, sz - 8, sx + 8, sz + 16))
    rr = int(11 + (TOP - GROUND) / 1.1) + 3                                # 끝 봉우리 비탈 전체
    keep.append((PX - rr, PZ - rr, PX + rr, PZ + rr))
    return _finish(b, '바람 산 위 제단 샘플 C — 산마루(계단밭 비탈·마루 길·끝 봉우리 돌 제단)', lvl, ox, oz, dF, keep)


SAMPLES = [
    ('maya_sky_temple_pa', '산 위 제단 A 뾰족 봉우리', peak_a),
    ('maya_sky_temple_pb', '산 위 제단 B 바위 기둥', peak_b),
    ('maya_sky_temple_pc', '산 위 제단 C 산마루', peak_c),
]
