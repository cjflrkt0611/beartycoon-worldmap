"""사막마을 건축물: 오아시스 마을 15종 + 협곡 아치 밑 도적 캠프(천막형) 5종.

모티브: 겔드 사막 마을 느낌(사암 성벽 도시, 평지붕·둥근 지붕, 뾰족 아치, 알록달록한 천 차양, 야자나무와 오아시스 물),
설정집 사막 재질(사암·매끄러운 사암·깎은 사암, 악지 테라코타 띠). 앞 마을보다 조금 작게.
필수 5종: 교역소(무역)·천 가게·향신료 가게(상점)·화덕 요리장(가마솥)·대장간·연금술 공방.
캠프 5종: 두목 천막·천막 숙소·목책 관문·협곡 망루·약탈품 창고 — 도적 기지(검은·붉은 천, 짙은 나무 기둥).
좌표: +X 동, +Z 남(앞), y=-1 땅 윗면. 원점은 앞쪽 가운데 땅 위.
"""
import math
from kit2 import (Build, st, stairs, slab, log, lantern, chain, candle, name_of, FULL, fill, clear, walls, band, door,
                  opening, column, disk, ring, cylinder, M, win, banner, hang_sign, cook_spot, forge, smith_tools,
                  alchemy_table, barrels, crates, chimney)
import schemlib as _sl

SAND = {'smooth_sandstone': 5, 'sandstone': 2, 'cut_sandstone': 1}
TRIM = 'cut_sandstone'
CHIS = 'chiseled_sandstone'
SS = 'smooth_sandstone'          # 계단·반블록 재질
SWALL = 'sandstone_wall'
FLOORD = {'smooth_sandstone': 3, 'cut_sandstone': 1}
TERRA = {'orange_terracotta': 3, 'terracotta': 2, 'yellow_terracotta': 2, 'white_terracotta': 1}   # 악지 띠
GROUND = {'sand': 3, 'sandstone': 1}
CLOTH = ['red', 'orange', 'yellow', 'purple', 'cyan', 'magenta']
POLE = 'stripped_acacia_log'
DPOLE = 'dark_oak_log'
FENCE = 'acacia_fence'
WATER = st('water', level=0)
POT = 'decorated_pot[cracked=false,facing=south,waterlogged=false]'

_sl.COL.update({'smooth_sandstone': (222, 206, 160), 'cut_sandstone': (216, 200, 150), 'chiseled_sandstone': (210, 192, 140),
                'sandstone': (216, 202, 152), 'sandstone_wall': (216, 202, 152), 'orange_terracotta': (162, 84, 38),
                'terracotta': (152, 94, 68), 'yellow_terracotta': (186, 134, 36), 'cyan_terracotta': (86, 92, 92),
                'light_blue_terracotta': (114, 108, 138), 'purple_wool': (122, 42, 172), 'magenta_wool': (190, 70, 180),
                'stripped_acacia_log': (174, 92, 60), 'acacia_planks': (168, 90, 50), 'acacia_fence': (168, 90, 50),
                'jungle_log': (86, 68, 26), 'jungle_leaves': (50, 120, 30), 'dark_oak_log': (60, 46, 26),
                'dark_oak_fence': (66, 44, 26), 'black_wool': (30, 30, 34), 'lily_pad': (40, 120, 40), 'cactus': (80, 130, 50),
                'gold_block': (240, 200, 50), 'smooth_red_sandstone': (180, 98, 40), 'cut_red_sandstone': (180, 98, 40),
                'iron_bars': (120, 120, 120), 'red_carpet': (170, 40, 40), 'orange_carpet': (230, 120, 30),
                'purple_carpet': (122, 42, 172), 'cyan_carpet': (40, 140, 150), 'yellow_carpet': (240, 200, 60),
                'brown_wool': (114, 72, 40), 'white_wool': (234, 236, 236), 'mud_bricks': (140, 106, 80), 'packed_mud': (140, 106, 80)})


def done(b):
    b.connect()
    (x0, y0, z0), (x1, y1, z1) = b.bounds()
    b.shift(-(x0 + x1) // 2, -z1)
    return b


def ground(b, x0, z0, x1, z1, mat=GROUND):
    """땅 칸(y=-2 사암, y=-1 모래·사암)."""
    fill(b, x0, -2, z0, x1, -2, z1, 'sandstone')
    fill(b, x0, -1, z0, x1, -1, z1, mat)


def dbox(b, x0, z0, x1, z1, y0, h, roof=True, cren=True, band_y=None, floor=FLOORD):
    """사암 네모 집: 벽 + 윗단 깎은 사암 띠 + 평지붕 + 톱니 난간(성가퀴). 반환: 지붕 위 칸 높이."""
    walls(b, x0, z0, x1, z1, y0, y0 + h - 1, SAND, corner=TRIM)
    band(b, x0, z0, x1, z1, y0 + h - 1, TRIM)
    if band_y is not None:
        band(b, x0, z0, x1, z1, y0 + band_y, TERRA)
    fill(b, x0 + 1, y0 - 1, z0 + 1, x1 - 1, y0 - 1, z1 - 1, floor)
    if roof:
        fill(b, x0, y0 + h, z0, x1, y0 + h, z1, SS)
        if cren:
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    if (x in (x0, x1) or z in (z0, z1)):
                        b.set(x, y0 + h + 1, z, TRIM if (x + z) % 2 == 0 else slab(SS))
    return y0 + h + 1


def parch(b, x, y, z, face, w=3, h=4):
    """뾰족 아치 구멍(face 쪽 벽). w 홀수. 위 두 모서리 거꾸로 계단."""
    hw = w // 2
    for d in range(-hw, hw + 1):
        for dy in range(h):
            if face in ('south', 'north'):
                b.set(x + d, y + dy, z, None)
            else:
                b.set(x, y + dy, z + d, None)
    if w >= 3:
        if face in ('south', 'north'):
            b.set(x - hw, y + h - 1, z, stairs(SS, 'west', 'top')); b.set(x + hw, y + h - 1, z, stairs(SS, 'east', 'top'))
        else:
            b.set(x, y + h - 1, z - hw, stairs(SS, 'north', 'top')); b.set(x, y + h - 1, z + hw, stairs(SS, 'south', 'top'))
    if face in ('south', 'north'):
        b.set(x, y + h, z, CHIS)
    else:
        b.set(x, y + h, z, CHIS)


def slit(b, x, y, z, face, h=2):
    """좁은 세로 창(그늘 창): 판유리 대신 철창 + 위 깎은 사암."""
    for dy in range(h):
        b.set(x, y + dy, z, 'iron_bars' if face else 'glass_pane')


def windows(b, x0, z0, x1, z1, y, every=3, h=2):
    for x in range(x0 + 2, x1 - 1, every):
        for z in (z0, z1):
            if name_of(b.b.get((x, y, z), 'air')) in SAND:
                slit(b, x, y, z, True, h)
    for z in range(z0 + 2, z1 - 1, every):
        for x in (x0, x1):
            if name_of(b.b.get((x, y, z), 'air')) in SAND:
                slit(b, x, y, z, True, h)


def ddome(b, cx, cz, y, r, mat=TRIM, finial=True, solid_ring=True):
    """둥근 지붕(반구 껍질) + 꼭대기 장식(금 + 피뢰침). 반환: 꼭대기 높이."""
    m = M(b, mat)
    top = y
    for dy in range(r + 1):
        rr = math.sqrt(max(0.0, (r + 0.45) ** 2 - dy ** 2))
        inner = math.sqrt(max(0.0, (r - 0.6) ** 2 - dy ** 2))
        for (x, z) in disk(cx, cz, rr):
            d = math.hypot(x - cx, z - cz)
            if d >= inner - 0.5 or dy >= r - 1:
                b.set(x, y + dy, z, m())
        top = y + dy
    if finial:
        b.set(cx, top + 1, cz, 'gold_block')
        b.set(cx, top + 2, cz, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
        return top + 2
    return top


def awning(b, x0, x1, z, y, depth=3, colors=('red', 'yellow'), face='south', posts=True):
    """줄무늬 천 차양: 벽(z)에서 face 쪽으로 depth 칸, 바깥으로 갈수록 한 칸 낮게. 바깥 끝 기둥."""
    sgn = 1 if face == 'south' else -1
    for x in range(x0, x1 + 1):
        for d in range(1, depth + 1):
            yy = y - (1 if d > depth // 2 + 1 else 0)
            b.set(x, yy, z + sgn * d, f'{colors[(x // 1) % len(colors)]}_wool')
    if posts:
        yy = y - (1 if depth > depth // 2 + 1 else 0)
        for x in (x0, x1):
            for y2 in range(0, yy):
                if (x, y2, z + sgn * depth) not in b.b:
                    b.set(x, y2, z + sgn * depth, FENCE)


def awning_x(b, z0, z1, x, y, depth=3, colors=('red', 'yellow'), face='east'):
    sgn = 1 if face == 'east' else -1
    for z in range(z0, z1 + 1):
        for d in range(1, depth + 1):
            yy = y - (1 if d > depth // 2 + 1 else 0)
            b.set(x + sgn * d, yy, z, f'{colors[z % len(colors)]}_wool')
    yy = y - (1 if depth > depth // 2 + 1 else 0)
    for z in (z0, z1):
        for y2 in range(0, yy):
            if (x + sgn * depth, y2, z) not in b.b:
                b.set(x + sgn * depth, y2, z, FENCE)


def palm(b, x, z, h=8, lean=(1, 0), y0=0):
    """야자나무: 정글 통나무 줄기(위로 갈수록 기울어짐) + 네 갈래 처진 잎 + 코코넛(코코아 대신 갈색 양털 없이 잎만)."""
    cx, cz = x, z
    for i in range(h):
        if i > h // 2 and i % 3 == 0:
            cx += lean[0]; cz += lean[1]
        b.set(cx, y0 + i, cz, 'jungle_log[axis=y]')
    ty = y0 + h
    leaf = st('jungle_leaves', distance=1, persistent=True, waterlogged=False)
    b.set(cx, ty, cz, leaf)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        for k in range(1, 4 if dx and dz else 5):
            yy = ty - (1 if k >= 3 else 0) - (1 if k >= 4 else 0)
            b.set(cx + dx * k, yy, cz + dz * k, leaf)
            if k == 1:
                b.set(cx + dx, ty - 1, cz + dz, leaf) if not (dx and dz) else None


def pool(b, x0, z0, x1, z1, rim=TRIM, lilies=0, deep=1):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                b.set(x, -1, z, rim)
                b.set(x, 0, z, slab(SS))
            else:
                for d in range(deep):
                    b.set(x, -1 - d, z, WATER)
                b.set(x, -1 - deep, z, 'sandstone')
    for _ in range(lilies):
        x, z = b.rng.randint(x0 + 1, x1 - 1), b.rng.randint(z0 + 1, z1 - 1)
        b.set(x, 0, z, 'lily_pad')


def rug(b, x0, z0, x1, z1, y, colors=('red', 'orange')):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c = colors[0] if (x in (x0, x1) or z in (z0, z1)) else colors[(x + z) % len(colors)]
            if (x, y, z) not in b.b:
                b.set(x, y, z, f'{c}_carpet')


def bed(b, x, y, z, facing, color='red'):
    dx, dz = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}[facing]
    b.set(x, y, z, st(f'{color}_bed', facing=facing, occupied=False, part='foot'))
    b.set(x + dx, y, z + dz, st(f'{color}_bed', facing=facing, occupied=False, part='head'))


def tent(b, x0, z0, x1, z1, y0, h, colors=('white', 'brown'), pole=DPOLE, open_front=True, stripes='x'):
    """A자 천막: 용마루는 X축(동서), 단면은 남북. 천은 줄무늬 양털, 양 끝 기둥 + 용마루 장대."""
    cz = (z0 + z1) / 2
    hw = (z1 - z0) / 2
    for z in range(z0, z1 + 1):
        d = abs(z - cz)
        hh = round(h - d * (h - 1) / max(hw, 1))
        for x in range(x0, x1 + 1):
            col = colors[(x if stripes == 'x' else z) % len(colors)]
            b.set(x, y0 + hh - 1, z, f'{col}_wool')
            if z in (z0, z1):
                for yy in range(y0, y0 + hh - 1):
                    pass
    czi = int(round(cz))
    for x in (x0, x1):
        for yy in range(y0, y0 + h - 1):
            b.set(x, yy, czi, log(pole))
    # 뒤(서쪽) 끝 막기, 앞(동쪽) 열기
    for z in range(z0, z1 + 1):
        d = abs(z - cz)
        hh = round(h - d * (h - 1) / max(hw, 1))
        for yy in range(y0, y0 + hh - 1):
            if (x0, yy, z) not in b.b:
                b.set(x0, yy, z, f'{colors[0]}_wool')
            if not open_front and (x1, yy, z) not in b.b:
                b.set(x1, yy, z, f'{colors[0]}_wool')
    # 처진 옆자락 끝 말뚝
    for x in (x0, x1):
        for z in (z0 - 1, z1 + 1):
            b.set(x, y0, z, 'dark_oak_fence')


def palisade(b, x0, z0, x1, z1, h=4, gap=None):
    """목책(짙은 참나무 통나무 + 끝 뾰족 울타리). 축 따라 한 줄. gap=(a,b) 구간 비움."""
    n = max(abs(x1 - x0), abs(z1 - z0))
    for i in range(n + 1):
        x = x0 + (1 if x1 > x0 else -1 if x1 < x0 else 0) * i
        z = z0 + (1 if z1 > z0 else -1 if z1 < z0 else 0) * i
        if gap and gap[0] <= i <= gap[1]:
            continue
        hh = h + (i % 2)
        for y in range(0, hh):
            b.set(x, y, z, log(DPOLE))
        b.set(x, hh, z, 'dark_oak_fence')


def firepit(b, x, z, y=0):
    for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        b.set(x + dx, y - 1, z + dz, 'cobblestone')
        b.set(x + dx, y, z + dz, slab('cobblestone')) if abs(dx) + abs(dz) == 2 else None
    b.set(x, y - 1, z, 'cobblestone')
    b.set(x, y, z, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))


def flagpole(b, x, z, h, color='black', y0=0):
    for y in range(y0, y0 + h):
        b.set(x, y, z, 'dark_oak_fence')
    b.set(x, y0 + h, z, st(f'{color}_banner', rotation=0))


def cactus_pot(b, x, y, z):
    b.set(x, y, z, 'potted_cactus')


# =====================================================================
# 마을 1. 교역소 — 무역
# =====================================================================
def d1_trade(seed=1):
    """오아시스 교역소(작은 대상 숙소): 네모 담장 안 마당, 사방 회랑(아치) 위 차양, 남쪽 뾰족 아치 대문, 북동 모서리 둥근 지붕 탑.
    마당에 짐·저울·낙타 매는 줄, 회랑 안 계산대."""
    b = Build('사막 교역소', seed)
    W, L = 26, 24
    ground(b, 0, 0, W - 1, L - 1, FLOORD)
    x0, x1, z0, z1 = 1, W - 2, 1, L - 2
    walls(b, x0, z0, x1, z1, 0, 6, SAND, corner=TRIM)
    band(b, x0, z0, x1, z1, 6, TRIM)
    band(b, x0, z0, x1, z1, 2, TERRA)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                b.set(x, 7, z, TRIM if (x + z) % 2 == 0 else None)
    # 안쪽 회랑(둘레 4칸 폭, 지붕은 벽 높이 5에 평지붕)
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            ring_ = min(x - x0, x1 - x, z - z0, z1 - z)
            if ring_ <= 4:
                b.set(x, 5, z, SS)
            if ring_ == 4:
                if (x + z) % 3 == 0:
                    column(b, x, z, 0, 5, TRIM)
                else:
                    b.set(x, 4, z, stairs(SS, 'north', 'top') if z == z1 - 4 else stairs(SS, 'south', 'top') if z == z0 + 4 else stairs(SS, 'west', 'top') if x == x1 - 4 else stairs(SS, 'east', 'top'))
            if ring_ == 5:
                b.set(x, 5, z, slab(SS))
    # 대문
    parch(b, W // 2, 0, z1, 'south', 3, 5)
    banner(b, W // 2 - 2, 4, z1 + 1, 'south', 'red'); banner(b, W // 2 + 2, 4, z1 + 1, 'south', 'red')
    # 둥근 지붕 탑(북동)
    tx, tz = x1 - 2, z0 + 2
    walls(b, tx - 2, tz - 2, tx + 2, tz + 2, 6, 10, SAND, corner=TRIM)
    windows(b, tx - 2, tz - 2, tx + 2, tz + 2, 8, 2, 1)
    ddome(b, tx, tz, 11, 3, {'cyan_terracotta': 3, 'light_blue_terracotta': 1})
    # 계산대·짐
    for x in range(x0 + 2, x1 - 1):
        if x % 2 == 0:
            b.set(x, 0, z0 + 2, 'barrel[facing=up,open=false]')
        else:
            b.set(x, 0, z0 + 2, slab(SS, 'top')); b.set(x, 1, z0 + 2, POT)
    crates(b, x0 + 2, z1 - 4, 0, 5, ('barrel', 'hay_block', 'chest'))
    crates(b, x1 - 4, z1 - 4, 0, 5, ('barrel', 'hay_block', 'chest'))
    cx, cz = W // 2, L // 2
    b.set(cx, 0, cz, CHIS); b.set(cx, 1, cz, SWALL); b.set(cx, 2, cz, log(POLE, 'x'))
    for d in (-1, 1):
        b.set(cx + d, 2, cz, log(POLE, 'x')); b.set(cx + d, 1, cz, lantern(True))
    for z in range(z0 + 6, z1 - 5):
        b.set(x0 + 6, 0, z, FENCE if z % 3 else 'hay_block[axis=y]')
    awning(b, x0 + 6, x1 - 6, z0 + 5, 6, 2, ('orange', 'white'), posts=False)
    rug(b, cx - 3, cz + 2, cx + 3, cz + 4, 0, ('red', 'yellow'))
    return done(b)


# =====================================================================
# 2. 천 가게 — 상점
# =====================================================================
def d2_shop_fabric(seed=2):
    """천 가게: 2층 사암 집, 1층 앞을 아치 셋으로 틔우고 줄무늬 차양 + 천 두루마리(색 양털) 진열, 베틀, 옥상 천막 그늘."""
    b = Build('사막 천 가게', seed)
    W, L = 18, 16
    ground(b, 0, 0, W - 1, L - 1)
    x0, x1, z0, z1 = 2, W - 3, 2, L - 6
    top = dbox(b, x0, z0, x1, z1, 0, 9, band_y=4)
    fill(b, x0 + 1, 4, z0 + 1, x1 - 1, 4, z1 - 1, 'acacia_planks')
    for x in (x0 + 3, (x0 + x1) // 2, x1 - 3):
        parch(b, x, 0, z1, 'south', 3, 3)
    windows(b, x0, z0, x1, z1, 6, 3, 2)
    awning(b, x0, x1, z1, 4, 3, ('purple', 'yellow'))
    for x in range(x0 + 1, x1):   # 천 두루마리 진열
        for y in (0, 1):
            if (x + y) % 2 == 0:
                b.set(x, y, z0 + 1, f'{CLOTH[(x + y) % len(CLOTH)]}_wool')
        b.set(x, 0, z1 + 2, slab('acacia', 'top')) if x % 3 else None
        if x % 3 == 1:
            b.set(x, 1, z1 + 2, f'{CLOTH[x % len(CLOTH)]}_carpet') if (x, 0, z1 + 2) in b.b else None
    b.set(x0 + 1, 0, z0 + 3, 'loom[facing=east]'); b.set(x1 - 1, 0, z0 + 3, 'loom[facing=west]')
    for y in range(0, 5):
        b.set(x1 - 1, y, z1 - 1, st('ladder', facing='west', waterlogged=False))
    for y in range(5, 10):
        b.set(x1 - 1, y, z1 - 1, st('ladder', facing='west', waterlogged=False))
    b.set(x1 - 1, 9, z1 - 1, st('ladder', facing='west', waterlogged=False))
    bed(b, x0 + 1, 5, z0 + 1, 'south', 'purple')
    rug(b, x0 + 3, z0 + 2, x1 - 3, z1 - 2, 5, ('purple', 'yellow'))
    # 옥상 그늘 천막(기둥 넷 + 천)
    for (x, z) in ((x0 + 1, z0 + 1), (x1 - 1, z0 + 1), (x0 + 1, z1 - 1), (x1 - 1, z1 - 1)):
        column(b, x, z, top, 3, FENCE)
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            b.set(x, top + 3, z, f'{"purple" if (x + z) % 2 else "yellow"}_wool')
    b.set(x1 - 1, top - 1, z1 - 1, None)
    return done(b)


# =====================================================================
# 3. 향신료·과일 가게 — 상점
# =====================================================================
def d3_shop_spice(seed=3):
    """향신료·과일 가게: 둥근 지붕 작은 가게 + 옆 노점(차양). 단지(향신료)·통·수박·호박·열매 상자, 매단 간판."""
    b = Build('사막 향신료 가게', seed)
    W, L = 18, 16
    ground(b, 0, 0, W - 1, L - 1)
    x0, x1, z0, z1 = 2, 10, 2, 10
    dbox(b, x0, z0, x1, z1, 0, 6, roof=True, cren=False, band_y=1)
    ddome(b, (x0 + x1) // 2, (z0 + z1) // 2, 7, 3, {'orange_terracotta': 2, 'yellow_terracotta': 1})
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            b.set(x, 7, z, slab(SS) if x % 2 else TRIM)
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            b.set(x, 7, z, slab(SS) if z % 2 else TRIM)
    parch(b, (x0 + x1) // 2, 0, z1, 'south', 3, 4)
    windows(b, x0, z0, x1, z1, 2, 3, 2)
    for x in range(x0 + 1, x1):
        b.set(x, 0, z0 + 1, slab(SS, 'top'))
        b.set(x, 1, z0 + 1, POT if x % 2 else 'flower_pot')
        b.set(x, 2, z0 + 1, slab(SS, 'top')) if False else None
    barrels(b, [(x0 + 1, 0, z1 - 1), (x1 - 1, 0, z1 - 1), (x0 + 1, 0, z1 - 2)])
    hang_sign(b, x1, 3, (z0 + z1) // 2, 'east', 'acacia')
    # 옆 노점
    sx0, sx1 = x1 + 2, W - 2
    for x in range(sx0, sx1 + 1):
        b.set(x, 0, z0 + 3, slab('acacia', 'top'))
        b.set(x, 0, z0 + 6, slab('acacia', 'top'))
    for i, x in enumerate(range(sx0, sx1 + 1)):
        b.set(x, 1, z0 + 3, ['melon', 'pumpkin', 'barrel[facing=up,open=true]', 'hay_block[axis=y]'][i % 4])
        b.set(x, 1, z0 + 6, [POT, 'sweet_berry_bush[age=3]' if False else 'flower_pot', 'potted_cactus', POT][i % 4])
    for (x, z) in ((sx0, z0 + 1), (sx1, z0 + 1), (sx0, z0 + 8), (sx1, z0 + 8)):
        column(b, x, z, 0, 4, FENCE)
    for x in range(sx0, sx1 + 1):
        for z in range(z0 + 1, z0 + 9):
            b.set(x, 4, z, f'{"red" if z % 2 else "white"}_wool')
    awning(b, x0, x1, z1, 4, 3, ('orange', 'yellow'))
    return done(b)


# =====================================================================
# 4. 화덕 요리장 — 가마솥
# =====================================================================
def d4_kitchen(seed=4):
    """화덕 요리장: 담장 두른 마당 부엌. 천 그늘 아래 가마솥 셋(모닥불), 흙 화덕(둥근 테라코타 + 화로), 훈제기, 긴 상·방석."""
    b = Build('사막 화덕 요리장', seed)
    W, L = 20, 18
    ground(b, 0, 0, W - 1, L - 1, FLOORD)
    x0, x1, z0, z1 = 1, W - 2, 1, L - 2
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                for y in range(0, 3):
                    b.set(x, y, z, M(b, SAND)())
                b.set(x, 3, z, slab(SS))
    parch(b, W // 2, 0, z1, 'south', 3, 3)
    b.set(W // 2, 3, z1, CHIS)
    # 북쪽 부엌 칸(지붕 있음)
    dbox(b, x0, z0, x1, z0 + 5, 0, 5, cren=True)
    for x in range(x0 + 2, x1 - 1, 2):
        b.set(x, 0, z0 + 5, None); b.set(x, 1, z0 + 5, None); b.set(x, 2, z0 + 5, None)
    for i, x in enumerate((x0 + 3, x0 + 7, x0 + 11)):
        cook_spot(b, x, 0, z0 + 2)
        b.set(x, 0, z0 + 1, 'cut_sandstone'); b.set(x, 1, z0 + 1, 'cut_sandstone')
    b.set(x0 + 5, 0, z0 + 1, 'smoker[facing=south,lit=true]'); b.set(x0 + 9, 0, z0 + 1, 'barrel[facing=up,open=false]')
    chimney(b, x0 + 5, z0, 1, 7, 'sandstone')
    # 흙 화덕(남동)
    ox, oz = x1 - 3, z1 - 4
    for (x, z) in disk(ox, oz, 2):
        b.set(x, 0, z, 'terracotta'); b.set(x, 1, z, 'terracotta')
    for (x, z) in disk(ox, oz, 1):
        b.set(x, 2, z, 'orange_terracotta')
    b.set(ox, 3, oz, 'terracotta')
    b.set(ox, 0, oz + 2, 'furnace[facing=south,lit=true]')
    b.set(ox, 1, oz, 'magma_block') if False else None
    # 마당 그늘 천 + 긴 상
    for (x, z) in ((x0 + 2, z0 + 7), (x0 + 11, z0 + 7), (x0 + 2, z0 + 12), (x0 + 11, z0 + 12)):
        column(b, x, z, 0, 4, FENCE)
    for x in range(x0 + 2, x0 + 12):
        for z in range(z0 + 7, z0 + 13):
            b.set(x, 4, z, f'{"orange" if x % 2 else "white"}_wool')
    for x in range(x0 + 3, x0 + 11):
        b.set(x, 0, z0 + 9, slab('acacia', 'top'))
        b.set(x, 0, z0 + 8, 'red_carpet'); b.set(x, 0, z0 + 10, 'red_carpet')
        if x % 3 == 0:
            b.set(x, 1, z0 + 9, POT)
    return done(b)


# =====================================================================
# 5. 대장간 — 대장간
# =====================================================================
def d5_smithy(seed=5):
    """사막 대장간: 사암 반벽의 트인 작업장 + 천 그늘, 화덕·용광로·굴뚝(연기), 모루·숫돌·담금질 물통, 칼 걸이(울타리·철창)."""
    b = Build('사막 대장간', seed)
    W, L = 20, 16
    ground(b, 0, 0, W - 1, L - 1, FLOORD)
    x0, x1, z0, z1 = 1, 12, 1, L - 3
    dbox(b, x0, z0, x1, z1, 0, 5, band_y=1)
    for x in range(x0 + 1, x1):
        for y in range(0, 4):
            b.set(x, y, z1, None) if (x - x0) % 4 else None
    forge(b, x0 + 3, 0, z0 + 3, mat='cut_sandstone')
    b.set(x0 + 6, 0, z0 + 1, 'blast_furnace[facing=south,lit=true]')
    chimney(b, x0 + 3, z0 + 1, 2, 9, 'sandstone')
    smith_tools(b, x0 + 5, 0, z0 + 7, 'north')
    for z in range(z0 + 2, z1 - 1):   # 칼 걸이
        b.set(x1 - 1, 1, z, 'iron_bars'); b.set(x1 - 1, 2, z, 'iron_bars') if z % 2 else None
    b.set(x1 - 1, 0, z0 + 2, 'barrel[facing=up,open=false]')
    # 동쪽 천 그늘 작업 마당
    for (x, z) in ((x1 + 5, z0 + 1), (x1 + 5, z1)):
        column(b, x, z, 0, 4, FENCE)
    for x in range(x1 + 1, x1 + 6):
        for z in range(z0 + 1, z1 + 1):
            b.set(x, 4 - (1 if x >= x1 + 4 else 0), z, f'{"red" if z % 2 else "orange"}_wool')
    b.set(x1 + 3, 0, z0 + 4, st('anvil', facing='north')); b.set(x1 + 3, 0, z0 + 6, 'grindstone[face=floor,facing=north]')
    b.set(x1 + 2, 0, z1 - 1, 'water_cauldron[level=3]')
    crates(b, x1 + 2, z0 + 1, 0, 3, ('barrel', 'chest'))
    for x in range(x1 + 1, W - 1):
        b.set(x, 0, z1 + 1, 'iron_block' if x % 4 == 0 else None) if False else None
    return done(b)


# =====================================================================
# 6. 연금술 공방 — 연금술
# =====================================================================
def d6_alchemy(seed=6):
    """연금술 공방: 둥근 사암 탑(반지름 5, 3층) + 청록 둥근 지붕, 옆 증류실(유리 구멍 지붕). 양조대·가마솥·선인장 화분·자수정·책장."""
    b = Build('사막 연금술 공방', seed)
    W, L = 20, 18
    ground(b, 0, 0, W - 1, L - 1, FLOORD)
    cx, cz, R = 6, 8, 5
    for y in range(0, 15):
        cylinder(b, cx, cz, R, y, y, SAND if y % 5 != 4 else TERRA)
    for f in range(3):
        y = f * 5
        for (x, z) in disk(cx, cz, R - 1):
            b.set(x, y - 1, z, 'acacia_planks' if f else 'cut_sandstone')
        for (x, z) in ((cx + R, cz), (cx - R, cz), (cx, cz + R)):
            if not (f == 0 and z == cz + R):
                b.set(x, y + 1, z, 'glass_pane'); b.set(x, y + 2, z, 'glass_pane')
    parch(b, cx, 0, cz + R, 'south', 1, 3)
    b.set(cx, 0, cz + R, None)
    for y in range(0, 14):
        b.set(cx, y, cz - R + 1, st('ladder', facing='south', waterlogged=False))
    alchemy_table(b, cx - 2, 0, cz - 2, 4)
    b.set(cx + 3, 0, cz + 1, 'water_cauldron[level=3]'); b.set(cx - 3, 0, cz + 2, 'potted_cactus')
    for (x, z) in ring(cx, cz, R - 1):
        if abs(x - cx) > 1 or z > cz:
            b.set(x, 5, z, 'bookshelf')
    b.set(cx, 5, cz + 1, 'lectern[facing=south,has_book=true,powered=false]')
    b.set(cx + 2, 10, cz, 'amethyst_block'); b.set(cx + 2, 11, cz, 'amethyst_cluster[facing=up,waterlogged=false]')
    alchemy_table(b, cx - 2, 10, cz + 2, 3)
    for (x, z) in disk(cx, cz, R):
        b.set(x, 14, z, SS)
    ddome(b, cx, cz, 15, R - 1, {'cyan_terracotta': 3, 'light_blue_terracotta': 1})
    for (x, z) in ring(cx, cz, R):
        b.set(x, 15, z, TRIM if (x + z) % 2 else slab(SS))
    # 증류실(동쪽)
    X0, X1, Z0, Z1 = cx + R, W - 2, 4, 14
    dbox(b, X0, Z0, X1, Z1, 0, 5, band_y=1)
    for x in range(X0 + 2, X1 - 1, 2):
        for z in range(Z0 + 2, Z1 - 1, 3):
            b.set(x, 5, z, 'glass')
    parch(b, (X0 + X1) // 2 + 1, 0, Z1, 'south', 3, 3)
    for x in range(X0 + 2, X1 - 1):
        b.set(x, 0, Z0 + 1, 'brewing_stand[has_bottle_0=true,has_bottle_1=false,has_bottle_2=true]' if x % 2 else 'cauldron')
    b.set(X1 - 1, 0, Z0 + 3, 'lava_cauldron'); b.set(X1 - 1, 0, Z0 + 4, 'water_cauldron[level=2]')
    for z in range(Z0 + 2, Z1 - 1, 2):
        b.set(X0 + 1, 0, z, 'potted_cactus' if z % 4 else 'potted_dead_bush')
    return done(b)


# =====================================================================
# 7. 오아시스 물 정자
# =====================================================================
def d7_oasis(seed=7):
    """오아시스 물 정자: 네모 연못(수련), 가운데 섬 위 기둥 여덟 둥근 지붕 정자, 둘레 야자 여섯·물 긷는 계단."""
    b = Build('사막 오아시스 정자', seed)
    W = 25
    c = W // 2
    ground(b, 0, 0, W - 1, W - 1, {'sand': 3, 'grass_block[snowy=false]': 1})
    pool(b, 2, 2, W - 3, W - 3, lilies=10, deep=2)
    for (x, z) in disk(c, c, 4):     # 가운데 섬
        b.set(x, -1, z, 'cut_sandstone'); b.set(x, -2, z, 'sandstone'); b.set(x, -3, z, 'sandstone')
    for i in range(-1, 2):           # 다리(남쪽)
        for z in range(c + 4, W - 2):
            b.set(c + i, -1, z, 'acacia_planks')
            b.set(c + i, -2, z, 'acacia_planks')
    for z in range(c + 4, W - 2):
        b.set(c - 2, 0, z, FENCE); b.set(c + 2, 0, z, FENCE)
    for (x, z) in ring(c, c, 3):
        if (x - c) % 3 == 0 and (z - c) % 3 == 0:
            column(b, x, z, 0, 5, TRIM)
    for (x, z) in ((c - 3, c), (c + 3, c), (c, c - 3), (c, c + 3)):
        column(b, x, z, 0, 5, TRIM)
    for (x, z) in disk(c, c, 3):
        b.set(x, 5, z, SS)
    ddome(b, c, c, 6, 3, {'white_terracotta': 2, 'smooth_sandstone': 1})
    b.set(c, 0, c, CHIS); b.set(c, 1, c, 'water_cauldron[level=3]')
    rug(b, c - 2, c - 2, c + 2, c + 2, 0, ('cyan', 'yellow'))
    for (x, z, ln) in ((1, 1, (1, 1)), (W - 2, 1, (-1, 1)), (1, W - 2, (1, -1)), (W - 2, W - 2, (-1, -1)), (1, c - 4, (1, 0)), (W - 2, c + 4, (-1, 0))):
        palm(b, x, z, 9, ln)
    return done(b)


# =====================================================================
# 8. 둥근 지붕 집
# =====================================================================
def d8_house_dome(seed=8):
    """둥근 지붕 집: 사암 네모 몸채 + 둥근 지붕, 앞 낮은 담 마당(물 항아리·화분), 옆 계단으로 오르는 옥상 모퉁이."""
    b = Build('사막 둥근 지붕 집', seed)
    W, L = 15, 17
    ground(b, 0, 0, W - 1, L - 1)
    x0, x1, z0, z1 = 2, W - 3, 1, 10
    dbox(b, x0, z0, x1, z1, 0, 6, cren=False, band_y=3)
    ddome(b, (x0 + x1) // 2, (z0 + z1) // 2, 7, 4, {'smooth_sandstone': 3, 'white_terracotta': 1})
    parch(b, (x0 + x1) // 2, 0, z1, 'south', 1, 3)
    b.set((x0 + x1) // 2, 0, z1, st('acacia_door', facing='south', half='lower', hinge='left', open=False, powered=False))
    b.set((x0 + x1) // 2, 1, z1, st('acacia_door', facing='south', half='upper', hinge='left', open=False, powered=False))
    windows(b, x0, z0, x1, z1, 1, 3, 2)
    bed(b, x0 + 1, 0, z0 + 1, 'south', 'orange'); b.set(x0 + 2, 0, z0 + 1, 'barrel[facing=up,open=false]')
    b.set(x1 - 1, 0, z0 + 1, 'furnace[facing=south,lit=false]'); b.set(x1 - 2, 0, z0 + 1, 'crafting_table')
    rug(b, x0 + 2, z0 + 3, x1 - 2, z1 - 2, 0, ('orange', 'red'))
    for x in range(x0 - 1, x1 + 2):    # 앞마당 낮은 담
        b.set(x, 0, L - 1, SWALL) if abs(x - (x0 + x1) // 2) > 1 else None
    for z in range(z1 + 1, L):
        b.set(x0 - 1, 0, z, SWALL); b.set(x1 + 1, 0, z, SWALL)
    b.set(x0 + 1, 0, z1 + 2, POT); b.set(x0 + 2, 0, z1 + 2, 'water_cauldron[level=3]'); b.set(x1 - 1, 0, z1 + 2, 'potted_cactus')
    for i in range(6):                 # 옆 계단(동쪽 벽 따라 옥상)
        b.set(x1 + 1, i, z0 + 2 + i, stairs(SS, 'south'))
        for y in range(0, i):
            b.set(x1 + 1, y, z0 + 2 + i, M(b, SAND)())
    return done(b)


# =====================================================================
# 9. 안뜰 집
# =====================================================================
def d9_house_court(seed=9):
    """안뜰 집: ㄷ자 2층 몸채가 작은 안뜰(야자 한 그루·작은 물확)을 둘러쌈. 2층 나무 덧창 발코니, 옥상 그늘 천."""
    b = Build('사막 안뜰 집', seed)
    W, L = 19, 19
    ground(b, 0, 0, W - 1, L - 1, FLOORD)
    x0, x1, z0, z1 = 1, W - 2, 1, L - 2
    walls(b, x0, z0, x1, z1, 0, 3, SAND, corner=TRIM)
    band(b, x0, z0, x1, z1, 3, TRIM)
    # 북·동·서 날개(2층)
    for (a0, b0, a1, b1) in ((x0, z0, x1, z0 + 6), (x0, z0, x0 + 5, z1), (x1 - 5, z0, x1, z1)):
        dbox(b, a0, b0, a1, b1, 0, 8, band_y=4)
        fill(b, a0 + 1, 3, b0 + 1, a1 - 1, 3, b1 - 1, 'acacia_planks')
    # 안뜰 비우기(날개 안쪽 벽은 남김)
    for x in range(x0 + 6, x1 - 5):
        for z in range(z0 + 7, z1):
            for y in range(0, 9):
                b.set(x, y, z, None)
            b.set(x, -1, z, 'cut_sandstone')
    for x in range(x0 + 6, x1 - 5):
        for y in range(0, 4):
            b.set(x, y, z1, M(b, SAND)())
        b.set(x, 4, z1, slab(SS))
    parch(b, W // 2, 0, z1, 'south', 1, 3)
    for (x, z, f) in ((x0 + 5, z0 + 10, 'east'), (x1 - 5, z0 + 10, 'west'), (W // 2, z0 + 6, 'south')):
        parch(b, x, 0, z, f, 1, 3)
    palm(b, W // 2 + 1, z0 + 10, 9, (0, 1))
    b.set(W // 2 - 2, 0, z1 - 3, CHIS); b.set(W // 2 - 2, 1, z1 - 3, 'water_cauldron[level=3]')
    for x in range(x0 + 6, x1 - 5):
        b.set(x, 0, z0 + 7, 'potted_cactus' if x % 2 else POT)
    windows(b, x0, z0, x1, z1, 5, 4, 2)
    for z in range(z0 + 8, z1 - 1, 3):   # 안뜰 쪽 2층 덧창
        for x, face in ((x0 + 5, 'east'), (x1 - 5, 'west')):
            b.set(x, 5, z, 'glass_pane'); b.set(x, 6, z, 'glass_pane')
            win(b, x, 5, z, face, h=2, shutter='acacia')
    bed(b, x0 + 1, 4, z0 + 1, 'south', 'cyan'); bed(b, x1 - 1, 4, z0 + 1, 'south', 'magenta')
    for y in range(0, 9):
        b.set(x0 + 1, y, z1 - 1, st('ladder', facing='north', waterlogged=False))
    for (x, z) in ((x0 + 2, z0 + 2), (x0 + 6, z0 + 2), (x0 + 2, z0 + 5), (x0 + 6, z0 + 5)):
        column(b, x, z, 9, 3, FENCE)
    for x in range(x0 + 2, x0 + 7):
        for z in range(z0 + 2, z0 + 6):
            b.set(x, 12, z, f'{"cyan" if (x + z) % 2 else "white"}_wool')
    return done(b)


# =====================================================================
# 10. 목욕탕
# =====================================================================
def d10_bath(seed=10):
    """목욕탕: 사암 몸채 위 작은 둥근 지붕 셋(꼭대기 유리 빛구멍), 안에 물탕 둘(청록 테라코타 모자이크 바닥), 김(모닥불 굴뚝)."""
    b = Build('사막 목욕탕', seed)
    W, L = 22, 16
    ground(b, 0, 0, W - 1, L - 1, FLOORD)
    x0, x1, z0, z1 = 1, W - 2, 1, L - 2
    dbox(b, x0, z0, x1, z1, 0, 6, cren=False, band_y=1)
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            b.set(x, -1, z, 'cyan_terracotta' if (x + z) % 2 else 'white_terracotta')
    for (px0, px1) in ((x0 + 2, x0 + 8), (x1 - 8, x1 - 2)):
        for x in range(px0, px1 + 1):
            for z in range(z0 + 2, z1 - 2):
                b.set(x, -1, z, WATER if px0 < x < px1 and z0 + 2 < z < z1 - 3 else 'cut_sandstone')
                if px0 < x < px1 and z0 + 2 < z < z1 - 3:
                    b.set(x, -2, z, 'sandstone')
    for i, dx in enumerate((x0 + 5, (x0 + x1) // 2, x1 - 5)):
        ddome(b, dx, (z0 + z1) // 2, 6, 3, {'smooth_sandstone': 2, 'white_terracotta': 1}, finial=False)
        b.set(dx, 9, (z0 + z1) // 2, 'glass')
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            b.set(x, 6, z, slab(SS))
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            b.set(x, 6, z, slab(SS))
    parch(b, (x0 + x1) // 2, 0, z1, 'south', 3, 4)
    windows(b, x0, z0, x1, z1, 2, 4, 1)
    chimney(b, x1 - 1, z0 + 1, 0, 9, 'sandstone')
    for x in range(x0 + 2, x1 - 1, 3):
        b.set(x, 0, z0 + 1, stairs('acacia', 'north'))
    return done(b)


# =====================================================================
# 11. 바람탑 집
# =====================================================================
def d11_windcatcher(seed=11):
    """바람탑 집(바드기르): 2층 사암 집 위로 높은 네모 바람 잡는 탑(사방 세로 틈, 위 톱니), 옥상 테라스."""
    b = Build('사막 바람탑 집', seed)
    W, L = 15, 15
    ground(b, 0, 0, W - 1, L - 1)
    x0, x1, z0, z1 = 1, W - 2, 1, L - 2
    top = dbox(b, x0, z0, x1, z1, 0, 8, band_y=4)
    fill(b, x0 + 1, 4, z0 + 1, x1 - 1, 4, z1 - 1, 'acacia_planks')
    parch(b, (x0 + x1) // 2, 0, z1, 'south', 1, 3)
    windows(b, x0, z0, x1, z1, 1, 4, 2); windows(b, x0, z0, x1, z1, 5, 4, 2)
    tx0, tz0 = x0 + 1, z0 + 1
    for y in range(top - 1, top + 9):
        walls(b, tx0, tz0, tx0 + 4, tz0 + 4, y, y, SAND, corner=TRIM)
    for y in range(top + 4, top + 8):    # 세로 틈
        for d in (1, 3):
            b.set(tx0 + d, y, tz0, None); b.set(tx0 + d, y, tz0 + 4, None)
            b.set(tx0, y, tz0 + d, None); b.set(tx0 + 4, y, tz0 + d, None)
    fill(b, tx0, top + 9, tz0, tx0 + 4, top + 9, tz0 + 4, SS)
    for (x, z) in ((tx0, tz0), (tx0 + 4, tz0), (tx0, tz0 + 4), (tx0 + 4, tz0 + 4), (tx0 + 2, tz0), (tx0 + 2, tz0 + 4), (tx0, tz0 + 2), (tx0 + 4, tz0 + 2)):
        b.set(x, top + 10, z, TRIM)
    for y in range(0, top):
        b.set(x1 - 1, y, z1 - 1, st('ladder', facing='west', waterlogged=False))
    for (x, z) in ((x1 - 1, z1 - 4), (x1 - 4, z1 - 1)):
        column(b, x, z, top, 3, FENCE)
    for x in range(x1 - 4, x1):
        for z in range(z1 - 4, z1):
            b.set(x, top + 3, z, f'{"yellow" if (x + z) % 2 else "orange"}_wool') if not (x == x1 - 1 and z == z1 - 1) else None
    b.set(x1 - 1, top + 3, z1 - 4, 'yellow_wool'); b.set(x1 - 4, top + 3, z1 - 1, 'orange_wool')
    bed(b, x0 + 1, 5, z1 - 3, 'east', 'yellow')
    return done(b)


# =====================================================================
# 12. 여관
# =====================================================================
def d12_inn(seed=12):
    """대상 여관: 2층 사암 몸채, 1층 식당(긴 상·통), 2층 방 넷(침대), 남쪽 2층 나무 발코니 + 차양, 옥상 천 그늘, 낙타 매는 기둥."""
    b = Build('사막 여관', seed)
    W, L = 24, 18
    ground(b, 0, 0, W - 1, L - 1)
    x0, x1, z0, z1 = 1, W - 2, 1, L - 6
    top = dbox(b, x0, z0, x1, z1, 0, 9, band_y=4)
    fill(b, x0 + 1, 4, z0 + 1, x1 - 1, 4, z1 - 1, 'acacia_planks')
    parch(b, (x0 + x1) // 2, 0, z1, 'south', 3, 4)
    windows(b, x0, z0, x1, z1, 1, 4, 2)
    for x in range(x0 + 3, x1 - 2):
        b.set(x, 0, z0 + 4, slab('acacia', 'top'))
        if x % 3 == 0:
            b.set(x, 1, z0 + 4, POT)
    barrels(b, [(x0 + 1, 0, z0 + 1), (x0 + 2, 0, z0 + 1), (x0 + 1, 1, z0 + 1), (x1 - 1, 0, z0 + 1)])
    for xm in range(x0 + 5, x1, 5):   # 2층 방
        for z in range(z0 + 1, z0 + 6):
            for y in range(5, 8):
                b.set(xm, y, z, 'acacia_planks')
        b.set(xm, 5, z0 + 5, None); b.set(xm, 6, z0 + 5, None)
    for xb in range(x0 + 2, x1 - 2, 5):
        bed(b, xb, 5, z0 + 1, 'south', CLOTH[xb % len(CLOTH)])
    for x in range(x0 + 1, x1):       # 발코니
        b.set(x, 4, z1 + 1, slab('acacia', 'top')); b.set(x, 4, z1 + 2, slab('acacia', 'top'))
        b.set(x, 5, z1 + 2, FENCE)
    for x in range(x0 + 1, x1, 4):
        b.set(x, 3, z1 + 2, FENCE); b.set(x, 2, z1 + 2, FENCE); b.set(x, 1, z1 + 2, FENCE); b.set(x, 0, z1 + 2, FENCE)
        parch(b, x + 2, 5, z1, 'south', 1, 2)
    awning(b, x0 + 1, x1 - 1, z1, 9, 2, ('cyan', 'white'), posts=False)
    for y in range(0, top):
        b.set(x1 - 1, y, z1 - 1, st('ladder', facing='west', waterlogged=False))
    for z in range(z1 + 4, L):
        pass
    for x in (x0 + 3, x1 - 3):
        b.set(x, 0, L - 1, FENCE); b.set(x, 1, L - 1, FENCE); b.set(x + 1, 0, L - 1, 'hay_block[axis=y]')
    hang_sign(b, x0, 3, (z0 + z1) // 2, 'west', 'acacia')
    return done(b)


# =====================================================================
# 13. 야자 정원 쉼터
# =====================================================================
def d13_garden(seed=13):
    """야자 정원: 네 칸 화단(풀·꽃·선인장) 사이 십자 물길, 가운데 작은 분수, 한쪽 천 그늘 퍼걸러와 걸상, 야자 넷."""
    b = Build('사막 야자 정원', seed)
    W = 21
    c = W // 2
    ground(b, 0, 0, W - 1, W - 1, FLOORD)
    for x in range(1, W - 1):
        for z in range(1, W - 1):
            if abs(x - c) <= 0 or abs(z - c) <= 0:
                b.set(x, -1, z, WATER); b.set(x, -2, z, 'sandstone')
            elif abs(x - c) == 1 or abs(z - c) == 1:
                b.set(x, -1, z, 'cut_sandstone')
            else:
                b.set(x, -1, z, 'grass_block[snowy=false]')
                if (x * 7 + z * 3) % 5 == 0:
                    b.set(x, 0, z, b.rng.choice(['dandelion', 'poppy', 'short_grass', 'orange_tulip', 'dead_bush']))
    for x in range(0, W):
        for z in (0, W - 1):
            b.set(x, -1, z, 'cut_sandstone'); b.set(x, 0, z, slab(SS))
    for z in range(0, W):
        for x in (0, W - 1):
            b.set(x, -1, z, 'cut_sandstone'); b.set(x, 0, z, slab(SS))
    for (x, z) in disk(c, c, 1):
        b.set(x, -1, z, 'cut_sandstone')
    b.set(c, 0, c, CHIS); b.set(c, 1, c, SWALL); b.set(c, 2, c, 'water_cauldron[level=3]')
    for (x, z) in ((4, 4), (W - 5, 4), (4, W - 5), (W - 5, W - 5)):
        palm(b, x, z, 8, (1 if x < c else -1, 0))
    # 퍼걸러(북쪽 가장자리)
    for x in range(3, W - 3, 4):
        column(b, x, 1, 0, 4, POLE)
    for x in range(2, W - 2):
        b.set(x, 4, 1, log(POLE, 'x'))
        b.set(x, 4, 2, f'{"magenta" if x % 2 else "white"}_wool'); b.set(x, 4, 0, f'{"magenta" if x % 2 else "white"}_wool')
    for x in range(4, W - 4, 2):
        b.set(x, 0, 2, stairs('acacia', 'north'))
    for x in (3, W - 4):
        b.set(x, 0, W - 3, 'potted_cactus') if False else None
    return done(b)


# =====================================================================
# 14. 마을 문
# =====================================================================
def d14_gate(seed=14):
    """마을 문: 둥근 탑 둘 사이 높은 뾰족 아치 문, 위 성가퀴 통로, 탑 꼭대기 천 덮개·깃발, 문 양옆 횃불."""
    b = Build('사막 마을 문', seed)
    W, L = 25, 11
    ground(b, 0, 0, W - 1, L - 1, FLOORD)
    c = W // 2
    for x in range(4, W - 4):        # 문 벽
        for z in range(3, 8):
            for y in range(0, 10):
                b.set(x, y, z, M(b, SAND)())
    band(b, 4, 3, W - 5, 7, 9, TRIM)
    for x in range(4, W - 4):
        for z in (3, 7):
            b.set(x, 10, z, TRIM if x % 2 else None)
        b.set(x, 3, 3, M(b, TERRA)()); b.set(x, 3, 7, M(b, TERRA)())
    for z in range(3, 8):            # 통로
        for d in range(-2, 3):
            for y in range(0, 6):
                b.set(c + d, y, z, None)
        b.set(c - 2, 5, z, stairs(SS, 'west', 'top')); b.set(c + 2, 5, z, stairs(SS, 'east', 'top'))
        b.set(c - 1, 6, z, stairs(SS, 'west', 'top')); b.set(c + 1, 6, z, stairs(SS, 'east', 'top'))
        b.set(c - 2, 4, z, None); b.set(c + 2, 4, z, None)
        b.set(c - 2, 5, z, stairs(SS, 'west', 'top')); b.set(c + 2, 5, z, stairs(SS, 'east', 'top'))
    b.set(c, 7, 7, CHIS); b.set(c, 7, 3, CHIS)
    for tx in (3, W - 4):            # 둥근 탑
        for y in range(0, 14):
            cylinder(b, tx, 5, 3, y, y, SAND if y % 6 != 5 else TERRA)
        for (x, z) in disk(tx, 5, 3):
            b.set(x, 14, z, SS)
        for (x, z) in ring(tx, 5, 3):
            b.set(x, 15, z, TRIM if (x + z) % 2 else None)
        for (x, z) in ((tx, 2), (tx, 8)):
            b.set(x, 9, z, 'iron_bars'); b.set(x, 10, z, 'iron_bars')
        for (x, z) in ((tx - 2, 3), (tx + 2, 3), (tx - 2, 7), (tx + 2, 7)):
            column(b, x, z, 15, 3, FENCE)
        for x in range(tx - 2, tx + 3):
            for z in range(3, 8):
                b.set(x, 18, z, f'{"red" if (x + z) % 2 else "yellow"}_wool')
        b.set(tx, 19, 5, 'dark_oak_fence'); b.set(tx, 20, 5, st('red_banner', rotation=0))
    for x in (c - 3, c + 3):
        b.set(x, 4, 8, st('wall_torch', facing='south')) if False else b.set(x, 3, 8, st('red_wall_banner', facing='south'))
        b.set(x, 7, 8, st('lantern', hanging=False, waterlogged=False)) if False else None
    for x in (c - 3, c + 3):
        b.set(x, 0, 9, CHIS); b.set(x, 1, 9, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
    return done(b)


# =====================================================================
# 15. 사막 사당
# =====================================================================
def d15_shrine(seed=15):
    """사막 사당: 세 단 기단 위 기둥 열둘 + 둥근 지붕(금빛 테 + 청록), 가운데 금 제단·초, 앞 돌 화로 한 쌍."""
    b = Build('사막 사당', seed)
    W = 17
    c = W // 2
    ground(b, 0, 0, W - 1, W - 1, FLOORD)
    for i in range(3):
        hw = c - 1 - i
        fill(b, c - hw, i - 1, c - hw, c + hw, i - 1, c + hw, 'cut_sandstone' if i < 2 else SS)
        for w in range(-1, 2):
            b.set(c + w, i - 1, c + hw + 1, stairs(SS, 'north')) if i else None
    for w in range(-1, 2):
        b.set(c + w, -1, c + c, stairs(SS, 'north')) if False else None
    y0 = 2
    for (x, z) in ring(c, c, 5):
        if (x + z) % 2 == 0 and abs(x - c) + abs(z - c) >= 5:
            column(b, x, z, y0, 6, TRIM, base=CHIS, cap=CHIS)
    for (x, z) in disk(c, c, 5):
        b.set(x, y0 + 6, z, SS)
    for (x, z) in ring(c, c, 6):
        b.set(x, y0 + 6, z, 'gold_block' if (x + z) % 3 == 0 else slab(SS, 'top'))
    ddome(b, c, c, y0 + 7, 4, {'cyan_terracotta': 3, 'light_blue_terracotta': 1})
    b.set(c, y0, c, 'gold_block'); b.set(c, y0 + 1, c, st('yellow_candle', candles=4, lit=True, waterlogged=False))
    for (x, z) in ((c - 1, c), (c + 1, c)):
        b.set(x, y0, z, st('orange_candle', candles=2, lit=True, waterlogged=False))
    rug(b, c - 2, c + 2, c + 2, c + 3, y0, ('red', 'yellow'))
    for x in (c - 5, c + 5):
        b.set(x, 0, W - 1, CHIS); b.set(x, 1, W - 1, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
    return done(b)


# =====================================================================
# 캠프 1. 두목 천막
# =====================================================================
def c1_chief_tent(seed=21):
    """두목 천막: 큰 A자 천막(검정·붉은 줄무늬, 길이 18), 안에 깔개·궤짝·두목 자리(계단 의자 + 깃발), 앞 화톳불·무기 걸이·해골 깃발대."""
    b = Build('도적 두목 천막', seed)
    W, L = 24, 18
    ground(b, 0, 0, W - 1, L - 1, {'sand': 3, 'coarse_dirt': 1})
    tent(b, 2, 3, 19, 13, 0, 8, ('black', 'red'), open_front=True)
    rug(b, 4, 5, 17, 11, 0, ('red', 'orange'))
    b.set(4, 0, 8, stairs('dark_oak', 'east')); b.set(4, 1, 8, None)
    b.set(3, 1, 8, st('red_wall_banner', facing='east')) if (2, 1, 8) in b.b else None
    for z in (6, 10):
        b.set(4, 0, z, st('chest', facing='east', type='single', waterlogged=False))
    b.set(5, 0, 6, 'gold_block'); b.set(5, 0, 10, 'barrel[facing=up,open=true]')
    for x in range(8, 17, 4):
        b.set(x, 6, 8, lantern(True))
    firepit(b, W - 2, 8)
    for z in (5, 11):                # 무기 걸이
        for x in range(20, 23):
            b.set(x, 0, z, 'dark_oak_fence'); b.set(x, 1, z, 'iron_bars' if x % 2 else 'dark_oak_fence')
    flagpole(b, W - 2, 2, 7, 'black'); flagpole(b, W - 2, L - 3, 7, 'red')
    return done(b)


# =====================================================================
# 캠프 2. 천막 숙소
# =====================================================================
def c2_tent_row(seed=22):
    """천막 숙소: 작은 천막 셋(흰·갈색, 잠자리 깔개), 가운데 화톳불과 통나무 걸상, 빨래 줄 천."""
    b = Build('도적 천막 숙소', seed)
    W, L = 26, 14
    ground(b, 0, 0, W - 1, L - 1, {'sand': 3, 'coarse_dirt': 1})
    for i, x0 in enumerate((1, 9, 17)):
        tent(b, x0, 2, x0 + 6, 7, 0, 5, (('white', 'brown'), ('brown', 'white'), ('white', 'orange'))[i])
        bed(b, x0 + 2, 0, 3, 'south', 'brown'); bed(b, x0 + 4, 0, 5, 'north', 'white')
        b.set(x0 + 1, 0, 6, 'barrel[facing=up,open=false]')
    firepit(b, W // 2, 10)
    for x in (W // 2 - 3, W // 2 + 3):
        b.set(x, 0, 10, log('stripped_spruce_log', 'z'))
    b.set(W // 2, 0, 12, log('stripped_spruce_log', 'x')); b.set(W // 2 + 1, 0, 12, log('stripped_spruce_log', 'x'))
    for x in (1, W - 2):
        for y in range(0, 4):
            b.set(x, y, 11, 'dark_oak_fence')
    for x in range(2, W - 2):
        b.set(x, 3, 11, 'tripwire[attached=false,disarmed=false,east=true,north=false,powered=false,south=false,west=true]' if False else
              (f'{CLOTH[x % len(CLOTH)]}_wool' if x % 3 == 0 else 'iron_chain[axis=x,waterlogged=false]'))
    return done(b)


# =====================================================================
# 캠프 3. 목책 관문
# =====================================================================
def c3_palisade_gate(seed=23):
    """목책 관문: 뾰족 통나무 목책 + 가운데 나무 문틀(두 문루 망대, 사다리), 해골 대신 검은 깃발, 앞 바리케이드(울타리 엇갈림)."""
    b = Build('도적 목책 관문', seed)
    W, L = 27, 11
    ground(b, 0, 0, W - 1, L - 1, {'sand': 3, 'coarse_dirt': 1})
    c = W // 2
    palisade(b, 0, 5, W - 1, 5, 4, gap=(c - 2, c + 2))
    for gx in (c - 3, c + 3):        # 문루 망대
        for (x, z) in ((gx - 1, 4), (gx + 1, 4), (gx - 1, 6), (gx + 1, 6)):
            column(b, x, z, 0, 8, log(DPOLE))
        for x in range(gx - 1, gx + 2):
            for z in range(4, 7):
                b.set(x, 7, z, 'dark_oak_planks')
                if x in (gx - 1, gx + 1) or z in (4, 6):
                    b.set(x, 8, z, 'dark_oak_fence')
        for y in range(0, 8):
            b.set(gx, y, 7, st('ladder', facing='south', waterlogged=False)) if False else None
        for z in range(4, 7):
            for x in range(gx - 1, gx + 2):
                b.set(x, 11, z, f'{"black" if (x + z) % 2 else "red"}_wool')
        for (x, z) in ((gx - 1, 4), (gx + 1, 6)):
            b.set(x, 9, z, 'dark_oak_fence'); b.set(x, 10, z, 'dark_oak_fence')
        b.set(gx + 1, 9, 4, 'dark_oak_fence'); b.set(gx + 1, 10, 4, 'dark_oak_fence')
        b.set(gx - 1, 9, 6, 'dark_oak_fence'); b.set(gx - 1, 10, 6, 'dark_oak_fence')
    for gx in (c - 3, c + 3):        # 사다리(목책 북면, 망대 바닥까지)
        for y in range(0, 8):
            b.set(gx, y, 5, log(DPOLE) if y < 7 else 'dark_oak_planks')
            b.set(gx, y, 4, st('ladder', facing='north', waterlogged=False))
    for z in (4, 6):
        b.set(c - 3, 0, z, log(DPOLE)) if False else None
    for x in range(c - 2, c + 3):    # 문 위 들보
        b.set(x, 6, 5, log(DPOLE, 'x'))
    b.set(c, 5, 6, st('black_wall_banner', facing='south'))
    for i, x in enumerate(range(c - 6, c + 7, 3)):   # 바리케이드
        b.set(x, 0, 9, 'dark_oak_fence'); b.set(x + 1, 0, 8, 'dark_oak_fence'); b.set(x, 1, 9, 'dark_oak_fence')
    flagpole(b, 1, 6, 6, 'black'); flagpole(b, W - 2, 6, 6, 'black')
    return done(b)


# =====================================================================
# 캠프 4. 협곡 망루
# =====================================================================
def c4_lookout(seed=24):
    """협곡 망루: 짙은 통나무 네 기둥 + 엇갈림 버팀, 꼭대기 망대(난간·천 지붕·종·등), 사다리, 아래 짐 더미."""
    b = Build('도적 협곡 망루', seed)
    W = 13
    ground(b, 0, 0, W - 1, W - 1, {'sand': 3, 'coarse_dirt': 1})
    lo, hi = 3, 9
    H = 16
    for (x, z) in ((lo, lo), (hi, lo), (lo, hi), (hi, hi)):
        column(b, x, z, 0, H, log(DPOLE))
    for y in range(3, H, 4):          # 가로 띠
        for x in range(lo, hi + 1):
            b.set(x, y, lo, log(DPOLE, 'x')); b.set(x, y, hi, log(DPOLE, 'x'))
        for z in range(lo, hi + 1):
            b.set(lo, y, z, log(DPOLE, 'z')); b.set(hi, y, z, log(DPOLE, 'z'))
    for k in range(1, hi - lo):       # 엇갈림 버팀(남·북, 대각선)
        for z in (lo, hi):
            b.set(lo + k, 3 + k, z, 'dark_oak_fence')
    for x in range(lo - 1, hi + 2):
        for z in range(lo - 1, hi + 2):
            b.set(x, H, z, 'dark_oak_planks')
            if x in (lo - 1, hi + 1) or z in (lo - 1, hi + 1):
                b.set(x, H + 1, z, 'dark_oak_fence')
    for (x, z) in ((lo, lo), (hi, lo), (lo, hi), (hi, hi)):
        column(b, x, z, H + 1, 3, 'dark_oak_fence')
    for x in range(lo - 1, hi + 2):
        for z in range(lo - 1, hi + 2):
            b.set(x, H + 4 if lo <= x <= hi and lo <= z <= hi else H + 3, z, f'{"black" if (x // 2) % 2 else "red"}_wool')
    b.set(6, H + 3, 6, 'bell[attachment=ceiling,facing=north,powered=false]')
    b.set(4, H + 3, 4, lantern(True)) if False else None
    for y in range(0, H + 1):
        b.set(6, y, lo - 1, st('ladder', facing='north', waterlogged=False))
    for y in range(0, H + 1):
        b.set(6, y, lo, log(DPOLE, 'x') if y in (3, 7, 11, 15) else 'dark_oak_planks')
    b.set(6, H, lo - 1, st('ladder', facing='north', waterlogged=False))
    crates(b, lo + 1, lo + 1, 0, 5, ('barrel', 'hay_block', 'chest'))
    flagpole(b, hi + 1, hi + 1, H + 6, 'black', 0) if False else None
    return done(b)


# =====================================================================
# 캠프 5. 약탈품 창고·우리
# =====================================================================
def c5_loot(seed=25):
    """약탈품 창고: 짙은 기둥 위 천 덮개(갈색·검정) 아래 궤짝·통·금 더미, 옆 철창 우리 둘, 부서진 수레."""
    b = Build('도적 약탈품 창고', seed)
    W, L = 22, 16
    ground(b, 0, 0, W - 1, L - 1, {'sand': 3, 'coarse_dirt': 1})
    x0, x1, z0, z1 = 1, 12, 2, 12
    for x in range(x0, x1 + 1, 4 if x1 - x0 > 8 else 3):
        for z in (z0, z1):
            column(b, x, z, 0, 5, log(DPOLE))
    for x in (x1,):
        for z in (z0, z1):
            column(b, x, z, 0, 5, log(DPOLE))
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            b.set(x, 5, z, log(DPOLE, 'x'))
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            mid = abs(z - (z0 + z1) / 2)
            b.set(x, 7 - (1 if mid > 3 else 0) - (1 if mid > 5 else 0), z, f'{"brown" if x % 3 else "black"}_wool')
    for z in range(z0, z1 + 1):
        b.set(x0, 6, z, log(DPOLE, 'z')) if False else None
    for x in range(x0, x1 + 1, 4):
        b.set(x, 6, (z0 + z1) // 2, log(DPOLE)) if False else None
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            b.set(x, 5, z, log(DPOLE, 'z'))
    for x in range(x0, x1 + 1):
        b.set(x, 6, z0 + 2, log(DPOLE, 'x')); b.set(x, 6, z1 - 2, log(DPOLE, 'x'))
    for i, (x, z) in enumerate([(x0 + 2, z0 + 2), (x0 + 3, z0 + 2), (x0 + 2, z0 + 3), (x0 + 6, z0 + 3), (x0 + 7, z0 + 3), (x0 + 6, z0 + 4)]):
        b.set(x, 0, z, st('chest', facing='south', type='single', waterlogged=False) if i % 2 else 'barrel[facing=up,open=true]')
    for (x, z) in ((x0 + 4, z1 - 3), (x0 + 5, z1 - 3), (x0 + 4, z1 - 2)):
        b.set(x, 0, z, 'gold_block')
    b.set(x0 + 4, 1, z1 - 3, 'raw_gold_block'); b.set(x0 + 8, 0, z1 - 2, 'decorated_pot[cracked=true,facing=south,waterlogged=false]')
    for (cx0, cz0) in ((14, 2), (14, 8)):   # 철창 우리
        for x in range(cx0, cx0 + 6):
            for z in range(cz0, cz0 + 5):
                if x in (cx0, cx0 + 5) or z in (cz0, cz0 + 4):
                    for y in range(0, 3):
                        b.set(x, y, z, log(DPOLE) if (x in (cx0, cx0 + 5) and z in (cz0, cz0 + 4)) else 'iron_bars')
                b.set(x, 3, z, 'dark_oak_planks')
        b.set(cx0 + 2, 0, cz0 + 4, None); b.set(cx0 + 2, 1, cz0 + 4, None)
        b.set(cx0 + 2, 0, cz0 + 4, st('iron_door', facing='south', half='lower', hinge='left', open=False, powered=False))
        b.set(cx0 + 2, 1, cz0 + 4, st('iron_door', facing='south', half='upper', hinge='left', open=False, powered=False))
        b.set(cx0 + 2, 0, cz0 + 2, 'hay_block[axis=y]')
    # 부서진 수레
    for x in range(3, 8):
        b.set(x, 1, L - 2, 'dark_oak_planks' if x != 7 else slab('dark_oak', 'bottom'))
    b.set(3, 0, L - 2, 'dark_oak_fence'); b.set(6, 0, L - 2, 'dark_oak_fence')
    b.set(4, 2, L - 2, 'barrel[facing=up,open=false]')
    return done(b)


DESIGNS = [
    ('des_d1_trade', '사막 1. 교역소 — 무역', d1_trade),
    ('des_d2_shop_fabric', '사막 2. 천 가게 — 상점', d2_shop_fabric),
    ('des_d3_shop_spice', '사막 3. 향신료·과일 가게 — 상점', d3_shop_spice),
    ('des_d4_kitchen', '사막 4. 화덕 요리장 — 가마솥 요리', d4_kitchen),
    ('des_d5_smithy', '사막 5. 대장간 — 대장간', d5_smithy),
    ('des_d6_alchemy', '사막 6. 연금술 공방 — 연금술', d6_alchemy),
    ('des_d7_oasis', '사막 7. 오아시스 물 정자', d7_oasis),
    ('des_d8_house_dome', '사막 8. 둥근 지붕 집', d8_house_dome),
    ('des_d9_house_court', '사막 9. 안뜰 집', d9_house_court),
    ('des_d10_bath', '사막 10. 목욕탕', d10_bath),
    ('des_d11_windcatcher', '사막 11. 바람탑 집', d11_windcatcher),
    ('des_d12_inn', '사막 12. 여관', d12_inn),
    ('des_d13_garden', '사막 13. 야자 정원', d13_garden),
    ('des_d14_gate', '사막 14. 마을 문', d14_gate),
    ('des_d15_shrine', '사막 15. 사당', d15_shrine),
    ('des_c1_chief_tent', '도적 캠프 1. 두목 천막', c1_chief_tent),
    ('des_c2_tent_row', '도적 캠프 2. 천막 숙소', c2_tent_row),
    ('des_c3_palisade_gate', '도적 캠프 3. 목책 관문·망대', c3_palisade_gate),
    ('des_c4_lookout', '도적 캠프 4. 협곡 망루', c4_lookout),
    ('des_c5_loot', '도적 캠프 5. 약탈품 창고·우리', c5_loot),
]
