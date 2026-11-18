"""유적 4차(11/19 사용자 "너무 균형잡혀 있어. 레아 루카리아도 참고"): 동심원·좌우 대칭 뼈대를 버린다.

레아 루카리아(마술학원)에서 가져온 원리
- 성이 **한쪽으로 치우친 울퉁불퉁한 바위 언덕** 위에 선다. 언덕 가장자리는 맨 바위 절벽(붉은·회색 띠)과 옹벽이 섞인다.
- 건물은 높이마다 다르게 몰린다(꼭대기에 큰 성당·첨탑 무리, 아래로 갈수록 성기고 작음).
- 정문·계단·다리는 비스듬히 들어오고 굽어 오른다. 탑은 크기·높이·간격이 제각각.
툰드라 성(로데일식): 꼭대기(대성당)를 북동쪽으로 치우친 언덕 위에 두고 단을 등고선(불규칙)으로, 서쪽은 맨 바위 절벽, 정문은 남서쪽,
 굽은 큰 계단, 건물은 꼭대기·동쪽에 빽빽. 3차의 바닥·천장·속(gothic_house2)·대성당 속·용 시체를 그대로 씀.
평야 성터: 바깥 성벽 둘레를 굽은 불규칙 곡선, 안쪽 성·본성은 북동쪽으로 치우침, 탑 간격·크기 제각각, 해자도 불규칙. 3차 디테일 유지.
"""
import math
from kit2 import Build, st, stairs, slab, log, lantern, name_of, FULL, fill, column, disk, ring, M
import ruins3, ruins4, ruins5
from ruins3 import nz, ruined_wall, tower, tree, overgrow, RUIN, TRIM, RUBBLE
from ruins4 import CAP, TRIMC, DOME
from ruins5 import gothic_house2, cathedral_interior, corpse_dragon


def blob_r(theta, R, ph):
    """방향 theta 의 불규칙 반지름."""
    return R * (1 + 0.17 * math.sin(2 * theta + ph[0]) + 0.10 * math.sin(3 * theta + ph[1]) + 0.05 * math.sin(5 * theta + ph[2]))


def blob_d(x, z, cx, cz, R, ph):
    """중심 (cx,cz) 불규칙 둘레 기준 거리 비(1 = 둘레)."""
    th = math.atan2(z - cz, x - cx)
    return math.hypot(x - cx, z - cz) / blob_r(th, R, ph)


def blob_pt(theta, cx, cz, R, ph):
    r = blob_r(theta, R, ph)
    return int(round(cx + r * math.cos(theta))), int(round(cz + r * math.sin(theta)))


def irregular_towers(rng, n_min_gap=0.28, n_max_gap=0.62, skip=None):
    a = rng.uniform(0, 0.4); out = []
    while a < 2 * math.pi - 0.15:
        if not (skip and skip(a)):
            out.append(a)
        a += rng.uniform(n_min_gap, n_max_gap)
    return out


# ---------------------------------------------------------------- 툰드라 성 4차
def frozen_capital(seed=962):
    b = Build('툰드라 버려진 성(로데일식) 4차', seed)
    rng = b.rng
    RO = 168
    phO = [rng.uniform(0, 6.28) for _ in range(3)]
    PX, PZ = 46, -40                                  # 꼭대기(북동으로 치우침)
    phP = [rng.uniform(0, 6.28) for _ in range(3)]
    LV = [0, 18, 36, 54]

    def level(x, z):
        if blob_d(x, z, 0, 0, RO - 10, phO) > 1:
            return -1
        s = blob_d(x, z, PX, PZ, 150, phP)
        h = 1 - s
        return 3 if h > 0.62 else 2 if h > 0.38 else 1 if h > 0.13 else 0
    L = {}
    for x in range(-RO - 30, RO + 31):
        for z in range(-RO - 30, RO + 31):
            k = level(x, z)
            if k >= 0:
                L[(x, z)] = k
    west_cliff = lambda x, z: x < PX - 40 and nz(b, x, z, 30, 6) > -0.4     # 서쪽은 맨 바위 절벽
    ROCK = {'stone': 4, 'andesite': 2, 'tuff': 2, 'cobblestone': 1, 'granite': 1}
    for (x, z), k in L.items():
        top = LV[k]
        lo = min(LV[L.get((x + dx, z + dz), 0)] for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))) if k > 0 else 0
        if top == 0:
            b.set(x, -1, z, 'stone_bricks' if (x + z) % 5 else 'polished_andesite')
            continue
        if lo < top:                                   # 단 가장자리: 옹벽 또는 맨 바위
            rock = west_cliff(x, z)
            for y in range(lo, top + 1):
                if rock:
                    b.set(x, y, z, M(b, ROCK)() if (y + int(3 * nz(b, x, z, 9, 2))) % 7 else 'granite')
                else:
                    niche = (y - lo) % 10 in (3, 4, 5, 6) and (x * 7 + z * 13) % 11 in (0, 1) and top - y > 3
                    b.set(x, y, z, None if niche else M(b, CAP)())
            if not rock and (x + z) % 2 == 0:
                b.set(x, top + 1, z, M(b, CAP)())
        else:
            b.set(x, top, z, 'polished_andesite' if (x % 6 == 0 or z % 6 == 0) else ('cracked_stone_bricks' if rng.random() < 0.1 else 'stone_bricks'))
            b.set(x, top - 1, z, 'stone')
    # 바깥 성벽(불규칙 둘레, 70% 남음) + 크기·간격 제각각인 탑
    cells = [(x, z) for x in range(-RO - 30, RO + 31) for z in range(-RO - 30, RO + 31)
             if 0.965 <= blob_d(x, z, 0, 0, RO, phO) <= 1.0]
    GA = math.radians(128)                               # 정문(남서)
    gx, gz = blob_pt(GA, 0, 0, RO, phO)
    cells = [(x, z) for (x, z) in cells if math.hypot(x - gx, z - gz) > 10]
    ruined_wall(b, cells, 30, mat=CAP, k=1, low=-0.3)
    for a in irregular_towers(rng, skip=lambda a: abs(a - GA) < 0.12):
        tx, tz = blob_pt(a, 0, 0, RO - 2, phO)
        r = rng.choice([6, 7, 8, 10])
        tp = tower(b, tx, tz, r, rng.choice([36, 44, 52, 64]), broken=rng.uniform(0.0, 0.5), mat=CAP)
        if tp > 34 and rng.random() < 0.6:
            for dy in range(r + 1):
                rr = math.sqrt(max(0, (r + 0.4) ** 2 - dy * dy))
                for (x, z) in ring(tx, tz, int(rr)):
                    b.set(x, tp + dy, z, M(b, DOME)())
    for (dx, dz, h, roof) in ((-14, -6, 66, 'dome'), (12, 8, 52, 'spire')):   # 정문 탑 둘(높이 다름)
        ruins4.gothic_house(b, gx + dx - 9, gz + dz - 9, 19, 19, 0, h, roof, ruin=0.0 if roof == 'dome' else 0.2)
    # 굽은 큰 계단: 정문 → 굽이 → 꼭대기
    path = ruins4.spline([(gx, 0, gz), (gx + 40, 0, gz - 30), (PX - 70, 0, PZ + 70), (PX - 20, 0, PZ + 50), (PX, 0, PZ + 30)], 4)
    ycur = 0
    seen = set()
    for (x, _, z) in path:
        x, z = int(round(x)), int(round(z))
        if (x, z) in seen:
            continue
        seen.add((x, z))
        want = LV[L.get((x, z), 0)]
        step = None
        if want > ycur:
            ycur += 1; step = True
        for w in range(-5, 6):
            for w2 in range(-5, 6):
                if w * w + w2 * w2 > 26:
                    continue
                xx, zz = x + w, z + w2
                for y in range(max(0, ycur - 2), ycur + 6):
                    if y > ycur:
                        b.b.pop((xx, y, zz), None)
                b.set(xx, ycur, zz, 'stone_bricks' if not step else 'polished_andesite')
                for y in range(0, ycur):
                    if (xx, y, zz) not in b.b:
                        b.set(xx, y, zz, 'stone')
    # 건물: 꼭대기·동쪽일수록 빽빽하고 높게
    used = []
    for _ in range(2600):
        if len(used) >= 170:
            break
        x, z = rng.randint(-RO + 12, RO - 26), rng.randint(-RO + 12, RO - 26)
        w, l = rng.randint(9, 17), rng.randint(9, 17)
        ks = {L.get((xx, zz), -1) for xx in (x - 3, x + w + 3) for zz in (z - 3, z + l + 3)} | {L.get((x + w // 2, z + l // 2), -1)}
        if len(ks) != 1 or -1 in ks:
            continue
        k = ks.pop()
        east = (x - PX) / 200.0
        if rng.random() > 0.35 + 0.2 * k + 0.3 * east:
            continue
        box = (x - 2, z - 2, x + w + 2, z + l + 2)
        if any(not (box[2] < u[0] or u[2] < box[0] or box[3] < u[1] or u[3] < box[1]) for u in used):
            continue
        if any(math.hypot(x + w / 2 - px, z + l / 2 - pz) < 14 for (px, _, pz) in path[::3]):
            continue
        if math.hypot(x + w / 2 - PX, z + l / 2 - PZ) < 46:
            continue
        used.append(box)
        h = rng.choice([14, 18, 22]) + 4 * k + rng.choice([0, 0, 8])
        gothic_house2(b, x, z, w, l, LV[k] + 1, h, rng.choice(['dome', 'spire', 'flat', 'spire']), ruin=rng.choice([0, 0, 0.2, 0.4]))
    # 꼭대기 대성당(3차 대성당 + 속)을 꼭대기 자리로 옮겨 붙임 + 한쪽에만 높은 종탑
    C = Build('_', seed + 1)
    Y = LV[3] + 1
    for (x0, z0, w, l) in ((-12, -38, 25, 76), (-36, -12, 73, 25)):
        gothic_house2(C, x0, z0, w, l, Y, 30, 'flat')
    for (tx, tz, hh) in ((-26, -26, 46), (26, -26, 58), (-26, 26, 40)):
        gothic_house2(C, tx - 5, tz - 5, 11, 11, Y, hh, 'spire')
    gothic_house2(C, 30, 18, 13, 13, Y, 84, 'spire')          # 높은 종탑(남동 한쪽만)
    cx, cz, Rd = 0, 0, 22
    for y in range(Y + 30, Y + 44):
        for (x, z) in ring(cx, cz, Rd):
            hole = (y - Y - 30) in range(4, 10) and (int(math.degrees(math.atan2(z - cz, x - cx))) % 20) < 6
            C.set(x, y, z, None if hole else ('gold_block' if y == Y + 43 else M(C, CAP)()))
    for dy in range(Rd + 1):
        rr = math.sqrt(max(0, (Rd + 0.4) ** 2 - dy * dy)); inr = math.sqrt(max(0, (Rd - 1.4) ** 2 - dy * dy))
        for (x, z) in disk(cx, cz, rr):
            if math.hypot(x - cx, z - cz) >= inr - 0.5:
                rib = int(math.degrees(math.atan2(z - cz, x - cx)) + 360) % 30 < 3
                if not (nz(C, x * 2, z * 2 + dy, 7, 5) > 0.5 and x > 2):
                    C.set(x, Y + 44 + dy, z, 'gold_block' if rib else M(C, DOME)())
    cathedral_interior(C, Y)
    for (x, y, z), s in C.b.items():
        b.set(x + PX, y, z + PZ, s)
    # 용 시체: 3차 모양을 꼭대기 기준으로 옮겨 붙임(꼬리는 동쪽 아래 단, 머리는 꼭대기 북동)
    D = Build('_', seed + 2)
    corpse_dragon(D)
    for (x, y, z), s in D.b.items():
        p = (x + PX, y, z + PZ)
        if p not in b.b or name_of(s) not in FULL:
            b.b[p] = s
    for _ in range(500):                                    # 무너진 돌덩이
        x, z = rng.randint(-RO, RO), rng.randint(-RO, RO)
        if (x, z) in L:
            y = LV[L[(x, z)]] + 1
            if (x, y, z) not in b.b and (x, y - 1, z) in b.b:
                b.set(x, y, z, rng.choice(RUBBLE))
    return ruins3.done(b)


# ---------------------------------------------------------------- 평야 성터 4차
def hyrule_ruin(seed=971):
    b = Build('평야 성터 4차', seed)
    rng = b.rng
    RO, RI = 198, 104
    phO = [rng.uniform(0, 6.28) for _ in range(3)]
    phI = [rng.uniform(0, 6.28) for _ in range(3)]
    IX, IZ = 34, -30                       # 안쪽 성·본성 치우침(북동)
    GA = math.radians(105)                 # 바깥 정문(남, 약간 서쪽)
    gx, gz = blob_pt(GA, 0, 0, RO, phO)
    outer = [(x, z) for x in range(-RO - 40, RO + 41) for z in range(-RO - 40, RO + 41) if 0.97 <= blob_d(x, z, 0, 0, RO, phO) <= 1.0
             and math.hypot(x - gx, z - gz) > 8]
    ruined_wall(b, outer, 26, k=0, low=-0.3)
    for a in irregular_towers(rng, 0.22, 0.55, skip=lambda a: abs(a - GA) < 0.08):
        tx, tz = blob_pt(a, 0, 0, RO - 3, phO)
        tower(b, tx, tz, rng.choice([6, 7, 8, 10]), rng.choice([34, 42, 50, 58]), broken=rng.uniform(0.0, 0.55), roof='blue')
    for (dx, r, h) in ((-14, 9, 56), (13, 7, 40)):
        tower(b, gx + dx, gz - 3, r, h, broken=0.05 if dx < 0 else 0.4, roof='blue')
    # 불규칙 해자(바깥 성벽 안쪽 둘레를 따라, 폭·선 굽음)
    water = set()
    for x in range(-RO - 30, RO + 31):
        for z in range(-RO - 30, RO + 31):
            d = blob_d(x, z, 0, 0, RO, phO) * RO
            mid = RO - 20 + 7 * nz(b, x, z, 40, 2) + 2 * nz(b, x, z, 11, 8)
            half = 5 + 4 * (nz(b, x, z, 30, 4) + 0.6)
            if abs(d - mid) <= half and math.hypot(x - gx, z - gz) > 7:
                depth = 1 + int(2.5 * (1 - abs(d - mid) / half))
                for y in range(-depth, 0):
                    b.set(x, y, z, st('water', level=0))
                b.set(x, -depth - 1, z, rng.choice(['mud', 'mud', 'gravel', 'clay']))
                water.add((x, z))
    for (x, z) in list(water):
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, z + dz)
            if q in water or (q[0], -1, q[1]) in b.b:
                continue
            b.set(q[0], -1, q[1], rng.choice(['grass_block[snowy=false]', 'grass_block[snowy=false]', 'dirt', 'mud'])); b.set(q[0], -2, q[1], 'dirt')
            r = rng.random()
            if r < 0.2 and name_of(b.b[(q[0], -1, q[1])]) in ('grass_block', 'dirt'):
                for y in range(rng.randint(1, 3)):
                    b.set(q[0], y, q[1], 'sugar_cane[age=0]')
            elif r < 0.25:
                b.set(q[0], 0, q[1], rng.choice(RUBBLE))
    for (x, z) in water:
        if rng.random() < 0.03 and (x, 0, z) not in b.b:
            b.set(x, 0, z, 'lily_pad')
    # 정문 → 본성 굽은 큰길(포장) + 다리
    path = ruins4.spline([(gx, 0, gz), (gx - 10, 0, gz - 60), (IX - 40, 0, IZ + 110), (IX - 5, 0, IZ + 70)], 4)
    for (x, _, z) in path:
        x, z = int(round(x)), int(round(z))
        for w in range(-4, 5):
            for w2 in range(-4, 5):
                if w * w + w2 * w2 <= 20:
                    p = (x + w, z + w2)
                    if p in water:
                        for y in range(-3, 1):
                            b.set(p[0], y, p[1], 'stone_bricks')
                    elif (p[0], 0, p[1]) not in b.b:
                        b.set(p[0], -1, p[1], rng.choice(['stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'andesite']))
    # 성 아랫마을: 바깥과 안쪽 성 사이에 골목 격자(살짝 비틀린 격자) + 2층 집
    for gx_ in range(-RO + 30, RO - 30, 13):
        for gz_ in range(-RO + 30, RO - 30, 13):
            ox = gx_ + int(4 * nz(b, gx_, gz_, 50, 3)); oz = gz_ + int(4 * nz(b, gz_, gx_, 50, 4))
            if not (blob_d(ox, oz, 0, 0, RO, phO) < 0.84 and blob_d(ox, oz, IX, IZ, RI, phI) > 1.12) or rng.random() < 0.2:
                continue
            if any(math.hypot(ox - px, oz - pz) < 9 for (px, _, pz) in path[::4]):
                continue
            w, l = rng.randint(8, 11), rng.randint(8, 11)
            hmax = rng.choice([6, 9, 12, 12, 14])
            cells = [(x, z) for x in range(ox, ox + w) for z in range(oz, oz + l) if x in (ox, ox + w - 1) or z in (oz, oz + l - 1)]
            cells = [(x, z) for (x, z) in cells if not (z == oz + l - 1 and x == ox + w // 2)]
            ruined_wall(b, cells, hmax, k=rng.randint(0, 11), low=-0.1, cren=False)
            if hmax >= 9:
                for x in range(ox + 1, ox + w - 1):
                    for z in range(oz + 1, oz + l - 1):
                        if rng.random() < 0.6:
                            b.set(x, 5, z, 'stone_bricks')
            if rng.random() < 0.25:
                tree(b, ox + w // 2, oz + l // 2, kind=rng.choice(['oak', 'birch']))
    # 안쪽 성벽(치우친 중심, 불규칙) + 탑
    GI = math.radians(110)
    igx, igz = blob_pt(GI, IX, IZ, RI, phI)
    inner = [(x, z) for x in range(IX - RI - 40, IX + RI + 41) for z in range(IZ - RI - 40, IZ + RI + 41)
             if 0.95 <= blob_d(x, z, IX, IZ, RI, phI) <= 1.0 and math.hypot(x - igx, z - igz) > 7]
    ruined_wall(b, inner, 34, k=3, low=-0.35)
    for a in irregular_towers(rng, 0.45, 0.9, skip=lambda a: abs(a - GI) < 0.1):
        tx, tz = blob_pt(a, IX, IZ, RI - 3, phI)
        tower(b, tx, tz, rng.choice([7, 9, 11]), rng.choice([48, 58, 70]), broken=rng.uniform(0.0, 0.4), roof='blue')
    # 안뜰 큰 건물(본성 둘레, 치우침)
    used = [(IX - 50, IZ - 70, IX + 50, IZ + 60)]
    for _ in range(22):
        for _try in range(40):
            w, l = rng.randint(14, 24), rng.randint(12, 20)
            cx, cz = rng.randint(IX - RI, IX + RI - w), rng.randint(IZ - RI, IZ + RI - l)
            box = (cx - 3, cz - 3, cx + w + 3, cz + l + 3)
            if blob_d(cx, cz, IX, IZ, RI, phI) > 0.88 or blob_d(cx + w, cz + l, IX, IZ, RI, phI) > 0.88:
                continue
            if all(box[2] < u[0] or u[2] < box[0] or box[3] < u[1] or u[3] < box[1] for u in used):
                used.append(box); break
        else:
            continue
        hh = rng.choice([12, 16, 20, 24])
        cells = [(x, z) for x in range(cx, cx + w) for z in range(cz, cz + l) if x in (cx, cx + w - 1) or z in (cz, cz + l - 1)]
        cells = [(x, z) for (x, z) in cells if not (z == cz + l - 1 and abs(x - (cx + w // 2)) <= 1)]
        ruined_wall(b, cells, hh, k=rng.randint(0, 11), low=-0.2, cren=False)
        for x in range(cx + 1, cx + w - 1):
            for z in range(cz + 1, cz + l - 1):
                if nz(b, x, z, 6, 3) > -0.1:
                    b.set(x, hh // 2, z, 'stone_bricks')
    # 본성: 3차 본성(홀·큰 탑·모서리 탑·방·성소·큰 계단)을 따로 만들어 치우친 자리로 붙임
    K = Build('_', seed + 5)
    ruins5_keep(K)
    for (x, y, z), s in K.b.items():
        b.set(x + IX, y, z + IZ, s)
    for _ in range(80):
        x, z = rng.randint(-RO + 10, RO - 10), rng.randint(-RO + 10, RO - 10)
        if blob_d(x, z, 0, 0, RO, phO) > 0.92 or any((x + dx, y, z + dz) in b.b for dx in (-2, 0, 2) for dz in (-2, 0, 2) for y in (-1, 0, 3, 6)):
            continue
        tree(b, x, z, kind=rng.choice(['oak', 'oak', 'birch', 'dark_oak']))
    overgrow(b, moss=0.4, vines=0.06, leafy=0.03, carpet=0.4)
    return ruins3.done(b)


def ruins5_keep(b):
    """3차 본성 부분만(원점 = 본성 가운데): 본성 담·홀·회랑·기둥·큰 탑(층)·모서리 탑·방(옥좌실·서고·식당)·성소·큰 계단, 첨탑 둘."""
    rng = b.rng
    cit = [(x, z) for x in range(-52, 53) for z in range(-62, 58) if (x in (-52, 52) or z in (-62, 57)) and not (abs(x) <= 4 and z == 57)]
    ruined_wall(b, cit, 22, k=7, low=-0.3)
    for sx in (-7, 7):
        tower(b, sx, 57, 4, 30, broken=0.1, roof='blue')
    hx0, hx1, hz0, hz1 = -34, 34, -8, 42
    hall = [(x, z) for x in range(hx0, hx1 + 1) for z in range(hz0, hz1 + 1) if (x in (hx0, hx1) or z in (hz0, hz1)) and not (z == hz1 and abs(x) <= 5)]
    ruined_wall(b, hall, 36, mat=RUIN, cren=False, k=6, low=-0.35)
    for x in range(hx0 + 1, hx1):
        for z in range(hz0 + 1, hz1):
            b.set(x, -1, z, rng.choice(['polished_andesite', 'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks']))
            if (x <= hx0 + 6 or x >= hx1 - 6) and nz(b, x, z, 8, 2) > -0.3:
                b.set(x, 14, z, 'stone_bricks')
    for x in (-20, -10, 10, 20):
        for z in range(0, 40, 8):
            column(b, x, z, 0, 30, TRIM, base='chiseled_stone_bricks', cap='chiseled_stone_bricks')
    for i in range(15):
        b.set(hx0 + 2, i, hz1 - 2 - i, stairs('stone_brick', 'north')); b.set(hx1 - 2, i, hz1 - 2 - i, stairs('stone_brick', 'north'))
    T, tcx, tcz = 11, 6, -26                                   # 큰 탑(가운데에서 비켜)
    for y in range(0, 100):
        hw = T if y < 62 else T - 2 if y < 84 else T - 4
        for x in range(tcx - hw, tcx + hw + 1):
            for z in range(tcz - hw, tcz + hw + 1):
                if x in (tcx - hw, tcx + hw) or z in (tcz - hw, tcz + hw):
                    if y > 86 and nz(b, x * 2, z * 2 + y, 5, 9) > 0.4 - (99 - y) * 0.02:
                        continue
                    b.set(x, y, z, 'polished_andesite' if (x in (tcx - hw, tcx + hw) and z in (tcz - hw, tcz + hw)) else M(b, RUIN)())
                elif y % 14 == 13 and y < 84 and not (x == tcx + hw - 2 and z == tcz):
                    b.set(x, y, z, 'stone_bricks')
        if y in (61, 83):
            for x in range(tcx - hw - 1, tcx + hw + 2):
                for z in range(tcz - hw - 1, tcz + hw + 2):
                    if x in (tcx - hw - 1, tcx + hw + 1) or z in (tcz - hw - 1, tcz + hw + 1):
                        b.set(x, y, z, 'dark_prismarine_slab[type=top,waterlogged=false]')
        if y % 12 == 6:
            for (x, z) in ((tcx, tcz - hw), (tcx, tcz + hw), (tcx - hw, tcz), (tcx + hw, tcz)):
                for dy in range(4):
                    b.set(x, y + dy, z, None)
    for y in range(0, 84):
        if (tcx + T - 1, y, tcz) in b.b:
            b.set(tcx + T - 2, y, tcz, st('ladder', facing='west', waterlogged=False))
    for (x, z, h) in ((hx0, hz0, 70), (hx1, hz0, 52), (hx0, hz1, 44), (hx1, hz1, 62)):     # 모서리 탑(높이 제각각)
        tower(b, x, z, rng.choice([5, 6, 8]), h, broken=rng.uniform(0.0, 0.35), roof='blue')
    for (sx, sz, h) in ((-40, -50, 84), (44, 20, 66)):          # 가는 첨탑 둘(한쪽 치우침)
        for y in range(0, h):
            for (x, z) in ring(sx, sz, 4):
                b.set(x, y, z, M(b, RUIN)())
        yy = h
        for rr in range(6, 0, -1):
            for _ in range(3):
                for (x, z) in ring(sx, sz, rr):
                    b.set(x, yy, z, 'dark_prismarine')
                yy += 1
        b.set(sx, yy, sz, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    for x in range(-6, 7):                                      # 옥좌실
        for z in range(hz0 + 1, hz0 + 8):
            b.set(x, 0, z, 'polished_andesite')
    for k in range(3):
        for x in range(-4 + k, 5 - k):
            b.set(x, 1 + k, hz0 + 2, 'gold_block' if k == 2 else 'chiseled_stone_bricks')
    b.set(0, 4, hz0 + 2, stairs('stone_brick', 'south'))
    for z in range(hz0 + 4, hz1 - 4, 2):
        for y in (15, 16, 17):
            b.set(hx0 + 2, y, z, 'bookshelf')
    for z in range(hz0 + 12, hz1 - 6):
        b.set(hx1 - 9, 0, z, slab('dark_oak', 'top'))
        if z % 4 == 0:
            b.set(hx1 - 9, 1, z, st('candle', candles=2, lit=False, waterlogged=False))
    for x in range(tcx - 6, tcx + 7):
        for z in range(tcz - 6, tcz + 7):
            b.set(x, 84, z, 'polished_andesite')
    for (x, z) in ((tcx - 5, tcz - 5), (tcx + 5, tcz - 5), (tcx - 5, tcz + 5), (tcx + 5, tcz + 5)):
        column(b, x, z, 85, 8, TRIM, cap='chiseled_stone_bricks')
    b.set(tcx, 85, tcz - 3, 'gold_block'); b.set(tcx, 86, tcz - 3, stairs('stone_brick', 'south'))
    for i in range(10):
        for x in range(-10, 11):
            b.set(x, i, hz1 + 30 - i * 2, stairs('stone_brick', 'north')); b.set(x, i, hz1 + 29 - i * 2, 'stone_bricks')
            for y in range(0, i):
                b.set(x, y, hz1 + 30 - i * 2, 'stone_bricks'); b.set(x, y, hz1 + 29 - i * 2, 'stone_bricks')
    for x in range(-12, 13):
        for z in range(hz1 + 1, hz1 + 10):
            b.set(x, 9, z, 'polished_andesite' if (x + z) % 3 else 'chiseled_stone_bricks')
            for y in range(0, 9):
                b.set(x, y, z, 'stone_bricks')


DESIGNS = [
    ('ruin_hyrule', '평야 성터 4차(불규칙 성벽·치우친 본성)', hyrule_ruin),
    ('ruin_frozen_capital', '툰드라 버려진 성 4차(치우친 바위 언덕·등고선 단, 용 시체 오르막)', frozen_capital),
    ('camp_tree', '몬스터 야영지 1. 나무 거점', ruins4.camp_tree),
    ('camp_skull', '몬스터 야영지 2. 해골 거점', ruins4.camp_skull),
    ('camp_tower', '몬스터 야영지 3. 망루 거점(디테일)', ruins5.camp_tower),
]
