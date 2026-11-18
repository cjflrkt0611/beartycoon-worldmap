"""큰 유적 셋 + 몬스터 야영지 3종 (11/19 사용자 지시).

1. 평야 성터(로비–황혼 사이 큰 평야): 모티브 하이랄 성 + 라우프 옛 유적. 거대한 성이 무너진 뒤 녹지에 먹힌 모습. 약 400×400(학원보다 큼).
   바깥 성벽(둥근 네모, 대부분 무너짐)·성탑 12·남쪽 성문, 이끼 낀 해자(물)·부서진 다리, 성 아랫마을 집터(낮은 벽)·큰길 열주 아치,
   안쪽 성벽·성탑 8, 가운데 본성(지붕 없는 큰 홀·기둥, 높이 약 95의 부러진 큰 탑, 모서리 탑 4, 청색 지붕 조각), 나무·이끼·덩굴·잎 덩어리.
2. 툰드라 버려진 성(모티브 도읍 로데일): 학원 규모(약 230×270). 두 단 돌 받침, 큰 성문 탑, 성벽, 대성당(신랑·버팀벽·금 장식),
   큰 원형 돔 홀, 큰 계단. 계단과 성벽에 걸쳐 **얼어붙은 용**(얼음·푸른 얼음·뼈, 펼친 날개·늘어진 목·말린 꼬리). 눈·고드름.
3. 몬스터 야영지 3종(모티브 젤다 BotW): 나무 거점(큰 나무 위 마루·오두막·밧줄 다리), 해골 거점(큰 해골 바위 속 모닥불),
   망루 거점(나무 망루·뾰족 목책·가죽 천막·해골 토템).
좌표: +X 동, +Z 남(앞), y=-1 땅 윗면. 원점은 앞쪽 가운데.
"""
import math
from kit2 import Build, st, stairs, slab, log, lantern, name_of, FULL, fill, column, disk, ring, cylinder, M
import schemlib as _sl

_sl.COL.update({'mossy_stone_bricks': (110, 125, 95), 'cracked_stone_bricks': (120, 120, 118), 'moss_block': (90, 120, 50),
                'moss_carpet': (90, 120, 50), 'oak_leaves': (60, 110, 40), 'birch_leaves': (90, 130, 60), 'dark_oak_leaves': (40, 80, 30),
                'azalea_leaves': (80, 120, 50), 'vine': (60, 110, 40), 'water': (60, 100, 200), 'dark_prismarine': (40, 90, 80),
                'dark_prismarine_stairs': (40, 90, 80), 'dark_prismarine_slab': (40, 90, 80), 'polished_diorite': (200, 200, 200),
                'calcite': (222, 222, 214), 'packed_ice': (140, 170, 230), 'blue_ice': (110, 150, 230), 'ice': (160, 190, 240),
                'snow': (245, 248, 250), 'snow_block': (245, 248, 250), 'bone_block': (220, 214, 190), 'gold_block': (240, 200, 50),
                'waxed_cut_copper': (200, 110, 70), 'deepslate_tiles': (58, 58, 62), 'deepslate_tile_stairs': (58, 58, 62),
                'spruce_log': (60, 42, 26), 'oak_log': (100, 80, 50), 'birch_log': (210, 210, 200), 'dark_oak_log': (60, 46, 26),
                'skeleton_skull': (220, 220, 210), 'brown_wool': (114, 72, 40), 'hay_block': (200, 170, 50), 'red_wool': (170, 40, 40)})

LEAF = lambda w='oak': st(f'{w}_leaves', distance=1, persistent=True, waterlogged=False)
RUIN = {'stone_bricks': 4, 'mossy_stone_bricks': 3, 'cracked_stone_bricks': 2, 'cobblestone': 1, 'mossy_cobblestone': 1}
TRIM = {'polished_andesite': 2, 'andesite': 1}
RUBBLE = ['cobblestone', 'mossy_cobblestone', 'stone_bricks', 'mossy_stone_bricks', slab('stone_brick'), slab('mossy_cobblestone'),
          stairs('stone_brick', 'north'), 'andesite']


def done(b):
    b.connect()
    for _ in range(3):           # 무너뜨리다 남은 외톨이 조각·받침 없는 덩굴 걷기
        fl = b.floating()
        if not fl:
            break
        for p in fl:
            b.b.pop(p, None)
    (x0, y0, z0), (x1, y1, z1) = b.bounds()
    b.shift(-(x0 + x1) // 2, -z1)
    return b


def nz(b, x, z, s=20.0, k=0):
    """부드러운 값 노이즈(대략 −1…1)."""
    r = b._nzr if hasattr(b, '_nzr') else None
    if r is None:
        b._nzr = r = [b.rng.uniform(0, 6.28) for _ in range(12)]
    a = x / s; c = z / s
    return (math.sin(a * 1.3 + r[k % 12]) * math.cos(c * 1.1 + r[(k + 1) % 12]) * 0.55 +
            math.sin(a * 2.7 + c * 1.9 + r[(k + 2) % 12]) * 0.3 + math.sin(c * 3.3 - a * 0.7 + r[(k + 3) % 12]) * 0.15)


def sq_r(x, z, R, p=4.0):
    """둥근 네모(초타원) 거리: 1 = 둘레."""
    return ((abs(x) / R) ** p + (abs(z) / R) ** p) ** (1 / p)


def ruined_wall(b, cells, hmax, mat=RUIN, cren=True, k=0, low=0.0):
    """벽 칸 목록(x,z)에 노이즈 높이로 무너진 벽. low: 무너진 비율 높이기."""
    m = M(b, mat)
    for (x, z) in cells:
        n = nz(b, x, z, 26, k) + 0.25 * nz(b, x, z, 7, k + 5) - low
        h = int(round(hmax * max(0.0, min(1.0, 0.55 + n))))
        if h <= 0:
            if b.rng.random() < 0.5:
                b.set(x, 0, z, b.rng.choice(RUBBLE))
            continue
        for y in range(0, h):
            b.set(x, y, z, m())
        if h >= hmax - 1 and cren and (x + z) % 2 == 0:
            b.set(x, h, z, m())


def tower(b, cx, cz, r, h, broken=0.5, roof=None, mat=RUIN):
    """둥근 탑: broken 비율만큼 윗부분이 들쭉날쭉 무너짐. roof='blue'면 남은 원뿔 지붕 조각."""
    m = M(b, mat)
    top = int(h * (1 - broken * b.rng.uniform(0.3, 1.0)))
    for y in range(0, top):
        for (x, z) in ring(cx, cz, r):
            cut = top - 1 - y < 6 and (nz(b, x * 3, z * 3 + y, 4, 7) > 0.2 + (top - 1 - y) * 0.12)
            if not cut:
                b.set(x, y, z, m())
        if y % 9 == 4:
            for (x, z) in ((cx + r, cz), (cx - r, cz), (cx, cz + r), (cx, cz - r)):
                if (x, y, z) in b.b:
                    b.set(x, y, z, None); b.set(x, y + 1, z, None)
    if roof and broken < 0.15:
        yy = top
        for rr in range(r + 1, 0, -1):
            for _ in range(2):
                for (x, z) in ring(cx, cz, rr):
                    if b.rng.random() < 0.85:
                        b.set(x, yy, z, 'dark_prismarine')
                yy += 1
        b.set(cx, yy, cz, 'dark_prismarine'); b.set(cx, yy + 1, cz, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    for _ in range(r * 4):     # 밑동 돌무더기
        a = b.rng.uniform(0, 6.28); d = r + b.rng.uniform(1, r + 3)
        x, z = int(cx + math.cos(a) * d), int(cz + math.sin(a) * d)
        if (x, 0, z) not in b.b:
            b.set(x, 0, z, b.rng.choice(RUBBLE))
    return top


def tree(b, x, z, h=None, kind='oak', y0=0):
    h = h or b.rng.randint(6, 11)
    lg = 'birch_log' if kind == 'birch' else 'dark_oak_log' if kind == 'dark_oak' else 'oak_log'
    for i in range(h):
        b.set(x, y0 + i, z, log(lg))
    R = 3 if h > 7 else 2
    for dy in range(-2, 3):
        rr = R - (1 if dy == 2 else 0) - (1 if dy == -2 else 0)
        for dx in range(-rr, rr + 1):
            for dz in range(-rr, rr + 1):
                if dx * dx + dz * dz <= rr * rr + 1 and b.rng.random() < 0.9 and (x + dx, y0 + h + dy, z + dz) not in b.b:
                    b.set(x + dx, y0 + h + dy, z + dz, LEAF(kind))


def overgrow(b, moss=0.35, vines=0.12, leafy=0.10, carpet=0.4, kinds=('oak', 'azalea')):
    """녹지에 먹힘: 돌 → 이끼 낀 돌, 윗면 이끼 깔개·잎 덩어리, 옆면 덩굴(아래로 늘어짐)."""
    items = list(b.b.items())
    for (x, y, z), s in items:
        nm = name_of(s)
        if nm == 'stone_bricks' and b.rng.random() < moss:
            b.b[(x, y, z)] = 'mossy_stone_bricks'
        elif nm == 'cobblestone' and b.rng.random() < moss:
            b.b[(x, y, z)] = 'mossy_cobblestone'
    tops = [(p, s) for p, s in b.b.items() if name_of(s) in FULL and (p[0], p[1] + 1, p[2]) not in b.b and p[1] >= 0]
    for (x, y, z), s in tops:
        r = b.rng.random()
        if r < leafy:
            for dx, dz in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
                if (x + dx, y + 1, z + dz) not in b.b and b.rng.random() < 0.7:
                    b.set(x + dx, y + 1, z + dz, LEAF(b.rng.choice(kinds)))
        elif r < leafy + carpet * 0.5:
            b.set(x, y + 1, z, 'moss_carpet')
    sides = [(p, s) for p, s in b.b.items() if name_of(s) in FULL and p[1] >= 2]
    for (x, y, z), s in sides:
        if b.rng.random() > vines:
            continue
        for d, (dx, dz), opp in (('north', (0, 1), 'north'), ('south', (0, -1), 'south'), ('east', (-1, 0), 'east'), ('west', (1, 0), 'west')):
            q = (x + dx, y, z + dz)
            if q in b.b:
                continue
            # 덩굴 칸 q 에서 벽은 반대쪽(opp 방향)에 있음
            ln = b.rng.randint(2, 7)
            for k in range(ln):
                qq = (q[0], y - k, q[2]); wall = (x, y - k, z)
                if qq in b.b or wall not in b.b or name_of(b.b[wall]) not in FULL or y - k < 0:
                    break
                b.b[qq] = st('vine', east=opp == 'east', north=opp == 'north', south=opp == 'south', up=False, west=opp == 'west')
            break


# =====================================================================
# 1. 평야 성터
# =====================================================================
def hyrule_ruin(seed=901):
    b = Build('평야 성터', seed)
    rng = b.rng
    RO, RI = 196, 108
    # 바깥 성벽
    outer = [(x, z) for x in range(-RO - 1, RO + 2) for z in range(-RO - 1, RO + 2) if RO - 5 <= sq_r(x, z, RO) * RO <= RO]
    outer = [(x, z) for (x, z) in outer if not (abs(x) <= 7 and z > 0)]      # 성문 자리
    ruined_wall(b, outer, 24, k=0, low=0.0)
    # 바깥 성탑 12
    for i in range(12):
        a = i * math.pi / 6 + 0.13
        # 초타원 위 점
        c, s_ = math.cos(a), math.sin(a)
        t = (abs(c) ** 4 + abs(s_) ** 4) ** -0.25
        tx, tz = int(c * t * (RO - 2)), int(s_ * t * (RO - 2))
        tower(b, tx, tz, 8, 44, broken=rng.uniform(0.2, 0.8))
    # 남쪽 성문(문루 탑 둘 + 아치 잔해)
    for sx in (-15, 15):
        tower(b, sx, RO - 2, 8, 42, broken=0.35 if sx < 0 else 0.7)
    for x in range(-8, 9):
        for z in range(RO - 5, RO + 1):
            for y in range(14, 19):
                if abs(x) >= 6 or (y >= 16 and x < 3):
                    b.set(x, y, z, M(b, RUIN)())
    for z in range(RO - 5, RO + 1):
        for y in range(0, 14):
            for x in (-8, -7, 7, 8):
                b.set(x, y, z, M(b, RUIN)())
    # 해자(이끼 둑 + 물) + 남쪽 부서진 다리
    for x in range(-RO + 6, RO - 5):
        for z in range(-RO + 6, RO - 5):
            d = sq_r(x, z, RO) * RO
            if RO - 22 <= d <= RO - 12:
                if abs(x) <= 4 and z > 0:
                    continue
                for y in (-3, -2, -1):
                    b.set(x, y, z, st('water', level=0))
                b.set(x, -4, z, 'mud')
            elif RO - 23 <= d < RO - 22 or RO - 12 < d <= RO - 11:
                b.set(x, -1, z, 'moss_block'); b.set(x, -2, z, 'dirt')
    for z in range(RO - 24, RO - 9):
        for x in range(-4, 5):
            if 0 < abs(z - (RO - 17)) or x < -1:            # 가운데 한 칸 무너짐(한쪽 반)
                b.set(x, 0, z, M(b, RUIN)() if abs(x) == 4 else 'stone_bricks')
            if abs(x) == 4 and (z % 3 == 0):
                b.set(x, 1, z, 'stone_brick_wall')
        for x in range(-4, 5):
            if (x, 0, z) in b.b:
                b.set(x, -1, z, 'stone_bricks'); b.set(x, -2, z, 'stone_bricks'); b.set(x, -3, z, 'stone_bricks')
    # 큰길(동서남북) 포장 + 라우프식 열주 아치
    for ax in range(4):
        for t in range(RI + 6, RO - 24):
            for w in range(-4, 5):
                x, z = [(w, t), (w, -t), (t, w), (-t, w)][ax]
                if rng.random() < 0.75:
                    b.set(x, -1, z, rng.choice(['stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'andesite']))
            if t % 12 == 0:
                for side in (-7, 7):
                    x, z = [(side, t), (side, -t), (t, side), (-t, side)][ax]
                    hh = rng.choice([4, 9, 14, 14, 14])
                    for y in range(0, hh):
                        b.set(x, y, z, M(b, TRIM)() if y not in (0, hh - 1) else 'chiseled_stone_bricks')
                    if hh == 14 and rng.random() < 0.6:   # 맞은편 기둥까지 아치(반쯤 남음)
                        for w in range(-6, 1 if rng.random() < 0.5 else 7):
                            x2, z2 = [(w, t), (w, -t), (t, w), (-t, w)][ax]
                            b.set(x2, 14 + (1 if abs(w) < 3 else 0), z2, M(b, RUIN)())
    # 성 아랫마을 집터
    for _ in range(90):
        for _try in range(20):
            cx, cz = rng.randint(-RO + 30, RO - 30), rng.randint(-RO + 30, RO - 30)
            d = sq_r(cx, cz, RO) * RO
            if RI + 12 < d < RO - 30 and min(abs(cx), abs(cz)) > 9:
                break
        else:
            continue
        w, l = rng.randint(7, 16), rng.randint(7, 16)
        hmax = rng.choice([2, 3, 5, 7, 9])
        cells = [(x, z) for x in range(cx, cx + w) for z in range(cz, cz + l) if x in (cx, cx + w - 1) or z in (cz, cz + l - 1)]
        ruined_wall(b, cells, hmax, k=rng.randint(0, 11), low=0.1)
        for x in range(cx + 1, cx + w - 1):
            for z in range(cz + 1, cz + l - 1):
                if rng.random() < 0.5:
                    b.set(x, -1, z, rng.choice(['cobblestone', 'mossy_cobblestone', 'stone_bricks']))
        if rng.random() < 0.35:
            tree(b, cx + w // 2, cz + l // 2, kind=rng.choice(['oak', 'birch', 'dark_oak']))
    # 안쪽 성벽 + 성탑 8
    inner = [(x, z) for x in range(-RI - 1, RI + 2) for z in range(-RI - 1, RI + 2) if RI - 5 <= sq_r(x, z, RI) * RI <= RI]
    inner = [(x, z) for (x, z) in inner if not (abs(x) <= 6 and z > 0)]
    ruined_wall(b, inner, 32, k=3, low=-0.12)
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8
        c, s_ = math.cos(a), math.sin(a)
        t = (abs(c) ** 4 + abs(s_) ** 4) ** -0.25
        tower(b, int(c * t * (RI - 2)), int(s_ * t * (RI - 2)), 8, 52, broken=rng.uniform(0.1, 0.7), roof='blue')
    # 본성: 지붕 없는 큰 홀
    hx0, hx1, hz0, hz1 = -32, 32, -6, 40
    hall = [(x, z) for x in range(hx0, hx1 + 1) for z in range(hz0, hz1 + 1) if x in (hx0, hx1) or z in (hz0, hz1)]
    hall = [(x, z) for (x, z) in hall if not (z == hz1 and abs(x) <= 5)]
    ruined_wall(b, hall, 32, mat=RUIN, cren=False, k=6, low=-0.1)
    for x in range(hx0 + 1, hx1):
        for z in range(hz0 + 1, hz1):
            b.set(x, -1, z, rng.choice(['polished_andesite', 'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks']))
    for x in (-18, -9, 9, 18):
        for z in range(2, 38, 8):
            hh = rng.choice([6, 12, 20, 28, 28])
            column(b, x, z, 0, hh, TRIM, base='chiseled_stone_bricks', cap='chiseled_stone_bricks' if hh == 28 else None)
    for x in range(hx0, hx1 + 1, 8):      # 큰 창 구멍(벽 높은 곳)
        for z in (hz0, hz1):
            for y in range(12, 22):
                if (x, y, z) in b.b and abs(x) > 5:
                    b.set(x, y, z, None)
    # 부러진 큰 탑(하이랄 성 중앙 탑) + 청색 지붕 조각
    T = 11
    tcx, tcz = 0, -24
    for y in range(0, 96):
        hw = T if y < 60 else T - 2 if y < 80 else T - 4
        for x in range(tcx - hw, tcx + hw + 1):
            for z in range(tcz - hw, tcz + hw + 1):
                if x in (tcx - hw, tcx + hw) or z in (tcz - hw, tcz + hw):
                    if y > 70 and nz(b, x * 2, z * 2 + y, 5, 9) > 0.35 - (95 - y) * 0.02:
                        continue
                    b.set(x, y, z, 'polished_andesite' if (x in (tcx - hw, tcx + hw) and z in (tcz - hw, tcz + hw)) else M(b, RUIN)())
        if y in (59, 79):
            for x in range(tcx - hw - 1, tcx + hw + 2):
                for z in range(tcz - hw - 1, tcz + hw + 2):
                    if x in (tcx - hw - 1, tcx + hw + 1) or z in (tcz - hw - 1, tcz + hw + 1):
                        b.set(x, y, z, 'dark_prismarine_slab[type=top,waterlogged=false]' if rng.random() < 0.7 else None)
        if y % 12 == 6:
            for (x, z) in ((tcx, tcz - hw), (tcx, tcz + hw), (tcx - hw, tcz), (tcx + hw, tcz)):
                for dy in range(4):
                    b.set(x, y + dy, z, None)
    # 안쪽 마당 큰 건물 잔해(병영·예배당·창고 등 14채, 벽 높이 10–20)
    for _ in range(14):
        for _try in range(30):
            cx, cz = rng.randint(-RI + 14, RI - 34), rng.randint(-RI + 14, RI - 34)
            if not (hx0 - 8 < cx + 12 and cx < hx1 + 8 and tcz - 20 < cz + 12 and cz < hz1 + 8):
                break
        w, l = rng.randint(16, 26), rng.randint(14, 22)
        cells = [(x, z) for x in range(cx, cx + w) for z in range(cz, cz + l) if x in (cx, cx + w - 1) or z in (cz, cz + l - 1)]
        cells = [(x, z) for (x, z) in cells if not (z == cz + l - 1 and abs(x - (cx + w // 2)) <= 2)]
        ruined_wall(b, cells, rng.choice([10, 14, 18, 20]), k=rng.randint(0, 11), low=-0.05, cren=False)
        for x in range(cx + 4, cx + w - 3, 5):
            hh = rng.choice([5, 9, 12, 16])
            column(b, x, cz + l // 2, 0, hh, TRIM)
    # 본성 모서리 탑 4
    for (x, z) in ((hx0, hz0), (hx1, hz0), (hx0, hz1), (hx1, hz1)):
        tower(b, x, z, 6, 62, broken=rng.uniform(0.15, 0.6), roof='blue')
    # 떨어진 큰 지붕 조각(청색) 몇 무더기
    for _ in range(9):
        x, z = rng.randint(-60, 60), rng.randint(-70, 60)
        for dx in range(-3, 4):
            for dz in range(-2, 3):
                if rng.random() < 0.7 and (x + dx, 0, z + dz) not in b.b:
                    b.set(x + dx, 0, z + dz, rng.choice(['dark_prismarine', 'dark_prismarine_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]']))
    # 나무(마당·집터·성벽 안)
    for _ in range(110):
        x, z = rng.randint(-RO + 10, RO - 10), rng.randint(-RO + 10, RO - 10)
        if any((x + dx, y, z + dz) in b.b for dx in (-2, 0, 2) for dz in (-2, 0, 2) for y in (0, 3, 6)):
            continue
        tree(b, x, z, kind=rng.choice(['oak', 'oak', 'birch', 'dark_oak']))
    overgrow(b, moss=0.45, vines=0.08, leafy=0.04, carpet=0.5)
    return done(b)


# =====================================================================
# 2. 툰드라 버려진 성(도읍 로데일 모티브) + 얼어붙은 용
# =====================================================================
PALE = {'polished_diorite': 3, 'calcite': 2, 'stone_bricks': 2, 'diorite': 1, 'cracked_stone_bricks': 1}


def snow_cap(b, p=0.85):
    for (x, y, z), s in list(b.b.items()):
        if name_of(s) in FULL and (x, y + 1, z) not in b.b and y >= 0 and b.rng.random() < p:
            b.set(x, y + 1, z, st('snow', layers=b.rng.choice([1, 1, 2, 3])))


def icicles(b, n=400):
    under = [(x, y, z) for (x, y, z), s in b.b.items() if name_of(s) in FULL and y >= 6 and (x, y - 1, z) not in b.b]
    for _ in range(n):
        if not under:
            break
        x, y, z = b.rng.choice(under)
        for k in range(1, b.rng.randint(2, 4)):
            if (x, y - k, z) in b.b:
                break
            b.set(x, y - k, z, 'ice')


def frozen_dragon(b, ox, oy, oz):
    """얼어붙은 용: 몸통(타원체, 얼음 겉 + 뼈 갈비), 목(곡선, 계단 위로 늘어짐), 머리, 꼬리(말림), 펼친 날개(뼈대 + 얼음 막)."""
    PI = {'packed_ice': 5, 'blue_ice': 2, 'ice': 1}
    m = M(b, PI)
    # 몸통 타원체 (길이 축 = z)
    a, bb, c = 9, 8, 17
    for x in range(-a, a + 1):
        for y in range(-bb, bb + 1):
            for z in range(-c, c + 1):
                e = (x / a) ** 2 + (y / bb) ** 2 + (z / c) ** 2
                if e <= 1.0 and (e > 0.72 or y < -bb + 3):
                    b.set(ox + x, oy + y, oz + z, 'bone_block[axis=x]' if (e > 0.9 and z % 4 == 0) else m())
    # 등뼈 가시
    for z in range(-c, c + 1, 3):
        for k in range(1, 4):
            b.set(ox, oy + bb + k - 1, oz + z, 'bone_block[axis=y]' if k < 3 else 'blue_ice')
    # 목: 앞(남, +z)으로 내려가는 곡선, 반지름 3→2
    nx, ny, nz_ = ox, oy + 2, oz + c
    for t in range(0, 34):
        r = 3 if t < 20 else 2
        nz_ += 1; ny = oy + 2 + int(4 * math.sin(t / 8)) - t // 3; nx = ox + int(3 * math.sin(t / 6))
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                if dx * dx + dy * dy <= r * r:
                    b.set(nx + dx, ny + dy, nz_, m() if dx * dx + dy * dy >= (r - 1) ** 2 else 'bone_block[axis=z]')
    # 머리(상자 + 뿔 + 턱)
    hx, hy, hz = nx, ny, nz_ + 1
    fill(b, hx - 3, hy - 2, hz, hx + 3, hy + 2, hz + 7, PI)
    fill(b, hx - 2, hy - 4, hz + 2, hx + 2, hy - 3, hz + 8, PI)
    for dx in (-2, 2):
        b.set(hx + dx, hy + 1, hz + 6, 'blue_ice')                    # 눈
        for k in range(1, 6):
            b.set(hx + dx * 2 // 2 + (dx // 2) * k, hy + 2 + k, hz - k // 2, 'bone_block[axis=y]')   # 뿔
    # 꼬리: 뒤(북)로 말림
    tx, ty, tz = ox, oy - 2, oz - c
    for t in range(0, 46):
        r = 3 if t < 15 else 2 if t < 32 else 1
        ang = t / 9.0
        tx = ox + int(16 * math.sin(ang)) ; tz = oz - c - int(14 * (1 - math.cos(ang))) - t // 4
        ty = oy - 3 - t // 12
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                if dx * dx + dy * dy <= r * r and ty + dy >= 0:
                    b.set(tx + dx, ty + dy, tz, m())
    # 날개 둘: 뼈대(뼈 블록 선) + 얼음 막(얼음, 군데군데 뚫림)
    for side in (-1, 1):
        sx, sy, sz = ox + side * a, oy + 4, oz + 4
        tips = [(side * 40, 30, -6), (side * 46, 18, -14), (side * 42, 6, -20)]
        root = (sx, sy, sz)
        arm = (sx + side * 18, sy + 22, sz - 4)
        def line(p, q, mat, th=0):
            n = int(max(abs(q[0] - p[0]), abs(q[1] - p[1]), abs(q[2] - p[2]))) + 1
            for i in range(n + 1):
                t = i / n
                x = round(p[0] + (q[0] - p[0]) * t); y = round(p[1] + (q[1] - p[1]) * t); z = round(p[2] + (q[2] - p[2]) * t)
                b.set(x, y, z, mat)
                if th:
                    b.set(x, y + 1, z, mat)
        line(root, arm, 'bone_block[axis=y]', 1)
        fingers = [(ox + tx_, oy + ty_, oz + tz_) for (tx_, ty_, tz_) in tips]
        for f in fingers:
            line(arm, f, 'bone_block[axis=x]')
        # 막: 팔–손가락–몸 사이 삼각형 채움
        pts = [root, arm] + fingers + [(sx + side * 4, sy - 6, sz - 12)]
        for i in range(1, len(pts) - 1):
            A, B_, C = arm, pts[i], pts[i + 1]
            n = 40
            for u in range(n + 1):
                for v in range(n + 1 - u):
                    w = 1 - u / n - v / n
                    x = round(A[0] * w + B_[0] * u / n + C[0] * v / n)
                    y = round(A[1] * w + B_[1] * u / n + C[1] * v / n)
                    z = round(A[2] * w + B_[2] * u / n + C[2] * v / n)
                    if (x, y, z) not in b.b and b.rng.random() < 0.93:
                        b.set(x, y, z, 'ice' if b.rng.random() < 0.8 else 'packed_ice')


def frozen_capital(seed=902):
    b = Build('툰드라 버려진 성', seed)
    rng = b.rng
    W, L = 220, 260
    hw, hl = W // 2, L // 2
    # 아래 받침단(돌, 높이 8, 가장자리 울퉁불퉁) + 위 받침단(+14)
    for x in range(-hw, hw + 1):
        for z in range(-hl, hl + 1):
            e = min(hw - abs(x), hl - abs(z)) + 3 * nz(b, x, z, 18, 1)
            if e < 0:
                continue
            h = 8
            for y in range(0, h):
                b.set(x, y, z, M(b, {'stone': 3, 'stone_bricks': 2, 'cobblestone': 1})() if e < 3 else 'stone')
            b.set(x, h, z, M(b, {'snow_block': 3, 'stone_bricks': 2, 'polished_diorite': 1})())
    T1 = 9
    ux0, ux1, uz0, uz1 = -70, 70, -hl + 20, 30
    for x in range(ux0, ux1 + 1):
        for z in range(uz0, uz1 + 1):
            for y in range(T1, T1 + 14):
                b.set(x, y, z, 'stone' if (ux0 < x < ux1 and uz0 < z < uz1) else M(b, PALE)())
            b.set(x, T1 + 14, z, M(b, {'snow_block': 2, 'polished_diorite': 2, 'calcite': 1})())
    T2 = T1 + 15
    # 큰 계단(남쪽, 아래 단 → 위 단, 폭 24)
    for i in range(15):
        for x in range(-12, 13):
            y = T2 - 1 - i
            b.set(x, y, uz1 + 1 + i, stairs('stone_brick', 'north') if abs(x) < 12 else 'polished_diorite')
            for yy in range(T1, y):
                b.set(x, yy, uz1 + 1 + i, 'stone')
    # 아래 단 계단(땅 → 아래 단, 남쪽 끝)
    for i in range(9):
        for x in range(-16, 17):
            y = 8 - i
            b.set(x, y, hl + 1 + i, stairs('stone_brick', 'north'))
            for yy in range(0, y):
                b.set(x, yy, hl + 1 + i, 'stone')
    # 성벽(아래 단 둘레) + 큰 성문 탑(남)
    rim = [(x, z) for x in range(-hw + 4, hw - 3) for z in range(-hl + 4, hl - 3) if x in (-hw + 4, hw - 4) or z in (-hl + 4, hl - 4)]
    rim = [(x, z) for (x, z) in rim if not (z == hl - 4 and abs(x) <= 10)]
    wall_cells = set()
    for (x, z) in rim:
        for dx in range(0, 3):
            for dz in range(0, 3):
                wall_cells.add((x + (dx if x < 0 else -dx) if abs(x) == hw - 4 else x, z + (dz if z < 0 else -dz) if abs(z) == hl - 4 else z))
    b2 = Build('_', 1)
    ruined_wall(b2, list(wall_cells), 24, mat=PALE, k=2, low=-0.05)
    for (x, y, z), s in b2.b.items():
        b.set(x, y + T1, z, s)
    for sx in (-16, 16):
        for y in range(T1, T1 + 58):
            for x in range(sx - 6, sx + 7):
                for z in range(hl - 10, hl + 1):
                    if x in (sx - 6, sx + 6) or z in (hl - 10, hl):
                        if y > T1 + 50 and rng.random() < 0.4:
                            continue
                        b.set(x, y, z, M(b, PALE)() if (y - T1) % 10 else 'gold_block' if (x + z) % 4 == 0 else 'chiseled_stone_bricks')
        for y in range(T1 + 58, T1 + 66):          # 뾰족 지붕(한쪽은 무너짐)
            r = 6 - (y - T1 - 58)
            if sx > 0 and y > T1 + 61:
                break
            for x in range(sx - r, sx + r + 1):
                for z in range(hl - 5 - r, hl - 5 + r + 1):
                    if abs(x - sx) == r or abs(z - (hl - 5)) == r:
                        b.set(x, y, z, 'deepslate_tiles')
    for x in range(-10, 11):                        # 성문 아치 위
        for y in range(T1 + 18, T1 + 26):
            for z in range(hl - 4, hl + 1):
                b.set(x, y, z, M(b, PALE)() if not (y == T1 + 18 and abs(x) < 8) else 'gold_block' if x % 3 == 0 else 'chiseled_stone_bricks')
    # 대성당: 신랑 34×90, 높이 38, 버팀벽, 금 띠, 서쪽 끝 둥근 앱스
    nx0, nx1, nz0, nz1 = -17, 17, uz0 + 10, uz0 + 100
    for y in range(T2, T2 + 38):
        for x in range(nx0, nx1 + 1):
            for z in range(nz0, nz1 + 1):
                if x in (nx0, nx1) or z in (nz0, nz1):
                    if z == nz1 and abs(x) <= 5 and y < T2 + 16:
                        continue
                    if (z - nz0) % 10 in (4, 5, 6) and T2 + 8 <= y <= T2 + 28 and x in (nx0, nx1):
                        b.set(x, y, z, 'glass_pane' if rng.random() < 0.4 else None)
                        continue
                    b.set(x, y, z, 'gold_block' if (y - T2) in (12, 30) and rng.random() < 0.6 else M(b, PALE)())
    for z in range(nz0, nz1 + 1, 10):               # 버팀벽
        for side in (-1, 1):
            for k in range(1, 7):
                for y in range(T2, T2 + 34 - k * 4):
                    b.set(side * (17 + k), y, z, M(b, PALE)())
    for k in range(18):                             # 지붕(삼각, 절반 무너짐)
        y = T2 + 38 + k
        for z in range(nz0, nz1 + 1):
            if z > nz0 + 50 and rng.random() < 0.6 + k * 0.02:
                continue
            for x in (-17 + k, 17 - k):
                b.set(x, y, z, 'deepslate_tile_stairs[facing=' + ('east' if x < 0 else 'west') + ',half=bottom,shape=straight,waterlogged=false]')
    # 큰 원형 돔 홀(성당 뒤, 북쪽)
    dcx, dcz, R = 0, nz0 - 4, 24
    for y in range(T2, T2 + 30):
        for (x, z) in ring(dcx, dcz, R):
            if z > dcz + 12:
                continue
            b.set(x, y, z, M(b, PALE)() if y - T2 not in (10, 20) else 'gold_block')
    for dy in range(0, R + 1):
        rr = math.sqrt(max(0, (R + 0.4) ** 2 - dy ** 2))
        inner = math.sqrt(max(0, (R - 1.4) ** 2 - dy ** 2))
        for (x, z) in disk(dcx, dcz, rr):
            dd = math.hypot(x - dcx, z - dcz)
            if dd >= inner - 0.5 and nz(b, x, z + dy, 9, 4) > -0.55:
                b.set(x, T2 + 30 + dy, z, 'waxed_cut_copper' if (x + z + dy) % 7 else 'gold_block')
    # 성 아랫마을 무너진 집 몇
    for _ in range(26):
        cx, cz = rng.randint(-hw + 12, hw - 26), rng.randint(32, hl - 20)
        if abs(cx) < 22:
            continue
        w, l = rng.randint(9, 15), rng.randint(9, 15)
        cells = [(x, z) for x in range(cx, cx + w) for z in range(cz, cz + l) if x in (cx, cx + w - 1) or z in (cz, cz + l - 1)]
        b3 = Build('_', rng.randint(0, 999))
        ruined_wall(b3, cells, rng.choice([4, 7, 10, 14]), mat=PALE, k=rng.randint(0, 11))
        for (x, y, z), s in b3.b.items():
            b.set(x, y + T1, z, s)
    # 얼어붙은 용: 큰 계단 위에 몸통, 목은 계단으로 늘어지고 꼬리는 성당 옆으로
    frozen_dragon(b, 28, T2 + 9, uz1 - 30)
    # 얼음 덩어리가 용을 감쌈(바닥 얼음 판)
    for (x, z) in disk(28, uz1 - 30, 22):
        if (x, T2, z) not in b.b and rng.random() < 0.8:
            b.set(x, T2, z, rng.choice(['packed_ice', 'ice', 'blue_ice', 'packed_ice']))
    icicles(b, 900)
    snow_cap(b, 0.8)
    return done(b)


# =====================================================================
# 3. 몬스터 야영지 3종
# =====================================================================
SKULL = 'skeleton_skull[powered=false,rotation=0]'


def spikes(b, pts, h=4):
    for (x, z) in pts:
        for y in range(0, h):
            b.set(x, y, z, log('stripped_spruce_log'))
        b.set(x, h, z, 'spruce_fence')
        if b.rng.random() < 0.15:
            b.set(x, h + 1, z, SKULL)


def camp_tree(seed=911):
    """나무 거점: 굵은 고목(3×3 줄기, 높이 22, 큰 수관) 둘레 두 층 나무 마루·오두막·망대, 사다리, 옆 나무와 밧줄 다리, 아래 모닥불·고기 걸이."""
    b = Build('몬스터 나무 거점', seed)
    for (cx, cz, H, R) in ((0, 0, 24, 8), (20, 6, 16, 5)):
        for y in range(0, H):
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    if (abs(dx) + abs(dz) < 2 or y < H - 4) and (H > 20 or abs(dx) + abs(dz) < 2):
                        b.set(cx + dx, y, cz + dz, log('oak_log'))
        for (dx, dz) in ((2, 0), (-2, 0), (0, 2), (0, -2)):   # 뿌리
            b.set(cx + dx, 0, cz + dz, log('oak_log', 'x' if dx else 'z'))
        for dy in range(-3, 5):
            rr = R - abs(dy - 1)
            for (x, z) in disk(cx, cz, rr):
                if b.rng.random() < 0.88 and (x, H + dy, z) not in b.b:
                    b.set(x, H + dy, z, LEAF('oak'))
    # 마루 두 층(큰 나무)
    for (y, r) in ((8, 6), (16, 5)):
        for (x, z) in disk(0, 0, r):
            if (x, y, z) not in b.b:
                b.set(x, y, z, 'spruce_planks')
        for (x, z) in ring(0, 0, r + 1):
            b.set(x, y, z, slab('spruce', 'top')); b.set(x, y + 1, z, 'spruce_fence')
        for (x, z) in ((r, r), (-r, r), (r, -r), (-r, -r)):
            for yy in range(0, y):
                if (x, yy, z) not in b.b:
                    b.set(x, yy, z, 'spruce_fence' if yy > 0 else log('spruce_log'))
    # 오두막(아래 마루, 가죽 지붕)
    for x in range(2, 6):
        for z in range(-5, -1):
            if x in (2, 5) or z in (-5, -2):
                for y in range(9, 12):
                    b.set(x, y, z, 'spruce_planks' if not (x == 2 and z == -3 and y < 11) else None)
            b.set(x, 12, z, 'brown_wool')
    b.set(3, 9, -4, 'hay_block[axis=y]'); b.set(4, 9, -4, 'chest[facing=south,type=single,waterlogged=false]')
    # 망대(위 마루) + 뿔피리 대신 종
    b.set(0, 18, 4, 'bell[attachment=floor,facing=north,powered=false]')
    # 사다리
    for y in range(0, 17):
        if (2, y, 0) not in b.b:
            b.set(2, y, 0, st('ladder', facing='east', waterlogged=False))
    b.set(2, 8, 0, st('ladder', facing='east', waterlogged=False)); b.set(2, 16, 0, st('ladder', facing='east', waterlogged=False))
    # 밧줄 다리(큰 나무 아래 마루 → 옆 나무 마루)
    for (x, z) in disk(20, 6, 3):
        if (x, 10, z) not in b.b:
            b.set(x, 10, z, 'spruce_planks')
    for x in range(7, 18):
        z = round(6 * (x - 7) / 11)
        y = 9 if 9 < x < 15 else 10 if x >= 15 else 8
        b.set(x, y, z, slab('spruce', 'top')); b.set(x, y + 1, z + 1, 'spruce_fence'); b.set(x, y + 1, z - 1, 'spruce_fence')
    # 아래 모닥불·고기 걸이·통·해골 깃대
    b.set(-8, 0, 8, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
    for (x, z) in ((-10, 8), (-6, 8)):
        b.set(x, 0, z, 'spruce_fence'); b.set(x, 1, z, 'spruce_fence')
    for x in range(-10, -5):
        b.set(x, 2, 8, 'spruce_fence')
    for (x, z) in ((-11, 4), (-9, 12), (-5, 11)):
        b.set(x, 0, z, 'barrel[facing=up,open=true]')
    for (x, z) in ((10, 14), (-12, -6)):
        for y in range(0, 5):
            b.set(x, y, z, 'spruce_fence')
        b.set(x, 5, z, SKULL)
    return done(b)


def camp_skull(seed=912):
    """해골 거점: 큰 해골 모양 바위(뼈·방해석·돌, 눈구멍·코 구멍·이빨 턱), 입으로 들어가 속에 모닥불·건초 잠자리·상자,
    정수리 망대(사다리), 둘레 뾰족 말뚝·해골 장대."""
    b = Build('몬스터 해골 거점', seed)
    cx, cy, cz, R = 0, 10, 0, 11
    SK = {'bone_block[axis=y]': 3, 'calcite': 2, 'smooth_stone': 1, 'diorite': 1}
    m = M(b, SK)
    for x in range(-R, R + 1):
        for y in range(-R, R + 1):
            for z in range(-R, R + 3):
                e = (x / R) ** 2 + (y / R) ** 2 + (z / (R + 2)) ** 2
                if 0.78 <= e <= 1.0 and cy + y >= 0:
                    b.set(cx + x, cy + y, cz + z, m())
    for y in range(0, cy):                              # 바닥
        pass
    for (x, z) in disk(cx, cz, R - 1):
        b.set(x, -1, z, 'coarse_dirt')
    # 눈구멍(앞 = 남)
    for ex in (-5, 5):
        for x in range(ex - 2, ex + 3):
            for y in range(cy + 1, cy + 5):
                for z in range(R - 2, R + 4):
                    b.set(x, y, z, None)
    for x in (-1, 0, 1):                                # 코 구멍
        for y in range(cy - 2, cy):
            for z in range(R - 2, R + 4):
                b.set(x, y, z, None)
    # 입(문) + 이빨
    for x in range(-6, 7):
        for y in range(0, cy - 4):
            for z in range(R - 4, R + 4):
                b.set(x, y, z, None)
    for x in range(-6, 7, 2):
        b.set(x, cy - 5, R + 1, 'bone_block[axis=y]'); b.set(x, cy - 6, R + 1, 'pointed_dripstone[thickness=tip,vertical_direction=down,waterlogged=false]')
    # 속: 모닥불·잠자리·상자·고기 걸이
    b.set(0, 0, 0, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
    for (x, z) in ((-6, -4), (-5, -5), (6, -3), (5, -5)):
        b.set(x, 0, z, 'hay_block[axis=y]')
    b.set(0, 0, -7, 'chest[facing=south,type=single,waterlogged=false]'); b.set(2, 0, -7, 'barrel[facing=up,open=true]')
    # 정수리 망대 + 사다리(안 뒤벽)
    for (x, z) in disk(0, -2, 3):
        b.set(x, cy + R, z, 'spruce_planks')
    for (x, z) in ring(0, -2, 4):
        b.set(x, cy + R, z, slab('spruce', 'top')); b.set(x, cy + R + 1, z, 'spruce_fence')
    for y in range(0, cy + R + 1):
        b.set(0, y, -R + 2, st('ladder', facing='south', waterlogged=False))
        b.set(0, y, -R + 1, m()) if (0, y, -R + 1) not in b.b else None
    for y in range(cy + R - 3, cy + R + 1):
        for (x, z) in ((0, -R + 2), (0, -R + 3)):
            pass
    # 둘레 말뚝 + 해골 장대
    pts = [(x, z) for (x, z) in ring(0, 2, R + 7) if not (z > R and abs(x) < 6) and (x + z) % 2 == 0]
    spikes(b, pts, 3)
    for (x, z) in ((-8, R + 8), (8, R + 8), (-R - 4, -6), (R + 4, -6)):
        for y in range(0, 6):
            b.set(x, y, z, 'spruce_fence')
        b.set(x, 6, z, SKULL)
    return done(b)


def camp_tower(seed=913):
    """망루 거점: 통나무 망루 둘(높이 14, 망대·가죽 지붕), 뾰족 목책 고리(문), 가죽 천막 셋, 해골 토템, 가운데 모닥불·고기 냄비."""
    b = Build('몬스터 망루 거점', seed)
    R = 17
    pts = [(x, z) for (x, z) in ring(0, 0, R) if not (z > 0 and abs(x) <= 3)]
    spikes(b, pts, 4)
    for (tx, tz) in ((-9, -9), (10, 8)):
        for (x, z) in ((tx - 2, tz - 2), (tx + 2, tz - 2), (tx - 2, tz + 2), (tx + 2, tz + 2)):
            for y in range(0, 14):
                b.set(x, y, z, log('spruce_log'))
        for k in range(1, 4):
            b.set(tx - 2 + k, 3 + k, tz - 2, 'spruce_fence'); b.set(tx - 2 + k, 3 + k, tz + 2, 'spruce_fence')
        for x in range(tx - 3, tx + 4):
            for z in range(tz - 3, tz + 4):
                b.set(x, 14, z, 'spruce_planks')
                if x in (tx - 3, tx + 3) or z in (tz - 3, tz + 3):
                    b.set(x, 15, z, 'spruce_fence')
        for (x, z) in ((tx - 3, tz - 3), (tx + 3, tz - 3), (tx - 3, tz + 3), (tx + 3, tz + 3)):
            for y in range(15, 18):
                b.set(x, y, z, 'spruce_fence')
        for x in range(tx - 3, tx + 4):
            for z in range(tz - 3, tz + 4):
                b.set(x, 18 + (1 if abs(x - tx) < 2 else 0), z, 'brown_wool')
        for y in range(0, 15):
            b.set(tx, y, tz - 3 + 1, st('ladder', facing='south', waterlogged=False)) if False else None
        for y in range(0, 15):
            b.set(tx - 1, y, tz - 1, st('ladder', facing='east', waterlogged=False)) if False else None
        for y in range(0, 15):
            b.set(tx - 2, y, tz, st('ladder', facing='east', waterlogged=False)) if False else None
        for y in range(1, 15):
            b.set(tx - 1, y, tz - 2, st('ladder', facing='east', waterlogged=False))
        b.set(tx + 1, 15, tz + 1, 'bell[attachment=floor,facing=north,powered=false]')
    # 가죽 천막 셋
    for (cx, cz, c) in ((8, -10, 'brown'), (-11, 6, 'brown'), (-2, 11, 'red')):
        for z in range(cz - 3, cz + 4):
            for x in range(cx - 3, cx + 4):
                hh = 4 - abs(x - cx)
                if hh >= 1:
                    b.set(x, hh - 1, z, f'{c}_wool' if abs(x - cx) == 3 or hh == 4 or abs(z - cz) == 3 else 'brown_wool')
        for z in range(cz - 3, cz + 4):
            for x in range(cx - 2, cx + 3):
                for y in range(0, 3 - abs(x - cx) + 0):
                    if abs(z - cz) < 3 and (x, y, z) in b.b and name_of(b.b[(x, y, z)]).endswith('wool') and y < 3 - abs(x - cx):
                        b.set(x, y, z, None)
        b.set(cx, 0, cz, 'hay_block[axis=y]')
    # 해골 토템 + 모닥불 냄비
    for (x, z) in ((3, 4), (-4, -3)):
        for y in range(0, 4):
            b.set(x, y, z, log('stripped_spruce_log'))
        b.set(x, 4, z, SKULL)
        b.set(x + 1, 3, z, 'bone_block[axis=x]'); b.set(x - 1, 3, z, 'bone_block[axis=x]')
    b.set(0, 0, 0, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
    b.set(0, 1, 0, 'cauldron')
    for (x, z) in ((-2, 0), (2, 0)):
        b.set(x, 0, z, 'spruce_fence'); b.set(x, 1, z, 'spruce_fence')
    for x in range(-2, 3):
        b.set(x, 2, 0, 'spruce_fence') if x not in (0,) else None
    for (x, z) in ((5, -2), (6, -3), (-6, 2)):
        b.set(x, 0, z, 'barrel[facing=up,open=true]')
    return done(b)


DESIGNS = [
    ('ruin_hyrule', '평야 성터(하이랄 성·라우프 유적)', hyrule_ruin),
    ('ruin_frozen_capital', '툰드라 버려진 성(로데일) + 얼어붙은 용', frozen_capital),
    ('camp_tree', '몬스터 야영지 1. 나무 거점', camp_tree),
    ('camp_skull', '몬스터 야영지 2. 해골 거점', camp_skull),
    ('camp_tower', '몬스터 야영지 3. 망루 거점', camp_tower),
]
