"""바람 하늘 신전 샘플 3차 3종 — 거대한 신전 하나, 창기둥·하늘기둥 형태가 축(12/04 사용자).

사용자: "1. 거대한 신전 하나만 존재. 2. 창기둥과 하늘기둥을 주축으로 디자인 설계할 것."
형태만 가져온다(앞 지적: 참고작 이름의 상징을 주제로 삼지 않음):
  - 하늘기둥(Sky Pillar) : 높이 솟은 둥근 탑. 층마다 몸통이 줄어드는 계단식 원통, 낡아 금 간 벽, 꼭대기는 지붕 없는 너른 단.
  - 창기둥(Spear Pillar) : 산꼭대기의 지붕 없는 폐허 마당. 하늘을 찌르는 높은 돌기둥들이 남아 있고 일부는 부러지거나 쓰러짐.
고원 위에는 신전 하나만 둔다(마을 돌집·따로 솟은 산 없음). 계단식 기단(고원 둑)과 들머리 돌문은 그대로.
해·달 짝, 좌우 대칭 배치, 반쪽 무늬는 쓰지 않는다. 오름 계단은 층마다 방향을 바꿔 감아 오른다(비대칭).

  A 하늘기둥 대탑 : 너른 계단식 원통 탑(5층) — 꼭대기가 창기둥 폐허 마당(부러진 돌기둥 둘레). 남쪽 문에서 창기둥 참배로.
  B 창기둥 대성역 : 3단 돌 대지 위에 거대한 돌기둥 숲(서 있는 것·부러진 것·쓰러진 것), 가장 높은 단 구석에 하늘기둥 탑 밑동.
  C 하늘기둥 첨탑 : 높은 원통 탑 하나(반지름 13–14), 바깥 벽을 나선 계단이 감아 오름 — 둘레를 거대한 창기둥 두 겹이 성글게 에워쌈.
"""
import math
import numpy as np
from kit2 import Build, stairs, slab, st
from wind_sky import SY, FACE
import wind_sky_alt as A

GRAY = A.GRAY
WEATHER = {'stone_bricks': 5, 'mossy_stone_bricks': 3, 'cracked_stone_bricks': 3, 'andesite': 1, 'tuff_bricks': 1}
GROUND = SY - 1


def _course(b, y, y0, y1):
    if y == y1:
        return 'calcite' if b.rng.random() < 0.6 else b.pick(WEATHER)
    if y == y0:
        return 'polished_andesite'
    return b.pick(WEATHER)


def drum(b, cx, cz, y0, y1, R, seed=0, notch=0.06, pil=True):
    """둥근 몸통 한 층(y0..y1, 윗면 y1). 벽은 낡은 돌, 윗면 테는 흰 띠, 벽기둥(바깥 1칸 돌출)이 성글게.
    notch: 윗면 테가 무너진 칸 비율(폐허)."""
    B = b.b
    rng = np.random.default_rng(seed)
    for X in range(-R - 1, R + 2):
        for Z in range(-R - 1, R + 2):
            d = math.hypot(X, Z)
            if d > R + 0.5:
                continue
            edge = d > R - 0.7
            for y in range(y0, y1 + 1):
                B[(cx + X, y, cz + Z)] = _course(b, y, y0, y1) if edge else 'stone'
            if not edge:
                B[(cx + X, y1, cz + Z)] = 'polished_andesite' if (X * 7 + Z * 3) % 5 else b.pick({'smooth_stone': 2, 'cracked_stone_bricks': 1, 'andesite': 1})
    n = max(8, int(2 * math.pi * R / 7)) if pil else 0
    a0 = rng.uniform(0, 2 * math.pi)
    for i in range(n):                                                   # 벽기둥(간격 조금씩 들쭉날쭉)
        a = a0 + 2 * math.pi * i / n + rng.uniform(-0.08, 0.08)
        X, Z = round((R + 1) * math.cos(a)), round((R + 1) * math.sin(a))
        for y in range(y0, y1):
            B[(cx + X, y, cz + Z)] = 'calcite' if y == y1 - 1 else ('polished_andesite' if y == y0 else b.pick(GRAY))
    b.drums = getattr(b, 'drums', []) + [(cx, cz, R, y1)]


def flight(b, cx, cz, R, top, h, ax, az, sgn, w=3):
    """원통(반지름 R, 윗면 top) 벽에 붙어 접선 방향으로 오르는 곧은 돌계단 h칸(폭 w).
    맨 위 칸이 (ax,az) 축 위 벽 바로 바깥, 아래로 갈수록 접선(sgn 쪽)으로 멀어짐."""
    B = b.b
    tx, tz = -az * sgn, ax * sgn                                         # 접선
    face = FACE[(-tx, -tz)]                                              # 오르는 쪽 = 축으로 돌아오는 쪽
    for j in range(h):
        y = top - j
        for k in range(1, w + 1):
            X = cx + ax * (R + k) + tx * j
            Z = cz + az * (R + k) + tz * j
            if math.hypot(X - cx, Z - cz) <= R + 0.5:
                continue
            B[(X, y, Z)] = stairs('stone_brick', face) if j < h - 1 or True else 'stone_bricks'
            for yy in range(top - h + 1, y):
                B[(X, yy, Z)] = 'stone_bricks'
            for yy in range(y + 1, y + 4):
                B.pop((X, yy, Z), None)
    return (cx + ax * (R + 2) + tx * (h - 1), cz + az * (R + 2) + tz * (h - 1))


def tower(b, cx, cz, tiers, y0=SY, seed=0, dirs=None):
    """계단식 원통 탑. tiers = [(R, h), ...] 아래부터. 층마다 접선 계단 하나, 방향은 dirs 순서(감아 오름).
    돌려줌: 층 윗면 y 목록."""
    tops = []
    prev = y0 - 1
    dirs = dirs or [((0, 1), 1), ((1, 0), 1), ((0, -1), 1), ((-1, 0), 1)]
    for i, (R, h) in enumerate(tiers):
        top = prev + h
        drum(b, cx, cz, prev + 1, top, R, seed=seed + i)
        (ax, az), sgn = dirs[i % len(dirs)]
        flight(b, cx, cz, R, top, h, ax, az, sgn)
        tops.append(top)
        prev = top
    return tops


def tiers_for(R_top, hs):
    """꼭대기 반지름과 층 높이들(위에서부터)로, 아래층이 접선 계단을 받칠 만큼 넓은 반지름을 계산."""
    Rs = [R_top]
    for h in hs[:-1]:
        R = Rs[-1]
        Rs.append(int(math.ceil(math.hypot(R + 3, h))) + 2)
    return list(zip(Rs[::-1], hs[::-1]))


def giant_spear(b, cx, cz, y0, H, broken=None, seed=0):
    """거대한 창 모양 돌기둥: 받침 7×7 두 단 → 굵은 몸(반지름 2) → 가는 몸(1) → 한 칸 창끝(돌담+끝 막대).
    broken = 0..1 이면 그 높이 비율에서 부러짐(윗단 들쭉날쭉, 밑에 잔해)."""
    B = b.b
    rng = np.random.default_rng(seed)
    if y0 == SY and not _on_grass(b, cx, cz, 4):                       # 고원 바닥이면 길·문 위는 피함
        return None
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            if abs(dx) + abs(dz) <= 5:
                B[(cx + dx, y0, cz + dz)] = 'polished_andesite'
            if max(abs(dx), abs(dz)) <= 2:
                B[(cx + dx, y0 + 1, cz + dz)] = 'chiseled_stone_bricks' if max(abs(dx), abs(dz)) == 2 else 'stone_bricks'
    top = y0 + 2 + H
    cut = None if broken is None else y0 + 2 + int(H * broken)
    for y in range(y0 + 2, top):
        f = (y - y0 - 2) / H
        r = 2 if f < 0.38 else (1 if f < 0.75 else 0)
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if r == 2 and abs(dx) + abs(dz) > 3:
                    continue
                if r == 1 and abs(dx) + abs(dz) > 1:
                    continue
                if cut is not None and y >= cut + ((dx * 3 + dz * 5) % 3):
                    continue
                B[(cx + dx, y, cz + dz)] = 'calcite' if (y - y0) % 7 == 0 else b.pick(WEATHER)
    if cut is None:
        B[(cx, top, cz)] = 'stone_brick_wall'; B[(cx, top + 1, cz)] = 'end_rod[facing=up]'
        return top + 1
    for k in range(int(rng.integers(3, 7))):                             # 부러진 조각
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(3.5, 7)
        X, Z = cx + round(r * math.cos(a)), cz + round(r * math.sin(a))
        if (X, y0, Z) not in B and (X, y0 - 1, Z) in B:                    # 받침 없는 허공엔 놓지 않음
            B[(X, y0, Z)] = b.pick({'cracked_stone_bricks': 2, 'mossy_cobblestone': 1, 'stone_bricks': 1})
    return cut


def _on_grass(b, x, z, r):
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            v = b.b.get((x + dx, GROUND, z + dz), '')
            if not (v.startswith('grass') or v == 'moss_block') or (x + dx, SY, z + dz) in b.b and b.b[(x + dx, SY, z + dz)] not in ('short_grass',):
                return False
    return True


def fallen(b, x0, z0, y0, L, ax, az):
    """쓰러진 기둥 토막: 십자 단면(반지름 1) 원기둥이 땅에 누움, 중간 두 군데 끊김."""
    B = b.b
    if y0 == SY and not all(_on_grass(b, x0 + ax * t, z0 + az * t, 2) for t in range(0, L, 3)):
        return
    gaps = {L // 3, L // 3 + 1, 2 * L // 3 + 1}
    for t in range(L):
        if t in gaps:
            continue
        X, Z = x0 + ax * t, z0 + az * t
        px, pz = az, ax
        if any((X + px * u, y0 - 1, Z + pz * u) not in B for u in (-1, 0, 1)):   # 단 밖으로 삐져나간 토막은 놓지 않음
            continue
        for (u, v) in ((0, 0), (1, 0), (-1, 0), (0, 1)):
            B[(X + px * u, y0 + v, Z + pz * u)] = 'calcite' if t % 7 == 0 else b.pick(WEATHER)


def ruin_floor(b, cx, cz, R, y, seed):
    """꼭대기 폐허 마당 바닥: 금 간 돌·이끼 덩어리(잡음), 테는 흰 띠."""
    B = b.b
    rng = np.random.default_rng(seed)
    for X in range(-R, R + 1):
        for Z in range(-R, R + 1):
            d = math.hypot(X, Z)
            if d <= R - 0.7:
                q = rng.random()
                B[(cx + X, y, cz + Z)] = ('mossy_stone_bricks' if q < 0.12 else 'cracked_stone_bricks' if q < 0.3 else
                                          'smooth_stone' if q < 0.45 else 'polished_andesite')


def dais(b, cx, cz, y, seed):
    """가운데 단(제단 자리): 3단으로 줄어드는 네모 단, 단마다 한쪽(어긋나게)에만 계단, 꼭대기 깎은 돌 받침과 등."""
    B = b.b
    for (hw, dy, ax, az) in ((5, 1, 0, 1), (3, 2, 1, 0), (2, 3, 0, 1)):
        for X in range(-hw, hw + 1):
            for Z in range(-hw, hw + 1):
                B[(cx + X, y + dy, cz + Z)] = 'chiseled_stone_bricks' if max(abs(X), abs(Z)) == hw else 'polished_andesite'
        for w in (-1, 0, 1):
            X, Z = ax * (hw + 1) + az * w, az * (hw + 1) + ax * w
            B[(cx + X, y + dy, cz + Z)] = stairs('stone_brick', FACE[(-ax, -az)])
    B[(cx, y + 4, cz)] = 'chiseled_stone_bricks'
    B[(cx, y + 5, cz)] = st('lantern', hanging=False, waterlogged=False)


def spear_ring(b, cx, cz, y, Rr, n, seed, hmin, hmax, skip_arc=None, ymax=77):
    """둘레 창기둥: 각도·높이·부러짐 제각각, skip_arc=(각, 폭) 자리는 비움(계단 도착)."""
    rng = np.random.default_rng(seed)
    a0 = rng.uniform(0, 2 * math.pi)
    for i in range(n):
        a = a0 + 2 * math.pi * i / n + rng.uniform(-0.15, 0.15)
        if skip_arc and abs((a - skip_arc[0] + math.pi) % (2 * math.pi) - math.pi) < skip_arc[1]:
            continue
        if rng.random() < 0.12:                                          # 빠진 자리
            continue
        X, Z = cx + round(Rr * math.cos(a)), cz + round(Rr * math.sin(a))
        H = int(rng.integers(hmin, hmax + 1))
        H = min(H, ymax - 2 - (y + 2))
        br = None if rng.random() < 0.55 else float(rng.uniform(0.35, 0.7))
        giant_spear(b, X, Z, y, H, broken=br, seed=seed + i)


def _finish(b, name):
    b.b = {k: v for k, v in b.b.items() if v is not None}
    b.meta = {'houses': 0}
    b.name = name
    return b


DIRS_A = [((0, 1), 1), ((1, 0), -1), ((0, -1), 1), ((-1, 0), 1), ((0, 1), -1), ((1, 0), 1), ((0, -1), -1)]


# ---------------- A 하늘기둥 대탑 ----------------
def pillar_a(seed=1471):
    b = Build('바람 기둥 신전 샘플 A 하늘기둥 대탑', seed)
    lvl, ox, oz, dF = A.base(b)
    cx, cz = 12, -12
    tiers = tiers_for(26, [8, 8, 7, 7, 6])                               # 위층부터 높이 → 아래 넓게
    tops = tower(b, cx, cz, tiers, seed=seed, dirs=DIRS_A)
    T = tops[-1]
    Rt = tiers[-1][0]
    ruin_floor(b, cx, cz, Rt, T, seed)
    dais(b, cx + 3, cz - 2, T, seed)
    arr = math.atan2(*(lambda d: (d[0][1], d[0][0]))(DIRS_A[(len(tiers) - 1) % len(DIRS_A)]))
    spear_ring(b, cx, cz, T + 1, Rt - 4, 12, seed + 7, 8, 14, skip_arc=(arr, 0.45))
    fallen(b, cx - 9, cz + 6, T + 1, 9, 1, 0)
    for i, (R, h) in enumerate(tiers[:-1]):                              # 층 테라스에 창기둥 몇 개
        y = tops[i] + 1
        Rn = tiers[i + 1][0]
        mid = (R + Rn) / 2 + 1
        rng = np.random.default_rng(seed + 50 + i)
        for k in range(3 + (i < 2)):
            a = rng.uniform(0, 2 * math.pi)
            X, Z = cx + round(mid * math.cos(a)), cz + round(mid * math.sin(a))
            if any(abs(X - p[0]) < 5 and abs(Z - p[1]) < 5 for p in getattr(b, 'stair_cols', [])):
                continue
            giant_spear(b, X, Z, y, int(rng.integers(6, 12)), broken=float(rng.uniform(0.3, 0.6)) if k % 2 else None, seed=seed + 60 + i * 5 + k)
    # 남쪽 문 → 탑 첫 계단까지 창기둥 참배로(한쪽씩 엇갈려, 높이 제각각)
    R0 = tiers[0][0]
    zs = list(range(cz + R0 + 12, 92, 11))
    rng = np.random.default_rng(seed + 99)
    for i, z in enumerate(zs):
        x = cx + (13 if i % 2 else -14) + int(rng.integers(-1, 3))
        giant_spear(b, x, z, SY, int(rng.integers(14, 30)), broken=float(rng.uniform(0.3, 0.6)) if i % 3 == 2 else None, seed=seed + 100 + i)
    fallen(b, cx + 18, cz + R0 + 20, SY, 12, 0, 1)
    return _finish(b, '바람 기둥 신전 샘플 A — 하늘기둥 대탑(계단식 원통 5층, 꼭대기 창기둥 폐허 마당, 창기둥 참배로)')


# ---------------- B 창기둥 대성역 ----------------
def platform(b, cx, cz, hx, hz, y0, y1, seed, cut=()):
    """모서리를 비스듬히 깎은 네모 돌 대지(y0..y1), 벽은 낡은 돌, 윗면 테 흰 띠."""
    B = b.b
    for X in range(-hx, hx + 1):
        for Z in range(-hz, hz + 1):
            if abs(X) + abs(Z) > hx + hz - 10:
                continue
            if any(c(X, Z) for c in cut):
                continue
            edge = (abs(X) >= hx or abs(Z) >= hz or abs(X) + abs(Z) >= hx + hz - 10 or
                    any(c(X + dx, Z + dz) for c in cut for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))))
            for y in range(y0, y1 + 1):
                B[(cx + X, y, cz + Z)] = _course(b, y, y0, y1) if edge else 'stone'
            if not edge:
                B[(cx + X, y1, cz + Z)] = 'polished_andesite' if (X * 5 + Z * 3) % 7 else 'smooth_stone'


def straight_stair(b, x, z, top, h, ax, az, w=5):
    """(x,z)에서 (ax,az) 쪽으로 내려가는 곧은 돌계단 h칸(맨 위가 top). 대지 벽 바깥에 붙임."""
    B = b.b
    face = FACE[(-ax, -az)]
    for j in range(h):
        y = top - j
        for k in range(-(w // 2), w // 2 + 1):
            X, Z = x + ax * j + az * k, z + az * j + ax * k
            B[(X, y, Z)] = stairs('stone_brick', face)
            for yy in range(top - h + 1, y):
                B[(X, yy, Z)] = 'stone_bricks'
            for yy in range(y + 1, y + 4):
                B.pop((X, yy, Z), None)


def pillar_b(seed=1472):
    b = Build('바람 기둥 신전 샘플 B 창기둥 대성역', seed)
    lvl, ox, oz, dF = A.base(b)
    cx, cz = 10, -8
    L = [(78, 56, 6), (58, 40, 6), (36, 26, 6)]                         # 3단 대지(반폭 x, 반폭 z, 높이)
    offs = [(0, 0), (-8, -5), (-18, -10)]                                # 위로 갈수록 북서로 치우침(비대칭)
    prev = SY - 1
    tops = []
    for i, (hx, hz, h) in enumerate(L):
        top = prev + h
        px, pz = cx + offs[i][0], cz + offs[i][1]
        platform(b, px, pz, hx, hz, prev + 1, top, seed + i)
        tops.append((px, pz, hx, hz, top))
        prev = top
    # 계단: 1단 남쪽(가운데서 동쪽으로 비낌), 2단 동쪽, 3단 남쪽(서쪽으로 비낌)
    p0 = tops[0]; straight_stair(b, p0[0] + 14, p0[1] + p0[3] + 1, p0[4], 6, 0, 1, w=7)
    p1 = tops[1]; straight_stair(b, p1[0] + p1[2] + 1, p1[1] + 6, p1[4], 6, 1, 0, w=5)
    p2 = tops[2]; straight_stair(b, p2[0] - 6, p2[1] + p2[3] + 1, p2[4], 6, 0, 1, w=5)
    # 1단 앞 계단 아래로 고원 바닥까지(대지 1단 높이 6 = 계단 6칸이라 바로 닿음)
    occupied = []

    def free(x, z, r):
        return all(math.hypot(x - q[0], z - q[1]) > r + q[2] for q in occupied)
    rng = np.random.default_rng(seed + 3)
    # 각 단 위 창기둥 숲(성긴 줄 + 흔들림, 단이 높을수록 기둥도 높음)
    for i, (px, pz, hx, hz, top) in enumerate(tops):
        inner = tops[i + 1] if i + 1 < len(tops) else None
        step = 15 - 2 * i
        for gx in range(-hx + 7, hx - 6, step):
            for gz in range(-hz + 7, hz - 6, step):
                x = px + gx + int(rng.integers(-3, 4)); z = pz + gz + int(rng.integers(-3, 4))
                if abs(x - px) + abs(z - pz) > hx + hz - 18:
                    continue
                if inner and abs(x - inner[0]) <= inner[2] + 5 and abs(z - inner[1]) <= inner[3] + 5:
                    continue
                if rng.random() < 0.2 or not free(x, z, 4):
                    continue
                if i == 2 and math.hypot(x - (px + 14), z - (pz - 8)) < 20:
                    continue
                H = int(rng.integers(18 + 6 * i, 30 + 6 * i))
                H = min(H, 77 - 4 - (top + 1))
                q = rng.random()
                if q < 0.15:
                    a = rng.integers(0, 4); ax, az = ((1, 0), (-1, 0), (0, 1), (0, -1))[a]
                    fallen(b, x, z, top + 1, int(rng.integers(9, 15)), ax, az)
                    occupied.append((x + ax * 6, z + az * 6, 7))
                    continue
                giant_spear(b, x, z, top + 1, H, broken=float(rng.uniform(0.3, 0.7)) if q < 0.45 else None, seed=seed + 10 * i + gx + gz)
                occupied.append((x, z, 4))
    # 가장 높은 단 동쪽 구석: 하늘기둥 탑 밑동(3층, 꼭대기 단)
    px, pz, hx, hz, top = tops[2]
    tcx, tcz = px + 14, pz - 8
    tt = tower(b, tcx, tcz, tiers_for(7, [7, 7, 6]), y0=top + 1, seed=seed + 40,
               dirs=[((0, 1), -1), ((-1, 0), 1), ((0, -1), -1)])
    ruin_floor(b, tcx, tcz, 7, tt[-1], seed + 41)
    dais(b, tcx, tcz, tt[-1], seed)
    return _finish(b, '바람 기둥 신전 샘플 B — 창기둥 대성역(3단 돌 대지 위 거대한 돌기둥 숲, 가장 높은 단에 하늘기둥 탑 밑동)')


# ---------------- C 하늘기둥 첨탑 ----------------
def helix(b, cx, cz, R, y0, y1, a0, w=3):
    """원통(반지름 R) 바깥 벽을 감아 오르는 나선 돌계단(폭 w, 바깥 낮은 돌담). 가운데 줄 기준 2칸에 1칸 오름.
    계단 칸 아래 한 칸만 받침(속은 비어 있는 나선 띠)."""
    B = b.b
    Rm = R + (w + 1) / 2
    total = (y1 - y0) * 2 / Rm                                         # 필요한 각(라디안)
    cells = {}
    for X in range(-R - w - 2, R + w + 3):
        for Z in range(-R - w - 2, R + w + 3):
            d = math.hypot(X, Z)
            if not (R + 0.5 < d <= R + w + 0.5):
                continue
            t = (math.atan2(Z, X) - a0) % (2 * math.pi)
            if t > total + 0.02:
                continue
            cells[(X, Z)] = (t, min(y1, y0 + int(t * Rm / 2)))
    for (X, Z), (t, y) in cells.items():
        tx, tz = -math.sin(a0 + t), math.cos(a0 + t)                    # 오르는 쪽(각이 커지는 쪽)
        f = (1, 0) if abs(tx) >= abs(tz) else (0, 1)
        f = (f[0] * (1 if tx >= 0 else -1), 0) if f[0] else (0, 1 if tz >= 0 else -1)
        nxt = (X + f[0], Z + f[1])
        up = nxt in cells and cells[nxt][1] > y
        B[(cx + X, y, cz + Z)] = stairs('stone_brick', FACE[f]) if up else ('polished_andesite' if (X + Z) % 3 else 'smooth_stone')
        if y > y0:
            B[(cx + X, y - 1, cz + Z)] = 'stone_bricks'
        for yy in range(y + 1, y + 4):
            B.pop((cx + X, yy, cz + Z), None)
    for (X, Z), (t, y) in cells.items():                               # 바깥 가장자리 돌담
        if math.hypot(X, Z) > R + w - 0.5 and y > y0 + 2 and (X * 3 + Z) % 5:
            for dX, dZ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (X + dX, Z + dZ)
                if q not in cells and math.hypot(*q) > R + w + 0.5:
                    B[(cx + q[0], y + 1, cz + q[1])] = 'stone_brick_wall'
                    B[(cx + q[0], y, cz + q[1])] = b.pick(WEATHER)
    return cells


def pillar_c(seed=1473):
    b = Build('바람 기둥 신전 샘플 C 하늘기둥 첨탑', seed)
    lvl, ox, oz, dF = A.base(b)
    cx, cz = 8, -14
    R, top = 13, 66
    drum(b, cx, cz, SY, top, R, seed=seed, pil=False)                    # 몸통 하나(벽기둥 없음: 나선 계단이 벽에 붙음)
    for y in range(SY + 7, top, 8):                                      # 층 띠(가로 흰 줄 대신 깎은 돌 띠, 군데군데 금)
        for X in range(-R - 1, R + 2):
            for Z in range(-R - 1, R + 2):
                k = (cx + X, y, cz + Z)
                if k in b.b and abs(math.hypot(X, Z) - R) < 0.7 and (X * 7 + Z * 3 + y) % 6:
                    b.b[k] = 'chiseled_stone_bricks'
    helix(b, cx, cz, R, SY, top, a0=math.pi / 2)                     # 남쪽에서 출발해 한 바퀴 가까이 감아 오름
    ruin_floor(b, cx, cz, R, top, seed)
    dais(b, cx - 2, cz + 1, top, seed)
    rng = np.random.default_rng(seed + 2)
    for i in range(5):                                                   # 꼭대기 둘레 낮은 창기둥 몇 개(세계 상한 안)
        a = math.pi / 2 + 0.9 + i * 1.05 + rng.uniform(-0.2, 0.2)
        giant_spear(b, cx + round((R - 3) * math.cos(a)), cz + round((R - 3) * math.sin(a)), top + 1, int(rng.integers(3, 7)),
                    broken=0.5 if i == 2 else None, seed=seed + 30 + i)
    R0 = R + 3
    spear_ring(b, cx, cz, SY, R0 + 26, 13, seed + 5, 26, 44, skip_arc=(math.pi / 2, 0.3))
    spear_ring(b, cx, cz, SY, R0 + 50, 10, seed + 6, 14, 30, skip_arc=(math.pi / 2, 0.25))
    for k in range(4):
        a = rng.uniform(0, 2 * math.pi); r = R0 + rng.uniform(32, 44)
        x, z = cx + round(r * math.cos(a)), cz + round(r * math.sin(a))
        ax, az = ((1, 0), (0, 1), (-1, 0), (0, -1))[k]
        fallen(b, x, z, SY, int(rng.integers(10, 16)), ax, az)
    return _finish(b, '바람 기둥 신전 샘플 C — 하늘기둥 첨탑(높은 원통 탑 하나를 나선 계단이 감아 오름, 둘레를 거대한 창기둥 두 겹이 성글게 에워쌈)')


SAMPLES = [
    ('maya_sky_temple_qa', '기둥 신전 A 하늘기둥 대탑', pillar_a),
    ('maya_sky_temple_qb', '기둥 신전 B 창기둥 대성역', pillar_b),
    ('maya_sky_temple_qc', '기둥 신전 C 하늘기둥 첨탑', pillar_c),
]
