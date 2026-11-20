"""평야 성터 9차(11/20 사용자 "옛 성터 내부 작은 구조물 형태가 너무 일정. 불규칙·자연스럽게 배치·설계, 길 위에는 건물 없게").
ruins6.hyrule_ruin 을 복사해 아랫마을·안뜰 건물만 바꿈(성벽·탑·해자·큰길·본성은 그대로). ruins8 의 잔해·고목은 감싸기로 그대로.
- 아랫마을: 살짝 비튼 격자 → 흩뿌린 자리(최소 간격 9–15, 노이즈), 큰길 9칸·해자 3칸 안엔 짓지 않음
- 모양: 네모·ㄱ자·두 칸·둥근 망루 집·벽 한두 면만 남은 집·주춧돌만 남은 터·긴 헛간, 크기 5–16
- 남은 높이: 안쪽 성에 가까울수록 높고, 덩어리(노이즈)로 다름. 창 구멍·문 구멍, 일부 2층 바닥 조각
"""
import math
from kit2 import Build, st, stairs, slab, log, lantern, name_of, FULL, fill, column, disk, ring, M
import ruins3, ruins4, ruins5, ruins6
from ruins3 import nz, ruined_wall, tower, tree, overgrow, RUIN, TRIM, RUBBLE
from ruins6 import blob_r, blob_d, blob_pt, irregular_towers, ruins5_keep


def _outline(kind, x0, z0, w, l, rng):
    """건물 모양 → 벽 칸 목록과 바닥 칸 목록."""
    cells = set()
    def rect(a0, c0, a1, c1):
        for x in range(a0, a1 + 1):
            for z in range(c0, c1 + 1):
                cells.add((x, z))
    if kind == 'L':
        rect(x0, z0, x0 + w - 1, z0 + l // 2)
        rect(x0, z0, x0 + w // 2, z0 + l - 1)
    elif kind == 'two':
        rect(x0, z0, x0 + w // 2, z0 + l - 1)
        rect(x0 + w // 2, z0 + 2, x0 + w - 1, z0 + l - 3)
    elif kind == 'round':
        r = max(3, min(w, l) // 2)
        for (x, z) in disk(x0 + r, z0 + r, r):
            cells.add((x, z))
    elif kind == 'barn':
        rect(x0, z0, x0 + w - 1, z0 + max(4, l // 2))
    else:
        rect(x0, z0, x0 + w - 1, z0 + l - 1)
    walls = {c for c in cells if any((c[0] + dx, c[1] + dz) not in cells for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    return walls, cells - walls


def ruin_house(b, rng, x0, z0, w, l, hmax, kind, low=0.0):
    k = rng.randint(0, 11)
    if kind == 'base':                                     # 주춧돌만 남은 터
        walls, inner = _outline('rect', x0, z0, w, l, rng)
        for (x, z) in walls:
            if rng.random() < 0.8:
                b.set(x, 0, z, M(b, RUIN)() if rng.random() < 0.6 else rng.choice(RUBBLE))
        return
    shape = {'hall': 'rect', 'shell': 'rect'}.get(kind, kind)
    walls, inner = _outline(shape, x0, z0, w, l, rng)
    if kind == 'shell':                                    # 벽 한두 면만 남음
        keep_side = rng.sample(['n', 's', 'e', 'w'], rng.choice([1, 2]))
        xs = [c[0] for c in walls]; zs = [c[1] for c in walls]
        def side(c):
            return ('n' if c[1] == min(zs) else 's' if c[1] == max(zs) else 'w' if c[0] == min(xs) else 'e')
        gone = [c for c in walls if side(c) not in keep_side]
        walls = [c for c in walls if side(c) in keep_side]
        for c in gone:
            if rng.random() < 0.35:
                b.set(c[0], 0, c[1], rng.choice(RUBBLE))
    walls = sorted(walls)
    # 문 하나(아무 면), 창 구멍
    if walls:
        d = rng.choice(walls)
        walls = [c for c in walls if c != d]
    ruined_wall(b, walls, hmax, k=k, low=low, cren=False)
    for (x, z) in walls:
        for y in (2, 3, 6, 7):
            if (x + z + k) % 5 == 0 and (x, y, z) in b.b and (x, y + 2, z) in b.b:
                b.b.pop((x, y, z), None)
    if hmax >= 9 and rng.random() < 0.6:                   # 2층 바닥 조각
        yb = rng.choice([4, 5])
        for (x, z) in inner:
            if nz(b, x * 1.0, z * 1.0, 5, k) > 0.0:
                b.set(x, yb, z, rng.choice(['stone_bricks', 'spruce_planks', 'mossy_stone_bricks']))
    for (x, z) in inner:                                   # 안 바닥·잔해
        r = rng.random()
        if r < 0.12:
            b.set(x, 0, z, rng.choice(RUBBLE))
        elif r < 0.16:
            b.set(x, 0, z, 'moss_carpet')


def town_houses(b, rng, phO, phI, IX, IZ, RO, RI, road, water):
    pts = []
    tries = 0
    while tries < 6000 and len(pts) < 150:
        tries += 1
        a = rng.uniform(0, 6.283); r = rng.uniform(0.2, 0.86) * RO
        ox, oz = int(r * math.cos(a)), int(r * math.sin(a))
        if not (blob_d(ox, oz, 0, 0, RO, phO) < 0.84 and blob_d(ox, oz, IX, IZ, RI, phI) > 1.1):
            continue
        gap = 9 + 6 * (nz(b, ox * 1.0, oz * 1.0, 40, 30) + 0.5)
        if any(math.hypot(ox - p[0], oz - p[1]) < gap for p in pts):
            continue
        kind = rng.choices(['rect', 'L', 'two', 'round', 'shell', 'base', 'barn'], [5, 3, 2, 1, 3, 2, 1])[0]
        w = rng.randint(5, 13) if kind != 'barn' else rng.randint(12, 16)
        l = rng.randint(5, 12)
        x0, z0 = ox - w // 2, oz - l // 2
        foot = [(x, z) for x in range(x0 - 1, x0 + w + 1) for z in range(z0 - 1, z0 + l + 1)]
        if any(c in road for c in foot) or any((c[0] + dx, c[1] + dz) in water for c in foot[::3] for dx in (-3, 0, 3) for dz in (-3, 0, 3)):
            continue
        if any((x, y, z) in b.b for (x, z) in foot[::2] for y in (1, 4)):
            continue
        pts.append((ox, oz))
        din = blob_d(ox, oz, IX, IZ, RI, phI)
        near = max(0.0, min(1.0, (2.2 - din) / 1.1))      # 안쪽 성 가까울수록 1
        hmax = int(4 + 10 * near + 3 * nz(b, ox * 1.0, oz * 1.0, 30, 31) + rng.randint(-1, 2))
        ruin_house(b, rng, x0, z0, w, l, max(3, hmax), kind, low=-0.05 - 0.15 * near)
        if rng.random() < 0.18:
            tree(b, ox + rng.randint(-2, 2), oz + rng.randint(-2, 2), kind=rng.choice(['oak', 'birch', 'dark_oak']))


def hyrule_ruin9(seed=971):
    b = Build('평야 성터 9차', seed)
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
    # 성 아랫마을(11/20 사용자 "작은 구조물 형태가 너무 일정, 불규칙·자연스럽게, 길 위엔 건물 없게"):
    # 흩뿌린 자리(최소 간격만) + 모양 여러 가지 + 안쪽 성 가까울수록 높이 남음 + 큰길 5칸·해자 안엔 짓지 않음
    road = set()
    for (x, _, z) in path:
        x, z = int(round(x)), int(round(z))
        for w in range(-9, 10):
            for w2 in range(-9, 10):
                if w * w + w2 * w2 <= 81:
                    road.add((x + w, z + w2))
    town_houses(b, rng, phO, phI, IX, IZ, RO, RI, road, water)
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
            if any((x, z) in road for x in range(cx - 2, cx + w + 3, 2) for z in range(cz - 2, cz + l + 3, 2)):
                continue                                   # 길 위엔 짓지 않음
            if all(box[2] < u[0] or u[2] < box[0] or box[3] < u[1] or u[3] < box[1] for u in used):
                used.append(box); break
        else:
            continue
        hh = rng.choice([10, 14, 18, 22, 26])
        ruin_house(b, rng, cx, cz, w, l, hh, rng.choice(['rect', 'L', 'two', 'rect', 'hall', 'shell']), low=-0.2)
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




DESIGNS = [('ruin9_hyrule', '평야 성터 9차(아랫마을·안뜰 불규칙, 길 위 건물 없음)', hyrule_ruin9)]
