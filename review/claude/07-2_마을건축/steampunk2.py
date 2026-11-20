"""바다마을 스팀펑크 2차: 건물 20종(1차 10종을 1.5배 이상으로 + 새 10종) + 네 섬 가운데 부유 기지(1차의 2배).
재질 원칙(1차와 같음): 벽돌·짙은 나무 + 구리(새것·바랜 것 섞기, 왁스 칠) + 짙은 심층암 테두리,
관·톱니는 쓰임이 보이게(보일러 → 관 → 건물, 굴뚝 연기), 둥근 창·시계·톱니 문양.
필수 기능 건물: 교역소(무역), 부품 가게·찻집(상점), 증기 대장간, 증류 연구소(연금술), 선원 식당(가마솥 요리).
모두 남쪽(+Z)이 앞, 원점 = 앞쪽 가운데 땅 위(부유 기지는 가운데, 발 칸 = 바닷물 바로 위).
"""
import math
from kit2 import (Build, st, stairs, slab, log, name_of, foundation, fill, clear, walls, band, door, opening, windows,
                  gable, hip, flat_roof, column, disk, ring, cylinder, dome, pipe, M, win, banner, cook_spot, forge,
                  smith_tools, alchemy_table, barrels, crates, hang_sign)
from steampunk import BR, TRIM, CU, CU2, CUB, ROOF, WOOD, DLOG, BULB, PANE, CBARS, clantern, cchain, rod, smoke, gear, \
    round_window, stack, tank

WATER = st('water', level=0)


def done(b, ox, oz):
    b.connect()
    b.shift(-ox, -oz)
    return b


def pilasters(b, x0, z0, x1, z1, y0, y1, every_x=4, every_z=4):
    for x in range(x0, x1 + 1, every_x):
        for z in (z0, z1):
            for y in range(y0, y1 + 1):
                b.set(x, y, z, TRIM)
    for z in range(z0, z1 + 1, every_z):
        for x in (x0, x1):
            for y in range(y0, y1 + 1):
                b.set(x, y, z, TRIM)


def tall_windows(b, x0, z0, x1, z1, y0, y1, step=4, skip_y=()):
    for x in range(x0 + 2, x1 - 1, step):
        for z in (z0, z1):
            for y in range(y0, y1 + 1):
                if y not in skip_y:
                    b.set(x, y, z, PANE); b.set(x + 1, y, z, PANE)
    for z in range(z0 + 2, z1 - 1, step):
        for x in (x0, x1):
            for y in range(y0, y1 + 1):
                if y not in skip_y:
                    b.set(x, y, z, PANE); b.set(x, y, z + 1, PANE)


def lamp_post(b, x, z, h=3):
    for y in range(0, h):
        b.set(x, y, z, 'polished_deepslate_wall')
    b.set(x, h, z, clantern(False))


# ================= 1차 10종 (1.5배 이상) =================
def p1_power(seed=101):
    """발전소(포니섬 가운데): 보일러 홀(33×23, 높이 16) + 큰 굴뚝 3 + 동쪽 구리 탱크 4, 탱크→홀→굴뚝 관,
    앞면 큰 톱니 문양과 구리 문, 안쪽 터빈 6, 앞마당 등 기둥과 울타리."""
    b = Build('스팀 발전소', seed)
    X0, X1, Z0, Z1 = 0, 32, 0, 22
    foundation(b, X0 - 1, Z0 - 9, X1 + 14, Z1 + 6, 3, 'cobblestone', {'polished_deepslate': 2, 'deepslate_tiles': 1})
    walls(b, X0, Z0, X1, Z1, 0, 15, BR, corner=TRIM)
    pilasters(b, X0, Z0, X1, Z1, 0, 15, 4, 11)
    band(b, X0, Z0, X1, Z1, 7, CU); band(b, X0, Z0, X1, Z1, 15, CU)
    tall_windows(b, X0, Z0, X1, Z1, 2, 13, 4, skip_y=(7,))
    # 앞 큰 문 + 톱니
    clear(b, 14, 0, Z1, 18, 5, Z1)
    for x in (14, 15, 17, 18):
        door(b, x, 0, Z1, 'south', 'waxed_copper', hinge='left' if x < 16 else 'right')
    fill(b, 14, 2, Z1, 18, 5, Z1, PANE)
    gear(b, 16, 10, Z1 + 1, 4)
    fill(b, 13, 6, Z1 + 1, 19, 6, Z1 + 1, slab(CU, 'top'))
    # 안쪽 터빈 6
    for x in (4, 9, 14, 19, 24, 28):
        fill(b, x, 0, 9, x + 1, 3, 12, {'iron_block': 2, 'waxed_copper_block': 1})
        b.set(x, 4, 10, st('piston', facing='up', extended=False)); b.set(x + 1, 4, 11, st('observer', facing='up', powered=False))
        pipe(b, [(x, 4, 12), (x, 9, 12), (x, 9, 1)])
    # 지붕 + 환기 지붕
    gable(b, X0, Z0, X1, Z1, 16, ROOF, axis='x', over=1, gable_mat=BR)
    for x in range(8, 25):
        b.set(x, 28, 11, slab(CU, 'top')); b.set(x, 27, 11, CBARS)
    # 뒤 굴뚝 3
    stack(b, 6, -5, 3, 0, 46)
    stack(b, 16, -5, 3, 0, 41)
    stack(b, 26, -5, 3, 0, 36)
    for (cx, h) in ((6, 22), (16, 20), (26, 18)):
        pipe(b, [(cx, h, 1), (cx, h, -1)], thick='waxed_exposed_copper')
    # 동쪽 탱크 4 + 관
    for i, (cx, cz) in enumerate([(39, 0), (39, 7), (39, 14), (39, 21)]):
        tank(b, cx, cz, 3, 0, 12)
        pipe(b, [(cx - 4, 8 - i, cz), (X1 + 1, 8 - i, cz)], thick='waxed_copper_block' if i % 2 else None)
        pipe(b, [(cx, 16 + (i % 2), cz), (cx, 19 + (i % 2), cz), (X1 + 1, 19 + (i % 2), cz)])
    # 앞 등·울타리
    for x in (3, 9, 23, 29):
        b.set(x, 9, Z1 + 1, BULB)
    for x in range(X0 - 1, X1 + 2):
        if x % 4 == 0:
            lamp_post(b, x, Z1 + 6, 3)
        elif not 13 <= x <= 19:
            b.set(x, 0, Z1 + 6, 'polished_deepslate_wall')
    return done(b, 16, Z1 + 6)


def p2_trade(seed=102):
    """교역소(무역 거래소·세관): 3층 벽돌 + 구리 모임지붕과 시계 톱니탑, 앞 짙은 나무 기둥 회랑, 안 거래대와 지도 탁자,
    동쪽 짐 크레인, 앞마당 상자 더미와 저울."""
    b = Build('스팀 교역소', seed)
    X0, X1, Z0, Z1 = 0, 22, 0, 15
    foundation(b, X0 - 1, Z0, X1 + 12, Z1 + 7, 2, 'cobblestone', {'polished_deepslate': 1, 'deepslate_tiles': 1})
    walls(b, X0, Z0, X1, Z1, 0, 12, BR, corner=TRIM)
    band(b, X0, Z0, X1, Z1, 4, CU); band(b, X0, Z0, X1, Z1, 8, CU)
    for y in (4, 8):
        fill(b, 1, y, 1, X1 - 1, y, Z1 - 1, WOOD)
    for y in (1, 5, 9):
        windows(b, X0, Z0, X1, Z1, y, 3, pane=PANE, h=2)
    clear(b, 9, 0, Z1, 13, 3, Z1)
    door(b, 10, 0, Z1, 'south', 'dark_oak'); door(b, 12, 0, Z1, 'south', 'dark_oak', hinge='right')
    fill(b, 9, 0, Z1, 9, 3, Z1, PANE); fill(b, 13, 0, Z1, 13, 3, Z1, PANE); fill(b, 10, 2, Z1, 12, 3, Z1, PANE)
    # 회랑
    for x in range(X0, X1 + 1, 4):
        for y in range(0, 5):
            b.set(x, y, Z1 + 3, log(DLOG))
    b.set(X1, 0, Z1 + 3, log(DLOG))
    for x in range(X0 - 1, X1 + 2):
        b.set(x, 5, Z1 + 1, slab(CU)); b.set(x, 5, Z1 + 2, slab(CU)); b.set(x, 5, Z1 + 3, stairs(CU, 'north'))
    # 지붕 + 시계탑
    hip(b, X0, Z0, X1, Z1, 13, CU, corner='waxed_copper_block', over=1)
    walls(b, 8, 5, 14, 11, 13, 21, BR, corner=TRIM)
    gear(b, 11, 18, 12, 2); gear(b, 11, 18, 4, 2)
    hip(b, 8, 5, 14, 11, 22, CU, corner='waxed_copper_block', over=1)
    b.set(11, 26, 8, rod())
    # 안: 거래대 + 지도 탁자 + 계단 사다리
    for x in range(2, 21):
        b.set(x, 0, 8, 'dark_oak_planks' if x % 5 else 'cartography_table')
    b.set(4, 1, 8, 'potted_fern'); b.set(17, 1, 8, clantern(False))
    for (x, z) in [(3, 3), (6, 3), (16, 3), (19, 3)]:
        b.set(x, 0, z, 'lectern[facing=south,has_book=false,powered=false]')
    for y in range(0, 12):
        b.set(1, y, 1, st('ladder', facing='east', waterlogged=False))
    banner(b, 7, 6, Z1 + 1, 'south', 'cyan'); banner(b, 15, 6, Z1 + 1, 'south', 'cyan')
    # 크레인(동쪽)
    for y in range(0, 15):
        b.set(X1 + 6, y, 8, log(DLOG))
    for x in range(X1 + 1, X1 + 12):
        b.set(x, 15, 8, log(DLOG, 'x'))
    for y in range(11, 15):
        b.set(X1 + 11, y, 8, cchain())
    b.set(X1 + 11, 10, 8, 'iron_block')
    pipe(b, [(X1 + 6, 3, 9), (X1 + 6, 14, 9)])
    # 앞마당 상자 더미 + 저울
    for (x, z) in [(X1 + 2, Z1 + 1), (X1 + 5, Z1 + 3), (X1 + 8, Z1 + 1), (2, Z1 + 5), (17, Z1 + 5)]:
        crates(b, x, z, n=b.rng.choice([3, 4, 5]), mats=('barrel', 'dark_oak_planks', 'hay_block', 'chest'))
    b.set(11, 0, Z1 + 6, 'iron_block'); b.set(11, 1, Z1 + 6, 'smithing_table')
    return done(b, 11, Z1 + 7)


def p3_shop_parts(seed=103):
    """상점: 기계 부품 가게(4층). 1층 큰 진열창 + 구리 차양, 동쪽 벽 톱니 간판, 매단 간판, 지붕창, 벽 관과 피뢰침."""
    b = Build('스팀 부품 상점', seed)
    X0, X1, Z0, Z1 = 0, 16, 0, 17
    foundation(b, X0, Z0, X1, Z1 + 2, 2, 'cobblestone', WOOD)
    walls(b, X0, Z0, X1, Z1, 0, 16, BR, corner=TRIM)
    for y in (5, 10):
        band(b, X0, Z0, X1, Z1, y, CU); fill(b, 1, y, 1, X1 - 1, y, Z1 - 1, WOOD)
    # 진열창 + 문
    fill(b, 1, 0, Z1, 6, 3, Z1, PANE); fill(b, 10, 0, Z1, 15, 3, Z1, PANE)
    for x in list(range(1, 7)) + list(range(10, 16)):
        b.set(x, 0, Z1, 'dark_oak_planks')
    clear(b, 7, 0, Z1, 9, 3, Z1)
    door(b, 8, 0, Z1, 'south', 'waxed_copper'); fill(b, 7, 0, Z1, 7, 3, Z1, TRIM); fill(b, 9, 0, Z1, 9, 3, Z1, TRIM)
    fill(b, 8, 2, Z1, 8, 3, Z1, PANE)
    for x in range(X0, X1 + 1):
        b.set(x, 4, Z1 + 1, stairs(CU, 'north')); b.set(x, 4, Z1 + 2, slab(CU))
    gear(b, X1 + 1, 8, 8, 2, plane='x')
    hang_sign(b, 8, 6, Z1, 'south', 'dark_oak')
    for y in (6, 11):
        windows(b, X0, Z0, X1, Z1, y, 3, pane=PANE, h=3)
    # 진열 + 작업대
    for (x, s_) in [(2, st('anvil', facing='east')), (4, st('grindstone', face='floor', facing='north')), (12, 'waxed_copper_block'),
                    (14, 'smithing_table')]:
        b.set(x, 0, Z1 - 1, s_)
    for x in range(2, 15, 3):
        b.set(x, 0, 2, 'crafting_table'); b.set(x + 1, 0, 2, st('barrel', facing='up', open=True))
    for y in range(0, 16):
        b.set(1, y, 5, st('ladder', facing='east', waterlogged=False))
    # 지붕 + 지붕창
    gable(b, X0, Z0, X1, Z1, 17, ROOF, axis='z', over=1, gable_mat=BR)
    round_window(b, 8, 20, Z1)
    pipe(b, [(X0 - 1, 0, 3), (X0 - 1, 21, 3)])
    b.set(X0 - 1, 22, 3, rod())
    b.set(X1 - 1, 3, Z1 + 1, clantern(True)); b.set(1, 3, Z1 + 1, clantern(True))
    return done(b, 8, Z1 + 2)


def p4_shop_tea(seed=104):
    """상점: 증기 찻집(2층). 튀어나온 진열창(베이) 둘, 구리 관 굴뚝과 연기, 바깥 테라스 탁자·등, 안 탁자와 찻주전자(가마솥)."""
    b = Build('스팀 찻집', seed)
    X0, X1, Z0, Z1 = 0, 19, 0, 13
    foundation(b, X0, Z0, X1, Z1 + 7, 2, 'cobblestone', {'polished_andesite': 2, 'deepslate_tiles': 1})
    walls(b, X0, Z0, X1, Z1, 0, 10, {'bricks': 3, 'dark_oak_planks': 1}, corner=log(DLOG))
    band(b, X0, Z0, X1, Z1, 5, CU)
    fill(b, 1, 5, 1, X1 - 1, 5, Z1 - 1, WOOD)
    for (xa, xb) in ((1, 6), (13, 18)):
        fill(b, xa, 0, Z1 + 1, xb, 0, Z1 + 1, 'dark_oak_planks')
        fill(b, xa, 1, Z1 + 1, xb, 3, Z1 + 1, PANE)
        fill(b, xa, 4, Z1 + 1, xb, 4, Z1 + 1, slab(CU))
        clear(b, xa, 0, Z1, xb, 3, Z1)
    door(b, 9, 0, Z1, 'south', 'dark_oak'); door(b, 10, 0, Z1, 'south', 'dark_oak', hinge='right')
    windows(b, X0, Z0, X1, Z1, 7, 3, pane=PANE, h=2)
    # 안 탁자 + 찻주전자
    for (x, z) in [(3, 4), (7, 4), (12, 4), (16, 4), (3, 9), (16, 9)]:
        b.set(x, 0, z, 'dark_oak_fence'); b.set(x, 1, z, 'white_carpet')
    fill(b, 7, 0, 8, 12, 0, 8, 'dark_oak_planks')
    cook_spot(b, 9, 0, 10); b.set(10, 1, 8, 'flower_pot'); b.set(8, 1, 8, 'waxed_copper_block')
    # 바깥 테라스
    for x in (3, 8, 12, 16):
        b.set(x, 0, Z1 + 4, 'dark_oak_fence'); b.set(x, 1, Z1 + 4, 'red_carpet')
    for x in (1, 18):
        lamp_post(b, x, Z1 + 6, 3)
    for x in range(X0, X1 + 1):
        if x % 2:
            b.set(x, 0, Z1 + 7, 'dark_oak_fence')
    gable(b, X0, Z0, X1, Z1, 11, ROOF, axis='x', over=1, gable_mat={'bricks': 1})
    fill(b, 17, 0, 2, 17, 19, 2, 'bricks')
    smoke(b, 17, 20, 2)
    pipe(b, [(18, 15, 2), (18, 21, 2)])
    b.set(9, 3, Z1 + 1, clantern(True)); b.set(9, 4, Z1 + 1, 'waxed_cut_copper')
    banner(b, 4, 7, Z1 + 1, 'south', 'brown'); banner(b, 15, 7, Z1 + 1, 'south', 'brown')
    return done(b, 9, Z1 + 7)


def p5_lighthouse(seed=105):
    """등대(높이 약 48): 벽돌·흰 띠 원통 탑(반지름 5→4→3), 전망대 난간, 유리 등실(바다 등불·구리 전구), 구리 지붕·피뢰침,
    옆 관리인 집(2층) 굴뚝 연기."""
    b = Build('스팀 등대', seed)
    for (x, z) in disk(0, 0, 6):
        b.set(x, -2, z, 'cobblestone'); b.set(x, -1, z, 'stone_bricks')
    for y in range(0, 36):
        m = 'white_terracotta' if (y // 5) % 2 else 'bricks'
        r = 5 if y < 14 else 4 if y < 26 else 3
        cylinder(b, 0, 0, r, y, y, m)
    clear(b, 0, 0, 5, 0, 1, 5); door(b, 0, 0, 5, 'south', 'waxed_copper')
    for y in (6, 12, 18, 24, 30):
        round_window(b, 0, y, 5 if y < 14 else 4 if y < 26 else 3)
    # 사다리 한 줄(z=-2, 뒤 벽 z=-3) — 탑이 좁아지는 26층에서 꺾이던 사다리를 곧게(11/21 통행 검토)
    fill(b, 0, 0, -3, 0, 35, -3, 'bricks')
    for y in range(0, 36):
        b.set(0, y, -2, st('ladder', facing='south', waterlogged=False))
    for (x, z) in disk(0, 0, 6):
        b.set(x, 36, z, 'waxed_cut_copper')
    b.set(0, 36, -2, st('ladder', facing='south', waterlogged=False))
    for (x, z) in ring(0, 0, 6):
        b.set(x, 37, z, CBARS)
    for y in range(37, 42):
        for (x, z) in ring(0, 0, 3):
            b.set(x, y, z, PANE if y < 41 else 'waxed_copper_block')
    fill(b, 0, 37, 0, 0, 38, 0, 'sea_lantern'); b.set(0, 39, 0, BULB)
    for k, r in enumerate((4, 3, 2, 1)):
        for (x, z) in ring(0, 0, r):
            b.set(x, 42 + k, z, 'waxed_exposed_cut_copper')
    b.set(0, 46, 0, 'waxed_copper_block'); b.set(0, 47, 0, rod())
    # 관리인 집
    X0, X1, Z0, Z1 = 6, 17, -4, 9
    foundation(b, X0, Z0, X1, Z1, 2, 'cobblestone', WOOD)
    walls(b, X0, Z0, X1, Z1, 0, 7, BR, corner=TRIM)
    fill(b, X0 + 1, 4, Z0 + 1, X1 - 1, 4, Z1 - 1, WOOD)
    door(b, 12, 0, Z1, 'south', 'dark_oak')
    windows(b, X0, Z0, X1, Z1, 1, 3, pane=PANE, h=2); windows(b, X0, Z0, X1, Z1, 5, 3, pane=PANE, h=2)
    gable(b, X0, Z0, X1, Z1, 8, ROOF, axis='x', over=1, gable_mat=BR)
    fill(b, 16, 0, -2, 16, 15, -2, 'bricks'); smoke(b, 16, 16, -2)
    crates(b, 8, 10, n=3, mats=('barrel', 'chest'))
    return done(b, 0, 9)


def p6_mooring(seed=106):
    """비행선 계류탑(높이 약 52): 네 다리 철골 탑(위로 좁아짐, 구리 창살 가새 띠), 가운데 사다리 기둥,
    꼭대기 계류 갑판·난간·구리 계류 기둥과 사슬, 아래 표 파는 작은 매표소."""
    b = Build('비행선 계류탑', seed)
    S = 13
    legs = [(0, 0), (S, 0), (0, S), (S, S)]
    for (x, z) in legs:
        for y in range(-3, 0):
            fill(b, x - 1 if x == 0 else x, y, z - 1 if z == 0 else z, x + 1 if x == 0 else x, y, z + 1 if z == 0 else z, 'polished_deepslate')
    H = 40
    for y in range(0, H):
        k = y // 10
        lo, hi = k, S - k
        for (x, z) in ((lo, lo), (hi, lo), (lo, hi), (hi, hi)):
            b.set(x, y, z, 'waxed_copper_block' if y % 10 == 9 else TRIM)
        if y % 10 == 9:
            for t in range(lo, hi + 1):
                for (x, z) in ((t, lo), (t, hi), (lo, t), (hi, t)):
                    if (x, y, z) not in b.b:
                        b.set(x, y, z, 'waxed_cut_copper_slab[type=top,waterlogged=false]')
            # 다음 단으로 안쪽 이음
            for (x, z) in ((lo, lo), (hi, lo), (lo, hi), (hi, hi)):
                nx = x + (1 if x == lo else -1); nz = z + (1 if z == lo else -1)
                b.set(nx, y, nz, 'waxed_copper_block')
        elif y % 4 == 2:
            for t in range(lo + 1, hi):
                for (x, z) in ((t, lo), (t, hi), (lo, t), (hi, t)):
                    b.set(x, y, z, CBARS)
    c = S // 2
    fill(b, c, 0, c, c, H - 1, c, TRIM)
    for y in range(0, H):
        b.set(c, y, c + 1, st('ladder', facing='south', waterlogged=False))
    for x in range(-2, S + 3):
        for z in range(-2, S + 3):
            b.set(x, H, z, 'dark_oak_planks' if 0 <= x <= S and 0 <= z <= S else slab('dark_oak'))
    b.set(c, H, c + 1, st('dark_oak_trapdoor', facing='south', half='top', open=False, powered=False, waterlogged=False))
    for x in range(-2, S + 3):
        for z in range(-2, S + 3):
            if x in (-2, S + 2) or z in (-2, S + 2):
                b.set(x, H + 1, z, CBARS)
    for y in range(H + 1, H + 9):
        b.set(c, y, c, 'waxed_copper_block' if y < H + 8 else 'waxed_chiseled_copper')
    b.set(c, H + 9, c, rod())
    for (x, z) in ((c - 1, c), (c + 1, c), (c, c - 1)):
        b.set(x, H + 7, z, 'waxed_cut_copper')
    for y in range(H + 3, H + 7):
        b.set(c + 1, y, c, cchain())
    for (x, z) in ((1, 1), (S - 1, S - 1), (1, S - 1), (S - 1, 1)):
        b.set(x, H + 1, z, BULB)
    # 매표소(다리 사이 1층)
    walls(b, 3, 3, 10, 6, 0, 3, BR, corner=TRIM)
    clear(b, 5, 0, 6, 5, 1, 6); windows(b, 3, 3, 10, 6, 1, 2, pane=PANE)
    fill(b, 2, 4, 2, 11, 4, 7, slab(CU))
    fill(b, c, 0, c, c, H - 1, c, TRIM)
    for y in range(0, H):
        b.set(c, y, c + 1, st('ladder', facing='south', waterlogged=False))
    return done(b, c, S + 2)


def p7_clock(seed=107):
    """시계탑(높이 약 46): 벽돌 탑신(11×11) + 구리 모서리, 네 면 큰 시계(지름 7), 창살 종루, 뾰족 구리 지붕, 아래 기단."""
    b = Build('스팀 시계탑', seed)
    foundation(b, -2, -2, 12, 12, 2, 'cobblestone', 'polished_deepslate')
    for x in range(-2, 13):
        for z in range(-2, 13):
            if x in (-2, 12) or z in (-2, 12):
                b.set(x, 0, z, slab('polished_deepslate'))
    walls(b, 0, 0, 10, 10, 0, 28, BR, corner='waxed_cut_copper')
    clear(b, 4, 0, 10, 6, 3, 10)
    door(b, 4, 0, 10, 'south', 'waxed_copper'); door(b, 6, 0, 10, 'south', 'waxed_copper', hinge='right')
    b.set(5, 0, 10, None); b.set(5, 1, 10, None); fill(b, 4, 2, 10, 6, 3, 10, PANE)
    for y in (6, 11, 16):
        round_window(b, 5, y, 10); round_window(b, 5, y, 0)
    band(b, 0, 0, 10, 10, 19, TRIM)
    for y in range(0, 28):
        b.set(1, y, 5, st('ladder', facing='east', waterlogged=False))
    for face, P in (('s', lambda u, v: (u, v, 11)), ('n', lambda u, v: (u, v, -1)),
                    ('e', lambda u, v: (11, v, u)), ('w', lambda u, v: (-1, v, u))):
        for (u, v) in disk(5, 24, 3):
            b.set(*P(u, v), 'white_terracotta' if (u, v) != (5, 24) else 'polished_blackstone')
        for (u, v) in ring(5, 24, 3):
            b.set(*P(u, v), 'waxed_cut_copper')
        for (u, v) in ((5, 25), (5, 26), (6, 24), (7, 24)):
            b.set(*P(u, v), 'polished_blackstone')
    for y in range(29, 34):
        for (x, z) in [(0, 0), (10, 0), (0, 10), (10, 10)]:
            b.set(x, y, z, 'waxed_copper_block')
        for t in range(1, 10):
            for (x, z) in ((t, 0), (t, 10), (0, t), (10, t)):
                b.set(x, y, z, CBARS)
    fill(b, 0, 34, 0, 10, 34, 10, TRIM)
    b.set(5, 33, 5, BULB)
    y = 35
    for r in (5, 5, 4, 4, 3, 3, 2, 2, 1, 1):
        for x in range(5 - r, 6 + r):
            for z in range(5 - r, 6 + r):
                if x in (5 - r, 5 + r) or z in (5 - r, 5 + r):
                    b.set(x, y, z, 'waxed_exposed_cut_copper')
        y += 1
    b.set(5, y, 5, 'waxed_copper_block'); b.set(5, y + 1, 5, rod())
    return done(b, 5, 12)


def p8_foundry(seed=108):
    """주조 공방: 톱니 모양 지붕(북쪽 유리) 4마디, 큰 굴뚝, 안 모루·숫돌·피스톤 망치 3, 용광로 줄, 앞 짐 내리는 들보와 마당."""
    b = Build('스팀 주조 공방', seed)
    X0, X1, Z0, Z1 = 0, 25, 0, 16
    foundation(b, X0, Z0 - 6, X1, Z1 + 5, 2, 'cobblestone', {'polished_deepslate': 1, 'deepslate_tiles': 1, 'cobblestone': 1})
    walls(b, X0, Z0, X1, Z1, 0, 9, BR, corner=TRIM)
    band(b, X0, Z0, X1, Z1, 4, TRIM)
    windows(b, X0, Z0, X1, Z1, 5, 2, pane=PANE, h=3)
    clear(b, 9, 0, Z1, 16, 5, Z1)
    for x in range(9, 17):
        b.set(x, 6, Z1, 'waxed_cut_copper')
    for i, (za, zb) in enumerate(((0, 3), (4, 7), (8, 11), (12, 16))):
        for x in range(X0, X1 + 1):
            for k, z in enumerate(range(zb, za - 1, -1)):
                b.set(x, 10 + k, z, stairs(ROOF, 'north'))
                for y in range(10, 10 + k):
                    if x in (X0, X1):
                        b.set(x, y, z, 'bricks')
            for y in range(10, 10 + (zb - za) + 1):
                b.set(x, y, za, PANE if X0 < x < X1 else 'bricks')
    stack(b, 20, -4, 3, 0, 34)
    pipe(b, [(20, 7, 0), (20, 7, -1)], thick='waxed_exposed_copper')
    for (x, z, s_) in [(3, 4, st('anvil', facing='north')), (6, 4, st('anvil', facing='east')), (3, 9, 'smithing_table'),
                       (6, 9, st('grindstone', face='floor', facing='east')), (18, 5, 'cauldron'), (19, 5, 'cauldron'),
                       (22, 10, st('stonecutter', facing='north'))]:
        b.set(x, 0, z, s_)
    for x in range(14, 24, 2):
        b.set(x, 0, 1, 'blast_furnace[facing=south,lit=true]')
    for x in (10, 13, 16):
        b.set(x, 0, 6, 'iron_block'); b.set(x, 1, 6, st('piston', facing='down', extended=False))
        for y in range(2, 10):
            b.set(x, y, 6, log(DLOG))
    for x in range(7, 19):
        b.set(x, 7, Z1 + 2, log(DLOG, 'x'))
    for x in (7, 18):
        for y in range(0, 7):
            b.set(x, y, Z1 + 2, log(DLOG))
    for y in (4, 5, 6):
        b.set(12, y, Z1 + 2, cchain())
    b.set(12, 3, Z1 + 2, 'iron_block')
    crates(b, 2, Z1 + 3, n=4, mats=('barrel', 'iron_block', 'coal_block'))
    crates(b, 21, Z1 + 3, n=4, mats=('barrel', 'raw_copper_block', 'coal_block'))
    return done(b, 12, Z1 + 5)


def p9_row(seed=109):
    """연립주택(5층): 좁고 높은 벽돌 + 앞으로 튀어나온 구리 베이(2–4층), 구리 지붕과 둥근 창, 벽 관·빗물 홈통, 굴뚝 연기, 앞 계단."""
    b = Build('스팀 연립주택', seed)
    X0, X1, Z0, Z1 = 0, 13, 0, 17
    foundation(b, X0, Z0, X1, Z1 + 3, 2, 'cobblestone', WOOD)
    walls(b, X0, Z0, X1, Z1, 0, 20, BR, corner=TRIM)
    for y in (4, 8, 12, 16):
        band(b, X0, Z0, X1, Z1, y, 'dark_oak_planks'); fill(b, 1, y, 1, X1 - 1, y, Z1 - 1, WOOD)
    door(b, 6, 0, Z1, 'south', 'dark_oak'); door(b, 7, 0, Z1, 'south', 'dark_oak', hinge='right')
    fill(b, 6, 2, Z1, 7, 2, Z1, 'waxed_cut_copper')
    for y in (1, 5, 9, 13, 17):
        windows(b, X0, Z0, X1, Z1, y, 3, pane=PANE, h=2, sill='dark_oak')
    for y in range(5, 16):
        for x in range(4, 10):
            b.set(x, y, Z1 + 1, PANE if (x in (5, 6, 7, 8) and y % 4 in (1, 2)) else 'dark_oak_planks')
    fill(b, 4, 16, Z1 + 1, 9, 16, Z1 + 1, slab(CU)); fill(b, 4, 4, Z1 + 1, 9, 4, Z1 + 1, stairs(CU, 'north', 'top'))
    for k in range(3):
        fill(b, 5, k - 1, Z1 + 1 + k, 8, k - 1, Z1 + 1 + k, stairs('stone_brick', 'north')) if k else None
    fill(b, 5, -1, Z1 + 2, 8, -1, Z1 + 3, 'stone_bricks')
    fill(b, 5, 0, Z1 + 1, 8, 0, Z1 + 1, slab('stone_brick')) if False else None
    for y in range(0, 20):
        b.set(1, y, 2, st('ladder', facing='east', waterlogged=False))
    gable(b, X0, Z0, X1, Z1, 21, CU, axis='z', over=1, gable_mat=BR)
    round_window(b, 6, 24, Z1); round_window(b, 7, 24, 0)
    fill(b, X1, 0, 4, X1, 28, 4, 'bricks'); smoke(b, X1, 29, 4)
    pipe(b, [(X0 - 1, 0, Z1 - 1), (X0 - 1, 20, Z1 - 1)])
    b.set(2, 3, Z1 + 1, clantern(True)); b.set(2, 4, Z1 + 1, 'waxed_cut_copper')
    return done(b, 6, Z1 + 3)


def p10_watertower(seed=110):
    """급수탑(높이 약 34): 네 짙은 나무 다리(가새 띠), 위 구리 물통(반지름 5, 바랜 띠), 원뿔 지붕, 사다리, 내려오는 굵은 관."""
    b = Build('스팀 급수탑', seed)
    S = 11
    legs = [(0, 0), (S, 0), (0, S), (S, S)]
    for (x, z) in legs:
        for y in range(-3, 0):
            b.set(x, y, z, 'polished_deepslate')
        for y in range(0, 18):
            b.set(x, y, z, log(DLOG))
    for y in (5, 11):
        for t in range(1, S):
            for (x, z) in ((t, 0), (t, S), (0, t), (S, t)):
                b.set(x, y, z, log(DLOG, 'x' if z in (0, S) else 'z'))
    fill(b, -2, 18, -2, S + 2, 18, S + 2, 'dark_oak_planks')
    for x in range(-2, S + 3):
        for z in range(-2, S + 3):
            if (x in (-2, S + 2) or z in (-2, S + 2)) and (x + z) % 2 == 0:
                b.set(x, 19, z, 'dark_oak_fence')
    c = S // 2
    tank(b, c, c, 5, 19, 9)
    for (x, z) in disk(c, c, 4):
        b.set(x, 19, z, 'waxed_copper_block')
    fill(b, c, 0, S + 1, c, 17, S + 1, TRIM)
    for y in range(0, 19):
        b.set(c, y, S + 2, st('ladder', facing='south', waterlogged=False))
    pipe(b, [(c + 3, 18, c), (c + 3, 0, c)], thick='waxed_exposed_copper')
    b.set(c + 3, -1, c, 'cobblestone')
    fill(b, c + 2, 0, c - 1, c + 4, 0, c + 1, 'polished_deepslate')
    return done(b, c, S + 2)


# ================= 새 10종 =================
def p12_smithy(seed=112):
    """대장간(증기): 구리 덮개 화덕 둘(모닥불), 증기 망치(피스톤·사슬), 모루·숫돌·대장장이 작업대, 담금질 물통,
    굴뚝 연기, 앞 열린 작업 마당과 연장 걸이."""
    b = Build('스팀 대장간', seed)
    X0, X1, Z0, Z1 = 0, 23, 0, 15
    foundation(b, X0, Z0, X1, Z1 + 5, 2, 'cobblestone', {'polished_deepslate': 2, 'deepslate_tiles': 1})
    walls(b, X0, Z0, X1, Z1, 0, 9, BR, corner=TRIM)
    band(b, X0, Z0, X1, Z1, 5, CU)
    windows(b, X0, Z0, X1, Z1, 3, 3, pane=PANE, h=2)
    clear(b, 2, 0, Z1, X1 - 2, 6, Z1)
    for x in (6, 12, 17):
        fill(b, x, 0, Z1, x, 6, Z1, TRIM)
    fill(b, 1, 7, Z1, X1 - 1, 7, Z1, 'waxed_cut_copper')
    for cx in (5, 17):
        forge(b, cx, 0, 3, mat='polished_deepslate', fire='magma_block')
        for y in range(2, 6):
            for dx in (-1, 0, 1):
                b.set(cx + dx, y, 2, 'waxed_cut_copper' if y < 5 else 'waxed_copper_block')
        stack(b, cx, 1, 1, 6, 22)
    # 증기 망치
    for x in (10, 13):
        for y in range(0, 8):
            b.set(x, y, 6, TRIM)
    fill(b, 10, 8, 6, 13, 8, 6, 'waxed_copper_block')
    b.set(11, 7, 6, cchain()); b.set(11, 6, 6, cchain()); b.set(11, 5, 6, st('piston', facing='down', extended=False))
    b.set(11, 0, 6, 'iron_block'); b.set(12, 0, 6, 'iron_block')
    pipe(b, [(13, 8, 5), (13, 8, 1), (5, 8, 1)])
    smith_tools(b, 5, 0, 9); smith_tools(b, 16, 0, 9, face='south')
    for x in range(2, 22, 3):
        b.set(x, 4, 1, cchain()); b.set(x, 5, 1, 'polished_deepslate')
    gable(b, X0, Z0, X1, Z1, 10, ROOF, axis='x', over=1, gable_mat=BR)
    # 앞 마당
    for (x, z, s_) in [(2, Z1 + 2, 'raw_iron_block'), (3, Z1 + 2, 'coal_block'), (21, Z1 + 2, 'iron_block'),
                       (20, Z1 + 3, 'raw_copper_block')]:
        b.set(x, 0, z, s_)
    fill(b, 9, -1, Z1 + 2, 14, -1, Z1 + 4, 'polished_deepslate')
    fill(b, 10, -1, Z1 + 3, 13, -1, Z1 + 3, WATER)
    hang_sign(b, 12, 5, Z1, 'south', 'dark_oak')
    return done(b, 12, Z1 + 5)


def p13_alchemy(seed=113):
    """연금술 연구소(증류 연구소): 벽돌 2층 + 유리 돔 온실(약초), 구리 증류 탱크 셋과 이어진 관, 양조대·가마솥 줄,
    책장·독서대, 꼭대기 번개 받는 코일(피뢰침)."""
    b = Build('스팀 증류 연구소', seed)
    X0, X1, Z0, Z1 = 0, 21, 0, 15
    foundation(b, X0, Z0, X1 + 8, Z1 + 2, 2, 'cobblestone', WOOD)
    walls(b, X0, Z0, X1, Z1, 0, 10, BR, corner=TRIM)
    band(b, X0, Z0, X1, Z1, 5, CU)
    fill(b, 1, 5, 1, X1 - 1, 5, Z1 - 1, WOOD)
    door(b, 10, 0, Z1, 'south', 'waxed_copper'); door(b, 11, 0, Z1, 'south', 'waxed_copper', hinge='right')
    windows(b, X0, Z0, X1, Z1, 2, 3, pane=PANE, h=2); windows(b, X0, Z0, X1, Z1, 7, 3, pane=PANE, h=2)
    alchemy_table(b, 2, 0, 2, 7); alchemy_table(b, 12, 0, 2, 7)
    for x in (3, 6, 15, 18):
        b.set(x, 0, 11, 'cauldron')
    fill(b, 1, 6, 1, 1, 8, 13, 'bookshelf'); fill(b, X1 - 1, 6, 1, X1 - 1, 8, 13, 'bookshelf')
    b.set(10, 6, 7, 'lectern[facing=south,has_book=false,powered=false]')
    b.set(12, 6, 5, 'amethyst_block'); b.set(12, 7, 5, 'amethyst_cluster[facing=up,waterlogged=false]')
    for y in range(0, 10):
        b.set(20, y, 7, st('ladder', facing='west', waterlogged=False))
    # 지붕: 평지붕 + 유리 돔 온실
    flat_roof(b, X0, Z0, X1, Z1, 11, TRIM, parapet=CBARS)
    for (x, z) in disk(10.5, 7.5, 5):
        b.set(int(x), 11, int(z), 'moss_block' if (x + z) % 3 else 'rooted_dirt')
    dome(b, 10.5, 12, 7.5, 5, PANE)
    for (x, z) in [(9, 6), (12, 9), (11, 6), (8, 9)]:
        b.set(x, 12, z, b.rng.choice(['fern', 'azalea', 'flowering_azalea', 'sweet_berry_bush[age=2]']))
    clear(b, 20, 11, 7, 20, 11, 7)
    # 동쪽 증류 탱크 3 + 관
    for i, cz in enumerate((3, 8, 13)):
        tank(b, X1 + 5, cz, 2, 0, 7 + i * 2)
        pipe(b, [(X1 + 3, 3 + i, cz), (X1 + 1, 3 + i, cz)])
    pipe(b, [(X1 + 5, 10, 3), (X1 + 5, 14, 3), (X1 + 5, 14, 13), (X1 + 5, 12, 13)], thick='waxed_exposed_copper')
    # 코일
    for y in range(12, 17):
        b.set(3, y, 3, 'waxed_copper_block' if y % 2 else 'waxed_copper_grate')
    b.set(3, 17, 3, rod())
    return done(b, 10, Z1 + 2)


def p14_kitchen(seed=114):
    """요리 공간(선원 식당): 큰 가마솥 넷(모닥불 위)과 구리 덮개·환기관, 긴 탁자 둘, 생선 통, 앞 노점 창구, 굴뚝 연기."""
    b = Build('스팀 선원 식당', seed)
    X0, X1, Z0, Z1 = 0, 24, 0, 15
    foundation(b, X0, Z0, X1, Z1 + 3, 2, 'cobblestone', {'polished_andesite': 2, 'deepslate_tiles': 1})
    walls(b, X0, Z0, X1, Z1, 0, 8, {'bricks': 4, 'dark_oak_planks': 1}, corner=TRIM)
    band(b, X0, Z0, X1, Z1, 4, CU)
    windows(b, X0, Z0, X1, Z1, 2, 3, pane=PANE, h=2)
    door(b, 12, 0, Z1, 'south', 'dark_oak')
    # 노점 창구(앞 서쪽)
    clear(b, 2, 1, Z1, 8, 2, Z1)
    for x in range(2, 9):
        b.set(x, 0, Z1, 'dark_oak_planks')
    for x in range(1, 10):
        b.set(x, 3, Z1 + 1, stairs(CU, 'north'))
    # 가마솥 넷 + 덮개
    for cx in (4, 9, 15, 20):
        cook_spot(b, cx, 0, 2)
        fill(b, cx - 1, 3, 1, cx + 1, 3, 3, 'waxed_cut_copper')
        b.set(cx, 4, 2, 'waxed_copper_grate')
        pipe(b, [(cx, 5, 2), (cx, 8, 2)])
    for x in range(1, X1):
        b.set(x, 0, 4, 'dark_oak_planks' if x % 5 else 'smoker[facing=south,lit=true]')
    # 긴 탁자 둘 + 걸상
    for z in (8, 11):
        for x in range(4, 21):
            b.set(x, 0, z, 'dark_oak_fence'); b.set(x, 1, z, slab('dark_oak'))
        for x in range(4, 21, 2):
            b.set(x, 0, z - 1, stairs('dark_oak', 'south')); b.set(x, 0, z + 1, stairs('dark_oak', 'north'))
    barrels(b, [(1, 0, 13), (1, 0, 12), (1, 1, 13), (23, 0, 13), (23, 0, 12)])
    gable(b, X0, Z0, X1, Z1, 9, ROOF, axis='x', over=1, gable_mat=BR)
    fill(b, X1 - 1, 0, 1, X1 - 1, 17, 1, 'bricks'); smoke(b, X1 - 1, 18, 1)
    banner(b, 6, 6, Z1 + 1, 'south', 'blue'); banner(b, 18, 6, Z1 + 1, 'south', 'blue')
    b.set(12, 3, Z1 + 1, clantern(True)); b.set(12, 4, Z1 + 1, 'waxed_cut_copper')
    return done(b, 12, Z1 + 3)


def p15_warehouse(seed=115):
    """부두 창고: 긴 벽돌 창고(짐 문 3), 지붕 위 위층 짐 문과 들보 도르래, 앞 철길 같은 짐 레일, 상자·통 더미."""
    b = Build('스팀 부두 창고', seed)
    X0, X1, Z0, Z1 = 0, 31, 0, 13
    foundation(b, X0, Z0, X1, Z1 + 4, 2, 'cobblestone', {'polished_deepslate': 1, 'spruce_planks': 1})
    walls(b, X0, Z0, X1, Z1, 0, 11, BR, corner=TRIM)
    pilasters(b, X0, Z0, X1, Z1, 0, 11, 8, 13)
    band(b, X0, Z0, X1, Z1, 6, CU)
    fill(b, 1, 6, 1, X1 - 1, 6, Z1 - 1, WOOD)
    for x0 in (4, 13, 22):
        clear(b, x0, 0, Z1, x0 + 4, 4, Z1)
        clear(b, x0 + 1, 7, Z1, x0 + 3, 9, Z1)
        for x in range(x0 - 1, x0 + 6):
            b.set(x, 5, Z1 + 1, stairs(CU, 'north'))
        b.set(x0 + 2, 11, Z1 + 1, log(DLOG, 'z')); b.set(x0 + 2, 11, Z1 + 2, log(DLOG, 'z'))
        b.set(x0 + 2, 10, Z1 + 2, cchain()); b.set(x0 + 2, 9, Z1 + 2, 'iron_block' if x0 != 13 else cchain())
    windows(b, X0, Z0, X1, Z1, 8, 4, pane=PANE, h=2, skip={(x, Z1) for x in range(32)})
    gable(b, X0, Z0, X1, Z1, 12, ROOF, axis='x', over=1, gable_mat=BR)
    for x in range(X0, X1 + 1):
        b.set(x, 0, Z1 + 3, st('rail', shape='east_west', waterlogged=False))
    for (x, z) in [(2, 3), (8, 4), (16, 2), (25, 5), (28, 9), (5, 10)]:
        crates(b, x, z, n=b.rng.choice([3, 4, 5]), mats=('barrel', 'spruce_planks', 'chest', 'hay_block'))
    crates(b, 1, Z1 + 1, n=3); crates(b, 29, Z1 + 1, n=3)
    banner(b, 11, 8, Z1 + 1, 'south', 'cyan')
    return done(b, 15, Z1 + 4)


def p16_drydock(seed=116):
    """수리 도크: 돌 경사 선대 위 반쯤 지은 증기선 몸통(짙은 나무 + 구리 띠, 굴뚝), 양옆 비계, 위 문 모양 크레인 다리."""
    b = Build('스팀 수리 도크', seed)
    L, Wd = 33, 17
    for x in range(0, Wd):
        for z in range(0, L):
            b.set(x, -2, z, 'cobblestone'); b.set(x, -1, z, 'polished_deepslate' if x in (0, Wd - 1) else 'stone_bricks')
    # 배 몸통(남북으로 긴 배, 뱃머리 북쪽)
    c = Wd // 2
    for z in range(3, L - 3):
        t = (z - 3) / (L - 7)
        half = 5 if t > 0.25 else int(1 + 16 * t)
        half = min(half, 5)
        for y in range(0, 7):
            hw = max(0, half - (2 if y == 0 else 1 if y == 1 else 0))
            for x in (c - hw, c + hw):
                b.set(x, y, z, 'waxed_cut_copper' if y == 3 else 'dark_oak_planks' if y < 6 else stairs('dark_oak', 'north') if False else 'stripped_dark_oak_log[axis=z]')
            if y == 0:
                for x in range(c - hw, c + hw + 1):
                    b.set(x, y, z, 'dark_oak_planks')
    for z in range(10, L - 4):
        for x in range(c - 4, c + 5):
            b.set(x, 5, z, 'spruce_planks' if (x + z) % 5 else None)
    # 배 굴뚝·선실
    walls(b, c - 2, 18, c + 2, 23, 6, 9, 'dark_oak_planks', corner=TRIM)
    fill(b, c - 2, 10, 18, c + 2, 10, 23, slab(CU))
    for y in range(6, 16):
        b.set(c, y, 15, 'bricks' if y < 14 else 'waxed_copper_block')
    smoke(b, c, 16, 15)
    # 비계(양옆)
    for x in (1, Wd - 2):
        for z in range(4, L - 3, 4):
            for y in range(0, 8):
                b.set(x, y, z, 'spruce_fence')
        for z in range(4, L - 3):
            b.set(x, 4, z, slab('spruce')); b.set(x, 8, z, slab('spruce'))
    # 문 모양 크레인 다리
    for x in (0, Wd - 1):
        for y in range(0, 15):
            b.set(x, y, 12, TRIM); b.set(x, y, 13, TRIM)
    for x in range(0, Wd):
        b.set(x, 15, 12, 'waxed_copper_block'); b.set(x, 15, 13, 'waxed_copper_block')
    for y in range(11, 15):
        b.set(c, y, 12, cchain())
    b.set(c, 10, 12, 'iron_block')
    crates(b, 2, L - 2, n=4, mats=('barrel', 'spruce_planks', 'iron_block'))
    return done(b, c, L - 1)


def p17_observatory(seed=117):
    """관측소: 둥근 벽돌 건물(반지름 8) 위 구리 돔(관측 틈), 돔 틈으로 나온 망원경(구리 관), 옆 계단탑, 둘레 난간 마당."""
    b = Build('스팀 관측소', seed)
    cx = cz = 9
    for (x, z) in disk(cx, cz, 10):
        b.set(x, -2, z, 'cobblestone'); b.set(x, -1, z, 'polished_deepslate')
    for (x, z) in ring(cx, cz, 10):
        if (x + z) % 2 == 0:
            b.set(x, 0, z, 'polished_deepslate_wall')
    for y in range(0, 12):
        cylinder(b, cx, cz, 8, y, y, BR if y % 6 != 5 else CU)
    for (x, z) in disk(cx, cz, 7):
        b.set(x, 6, z, WOOD)
    for y in (2, 8):
        for (x, z) in ((cx, cz + 8), (cx + 8, cz), (cx, cz - 8)):
            b.set(x, y, z, PANE); b.set(x, y + 1, z, PANE)
    clear(b, cx, 0, cz + 8, cx, 1, cz + 8); door(b, cx, 0, cz + 8, 'south', 'waxed_copper')
    dome(b, cx, 12, cz, 8, CU2)
    for y in range(12, 21):
        for x in (cx - 1, cx, cx + 1):
            for z in range(cz - 9, cz + 1):
                if (x, y, z) in b.b and y >= 14:
                    b.set(x, y, z, None)
    # 망원경
    for k in range(0, 9):
        b.set(cx, 13 + k, cz - k, 'waxed_copper_block' if k % 3 else 'waxed_chiseled_copper')
    b.set(cx, 12, cz, 'polished_deepslate'); b.set(cx, 22, cz - 9, 'glass')
    for y in range(7, 12):
        b.set(cx, y, cz, TRIM)
    b.set(cx + 2, 7, cz + 2, 'lectern[facing=south,has_book=false,powered=false]'); b.set(cx - 2, 7, cz + 2, 'cartography_table')
    for y in range(0, 12):
        b.set(cx - 7, y, cz, st('ladder', facing='east', waterlogged=False))
    b.set(cx - 7, 6, cz, st('ladder', facing='east', waterlogged=False))
    # 계단탑(동쪽)
    cylinder(b, cx + 10, cz, 2, 0, 15, BR)
    for (x, z) in ring(cx + 10, cz, 3):
        b.set(x, 16, z, slab(CU))
    for (x, z) in disk(cx + 10, cz, 2):
        b.set(x, 16, z, 'waxed_cut_copper')
    b.set(cx + 10, 17, cz, BULB)
    return done(b, cx, cz + 10)


def p18_telegraph(seed=118):
    """무선 전신탑(높이 약 44): 세 다리 철골 돛대(구리 코일 고리), 꼭대기 피뢰침과 전구, 아래 전신국(벽돌 1층·구리 지붕)."""
    b = Build('스팀 무선 전신탑', seed)
    cx, cz = 7, 6
    for y in range(-3, 0):
        for (x, z) in ((cx - 4, cz + 3), (cx + 4, cz + 3), (cx, cz - 5)):
            b.set(x, y, z, 'polished_deepslate')
    H = 38
    for y in range(0, H):
        f = 1 - y / H
        for (x, z) in ((cx - 4, cz + 3), (cx + 4, cz + 3), (cx, cz - 5)):
            px = cx + round((x - cx) * f); pz = cz + round((z - cz) * f)
            b.set(px, y, pz, TRIM if y % 6 else 'waxed_copper_block')
        if y % 6 == 0 and y > 0:
            r = max(1, round(4 * f))
            for (x, z) in ring(cx, cz, r):
                b.set(x, y, z, 'waxed_copper_grate')
    fill(b, cx, 0, cz, cx, H + 2, cz, 'waxed_copper_block')
    for y in (H - 8, H - 4):
        for (x, z) in ring(cx, cz, 2):
            b.set(x, y, z, 'waxed_cut_copper')
    b.set(cx, H + 3, cz, rod()); b.set(cx + 1, H + 1, cz, BULB); b.set(cx - 1, H + 1, cz, BULB)
    # 전신국
    X0, X1, Z0, Z1 = 0, 13, 8, 16
    foundation(b, X0, Z0, X1, Z1, 2, 'cobblestone', WOOD)
    walls(b, X0, Z0, X1, Z1, 0, 5, BR, corner=TRIM)
    door(b, 7, 0, Z1, 'south', 'dark_oak')
    windows(b, X0, Z0, X1, Z1, 2, 3, pane=PANE, h=2)
    for x in range(2, 12, 3):
        b.set(x, 0, Z0 + 2, 'note_block[instrument=harp,note=0,powered=false]'); b.set(x + 1, 0, Z0 + 2, 'lectern[facing=south,has_book=false,powered=false]')
    hip(b, X0, Z0, X1, Z1, 6, CU, corner='waxed_copper_block', over=1)
    pipe(b, [(cx, 6, cz + 1), (cx, 6, Z0 - 1)])
    return done(b, 7, Z1)


def p19_engineer(seed=119):
    """기술자의 집: 2층 벽돌·나무 + 1층 톱니 작업실(큰 창), 2층 발코니, 지붕 위 작은 풍차형 프로펠러(구리), 굴뚝 연기."""
    b = Build('스팀 기술자의 집', seed)
    X0, X1, Z0, Z1 = 0, 13, 0, 13
    foundation(b, X0, Z0, X1, Z1 + 3, 2, 'cobblestone', WOOD)
    walls(b, X0, Z0, X1, Z1, 0, 4, BR, corner=TRIM)
    walls(b, X0, Z0, X1, Z1, 5, 9, {'dark_oak_planks': 3, 'bricks': 1}, corner=log(DLOG))
    fill(b, 1, 4, 1, X1 - 1, 4, Z1 - 1, WOOD)
    band(b, X0, Z0, X1, Z1, 4, CU)
    fill(b, 1, 1, Z1, 6, 3, Z1, PANE)
    door(b, 9, 0, Z1, 'south', 'dark_oak')
    gear(b, 3, 7, Z1 + 1, 2)
    windows(b, X0, Z0, X1, Z1, 6, 3, pane=PANE, h=2, skip={(x, Z1) for x in range(0, 6)})
    for x in range(X0, X1 + 1):
        b.set(x, 4, Z1 + 1, slab(WOOD.replace('_planks', ''), 'top')); b.set(x, 4, Z1 + 2, slab(WOOD.replace('_planks', ''), 'top'))
        b.set(x, 5, Z1 + 2, 'dark_oak_fence' if x % 2 == 0 else None)
    for x in (X0, X1):
        for y in range(0, 4):
            b.set(x, y, Z1 + 2, log(DLOG))
    door(b, 10, 5, Z1, 'south', 'dark_oak')
    b.set(2, 0, 2, 'crafting_table'); b.set(3, 0, 2, 'smithing_table'); b.set(4, 0, 2, st('grindstone', face='floor', facing='south'))
    b.set(6, 0, 2, 'waxed_copper_block'); b.set(7, 0, 2, st('piston', facing='up', extended=False))
    fill(b, 13, 0, 2, 13, 9, 2, 'bricks')
    for y in range(0, 10):
        b.set(12, y, 2, st('ladder', facing='west', waterlogged=False))
    gable(b, X0, Z0, X1, Z1, 10, ROOF, axis='x', over=1, gable_mat={'dark_oak_planks': 1})
    # 프로펠러
    fill(b, 3, 15, 6, 3, 18, 6, TRIM)
    for k in range(-3, 4):
        b.set(3 + k, 19, 6, 'waxed_cut_copper_slab[type=bottom,waterlogged=false]')
        b.set(3, 19 + (k if k > 0 else 0), 6, 'waxed_cut_copper') if k > 0 else None
    b.set(3, 19, 6, 'waxed_copper_block')
    fill(b, 11, 0, 11, 11, 17, 11, 'bricks'); smoke(b, 11, 18, 11)
    return done(b, 7, Z1 + 3)


def p20_subhangar(seed=120):
    """잠수정 격납고: 반쯤 물에 잠긴 둥근 지붕 격납고(구리 아치 + 유리 띠), 안 물길과 구리 잠수정(둥근 창·프로펠러),
    옆 하역 단과 크레인."""
    b = Build('스팀 잠수정 격납고', seed)
    X0, X1, Z0, Z1 = 0, 21, 0, 28
    foundation(b, X0, Z0, X1, Z1, 3, 'cobblestone', 'polished_deepslate')
    # 물길(가운데 폭 9, 깊이 3)
    for x in range(6, 16):
        for z in range(Z0 + 1, Z1 + 1):
            for y in (-3, -2, -1):
                b.set(x, y, z, WATER)
            b.set(x, -4, z, 'stone_bricks')
    for z in range(Z0 + 1, Z1 + 1):
        for x in (5, 16):
            for y in (-3, -2, -1):
                b.set(x, y, z, 'stone_bricks')
    # 둥근 지붕(반원 아치, 남북으로 긴)
    R = 10
    cx = 10.5
    for z in range(Z0, Z1 - 2):
        for x in range(X0, X1 + 1):
            for y in range(0, R + 2):
                d = math.hypot(x - cx, y)
                if R - 0.5 <= d <= R + 0.5:
                    m = 'waxed_copper_block' if z % 5 == 0 else (PANE if y > 7 else CU)
                    b.set(x, y, z, m)
    for x in range(X0, X1 + 1):
        for y in range(0, R + 1):
            if math.hypot(x - cx, y) <= R - 0.5 and (x < 5 or x > 16 or y > 4):
                b.set(x, y, Z0, M(b, BR)())
    # 잠수정
    zc = 14
    for z in range(zc - 7, zc + 8):
        t = abs(z - zc) / 8
        r = 3 if t < 0.6 else 2 if t < 0.85 else 1
        for (x, y) in ring(10.5, -0.5, r):
            if (x, y) and -3 <= y:
                b.set(int(x), y, z, CU2 and M(b, CU2)())
    for z in (zc - 3, zc, zc + 3):
        b.set(13, 0, z, PANE); b.set(8, 0, z, PANE)
    fill(b, 10, 3, zc - 1, 11, 4, zc + 1, 'waxed_copper_block'); b.set(10, 5, zc, rod())
    b.set(10, -1, zc + 8, 'waxed_cut_copper'); b.set(10, -2, zc + 9, 'waxed_copper_grate')
    # 하역 단 + 크레인
    for z in range(Z0 + 2, Z1, 6):
        b.set(2, 0, z, st('barrel', facing='up', open=False)); b.set(19, 0, z, 'chest[facing=west,type=single,waterlogged=false]')
    for y in range(0, 9):
        b.set(3, y, 20, TRIM)
    for x in range(3, 11):
        b.set(x, 9, 20, log(DLOG, 'x'))
    for y in range(5, 9):
        b.set(10, y, 20, cchain())
    b.set(10, 4, 20, 'iron_block')
    return done(b, 10, Z1)


def p21_arcade(seed=121):
    """시장 아케이드: 철골·유리 둥근 지붕이 덮인 긴 시장 통로(남북), 양옆 가게 칸 6씩(구리 차양·깃발),
    양 끝 벽돌 문 건물과 시계, 가운데 십자 교차 돔."""
    b = Build('스팀 시장 아케이드', seed)
    X0, X1, Z0, Z1 = 0, 22, 0, 34
    foundation(b, X0, Z0, X1, Z1, 2, 'cobblestone', {'polished_andesite': 2, 'deepslate_tiles': 1, 'smooth_stone': 1})
    # 양옆 가게 줄(폭 6)
    for (xa, xb, face, xi) in ((0, 6, 'east', 6), (16, 22, 'west', 16)):
        walls(b, xa, 2, xb, Z1 - 2, 0, 7, BR, corner=TRIM)
        fill(b, xa + 1, 4, 3, xb - 1, 4, Z1 - 3, WOOD)
        for zc in range(3, Z1 - 2, 5):
            fill(b, xa + 1, 0, zc + 4, xb - 1, 3, zc + 4, BR) if zc + 4 < Z1 - 2 else None
            clear(b, xi, 1, zc + 1, xi, 2, zc + 3)
            b.set(xi, 0, zc + 2, 'dark_oak_planks'); b.set(xi, 0, zc + 1, 'dark_oak_planks'); b.set(xi, 0, zc + 3, 'dark_oak_planks')
            ox = 1 if face == 'east' else -1
            for z in range(zc + 1, zc + 4):
                b.set(xi + ox, 3, z, stairs(CU, 'west' if face == 'east' else 'east'))
            banner(b, xi + ox, 5, zc + 2, face, b.rng.choice(['cyan', 'orange', 'brown', 'blue', 'yellow']))
            crates(b, (xa + 2) if face == 'east' else (xb - 3), zc + 1, n=3, mats=('barrel', 'chest', 'hay_block'))
        windows(b, xa, 2, xb, Z1 - 2, 5, 3, pane=PANE, h=2)
        gable(b, xa, 2, xb, Z1 - 2, 8, ROOF, axis='z', over=1, gable_mat=BR)
    # 가운데 통로 철골 아치 지붕
    cx = 11
    for z in range(2, Z1 - 1):
        for x in range(7, 16):
            dx = abs(x - cx)
            y = 12 - (dx * dx) // 6
            b.set(x, y, z, 'waxed_copper_block' if z % 4 == 2 else PANE if dx < 4 else CU)
        if z % 4 == 2:
            for y in range(8, 12):
                b.set(7, y, z, TRIM); b.set(15, y, z, TRIM)
    # 양 끝 문 건물
    for (za, zb, fz) in ((Z1 - 2, Z1, 'south'), (0, 2, 'north')):
        walls(b, X0, za, X1, zb, 0, 13, BR, corner=TRIM)
        fill(b, X0 + 1, 0, za + 1 if zb - za > 1 else za, X1 - 1, 13, zb - 1 if zb - za > 1 else zb, BR)
        clear(b, 8, 0, za, 14, 6, zb)
        for x in range(8, 15):
            b.set(x, 7, za, 'waxed_cut_copper'); b.set(x, 7, zb, 'waxed_cut_copper')
        gear(b, 11, 10, zb + 1 if fz == 'south' else za - 1, 2)
        gable(b, X0, za, X1, zb, 14, ROOF, axis='x', over=1, gable_mat=BR)
    # 가운데 교차 돔
    dome(b, 11, 12, 17, 4, PANE)
    b.set(11, 17, 17, 'waxed_copper_block'); b.set(11, 18, 17, rod())
    for z in range(4, Z1 - 3, 6):
        b.set(11, 11, z, cchain()); b.set(11, 10, z, clantern(True))
    return done(b, 11, Z1)


def command_tower(b):
    """부유 기지 지휘탑(3차, 높이 약 85 = 1차 탑의 2배): 4단으로 좁아지는 탑.
    1단 벽돌 15×15(4층, 네 문) + 네 모서리 둥근 망루(구리 원뿔 지붕) → 발코니 → 2단 11×11(네 면 큰 톱니 시계)
    → 망루에서 2단으로 기대는 구리 버팀대 → 3단 9×9 유리 커튼월 → 전망대(난간·유리방) → 구리 돔 → 등탑·안테나 돛대.
    가운데 기둥에 꼭대기까지 사다리."""
    # 1단
    T1 = 7
    walls(b, -T1, -T1, T1, T1, 1, 22, BR, corner=TRIM)
    for y in (6, 12, 18):
        band(b, -T1, -T1, T1, T1, y, CU); fill(b, -T1 + 1, y, -T1 + 1, T1 - 1, y, T1 - 1, WOOD)
    for x in (-3, 3):
        for y in range(1, 23):
            for z in (-T1, T1):
                b.set(x, y, z, TRIM)
            b.set(-T1 if x < 0 else T1, y, x, TRIM)
    for y in (2, 8, 14, 20):
        windows(b, -T1, -T1, T1, T1, y, 2, pane=PANE, h=2)
    for (x0, z0) in ((0, T1), (0, -T1), (T1, 0), (-T1, 0)):
        if x0 == 0:
            clear(b, -1, 1, z0, 1, 4, z0)
        else:
            clear(b, x0, 1, -1, x0, 4, 1)
    gear(b, 0, 9, T1 + 1, 2); gear(b, 0, 9, -T1 - 1, 2)
    # 모서리 망루
    for sx in (-1, 1):
        for sz in (-1, 1):
            cx, cz = sx * T1, sz * T1
            for y in range(1, 29):
                cylinder(b, cx, cz, 2, y, y, CU if y % 7 == 0 else BR, hollow=False)
            for y in (6, 13, 20, 26):
                b.set(cx + 2 * sx, y, cz, PANE); b.set(cx, y, cz + 2 * sz, PANE)
            for k, r in enumerate((3, 2, 2, 1)):
                for (x, z) in ring(cx, cz, r):
                    b.set(x, 29 + k, z, 'waxed_exposed_cut_copper')
            b.set(cx, 29, cz, 'waxed_copper_block'); b.set(cx, 30, cz, 'waxed_copper_block'); b.set(cx, 31, cz, 'waxed_copper_block')
            b.set(cx, 32, cz, 'waxed_copper_block'); b.set(cx, 33, cz, rod())
            # 2단으로 기대는 버팀대
            for k in range(0, 4):
                for dy in (0, 1):
                    b.set(cx - sx * (k + 1), 23 + 3 * k + dy, cz - sz * (k + 1), 'waxed_copper_block')
                b.set(cx - sx * (k + 1), 25 + 3 * k, cz - sz * (k + 1), 'waxed_copper_block')
    # 1단 위 발코니
    fill(b, -T1 - 1, 23, -T1 - 1, T1 + 1, 23, T1 + 1, 'waxed_cut_copper')
    for x in range(-T1 - 1, T1 + 2):
        for z in range(-T1 - 1, T1 + 2):
            if (x in (-T1 - 1, T1 + 1) or z in (-T1 - 1, T1 + 1)) and (x, 24, z) not in b.b:
                b.set(x, 24, z, CBARS)
    # 2단
    T2 = 5
    walls(b, -T2, -T2, T2, T2, 24, 44, BR, corner='waxed_copper_block')
    for y in (29, 34, 39):
        band(b, -T2, -T2, T2, T2, y, TRIM); fill(b, -T2 + 1, y, -T2 + 1, T2 - 1, y, T2 - 1, WOOD)
    for y in (25, 30, 40):
        windows(b, -T2, -T2, T2, T2, y, 2, pane=PANE, h=3)
    for (P, c) in (('z', T2 + 1), ('z', -T2 - 1), ('x', T2 + 1), ('x', -T2 - 1)):
        gear(b, 0, 35, c, 3, plane=P)
        b.set(*((0, 36, c) if P == 'z' else (c, 36, 0)), 'polished_blackstone')
        b.set(*((1, 35, c) if P == 'z' else (c, 35, 1)), 'polished_blackstone')
    fill(b, -T2 - 1, 45, -T2 - 1, T2 + 1, 45, T2 + 1, TRIM)
    # 3단 유리 커튼월
    T3 = 4
    for y in range(46, 58):
        for x in range(-T3, T3 + 1):
            for z in range(-T3, T3 + 1):
                if x in (-T3, T3) or z in (-T3, T3):
                    edge = abs(x) == T3 and abs(z) == T3
                    b.set(x, y, z, 'waxed_copper_block' if edge or y % 4 == 1 else (TRIM if (x + z) % 4 == 0 else PANE))
    for y in (49, 53):
        fill(b, -T3 + 1, y, -T3 + 1, T3 - 1, y, T3 - 1, WOOD)
    # 전망대
    fill(b, -7, 58, -7, 7, 58, 7, 'waxed_cut_copper')
    for x in range(-7, 8):
        for z in range(-7, 8):
            if x in (-7, 7) or z in (-7, 7):
                b.set(x, 59, z, CBARS)
    for y in range(59, 63):
        for x in range(-5, 6):
            for z in range(-5, 6):
                if x in (-5, 5) or z in (-5, 5):
                    b.set(x, y, z, PANE if (abs(x), abs(z)) != (5, 5) else 'waxed_copper_block')
    for (x, z) in ((7, 7), (-7, 7), (7, -7), (-7, -7)):
        b.set(x, 59, z, 'waxed_copper_block'); b.set(x, 60, z, BULB)
    fill(b, -5, 63, -5, 5, 63, 5, TRIM)
    # 돔 + 등탑 + 돛대
    dome(b, 0, 63, 0, 5, CU2)
    for y in range(69, 72):
        for (x, z) in ring(0, 0, 1):
            b.set(x, y, z, PANE)
        b.set(0, y, 0, 'sea_lantern')
    for (x, z) in disk(0, 0, 2):
        b.set(x, 72, z, 'waxed_cut_copper')
    for y in range(73, 86):
        b.set(0, y, 0, 'waxed_copper_block' if y % 4 else 'waxed_chiseled_copper')
    for yy in (76, 80):
        for (x, z) in ring(0, 0, 2):
            b.set(x, yy, z, 'waxed_copper_grate')
        for (x, z) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            b.set(x, yy, z, 'waxed_cut_copper')
        for (x, z) in ((2, 0), (-2, 0)):
            b.set(x, yy - 1, z, cchain()); b.set(x, yy - 2, z, BULB)
    b.set(0, 86, 0, rod())
    # 가운데 기둥 + 사다리(꼭대기 돔 밑까지)
    for y in range(1, 63):
        b.set(0, y, 0, TRIM)
        b.set(0, y, 1, st('ladder', facing='south', waterlogged=False))
    # 바깥 관(동·서 면을 타고 오름)
    pipe(b, [(T1 + 1, 1, 4), (T1 + 1, 22, 4)], thick='waxed_exposed_copper')
    pipe(b, [(-T1 - 1, 1, -4), (-T1 - 1, 22, -4)], thick='waxed_exposed_copper')
    pipe(b, [(T2 + 1, 24, 3), (T2 + 1, 44, 3)])
    pipe(b, [(-T2 - 1, 24, -3), (-T2 - 1, 44, -3)])


def p11_base(seed=111):
    """네 섬 가운데 부유 기지(1차의 2배): 팔각 갑판(반지름 36, 구리 테·난간), 아래 선체 4칸, 둘레 부표 12,
    가운데 지휘탑(높이 약 85, 4단·모서리 망루·시계 4면·돔·돛대), 북동 발전 구역(굴뚝 2·탱크 4), 남서 착륙장 둘, 북서 창고 둘,
    남동 크레인 둘, 네 방향 부두(섬 쪽, 길이 18), 갑판 등 기둥."""
    b = Build('부유 기지', seed)
    R = 36

    def octo(x, z, r):
        return max(abs(x), abs(z)) <= r and abs(x) + abs(z) <= r * 1.42
    for x in range(-R, R + 1):
        for z in range(-R, R + 1):
            if not octo(x, z, R):
                continue
            edge = not octo(x, z, R - 1)
            b.set(x, 0, z, 'waxed_cut_copper' if edge else ('dark_oak_planks' if (x * 3 + z) % 9 else 'polished_deepslate'))
            for y in range(-4, 0):
                b.set(x, y, z, 'polished_deepslate' if edge or (x % 8 == 0 or z % 8 == 0) else 'deepslate_tiles')
            if edge:
                b.set(x, 1, z, CBARS)
    for i in range(12):
        a = i * math.pi / 6 + math.pi / 12
        cx, cz = int(round(math.cos(a) * (R + 2))), int(round(math.sin(a) * (R + 2)))
        cylinder(b, cx, cz, 3, -4, 0, CU2, hollow=False)
        b.set(cx, 1, cz, BULB)
    for d, (dx, dz) in {'n': (0, -1), 's': (0, 1), 'e': (1, 0), 'w': (-1, 0)}.items():
        for k in range(R - 1, R + 18):
            for w in range(-3, 4):
                x = dx * k + (w if dx == 0 else 0); z = dz * k + (w if dz == 0 else 0)
                b.set(x, 0, z, 'spruce_planks' if abs(w) < 3 else 'dark_oak_planks')
                if abs(w) == 3 and k % 4 == 0:
                    for y in range(-4, 0):
                        b.set(x, y, z, log(DLOG))
                    b.set(x, 1, z, 'dark_oak_fence')
            if k == R + 17:
                for w in (-3, 3):
                    x = dx * k + (w if dx == 0 else 0); z = dz * k + (w if dz == 0 else 0)
                    b.set(x, 1, z, 'dark_oak_fence'); b.set(x, 2, z, clantern(False))
        for w in range(-2, 3):
            for k in (R - 1, R):
                x = dx * k + (w if dx == 0 else 0); z = dz * k + (w if dz == 0 else 0)
                b.set(x, 1, z, None)
    command_tower(b)
    # 발전 구역(북동)
    stack(b, 20, -18, 3, 1, 34)
    stack(b, 26, -11, 3, 1, 30)
    for (cx, cz) in ((12, -22), (16, -26), (28, -20), (30, -6)):
        tank(b, cx, cz, 3, 1, 8)
    pipe(b, [(15, 6, -22), (17, 6, -22), (17, 6, -18)], thick='waxed_copper_block')
    pipe(b, [(28, 5, -16), (28, 5, -14), (26, 5, -14)], thick='waxed_copper_block')
    pipe(b, [(17, 9, -18), (9, 9, -18), (9, 9, -10)])
    walls(b, 10, -16, 18, -10, 1, 6, BR, corner=TRIM)
    hip(b, 10, -16, 18, -10, 7, ROOF, corner='polished_deepslate', over=1)
    # 착륙장 둘(남서)
    for (lx, lz) in ((-20, 16), (-10, 28)):
        for (x, z) in disk(lx, lz, 7):
            b.set(x, 1, z, 'waxed_cut_copper_slab[type=bottom,waterlogged=false]' if (x - lx) ** 2 + (z - lz) ** 2 > 9 else 'waxed_copper_block')
        for (x, z) in ring(lx, lz, 7):
            if (x + z) % 3 == 0:
                b.set(x, 2, z, BULB)
    # 창고 둘(북서)
    for (x0, z0) in ((-28, -20), (-18, -28)):
        walls(b, x0, z0, x0 + 10, z0 + 7, 1, 7, BR, corner=TRIM)
        clear(b, x0 + 4, 1, z0 + 7, x0 + 6, 3, z0 + 7)
        gable(b, x0, z0, x0 + 10, z0 + 7, 8, ROOF, axis='x', over=1, gable_mat=BR)
        crates(b, x0 + 2, z0 + 9, y=1, n=5, mats=('barrel', 'spruce_planks', 'hay_block', 'chest'))
    # 크레인 둘(남동, 부두 옆)
    for (x0, z0) in ((7, 26), (26, 7)):
        for y in range(1, 20):
            b.set(x0, y, z0, TRIM)
        horiz_z = z0 == 26
        for k in range(-4, 14):
            p = (x0, 20, z0 + k) if horiz_z else (x0 + k, 20, z0)
            b.set(*p, log(DLOG, 'z' if horiz_z else 'x'))
        end = (x0, z0 + 13) if horiz_z else (x0 + 13, z0)
        for y in range(15, 20):
            b.set(end[0], y, end[1], cchain())
        b.set(end[0], 14, end[1], 'iron_block')
    # 갑판 등 기둥
    for i in range(16):
        a = i * math.pi / 8
        x, z = int(round(math.cos(a) * 30)), int(round(math.sin(a) * 30))
        if (x, 1, z) not in b.b:
            b.set(x, 1, z, 'polished_deepslate_wall'); b.set(x, 2, z, 'polished_deepslate_wall'); b.set(x, 3, z, clantern(False))
    b.connect()
    return b


DESIGNS = [
    ('sp_p1_powerplant', '스팀 1. 발전소(포니섬 가운데)', p1_power),
    ('sp_p2_trade', '스팀 2. 교역소(거래소·세관) — 무역', p2_trade),
    ('sp_p3_shop_parts', '스팀 3. 기계 부품 가게 — 상점', p3_shop_parts),
    ('sp_p4_shop_tea', '스팀 4. 증기 찻집 — 상점', p4_shop_tea),
    ('sp_p5_lighthouse', '스팀 5. 등대', p5_lighthouse),
    ('sp_p6_mooring', '스팀 6. 비행선 계류탑', p6_mooring),
    ('sp_p7_clock', '스팀 7. 시계탑', p7_clock),
    ('sp_p8_foundry', '스팀 8. 주조 공방', p8_foundry),
    ('sp_p9_row', '스팀 9. 연립주택', p9_row),
    ('sp_p10_watertower', '스팀 10. 급수탑', p10_watertower),
    ('sp_p12_smithy', '스팀 11. 증기 대장간 — 대장간', p12_smithy),
    ('sp_p13_alchemy', '스팀 12. 증류 연구소 — 연금술', p13_alchemy),
    ('sp_p14_kitchen', '스팀 13. 선원 식당 — 요리', p14_kitchen),
    ('sp_p15_warehouse', '스팀 14. 부두 창고', p15_warehouse),
    ('sp_p16_drydock', '스팀 15. 수리 도크', p16_drydock),
    ('sp_p17_observatory', '스팀 16. 관측소', p17_observatory),
    ('sp_p18_telegraph', '스팀 17. 무선 전신탑', p18_telegraph),
    ('sp_p19_engineer', '스팀 18. 기술자의 집', p19_engineer),
    ('sp_p20_subhangar', '스팀 19. 잠수정 격납고', p20_subhangar),
    ('sp_p21_arcade', '스팀 20. 시장 아케이드 — 상점', p21_arcade),
    ('sp_p11_base', '스팀 부유 기지(네 섬 가운데)', p11_base),
]
