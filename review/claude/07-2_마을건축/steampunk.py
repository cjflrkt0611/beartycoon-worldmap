"""바다마을 스팀펑크 건물 10종 + 네 섬 가운데 부유 기지.
재질 원칙(조사 정리): 벽돌·짙은 나무 + 구리(새것·바랜 것 섞기) + 짙은 금속 테두리, 관·톱니는 '쓰임이 있어 보이게'
(보일러 → 관 → 건물, 굴뚝 연기), 리벳 대신 구리 띠·창살, 둥근 창·시계·톱니 문양.
모두 남쪽(+Z)이 앞, 원점 = 앞쪽 가운데 땅 위(부유 기지는 가운데, 발 칸 = 바닷물 바로 위).
"""
from kit import (Build, st, stairs, slab, log, ladder, name_of, foundation, fill, clear, walls, band, door,
                 opening, windows, gable, hip, flat_roof, column, disk, ring, cylinder, dome, pipe, M)

BR = {'bricks': 9, 'deepslate_bricks': 1}
TRIM = 'polished_deepslate'
CU = 'waxed_cut_copper'
CU2 = {'waxed_cut_copper': 3, 'waxed_exposed_cut_copper': 2, 'waxed_weathered_cut_copper': 1}
CUB = {'waxed_copper_block': 2, 'waxed_exposed_copper': 1}
ROOF = 'deepslate_tile'
WOOD = 'dark_oak_planks'
DLOG = 'dark_oak_log'
BULB = 'waxed_copper_bulb[lit=true,powered=false]'
PANE = 'glass_pane'
CBARS = 'waxed_copper_bars'


def clantern(hanging=True):
    return st('copper_lantern', hanging=hanging, waterlogged=False)


def cchain(axis='y'):
    return st('waxed_copper_chain', axis=axis, waterlogged=False)


def rod(facing='up'):
    return st('waxed_lightning_rod', facing=facing, powered=False, waterlogged=False)


def smoke(b, x, y, z):
    """굴뚝 연기: 건초 위 신호 모닥불(연기가 높이 오름)."""
    b.set(x, y, z, 'hay_block[axis=y]')
    b.set(x, y + 1, z, st('campfire', facing='north', lit=True, signal_fire=True, waterlogged=False))


def gear(b, cx, cy, c, r, plane='z'):
    """벽면 톱니바퀴 문양. plane='z': 남북 면(X·Y 평면, z=c), 'x': 동서 면(Z·Y 평면, x=c)."""
    P = (lambda u, v: (u, v, c)) if plane == 'z' else (lambda u, v: (c, v, u))
    rim = ring(cx, cy, r)
    for i, (u, v) in enumerate(sorted(rim, key=lambda p: __import__('math').atan2(p[1] - cy, p[0] - cx))):
        b.set(*P(u, v), 'waxed_chiseled_copper')
        if i % 2 == 0:  # 톱니
            du, dv = u - cx, v - cy
            n = max(abs(du), abs(dv)) or 1
            q = P(u + round(du / n), v + round(dv / n))
            if q not in b.b:
                b.set(*q, 'waxed_cut_copper')
    for k in range(-r + 1, r):
        b.set(*P(cx + k, cy), 'waxed_copper_grate'); b.set(*P(cx, cy + k), 'waxed_copper_grate')
    b.set(*P(cx, cy), 'waxed_copper_block')


def round_window(b, cx, cy, c, plane='z'):
    """둥근 창(가운데 유리 + 둘레 구리)."""
    P = (lambda u, v: (u, v, c)) if plane == 'z' else (lambda u, v: (c, v, u))
    for du, dv in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        b.set(*P(cx + du, cy + dv), 'waxed_cut_copper')
    b.set(*P(cx, cy), PANE)


def stack(b, cx, cz, r, y0, y1, band_every=6):
    """벽돌 굴뚝(속 빈 원기둥) + 구리 띠 + 꼭대기 연기."""
    for y in range(y0, y1 + 1):
        m = 'waxed_cut_copper' if (y - y0) % band_every == band_every - 1 else BR
        cylinder(b, cx, cz, r, y, y, m)
    for (x, z) in ring(cx, cz, r + 1):
        b.set(x, y1, z, 'waxed_cut_copper_slab[type=top,waterlogged=false]')
    smoke(b, cx, y1 - 1, cz)
    fill(b, cx, y0, cz, cx, y1 - 2, cz, 'bricks')


def tank(b, cx, cz, r, y0, h, mat=None, cap=True):
    cylinder(b, cx, cz, r, y0, y0 + h - 1, mat or CU2, hollow=True)
    for y in range(y0, y0 + h, 3):
        for (x, z) in ring(cx, cz, r):
            b.set(x, y, z, 'waxed_copper_block')
    if cap:
        for k in range(r + 1):
            for (x, z) in ring(cx, cz, r - k) if r - k > 0 else [(cx, cz)]:
                b.set(x, y0 + h + k, z, 'waxed_exposed_cut_copper')


def done(b, ox, oz):
    b.connect()
    b.shift(-ox, -oz)
    return b


# ================= 건물 =================
def p1_power(seed=101):
    """발전소(포니섬 가운데): 보일러 홀 + 큰 굴뚝 2 + 동쪽 구리 탱크 3, 탱크→홀→굴뚝 관, 앞면 큰 톱니 문양."""
    b = Build('스팀 발전소', seed)
    X0, X1, Z0, Z1 = 0, 20, 0, 14
    foundation(b, X0 - 1, Z0 - 6, X1 + 9, Z1 + 1, 3, 'cobblestone', {'polished_deepslate': 2, 'deepslate_tiles': 1})
    walls(b, X0, Z0, X1, Z1, 0, 10, BR, corner=TRIM)
    for x in range(X0, X1 + 1, 4):  # 벽기둥
        for y in range(0, 11):
            b.set(x, y, Z0, TRIM); b.set(x, y, Z1, TRIM)
    for z in range(Z0, Z1 + 1, 7):
        for y in range(0, 11):
            b.set(X0, y, z, TRIM); b.set(X1, y, z, TRIM)
    band(b, X0, Z0, X1, Z1, 5, CU)
    band(b, X0, Z0, X1, Z1, 10, CU)
    # 높은 아치 창
    for x in range(X0 + 2, X1, 4):
        for z in (Z0, Z1):
            for y in range(2, 9):
                if y != 5:
                    b.set(x, y, z, PANE); b.set(x + 1, y, z, PANE)
    for z in range(Z0 + 2, Z1, 7):
        for y in range(2, 9):
            if y != 5:
                b.set(X0, y, z + 1, PANE); b.set(X0, y, z + 2, PANE)
    # 앞 큰 문 + 톱니
    clear(b, 9, 0, Z1, 11, 3, Z1)
    for x in (9, 11):
        door(b, x, 0, Z1, 'south', 'waxed_copper', hinge='left' if x == 9 else 'right')
    b.set(10, 0, Z1, None); b.set(10, 1, Z1, None)
    fill(b, 9, 2, Z1, 11, 3, Z1, PANE)
    gear(b, 10, 7, Z1 + 1, 3)
    b.set(10, 4, Z1 + 1, slab(CU, 'top'))
    # 안쪽 터빈(창 너머로 보이게)
    for x in (4, 8, 12, 16):
        fill(b, x, 0, 6, x + 1, 2, 8, {'iron_block': 2, 'waxed_copper_block': 1})
        b.set(x, 3, 7, st('piston', facing='up', extended=False)); b.set(x + 1, 3, 7, st('observer', facing='up', powered=False))
    # 지붕(용마루 동서) + 가운데 환기 지붕
    gable(b, X0, Z0, X1, Z1, 11, ROOF, axis='x', over=1, gable_mat=BR)
    for x in range(6, 15):
        b.set(x, 19, 7, slab(CU, 'top'))
        b.set(x, 18, 7, CBARS)
    # 뒤 굴뚝 2
    stack(b, 4, -3, 2, 0, 30)
    stack(b, 16, -3, 2, 0, 26)
    # 동쪽 탱크 3 + 관
    for i, (cx, cz) in enumerate([(25, 2), (25, 8), (25, 13)]):
        tank(b, cx, cz, 2, 0, 8)
        pipe(b, [(cx - 3, 6 - i, cz), (X1 + 1, 6 - i, cz)], thick='waxed_copper_block' if i == 1 else None)
        pipe(b, [(cx, 12 + (i % 2), cz), (cx, 14 + (i % 2), cz), (X1 + 1, 14 + (i % 2), cz)])
    # 굴뚝으로 가는 관(지붕 위)
    pipe(b, [(4, 18, 2), (4, 18, -1)], thick='waxed_exposed_copper')
    pipe(b, [(16, 16, 2), (16, 16, -1)], thick='waxed_exposed_copper')
    # 앞 등
    for x in (2, 6, 14, 18):
        b.set(x, 6, Z1 + 1, BULB)
    # 앞마당 철 울타리 일부 + 등 기둥
    for x in (6, 14):
        for y in range(0, 3):
            b.set(x, y, Z1 + 4, 'polished_deepslate_wall')
        b.set(x, 3, Z1 + 4, clantern(False))
    return done(b, 10, Z1 + 1)


def p2_trade(seed=102):
    """교역소(무역 거래소·세관): 2층 벽돌 + 구리 경사 지붕, 앞 기둥 회랑, 시계 톱니, 옆 짐 크레인과 상자."""
    b = Build('스팀 교역소', seed)
    X0, X1, Z0, Z1 = 0, 14, 0, 10
    foundation(b, X0 - 1, Z0, X1 + 6, Z1 + 3, 2, 'cobblestone', {'polished_deepslate': 1, 'deepslate_tiles': 1})
    walls(b, X0, Z0, X1, Z1, 0, 8, BR, corner=TRIM)
    band(b, X0, Z0, X1, Z1, 4, CU)
    windows(b, X0, Z0, X1, Z1, 1, 3, pane=PANE, h=2)
    windows(b, X0, Z0, X1, Z1, 6, 3, pane=PANE, h=2)
    clear(b, 6, 0, Z1, 8, 2, Z1)
    door(b, 7, 0, Z1, 'south', 'dark_oak')
    fill(b, 6, 0, Z1, 6, 2, Z1, PANE); fill(b, 8, 0, Z1, 8, 2, Z1, PANE)
    # 앞 회랑(짙은 나무 기둥 + 구리 지붕)
    for x in range(X0, X1 + 1, 3):
        for y in range(0, 4):
            b.set(x, y, Z1 + 2, log(DLOG))
    for x in range(X0 - 1, X1 + 2):
        b.set(x, 4, Z1 + 1, slab(CU, 'bottom')); b.set(x, 4, Z1 + 2, stairs(CU, 'north'))
    # 경사 지붕(구리) + 시계
    hip(b, X0, Z0, X1, Z1, 9, CU, corner='waxed_copper_block', over=1)
    gear(b, 7, 12, Z1 - 3, 2)
    for y in range(9, 14):
        for x in (5, 9):
            b.set(x, y, Z1 - 3, 'bricks')
    fill(b, 5, 14, Z1 - 3, 9, 14, Z1 - 3, slab(ROOF, 'bottom'))
    # 안: 거래대
    for x in range(2, 13):
        b.set(x, 0, 5, 'dark_oak_planks' if x % 4 else 'cartography_table')
    b.set(3, 1, 5, 'potted_fern'); b.set(11, 1, 5, clantern(False))
    # 옆 크레인(동쪽)
    for y in range(0, 10):
        b.set(X1 + 4, y, 6, log(DLOG))
    for x in range(X1 + 1, X1 + 8):
        b.set(x, 10, 6, log(DLOG, 'x'))
    b.set(X1 + 7, 9, 6, cchain()); b.set(X1 + 7, 8, 6, cchain()); b.set(X1 + 7, 7, 6, 'iron_block')
    pipe(b, [(X1 + 4, 3, 7), (X1 + 4, 9, 7)])
    # 상자 더미
    for (x, z, h) in [(X1 + 2, 9, 2), (X1 + 3, 9, 1), (X1 + 2, 10, 1), (X1 + 5, 10, 3), (X1 + 6, 10, 1), (X1 + 5, 11, 1)]:
        for y in range(h):
            b.set(x, y, z, b.rng.choice(['dark_oak_planks', 'spruce_planks', 'hay_block[axis=y]']))
    return done(b, 7, Z1 + 2)


def p3_shop_parts(seed=103):
    """상점: 기계 부품 가게. 1층 큰 진열창 + 구리 차양, 벽 톱니 간판, 3층 지붕창, 벽 관."""
    b = Build('스팀 부품 상점', seed)
    X0, X1, Z0, Z1 = 0, 8, 0, 8
    foundation(b, X0, Z0, X1, Z1, 2, 'cobblestone', WOOD)
    walls(b, X0, Z0, X1, Z1, 0, 11, BR, corner=TRIM)
    band(b, X0, Z0, X1, Z1, 4, CU); band(b, X0, Z0, X1, Z1, 8, 'dark_oak_planks')
    # 진열창 + 문
    fill(b, 1, 0, Z1, 3, 2, Z1, PANE); fill(b, 5, 0, Z1, 7, 2, Z1, PANE)
    b.set(4, 0, Z1, None); b.set(4, 1, Z1, None)
    door(b, 4, 0, Z1, 'south', 'waxed_copper')
    for x in range(1, 8):
        b.set(x, 0, Z1, 'dark_oak_planks') if x != 4 else None
    for x in range(X0, X1 + 1):
        b.set(x, 3, Z1 + 1, stairs(CU, 'north', 'bottom'))
    gear(b, X1 + 1, 6, 4, 1, plane='x')   # 동쪽 벽 톱니 간판
    windows(b, X0, Z0, X1, Z1, 5, 2, pane=PANE, h=2, skip={(x, Z1) for x in range(9)} - {(2, Z1), (6, Z1)})
    windows(b, X0, Z0, X1, Z1, 9, 2, pane=PANE, h=1)
    # 진열: 모루·숫돌·구리 블록
    b.set(2, 0, Z1 - 1, st('anvil', facing='east')); b.set(6, 0, Z1 - 1, st('grindstone', face='floor', facing='north'))
    b.set(6, 0, Z1 - 2, 'waxed_copper_block'); b.set(1, 0, 1, 'smithing_table'); b.set(2, 0, 1, 'crafting_table')
    # 지붕(용마루 남북) + 지붕창
    gable(b, X0, Z0, X1, Z1, 12, ROOF, axis='z', over=1, gable_mat=BR)
    round_window(b, 4, 14, Z1)
    pipe(b, [(X0 - 1, 0, 2), (X0 - 1, 13, 2)])
    b.set(X0 - 1, 14, 2, st('waxed_lightning_rod', facing='up', powered=False, waterlogged=False))
    b.set(2, 3, Z1 + 2, None)
    b.set(X1 - 1, 2, Z1 + 1, clantern(True)); b.set(1, 2, Z1 + 1, clantern(True))
    return done(b, 4, Z1 + 1)


def p4_shop_tea(seed=104):
    """상점: 증기 찻집. 튀어나온 둥근 진열창(베이), 굴뚝 관과 연기, 바깥 탁자, 구리 등."""
    b = Build('스팀 찻집', seed)
    X0, X1, Z0, Z1 = 0, 10, 0, 8
    foundation(b, X0, Z0, X1, Z1 + 4, 2, 'cobblestone', {'polished_andesite': 2, 'deepslate_tiles': 1})
    walls(b, X0, Z0, X1, Z1, 0, 7, {'bricks': 3, 'dark_oak_planks': 1}, corner=log(DLOG))
    band(b, X0, Z0, X1, Z1, 3, CU)
    # 베이 창(앞 서쪽): 한 칸 튀어나옴
    fill(b, 1, 0, Z1 + 1, 4, 0, Z1 + 1, 'dark_oak_planks')
    fill(b, 1, 1, Z1 + 1, 4, 2, Z1 + 1, PANE)
    fill(b, 1, 3, Z1 + 1, 4, 3, Z1 + 1, slab(CU, 'bottom'))
    clear(b, 1, 0, Z1, 4, 2, Z1)
    door(b, 7, 0, Z1, 'south', 'dark_oak')
    windows(b, X0, Z0, X1, Z1, 5, 3, pane=PANE, h=2)
    # 안 탁자
    for (x, z) in [(2, 3), (6, 3), (2, 6)]:
        b.set(x, 0, z, 'dark_oak_fence'); b.set(x, 1, z, 'white_carpet')
    fill(b, 6, 0, 6, 9, 0, 6, 'dark_oak_planks'); b.set(9, 1, 6, 'waxed_copper_block'); b.set(8, 1, 6, 'flower_pot')
    # 바깥 탁자
    for x in (3, 8):
        b.set(x, 0, Z1 + 3, 'dark_oak_fence'); b.set(x, 1, Z1 + 3, 'red_carpet')
    gable(b, X0, Z0, X1, Z1, 8, ROOF, axis='x', over=1, gable_mat={'bricks': 1})
    # 굴뚝(구리 관) + 연기
    fill(b, 9, 0, 1, 9, 13, 1, 'bricks')
    smoke(b, 9, 14, 1)
    pipe(b, [(10, 12, 1), (10, 16, 1)])
    b.set(5, 2, Z1 + 1, clantern(True)); b.set(5, 3, Z1 + 1, 'waxed_cut_copper')
    return done(b, 5, Z1 + 1)


def p5_lighthouse(seed=105):
    """등대: 벽돌·흰 띠 원통 탑, 꼭대기 난간 전망대와 유리 등실(구리 등), 구리 지붕과 피뢰침, 옆 관리인 집."""
    b = Build('스팀 등대', seed)
    for (x, z) in disk(0, 0, 4):
        b.set(x, -2, z, 'cobblestone'); b.set(x, -1, z, 'stone_bricks')
    for y in range(0, 22):
        m = 'white_terracotta' if (y // 4) % 2 else 'bricks'
        cylinder(b, 0, 0, 3 if y < 12 else 2, y, y, m)
    clear(b, 0, 0, 3, 0, 1, 3); door(b, 0, 0, 3, 'south', 'waxed_copper')
    for y in range(0, 21):
        b.set(0, y, -1 if y < 12 else 0, st('ladder', facing='south', waterlogged=False)) if False else None
    for y in (5, 10, 15):
        round_window(b, 0, y, 3 if y < 12 else 2)
    # 전망대 + 난간
    for (x, z) in disk(0, 0, 4):
        b.set(x, 22, z, 'waxed_cut_copper')
    for (x, z) in ring(0, 0, 4):
        b.set(x, 23, z, CBARS)
    # 등실
    for y in range(23, 27):
        for (x, z) in ring(0, 0, 2):
            b.set(x, y, z, PANE if y < 26 else 'waxed_copper_block')
    fill(b, 0, 23, 0, 0, 24, 0, 'sea_lantern')
    b.set(0, 25, 0, BULB)
    for k, r in enumerate((3, 2, 1)):
        for (x, z) in ring(0, 0, r):
            b.set(x, 27 + k, z, 'waxed_exposed_cut_copper')
    b.set(0, 30, 0, 'waxed_copper_block'); b.set(0, 31, 0, rod())
    # 관리인 집
    foundation(b, 4, -2, 9, 3, 2, 'cobblestone', WOOD)
    walls(b, 4, -2, 9, 3, 0, 3, BR, corner=TRIM)
    door(b, 7, 0, 3, 'south', 'dark_oak')
    windows(b, 4, -2, 9, 3, 1, 2, pane=PANE)
    gable(b, 4, -2, 9, 3, 4, ROOF, axis='x', over=1, gable_mat=BR)
    fill(b, 8, 0, -1, 8, 8, -1, 'bricks'); smoke(b, 8, 9, -1)
    return done(b, 0, 4)


def p6_mooring(seed=106):
    """비행선 계류탑: 네 다리 철골 탑(구리 창살 가새), 사다리, 꼭대기 계류 갑판·난간·구리 계류 기둥과 사슬."""
    b = Build('비행선 계류탑', seed)
    legs = [(0, 0), (8, 0), (0, 8), (8, 8)]
    for (x, z) in legs:
        for y in range(-3, 0):
            b.set(x, y, z, 'polished_deepslate')
    H = 26
    for y in range(0, H):
        k = y // 9  # 위로 갈수록 안쪽으로
        for (x, z) in legs:
            xx = x + (k if x == 0 else -k); zz = z + (k if z == 0 else -k)
            b.set(xx, y, zz, 'waxed_copper_block' if y % 9 == 8 else TRIM)
    # 층마다 구리 창살 가새 고리
    for y in (8, 17):
        k = y // 9
        lo, hi = k, 8 - k
        for x in range(lo, hi + 1):
            for z in range(lo, hi + 1):
                if x in (lo, hi) or z in (lo, hi):
                    if (x, y, z) not in b.b:
                        b.set(x, y, z, 'waxed_cut_copper_slab[type=top,waterlogged=false]')
    for y in range(0, H):  # 3칸마다 다리 사이를 잇는 창살 띠
        k = y // 9
        lo, hi = k, 8 - k
        if y % 3 == 2 and y % 9 != 8:
            for t in range(lo + 1, hi):
                for (x, z) in ((t, lo), (t, hi), (lo, t), (hi, t)):
                    b.set(x, y, z, CBARS)
    # 사다리(가운데 기둥)
    fill(b, 4, 0, 4, 4, H - 1, 4, TRIM)
    for y in range(0, H):
        b.set(4, y, 5, st('ladder', facing='south', waterlogged=False))
    # 계류 갑판
    for x in range(-1, 10):
        for z in range(-1, 10):
            b.set(x, H, z, 'dark_oak_planks' if 0 <= x <= 8 and 0 <= z <= 8 else slab('dark_oak'))
    b.set(4, H, 5, st('dark_oak_trapdoor', facing='south', half='top', open=False, powered=False, waterlogged=False))
    for x in range(-1, 10):
        for z in range(-1, 10):
            if x in (-1, 9) or z in (-1, 9):
                b.set(x, H + 1, z, CBARS)
    # 계류 기둥
    for y in range(H + 1, H + 7):
        b.set(4, y, 4, 'waxed_copper_block' if y < H + 6 else 'waxed_chiseled_copper')
    b.set(4, H + 7, 4, rod())
    for (x, z) in ((3, 4), (5, 4), (4, 3)):
        b.set(x, H + 5, z, 'waxed_cut_copper')
    for y in range(H + 2, H + 5):
        b.set(5, y, 4, cchain())
    b.set(2, H + 1, 2, BULB); b.set(6, H + 1, 6, BULB)
    return done(b, 4, 8)


def p7_clock(seed=107):
    """시계탑: 벽돌 탑신 + 구리 모서리, 네 면 시계(흰 판·검은 바늘), 창살 종루, 뾰족 구리 지붕."""
    b = Build('스팀 시계탑', seed)
    foundation(b, 0, 0, 6, 6, 2, 'cobblestone', 'polished_deepslate')
    walls(b, 0, 0, 6, 6, 0, 18, BR, corner='waxed_cut_copper')
    door(b, 3, 0, 6, 'south', 'waxed_copper')
    for y in (4, 8):
        round_window(b, 3, y, 6); round_window(b, 3, y, 0)
    band(b, 0, 0, 6, 6, 12, TRIM)
    # 시계(네 면): 지름 5 흰 판, 시침·분침
    for face, P in (('s', lambda u, v: (u, v, 7)), ('n', lambda u, v: (u, v, -1)),
                    ('e', lambda u, v: (7, v, u)), ('w', lambda u, v: (-1, v, u))):
        for (u, v) in disk(3, 15, 2):
            b.set(*P(u, v), 'white_terracotta' if (u, v) != (3, 15) else 'polished_blackstone')
        for (u, v) in ring(3, 15, 2):
            b.set(*P(u, v), 'waxed_cut_copper')
        b.set(*P(3, 16), 'polished_blackstone'); b.set(*P(4, 15), 'polished_blackstone')
    # 종루
    for y in range(19, 22):
        for (x, z) in [(0, 0), (6, 0), (0, 6), (6, 6)]:
            b.set(x, y, z, 'waxed_copper_block')
        for t in range(1, 6):
            for (x, z) in ((t, 0), (t, 6), (0, t), (6, t)):
                b.set(x, y, z, CBARS)
    fill(b, 0, 22, 0, 6, 22, 6, TRIM)
    b.set(3, 21, 3, BULB); b.set(3, 20, 3, None)
    # 뾰족 지붕
    y = 23
    for r in (3, 3, 2, 2, 1, 1):
        for x in range(3 - r, 4 + r):
            for z in range(3 - r, 4 + r):
                if x in (3 - r, 3 + r) or z in (3 - r, 3 + r):
                    b.set(x, y, z, 'waxed_exposed_cut_copper')
        y += 1
    b.set(3, y, 3, 'waxed_copper_block'); b.set(3, y + 1, 3, rod())
    return done(b, 3, 6)


def p8_foundry(seed=108):
    """주조 공방: 톱니 모양 지붕(북쪽 유리), 큰 굴뚝, 안 모루·숫돌·피스톤 망치, 앞 짐 내리는 들보."""
    b = Build('스팀 주조 공방', seed)
    X0, X1, Z0, Z1 = 0, 16, 0, 10
    foundation(b, X0, Z0, X1, Z1, 2, 'cobblestone', {'polished_deepslate': 1, 'deepslate_tiles': 1, 'cobblestone': 1})
    walls(b, X0, Z0, X1, Z1, 0, 6, BR, corner=TRIM)
    band(b, X0, Z0, X1, Z1, 3, TRIM)
    windows(b, X0, Z0, X1, Z1, 4, 2, pane=PANE, h=2)
    clear(b, 6, 0, Z1, 10, 3, Z1)  # 큰 출입구
    for x in range(6, 11):
        b.set(x, 4, Z1, 'waxed_cut_copper')
    # 톱니 지붕: 남→북 3마디, 마디마다 남쪽은 경사, 북쪽은 유리 수직면
    for i, zs in enumerate(((0, 3), (4, 7), (8, 10))):
        za, zb = zs
        for x in range(X0, X1 + 1):
            for k, z in enumerate(range(zb, za - 1, -1)):
                b.set(x, 7 + k, z, stairs(ROOF, 'north'))
                for y in range(7, 7 + k):
                    if x in (X0, X1):
                        b.set(x, y, z, 'bricks')
            hgt = 7 + (zb - za)
            for y in range(7, hgt + 1):
                b.set(x, y, za, PANE if X0 < x < X1 else 'bricks')
    # 큰 굴뚝
    stack(b, 13, -3, 2, 0, 22)
    pipe(b, [(13, 5, 0), (13, 5, -1)], thick='waxed_exposed_copper')
    # 안 작업대
    for (x, z, s_) in [(2, 3, st('anvil', facing='north')), (4, 3, st('anvil', facing='east')),
                       (2, 6, 'smithing_table'), (4, 6, st('grindstone', face='floor', facing='east')),
                       (12, 4, 'cauldron'), (13, 4, 'cauldron'), (14, 7, st('stonecutter', facing='north'))]:
        b.set(x, 0, z, s_)
    for x in (8, 10):
        b.set(x, 0, 3, 'iron_block'); b.set(x, 1, 3, st('piston', facing='down', extended=False))
        for y in range(2, 7):
            b.set(x, y, 3, log(DLOG))
    # 앞 짐 들보
    for x in range(5, 12):
        b.set(x, 5, Z1 + 1, log(DLOG, 'x'))
    b.set(8, 4, Z1 + 1, cchain()); b.set(8, 3, Z1 + 1, cchain()); b.set(8, 2, Z1 + 1, 'iron_block')
    return done(b, 8, Z1 + 1)


def p9_row(seed=109):
    """연립주택: 좁고 높은 3층 + 구리 지붕창, 벽 관과 빗물 홈통, 굴뚝 연기."""
    b = Build('스팀 연립주택', seed)
    X0, X1, Z0, Z1 = 0, 6, 0, 10
    foundation(b, X0, Z0, X1, Z1, 2, 'cobblestone', WOOD)
    walls(b, X0, Z0, X1, Z1, 0, 12, BR, corner=TRIM)
    for y in (4, 8):
        band(b, X0, Z0, X1, Z1, y, 'dark_oak_planks')
        fill(b, 1, y, 1, X1 - 1, y, Z1 - 1, WOOD)
    door(b, 3, 0, Z1, 'south', 'dark_oak')
    b.set(3, 2, Z1, 'waxed_cut_copper')
    for y in (1, 5, 9):
        windows(b, X0, Z0, X1, Z1, y, 2, pane=PANE, h=2, sill='dark_oak')
    # 앞 튀어나온 베이(2–3층)
    for y in range(5, 11):
        for x in (2, 3, 4):
            b.set(x, y, Z1 + 1, PANE if y not in (8,) and x == 3 else 'dark_oak_planks')
    fill(b, 2, 11, Z1 + 1, 4, 11, Z1 + 1, slab(CU, 'bottom'))
    fill(b, 2, 4, Z1 + 1, 4, 4, Z1 + 1, stairs(CU, 'north', 'top'))
    # 지붕(용마루 남북, 구리) + 지붕창
    gable(b, X0, Z0, X1, Z1, 13, CU, axis='z', over=1, gable_mat=BR)
    round_window(b, 3, 14, Z1)
    # 굴뚝 + 홈통 관
    fill(b, X1, 0, 2, X1, 17, 2, 'bricks')
    smoke(b, X1, 18, 2)
    pipe(b, [(X0 - 1, 0, Z1 - 1), (X0 - 1, 12, Z1 - 1)])
    b.set(1, 3, Z1 + 1, clantern(True)); b.set(1, 4, Z1 + 1, 'waxed_cut_copper')
    return done(b, 3, Z1 + 1)


def p10_watertower(seed=110):
    """급수탑: 네 다리 위 구리 물통(바랜 띠), 원뿔 지붕, 사다리, 내려오는 관."""
    b = Build('스팀 급수탑', seed)
    legs = [(0, 0), (6, 0), (0, 6), (6, 6)]
    for (x, z) in legs:
        for y in range(-3, 0):
            b.set(x, y, z, 'polished_deepslate')
        for y in range(0, 12):
            b.set(x, y, z, log(DLOG))
    for y in (4, 8):
        for t in range(1, 6):
            for (x, z) in ((t, 0), (t, 6), (0, t), (6, t)):
                b.set(x, y, z, log(DLOG, 'x' if z in (0, 6) else 'z'))
    fill(b, -1, 12, -1, 7, 12, 7, 'dark_oak_planks')
    tank(b, 3, 3, 3, 13, 6)
    for (x, z) in disk(3, 3, 2):
        b.set(x, 13, z, 'waxed_copper_block')
    for y in range(0, 12):
        b.set(3, y, -1, st('ladder', facing='north', waterlogged=False)) if False else None
    fill(b, 3, 0, 7, 3, 11, 7, TRIM)
    for y in range(0, 13):
        b.set(3, y, 8, st('ladder', facing='south', waterlogged=False))
    pipe(b, [(5, 12, 3), (5, 0, 3)], thick='waxed_exposed_copper')
    b.set(5, -1, 3, 'cobblestone')
    return done(b, 3, 8)


def p11_base(seed=111):
    """네 섬 가운데 부유 기지: 팔각 갑판(구리 띠), 둘레 부표 8, 가운데 지휘탑·굴뚝·발전기, 네 방향 부두, 크레인, 착륙장."""
    b = Build('부유 기지', seed)
    R = 18
    import math as _m
    def octo(x, z, r):
        return max(abs(x), abs(z)) <= r and abs(x) + abs(z) <= r * 1.42
    for x in range(-R, R + 1):
        for z in range(-R, R + 1):
            if not octo(x, z, R):
                continue
            edge = not octo(x, z, R - 1)
            b.set(x, 0, z, 'waxed_cut_copper' if edge else ('dark_oak_planks' if (x * 3 + z) % 7 else 'polished_deepslate'))
            for y in range(-3, 0):
                b.set(x, y, z, 'polished_deepslate' if edge or (x % 6 == 0 or z % 6 == 0) else 'deepslate_tiles')
            if edge:
                b.set(x, 1, z, CBARS)
    # 둘레 부표
    for i in range(8):
        a = i * _m.pi / 4 + _m.pi / 8
        cx, cz = int(round(_m.cos(a) * (R + 1))), int(round(_m.sin(a) * (R + 1)))
        cylinder(b, cx, cz, 2, -3, 0, CU2, hollow=False)
        b.set(cx, 1, cz, BULB)
    # 네 방향 부두(섬 쪽)
    for d, (dx, dz) in {'n': (0, -1), 's': (0, 1), 'e': (1, 0), 'w': (-1, 0)}.items():
        for k in range(R - 1, R + 9):
            for w in (-2, -1, 0, 1, 2):
                x = dx * k + (w if dx == 0 else 0); z = dz * k + (w if dz == 0 else 0)
                b.set(x, 0, z, 'spruce_planks' if abs(w) < 2 else 'dark_oak_planks')
                if abs(w) == 2 and k % 3 == 0:
                    for y in range(-3, 0):
                        b.set(x, y, z, log(DLOG))
                    b.set(x, 1, z, 'dark_oak_fence')
            if k == R + 8:
                for w in (-2, 2):
                    x = dx * k + (w if dx == 0 else 0); z = dz * k + (w if dz == 0 else 0)
                    b.set(x, 1, z, 'dark_oak_fence'); b.set(x, 2, z, clantern(False))
        # 부두 들어가는 자리 난간 터기
        for w in (-1, 0, 1):
            for k in (R - 1, R):
                x = dx * k + (w if dx == 0 else 0); z = dz * k + (w if dz == 0 else 0)
                b.set(x, 1, z, None)
    # 지휘탑(가운데)
    walls(b, -4, -4, 4, 4, 1, 9, BR, corner=TRIM)
    band(b, -4, -4, 4, 4, 5, CU)
    for (x0, z0) in ((0, 4), (0, -4), (4, 0), (-4, 0)):
        clear(b, x0, 1, z0, x0, 2, z0)
    windows(b, -4, -4, 4, 4, 3, 2, pane=PANE, h=1)
    windows(b, -4, -4, 4, 4, 7, 2, pane=PANE, h=2)
    fill(b, -3, 5, -3, 3, 5, 3, WOOD)
    # 전망 층
    fill(b, -5, 10, -5, 5, 10, 5, 'waxed_cut_copper')
    for y in range(11, 14):
        for x in range(-3, 4):
            for z in range(-3, 4):
                if x in (-3, 3) or z in (-3, 3):
                    b.set(x, y, z, PANE if (x, z) not in ((-3, -3), (3, -3), (-3, 3), (3, 3)) else 'waxed_copper_block')
    for x in range(-5, 6):
        for z in range(-5, 6):
            if x in (-5, 5) or z in (-5, 5):
                b.set(x, 11, z, CBARS)
    hip(b, -3, -3, 3, 3, 14, CU, corner='waxed_copper_block', over=1)
    gear(b, 0, 7, 5, 2)
    for y in range(18, 24):
        b.set(0, y, 0, 'waxed_copper_block' if y < 23 else 'waxed_chiseled_copper')
    b.set(0, 24, 0, rod())
    # 굴뚝 + 발전기(북동)
    stack(b, 10, -9, 2, 1, 18)
    for (cx, cz) in ((6, -11), (13, -5)):
        tank(b, cx, cz, 2, 1, 5)
    pipe(b, [(8, 4, -11), (8, 4, -9)], thick='waxed_copper_block')
    pipe(b, [(13, 3, -7), (12, 3, -7), (12, 3, -9)], thick='waxed_copper_block')
    pipe(b, [(7, 6, -9), (5, 6, -9), (5, 6, -5)])
    # 크레인(남동 부두 옆)
    for y in range(1, 13):
        b.set(5, y, 13, TRIM)
    for k in range(-3, 9):
        b.set(5, 13, 13 + k, log(DLOG, 'z'))
    for y in range(9, 13):
        b.set(5, y, 20, cchain())
    b.set(5, 8, 20, 'iron_block')
    # 착륙장(남서)
    for (x, z) in disk(-10, 9, 5):
        b.set(x, 1, z, 'waxed_cut_copper_slab[type=bottom,waterlogged=false]' if ((x + 10) ** 2 + (z - 9) ** 2) > 6 else 'waxed_copper_block')
    for (x, z) in ring(-10, 9, 5):
        if (x + z) % 3 == 0:
            b.set(x, 2, z, BULB)
    # 창고(북서)
    walls(b, -14, -10, -8, -5, 1, 5, BR, corner=TRIM)
    clear(b, -11, 1, -5, -11, 2, -5)
    gable(b, -14, -10, -8, -5, 6, ROOF, axis='x', over=1, gable_mat=BR)
    for (x, z, h) in [(-7, -3, 2), (-6, -3, 1), (-7, -2, 1), (-13, -3, 2)]:
        for y in range(1, 1 + h):
            b.set(x, y, z, b.rng.choice(['dark_oak_planks', 'spruce_planks', 'hay_block[axis=y]']))
    # 갑판 등 기둥
    for (x, z) in ((-12, 0), (12, 0), (0, 12), (0, -12), (9, 9), (-9, -9)):
        b.set(x, 1, z, 'polished_deepslate_wall'); b.set(x, 2, z, 'polished_deepslate_wall'); b.set(x, 3, z, clantern(False))
    b.connect()
    return b


DESIGNS = [
    ('sp_p1_powerplant', '스팀 1. 발전소(포니섬 가운데)', p1_power),
    ('sp_p2_trade', '스팀 2. 교역소(무역 거래소·세관) — 무역', p2_trade),
    ('sp_p3_shop_parts', '스팀 3. 기계 부품 가게 — 상점', p3_shop_parts),
    ('sp_p4_shop_tea', '스팀 4. 증기 찻집 — 상점', p4_shop_tea),
    ('sp_p5_lighthouse', '스팀 5. 등대', p5_lighthouse),
    ('sp_p6_mooring', '스팀 6. 비행선 계류탑', p6_mooring),
    ('sp_p7_clock', '스팀 7. 시계탑', p7_clock),
    ('sp_p8_foundry', '스팀 8. 주조 공방', p8_foundry),
    ('sp_p9_row', '스팀 9. 연립주택', p9_row),
    ('sp_p10_watertower', '스팀 10. 급수탑', p10_watertower),
    ('sp_p11_base', '스팀 11. 네 섬 가운데 부유 기지', p11_base),
]
