"""화산 폐마을 2차(모티브: 폼페이 + 중세) 20종. 1차보다 가로·세로 1.5배 이상, 붉은 벽돌 없음(사용자 11/18 "붉은 벽돌만 빼").

재질: 석재 벽돌 + 금 간 석재 벽돌(1차 지침) + 응회암·금 간 심층암 타일 조금, 흑암·현무암 기둥, 붉은 칠 띠(폼페이 벽화색),
검게 그을린 흑암 지붕, 바닥 틈 마그마, 화산재(회색 가루). → 건물만 봐도 화산 지역으로 읽히게.
중턱 마을 10종(무역·상점2·대장간·연금술 연구소·요리 공간 포함) + 화산 곳곳 10종.
모두 남쪽(+Z)이 앞, 원점 = 앞쪽 가운데 땅 위.
"""
import math
from kit2 import (Build, st, stairs, slab, log, lantern, chain, candle, name_of, FULL, foundation, fill, clear, walls,
                  band, door, opening, windows, gable, hip, flat_roof, column, disk, ring, cylinder, dome, explode,
                  collapse_above, ash, ground_ash, M, win, banner, cook_spot, forge, smith_tools, alchemy_table,
                  barrels, crates, chimney, ladder_up)

WALL = {'stone_bricks': 4, 'cracked_stone_bricks': 4, 'tuff': 1, 'cracked_deepslate_tiles': 1}
WALL2 = {'cracked_stone_bricks': 5, 'stone_bricks': 2, 'cobbled_deepslate': 2, 'blackstone': 1}
RED = {'red_terracotta': 4, 'terracotta': 1}
FLOOR = {'polished_tuff': 3, 'smooth_basalt': 2, 'polished_deepslate': 1}
FOUND = {'cobbled_deepslate': 3, 'blackstone': 1}
ROOF = 'polished_blackstone'          # 그을린 검은 지붕
SHAFT = {'polished_basalt': 3, 'basalt': 1}
CAP = 'chiseled_tuff'
BASE = 'polished_blackstone'
ARCH = 'stone_brick'                  # 아치 계단
SLAB = 'polished_tuff'
SCORCH = {'blackstone': 3, 'basalt': 2, 'cobbled_deepslate': 1}
DEBRIS = ['cracked_stone_bricks', slab('stone_brick'), stairs('stone_brick', 'north'), 'blackstone', slab('cobbled_deepslate'),
          'cobbled_deepslate', 'tuff']
ASHM = {'gray_concrete_powder': 3, 'light_gray_concrete_powder': 2, 'tuff': 2}
WATER = st('water', level=0)
AMPHORA = 'decorated_pot[cracked=false,facing=north,waterlogged=false]'
AMPHORA_C = 'decorated_pot[cracked=true,facing=north,waterlogged=false]'


def boom(b, cx, cy, cz, r, debris=12, magma=0):
    return explode(b, cx, cy, cz, r, debris=debris, scorch=SCORCH, debris_mats=DEBRIS, magma=magma)


def ragged(b, x0, z0, x1, z1, drop, chance=0.5):
    """둘레 벽 윗부분을 들쭉날쭉 무너뜨린다."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if not (x in (x0, x1) or z in (z0, z1)) or b.rng.random() > chance:
                continue
            col = sorted(p[1] for p in b.b if p[0] == x and p[2] == z and p[1] >= 0)
            for _ in range(b.rng.randint(1, drop)):
                if not col:
                    break
                y = col.pop()
                if (x, y + 1, z) in b.b:
                    break
                b.b.pop((x, y, z), None)


def cracks(b, x0, z0, x1, z1, n):
    """땅 틈에 마그마(바닥 칸만)."""
    for _ in range(n):
        x, z = b.rng.randint(x0, x1), b.rng.randint(z0, z1)
        for k in range(b.rng.randint(1, 3)):
            p = (x + k * b.rng.choice((0, 1)), -1, z + k * b.rng.choice((0, 1)))
            if p in b.b and (p[0], 0, p[2]) not in b.b:
                b.set(*p, 'magma_block')


def done(b, ox, oz, ash_c=0.3, ground=None, magma=0):
    collapse_above(b)
    if ground:
        ground_ash(b, *ground, mats={'tuff': 3, 'gray_concrete_powder': 2, 'gravel': 1})
        if magma:
            cracks(b, ground[0], ground[1], ground[2], ground[3], magma)
    ash(b, ash_c, mats=ASHM)
    b.connect()
    b.shift(-ox, -oz)
    return b


def plaster_band(b, x0, z0, x1, z1, y0, y1):
    """폼페이식 붉은 칠 벽 아랫단(y0..y1)."""
    for y in range(y0, y1 + 1):
        band(b, x0, z0, x1, z1, y, RED)


def colonnade(b, pts, y0, h, beam_y=None):
    for (x, z) in pts:
        column(b, x, z, y0, h, SHAFT, base=BASE, cap=CAP)


def amphorae(b, pts):
    for (x, y, z) in pts:
        b.set(x, y, z, AMPHORA if b.rng.random() < 0.7 else AMPHORA_C)


def tile_roof(b, x0, z0, x1, z1, y, axis='x', over=1, gable_mat=None, keep=None, hip_=False):
    if hip_:
        return hip(b, x0, z0, x1, z1, y, ROOF, corner='polished_blackstone', over=over, keep=keep)
    return gable(b, x0, z0, x1, z1, y, ROOF, axis=axis, over=over, gable_mat=gable_mat or WALL, keep=keep)


# ================= 중턱 마을 10종 =================
def v1_trade(seed=1):
    """교역소(시장 회랑): 둘레 2층 가게 줄(동·서 6칸씩) + 안뜰 현무암 회랑 + 가운데 둥근 정자 터(저울대),
    남쪽 큰 아치 문과 양옆 작은 아치, 북쪽 2층 창고 회랑. 북동 모서리가 폭발로 뚫림."""
    b = Build('화산 교역소', seed)
    X0, X1, Z0, Z1 = 0, 37, 0, 31
    foundation(b, X0, Z0, X1, Z1, 3, FOUND, FLOOR)
    walls(b, X0, Z0, X1, Z1, 0, 8, WALL, corner=BASE)
    plaster_band(b, X0, Z0, X1, Z1, 0, 1)
    band(b, X0, Z0, X1, Z1, 4, 'polished_tuff')
    # 남쪽 큰 아치 문 + 양옆 작은 아치
    opening(b, 16, 0, Z1, 21, 5, Z1, arch=ARCH)
    for x0 in (8, 27):
        opening(b, x0, 0, Z1, x0 + 2, 3, Z1, arch=ARCH)
    fill(b, 15, 7, Z1, 22, 8, Z1, 'chiseled_tuff')
    banner(b, 18, 6, Z1 + 1, 'south', 'red'); banner(b, 19, 6, Z1 + 1, 'south', 'black')
    # 앞 계단 단
    fill(b, 14, -1, Z1 + 1, 23, -1, Z1 + 2, 'polished_tuff')
    fill(b, 15, 0, Z1 + 1, 22, 0, Z1 + 1, slab(SLAB))
    # 동·서 가게 줄(깊이 6, 칸 폭 4, 2층 바닥)
    for (xa, xb, xi) in ((1, 6, 7), (31, 36, 30)):
        for zc in range(2, Z1 - 3, 5):
            fill(b, xa, 0, zc - 1, xb, 3, zc - 1, WALL)       # 칸막이
            b.set(xi, 0, zc + 1, 'polished_diorite')           # 판매대
            b.set(xi, 0, zc + 2, 'polished_diorite')
            b.set(xi, 1, zc + 2, AMPHORA)
        fill(b, xa, 4, 1, xb, 4, Z1 - 1, slab(SLAB, 'top'))
        for z in range(1, Z1):
            b.set(xi, 4, z, 'polished_tuff' if z % 5 else 'chiseled_tuff')
        for z in range(2, Z1 - 1, 4):
            column(b, xi, z, 0, 4, SHAFT, base=BASE)
    # 북쪽 창고 회랑(2층)
    fill(b, 1, 0, 1, 36, 0, 6, FLOOR)
    for x in range(9, 30, 4):
        column(b, x, 7, 0, 8, SHAFT, base=BASE, cap=CAP)
    fill(b, 8, 8, 1, 30, 8, 7, slab(SLAB, 'top'))
    crates(b, 10, 2, n=5); crates(b, 22, 3, n=4); crates(b, 27, 2, n=3)
    amphorae(b, [(14, 0, 2), (15, 0, 2), (14, 0, 3), (18, 0, 2), (19, 0, 2)])
    # 안뜰 회랑
    pts = [(x, 11) for x in range(11, 28, 4)] + [(x, 26) for x in range(11, 28, 4)] + \
          [(11, z) for z in range(15, 26, 4)] + [(27, z) for z in range(15, 26, 4)]
    colonnade(b, pts, 0, 6)
    for x in range(11, 28):
        b.set(x, 6, 11, 'polished_tuff'); b.set(x, 6, 26, 'polished_tuff')
    for z in range(11, 27):
        b.set(11, 6, z, 'polished_tuff'); b.set(27, 6, z, 'polished_tuff')
    # 가운데 둥근 정자 터 + 저울대
    for (x, z) in disk(19, 18, 4):
        b.set(x, 0, z, slab('smooth_stone'))
    for i in range(8):
        a = i * math.pi / 4
        x, z = 19 + round(4 * math.cos(a)), 18 + round(4 * math.sin(a))
        column(b, x, z, 0, b.rng.choice([2, 3, 5]), SHAFT, base=BASE)
    b.set(19, 0, 18, 'polished_blackstone'); b.set(19, 1, 18, 'smithing_table')
    b.set(18, 1, 18, st('heavy_weighted_pressure_plate', power=0)) if False else None
    # 지붕(동·서 가게 줄 위 한쪽 경사, 북쪽 박공) — 일부만 남음
    tile_roof(b, 0, 0, 37, 7, 9, axis='x', over=0, keep=lambda x, y, z: b.rng.random() < 0.75)
    boom(b, 33, 7, 3, 6, debris=20)
    boom(b, 5, 6, 26, 4, debris=10)
    ragged(b, X0, Z0, X1, Z1, 3, 0.45)
    return done(b, 19, Z1 + 2, 0.3, (0, 0, 37, 31, 0.25), magma=6)


def v2_shop_food(seed=2):
    """상점: 길가 음식 판매대(테르모폴리움). L자 흰 돌 판매대에 박힌 항아리(가마솥) 5개, 붉은 벽 신단,
    뒤 부엌 화덕, 2층 살림집과 길 쪽 나무 발코니. 동쪽 지붕이 내려앉음."""
    b = Build('화산 음식 판매대', seed)
    X0, X1, Z0, Z1 = 0, 18, 0, 14
    foundation(b, X0, Z0, X1, Z1 + 3, 2, FOUND, FLOOR)
    walls(b, X0, Z0, X1, Z1, 0, 5, WALL, corner=BASE)
    plaster_band(b, X0, Z0, X1, Z1, 0, 2)
    clear(b, 1, 0, Z1, 15, 4, Z1)                 # 길 쪽 통째로 열림
    for x in (5, 10, 15):
        column(b, x, Z1, 0, 5, SHAFT, base=BASE)
    fill(b, 0, 5, Z1, 18, 5, Z1, 'polished_tuff')
    # L자 판매대
    for x in range(1, 12):
        b.set(x, 0, Z1 - 3, 'cauldron' if x in (2, 4, 6, 8) else 'polished_diorite')
    for z in range(Z1 - 6, Z1 - 3):
        b.set(11, 0, z, 'cauldron' if z == Z1 - 5 else 'polished_diorite')
    for x in (3, 5, 9):
        b.set(x, 1, Z1 - 3, b.rng.choice(['flower_pot', 'potted_dead_bush', candle(2)]))
    amphorae(b, [(1, 0, 1), (2, 0, 1), (1, 0, 2), (1, 1, 1)])
    # 신단(라라리움)
    fill(b, 7, 0, 0, 9, 3, 0, 'red_terracotta'); b.set(8, 2, 1, slab(SLAB, 'top')); b.set(8, 3, 1, candle(3))
    b.set(8, 4, 0, 'chiseled_tuff')
    # 뒤 부엌: 칸막이 + 화덕 + 요리 가마솥
    fill(b, 13, 0, 1, 13, 3, 6, WALL)
    clear(b, 13, 0, 4, 13, 1, 4)
    fill(b, 15, 0, 1, 17, 1, 2, 'polished_blackstone'); b.set(16, 0, 1, 'smoker[facing=south,lit=false]')
    cook_spot(b, 15, 0, 4); b.set(17, 0, 5, 'barrel[facing=up,open=false]')
    # 2층 + 발코니
    fill(b, 1, 5, 1, 17, 5, Z1 - 1, 'spruce_planks')
    walls(b, X0, Z0, X1, Z1 - 4, 6, 9, WALL)
    windows(b, X0, Z0, X1, Z1 - 4, 7, 3, pane='iron_bars')
    for x in range(0, 19):
        b.set(x, 5, Z1 + 1, slab('spruce'))
        b.set(x, 6, Z1 + 1, 'spruce_fence' if x % 2 == 0 else None)
        b.set(x, 5, Z1, 'spruce_planks')
    for x in (0, 6, 12, 18):
        b.set(x, 4, Z1 + 1, 'spruce_fence'); b.set(x, 3, Z1 + 1, 'spruce_fence')
    ladder_up(b, 12, 6, 0, 4, 'west') if False else None
    for y in range(0, 5):
        b.set(12, y, 7, st('ladder', facing='east', waterlogged=False))
    fill(b, 11, 0, 7, 11, 4, 7, WALL)
    clear(b, 12, 5, 7, 12, 5, 7)
    tile_roof(b, X0, Z0, X1, Z1 - 4, 10, axis='x', over=1,
              keep=lambda x, y, z: not (x > 11 and b.rng.random() < 0.75))
    ragged(b, X0, Z0, X1, Z1 - 4, 2, 0.3)
    chimney(b, 17, 1, 2, 13, {'polished_blackstone': 2, 'blackstone': 1})
    return done(b, 9, Z1 + 3, 0.3, (0, 0, 18, 17, 0.2), magma=2)


def v3_shop_bakery(seed=3):
    """상점: 빵집·방앗간. 모래시계 맷돌 4, 흑암 둥근 화덕(훈연기) + 굴뚝, 앞 판매 칸, 밀가루 자루, 반쯤 남은 지붕."""
    b = Build('화산 빵집', seed)
    X0, X1, Z0, Z1 = 0, 21, 0, 20
    foundation(b, X0, Z0, X1, Z1 + 2, 2, FOUND, FLOOR)
    walls(b, X0, Z0, X1, Z1, 0, 6, WALL, corner=BASE)
    plaster_band(b, X0, Z0, X1, Z1, 0, 1)
    # 앞 판매 칸(서쪽 7칸) + 출입문
    fill(b, 7, 0, 13, 7, 3, Z1, WALL)
    clear(b, 1, 0, Z1, 6, 3, Z1)
    for x in range(1, 7):
        b.set(x, 0, Z1, 'polished_diorite')
    for x in (2, 5):
        b.set(x, 1, Z1, b.rng.choice(['flower_pot', candle(2)]))
    fill(b, 0, 4, Z1 + 1, 7, 4, Z1 + 1, slab('spruce'))
    opening(b, 11, 0, Z1, 13, 3, Z1, arch=ARCH)
    # 맷돌 4
    for (x, z) in [(10, 9), (15, 9), (10, 14), (15, 14)]:
        b.set(x, 0, z, 'polished_basalt[axis=y]'); b.set(x, 1, z, 'tuff_wall'); b.set(x, 2, z, 'basalt[axis=y]')
        b.set(x, 3, z, slab('polished_tuff'))
    # 둥근 화덕(흑암 돔) 뒤 동쪽
    for (x, z) in disk(16, 4, 3):
        b.set(x, 0, z, 'polished_blackstone')
    for (x, z) in ring(16, 4, 3):
        b.set(x, 1, z, 'polished_blackstone')
    for (x, z) in disk(16, 4, 2):
        b.set(x, 2, z, 'polished_blackstone')
    fill(b, 15, 3, 3, 17, 3, 5, 'polished_blackstone')
    b.set(16, 1, 7, 'smoker[facing=south,lit=true]'); b.set(16, 1, 6, 'magma_block')
    clear(b, 16, 1, 6, 16, 1, 6); b.set(16, 1, 6, 'magma_block')
    # 반죽대·자루·빵 선반
    b.set(2, 0, 2, 'crafting_table'); b.set(3, 0, 2, 'crafting_table')
    for (x, z) in [(2, 5), (3, 5), (2, 6), (5, 2)]:
        b.set(x, 0, z, 'hay_block[axis=y]')
    b.set(2, 1, 5, 'hay_block[axis=y]')
    barrels(b, [(5, 0, 5), (5, 1, 5), (19, 0, 17), (19, 0, 18)])
    # 2층 다락(서쪽 절반)
    fill(b, 1, 6, 1, 9, 6, 12, 'spruce_planks')
    tile_roof(b, X0, Z0, X1, Z1, 7, hip_=True, over=0,
              keep=lambda x, y, z: b.rng.random() < 0.55 and not (z < 9 and x > 11))
    boom(b, 5, 6, 3, 4, debris=10)
    ragged(b, X0, Z0, X1, Z1, 2, 0.4)
    chimney(b, 16, 4, 4, 15, {'polished_blackstone': 2, 'blackstone': 1})
    return done(b, 6, Z1 + 2, 0.35, (0, 0, 21, 22, 0.2), magma=3)


def v4_temple(seed=4):
    """신전: 4단 높은 기단, 앞 넓은 계단, 앞 현무암 기둥 8 + 옆 기둥, 안쪽 성소와 신상 받침. 지붕은 뒤쪽만,
    기둥 하나는 계단 옆에 쓰러짐, 앞 제단."""
    b = Build('화산 신전', seed)
    X0, X1, Z0, Z1 = 0, 24, 0, 28
    foundation(b, X0, Z0, X1, Z1, 2, FOUND)
    PH = 4
    for y in range(0, PH):
        fill(b, X0, y, Z0, X1, y, Z1 - 5, {'tuff': 4, 'cracked_deepslate_tiles': 2, 'polished_tuff': 2})
    band(b, X0, Z0, X1, Z1 - 5, 0, 'polished_blackstone')
    for k in range(PH + 1):
        for x in range(3, X1 - 2):
            b.set(x, k, Z1 - 1 - k + 1 if False else Z1 - k, stairs('polished_tuff', 'north'))
            for y in range(0, k):
                b.set(x, y, Z1 - k, 'polished_tuff')
    for z in range(Z1 - 4, Z1 + 1):
        for y in range(0, PH):
            for x in (2, X1 - 2):
                b.set(x, y, z, 'polished_tuff')
    fill(b, 1, PH, 1, X1 - 1, PH, Z1 - 5, {'polished_tuff': 3, 'chiseled_tuff': 1, 'smooth_basalt': 2})
    # 기둥
    for x in range(1, X1, 3):
        column(b, x, Z1 - 6, PH, 11, SHAFT, base=BASE, cap=CAP)
    for z in range(Z1 - 9, 3, -3):
        for x in (1, X1 - 1):
            column(b, x, z, PH, 11, SHAFT, base=BASE, cap=CAP)
    # 성소
    walls(b, 4, 2, X1 - 4, 14, PH, PH + 12, WALL)
    plaster_band(b, 4, 2, X1 - 4, 14, PH, PH + 2)
    opening(b, 10, PH, 14, 14, PH + 7, 14, arch=ARCH)
    fill(b, 10, PH, 4, 14, PH + 1, 6, 'polished_blackstone')
    fill(b, 11, PH + 2, 5, 13, PH + 4, 5, 'chiseled_tuff')
    b.set(12, PH + 5, 5, 'polished_basalt[axis=y]'); b.set(12, PH + 6, 5, CAP)
    for x in (10, 14):
        b.set(x, PH + 2, 6, candle(3))
    # 처마 들보와 남은 지붕(뒤쪽)
    fill(b, 1, PH + 11, Z1 - 6, X1 - 1, PH + 11, Z1 - 6, 'polished_tuff')
    gable(b, 1, 1, X1 - 1, Z1 - 6, PH + 11, ROOF, axis='z', over=0, gable_mat=WALL,
          keep=lambda x, y, z: z < 10 and b.rng.random() < 0.8)
    # 앞 제단
    fill(b, 11, 0, Z1 + 3, 13, 1, Z1 + 4, 'polished_blackstone'); fill(b, 11, 2, Z1 + 3, 13, 2, Z1 + 4, slab('polished_tuff'))
    b.set(12, 3, Z1 + 3, candle(4))
    boom(b, 19, PH + 10, 12, 6, debris=20)
    # 쓰러진 기둥
    for k in range(8):
        b.set(X1 + 3, 0, 12 + k, 'polished_basalt[axis=z]' if k % 2 else 'basalt[axis=z]')
    b.set(X1 + 3, 0, 20, CAP)
    return done(b, 12, Z1 + 4, 0.3, (0, 0, 24, 32, 0.2), magma=4)


def v5_domus(seed=5):
    """저택: 남쪽 좁은 현관 → 아트리움(가운데 뚫린 지붕 아래 빗물 수조, 물) → 뒤 정원 기둥 회랑.
    길 쪽 가게 2칸, 앞쪽 2층. 서쪽은 폭발로 무너짐."""
    b = Build('화산 저택', seed)
    X0, X1, Z0, Z1 = 0, 35, 0, 26
    foundation(b, X0, Z0, X1, Z1, 2, FOUND, FLOOR)
    walls(b, X0, Z0, X1, Z1, 0, 5, WALL, corner=BASE)
    plaster_band(b, X0, Z0, X1, Z1, 0, 2)
    door(b, 17, 0, Z1, 'south', 'dark_oak'); door(b, 18, 0, Z1, 'south', 'dark_oak', hinge='right')
    fill(b, 16, 2, Z1, 19, 3, Z1, 'chiseled_tuff')
    # 길 쪽 가게 2칸(열림) + 방 칸막이
    for x in (7, 14, 21, 28):
        fill(b, x, 0, 19, x, 4, Z1 - 1, WALL)
    clear(b, 1, 0, Z1, 6, 3, Z1); clear(b, 29, 0, Z1, 34, 3, Z1)
    for x in range(1, 7):
        b.set(x, 0, Z1 - 1, 'polished_diorite')
    amphorae(b, [(30, 0, 24), (31, 0, 24), (33, 0, 21), (30, 1, 24)])
    # 아트리움
    walls(b, 8, 7, 27, 19, 0, 4, WALL)
    plaster_band(b, 8, 7, 27, 19, 0, 2)
    opening(b, 16, 0, 19, 19, 3, 19, arch=ARCH)
    opening(b, 15, 0, 7, 20, 3, 7, arch=ARCH)
    for (x, z) in [(x, z) for x in range(13, 23) for z in range(11, 16)]:
        edge = x in (13, 22) or z in (11, 15)
        b.set(x, -1, z, 'polished_tuff' if edge else WATER)
        b.set(x, -2, z, 'polished_tuff')
    for x in range(12, 24):
        for z in (10, 16):
            b.set(x, 0, z, slab('polished_tuff'))
    tile_roof(b, 8, 7, 27, 19, 5, hip_=True, over=1,
              keep=lambda x, y, z: not (12 <= x <= 23 and 10 <= z <= 16) and y <= 8)
    # 뒤 정원 기둥 회랑
    for x in range(3, 34, 4):
        column(b, x, 4, 0, 5, SHAFT, base=BASE, cap=CAP)
    for x in range(2, 34):
        b.set(x, 5, 4, slab('polished_tuff'))
    for (x, z) in [(6, 2), (12, 2), (25, 2), (30, 2)]:
        b.set(x, 0, z, 'potted_dead_bush' if b.rng.random() < 0.5 else 'dead_bush')
    for x in range(1, 35):
        if x % 6 == 0:
            b.set(x, 0, 1, AMPHORA_C)
    # 앞쪽 2층
    walls(b, X0, 19, X1, Z1, 6, 10, WALL)
    plaster_band(b, X0, 19, X1, Z1, 6, 6)
    fill(b, 1, 5, 20, X1 - 1, 5, Z1 - 1, 'spruce_planks')
    windows(b, X0, 19, X1, Z1, 8, 3, pane='iron_bars')
    tile_roof(b, 0, 19, 35, 26, 11, axis='x', over=1, keep=lambda x, y, z: b.rng.random() < 0.85)
    boom(b, 4, 6, 15, 7, debris=22)
    ragged(b, X0, Z0, X1, Z1, 2, 0.35)
    return done(b, 17, Z1, 0.3, (0, 0, 35, 26, 0.2), magma=4)


def v6_gate(seed=6):
    """성문: 앞으로 튀어나온 네모 탑 2 + 가운데 아치 통로(폭 7) + 위 성가퀴 길, 앞 오르막 단,
    양옆 성벽 그루터기. 동쪽 탑 꼭대기는 날아감."""
    b = Build('화산 성문', seed)
    foundation(b, -4, 0, 39, 14, 3, FOUND)
    for (x0, x1) in ((0, 10), (25, 35)):
        walls(b, x0, 0, x1, 14, 0, 14, WALL, corner=BASE)
        fill(b, x0 + 1, 0, 1, x1 - 1, 0, 13, 'cobbled_deepslate')
        for y in (5, 10):
            fill(b, x0 + 1, y, 1, x1 - 1, y, 13, 'spruce_planks')
        for y in (3, 8, 12):
            for (x, z) in [((x0 + x1) // 2, 0), ((x0 + x1) // 2, 14), (x0, 7), (x1, 7)]:
                b.set(x, y, z, 'iron_bars'); b.set(x, y + 1, z, 'iron_bars')
        for x in range(x0, x1 + 1):
            for z in (0, 14):
                if x % 2 == 0:
                    b.set(x, 15, z, 'cobbled_deepslate_wall')
        for z in range(0, 15):
            for x in (x0, x1):
                if z % 2 == 0:
                    b.set(x, 15, z, 'cobbled_deepslate_wall')
        for y in range(0, 14):
            b.set(x0 + 1, y, 12, st('ladder', facing='east', waterlogged=False))
        for y in (5, 10):
            b.set(x0 + 1, y, 12, st('ladder', facing='east', waterlogged=False))
        plaster_band(b, x0, 0, x1, 14, 0, 1)
        # 11/25 사용자 "위층까지 올라갈 수 있게": 탑에 출입문이 없어 안 사다리에 못 닿던 것 → 남쪽 벽에 문 + 디딤 계단
        dx_ = x0 + 3
        b.set(dx_, 1, 14, st('spruce_door', facing='south', half='lower', hinge='left', open=False, powered=False))
        b.set(dx_, 2, 14, st('spruce_door', facing='south', half='upper', hinge='left', open=False, powered=False))
        b.set(dx_, 0, 15, stairs('cobbled_deepslate', 'north'))
        b.set(dx_, 1, 13, None); b.set(dx_, 2, 13, None)
    # 가운데 통로 벽 + 아치(폭 7)
    fill(b, 11, 0, 2, 24, 11, 12, WALL)
    clear(b, 14, 0, 2, 21, 6, 12)
    for z in range(2, 13):
        b.set(14, 6, z, stairs(ARCH, 'west', 'top')); b.set(21, 6, z, stairs(ARCH, 'east', 'top'))
        b.set(15, 7, z, stairs(ARCH, 'west', 'top')); b.set(20, 7, z, stairs(ARCH, 'east', 'top'))
    clear(b, 15, 7, 2, 20, 7, 12)
    for z in range(2, 13):
        b.set(15, 7, z, stairs(ARCH, 'west', 'top')); b.set(20, 7, z, stairs(ARCH, 'east', 'top'))
    for x in range(11, 25):
        b.set(x, 12, 2, 'cobbled_deepslate_wall' if x % 2 == 0 else None)
        b.set(x, 12, 12, 'cobbled_deepslate_wall' if x % 2 == 0 else None)
    fill(b, 16, 9, 12, 19, 10, 12, 'chiseled_tuff')
    banner(b, 17, 8, 13, 'south', 'black'); banner(b, 18, 8, 13, 'south', 'red')
    b.set(17, 6, 7, lantern(True)); b.set(17, 7, 7, chain()); b.set(17, 8, 7, 'tuff')
    for x in (16, 17, 18, 19):
        b.set(x, 8, 7, 'tuff')
    # 앞 오르막 단
    for k in range(4):
        fill(b, 13, -1, 15 + k, 22, -1, 15 + k, 'polished_tuff')
    for x in range(13, 23):
        b.set(x, 0, 15, slab('polished_tuff'))
    # 성벽 그루터기
    for x in list(range(-4, 0)) + list(range(36, 40)):
        for y in range(0, b.rng.randint(4, 9)):
            for z in (4, 5, 6, 7):
                b.set(x, y, z, M(b, WALL2)())
    boom(b, 32, 14, 4, 6, debris=20)
    ragged(b, -4, 4, 39, 7, 3, 0.4)
    return done(b, 17, 18, 0.25, (-4, 0, 39, 18, 0.2), magma=3)


def v7_smithy(seed=7):
    """대장간(새): 굵은 현무암 기둥에 반쯤 열린 작업장. 마그마 화덕 둘 + 흑암 굴뚝(연기), 모루·숫돌·대장장이 작업대,
    담금질 물통, 용광로 줄, 광석·숯 더미, 벽에 걸린 사슬. 뒤에 자재 창고, 지붕 한쪽이 무너짐."""
    b = Build('화산 대장간', seed)
    X0, X1, Z0, Z1 = 0, 25, 0, 21
    foundation(b, X0, Z0, X1, Z1 + 2, 2, FOUND, {'smooth_basalt': 2, 'polished_blackstone': 1, 'cobbled_deepslate': 1})
    # 뒤·옆 벽(높이 7), 앞은 기둥만
    walls(b, X0, Z0, X1, Z1, 0, 7, WALL, corner=BASE)
    plaster_band(b, X0, Z0, X1, Z1, 0, 0)
    clear(b, 1, 0, Z1, X1 - 1, 7, Z1)
    for x in (0, 6, 12, 19, 25):
        fill(b, x, 0, Z1, x, 7, Z1, 'polished_basalt[axis=y]')
    fill(b, 0, 7, Z1, X1, 7, Z1, 'polished_blackstone')
    # 마그마 화덕 둘 + 굴뚝
    forge(b, 6, 0, 4)
    forge(b, 18, 0, 4)
    for (cx) in (6, 18):
        for y in range(3, 12):
            for dx in (-1, 0, 1):
                b.set(cx + dx, y, 2, 'polished_blackstone' if y % 4 else 'blackstone')
        b.set(cx, 12, 2, 'polished_blackstone')
        b.set(cx, 13, 2, 'hay_block[axis=y]')
        b.set(cx, 14, 2, st('campfire', facing='north', lit=True, signal_fire=True, waterlogged=False))
        fill(b, cx - 1, 2, 3, cx + 1, 2, 3, 'polished_blackstone')
    # 작업 줄
    smith_tools(b, 5, 0, 10)
    smith_tools(b, 17, 0, 10, face='south')
    for x in (3, 10, 15, 22):
        b.set(x, 0, 1, 'blast_furnace[facing=south,lit=false]')
    b.set(11, 0, 1, 'blast_furnace[facing=south,lit=true]')
    # 걸린 사슬·연장(벽)
    for x in range(2, 24, 3):
        b.set(x, 5, 1, chain()); b.set(x, 4, 1, chain()); b.set(x, 6, 1, 'polished_blackstone')
    # 광석·숯 더미(앞마당)
    for (x, z, s) in [(2, Z1 + 1, 'raw_iron_block'), (3, Z1 + 1, 'coal_block'), (2, Z1 + 2, 'coal_block'),
                      (22, Z1 + 1, 'raw_iron_block'), (23, Z1 + 1, 'iron_block'), (3, Z1 + 2, 'gravel')]:
        b.set(x, 0, z, s)
    b.set(2, 1, Z1 + 1, 'coal_block')
    # 담금질 수조(앞 가운데)
    fill(b, 11, -1, 15, 14, -1, 17, 'polished_blackstone')
    fill(b, 12, -1, 16, 13, -1, 16, WATER)
    for x in range(11, 15):
        for z in (15, 17):
            b.set(x, 0, z, slab('polished_blackstone'))
    b.set(11, 0, 16, slab('polished_blackstone')); b.set(14, 0, 16, slab('polished_blackstone'))
    # 뒤 자재 창고(서쪽 칸)
    fill(b, 1, 0, 8, 1, 0, 14, 'cobbled_deepslate_wall')
    crates(b, 2, 14, n=4, mats=('barrel', 'chest', 'spruce_planks'))
    # 지붕: 한쪽 경사(뒤 높고 앞 낮음)
    def rh(z):  # 지붕 높이(반 칸 단위): 뒤 12 → 앞 8
        j = (z - Z0 + 1) // 3
        return 12 - j // 2, ('top' if j % 2 == 0 else 'bottom')
    for z in range(Z0 - 1, Z1 + 2):
        y, t = rh(z)
        for x in range(X0 - 1, X1 + 2):
            if x > 16 and z > 9 and b.rng.random() < 0.85:
                continue
            b.set(x, y, z, slab(ROOF, t))
    for z in range(Z0, Z1):
        y, t = rh(z)
        for yy in range(8, y + (1 if t == 'top' else 0)):
            b.set(X0, yy, z, M(b, WALL)()); b.set(X1, yy, z, M(b, WALL)())
            if z == Z0:
                for x in range(X0, X1 + 1):
                    b.set(x, yy, z, M(b, WALL)())
    boom(b, 23, 9, 14, 4, debris=10)
    return done(b, 12, Z1 + 2, 0.25, (0, 0, 25, 23, 0.25), magma=5)


def v8_alchemy(seed=8):
    """연금술 연구소(새): 둥근 3층 탑(반지름 7) + 옆 실험실. 양조대·가마솥(물·용암)·자수정·우는 흑요석,
    책장·독서대, 꼭대기 관측 고리(유황 연기). 한쪽 벽이 터져 안이 보임."""
    b = Build('화산 연금술 연구소', seed)
    cx, cz, R = 9, 9, 7
    for (x, z) in disk(cx, cz, R + 1):
        b.set(x, -2, z, 'cobbled_deepslate'); b.set(x, -1, z, 'polished_deepslate')
    for y in range(0, 21):
        m = WALL if y % 7 else 'polished_blackstone'
        cylinder(b, cx, cz, R, y, y, m)
        if y in (0, 1):
            cylinder(b, cx, cz, R, y, y, RED)
    for y in (7, 14):
        for (x, z) in disk(cx, cz, R - 1):
            b.set(x, y, z, 'spruce_planks')
    # 창(층마다 4방향)
    for y in (3, 10, 17):
        for (x, z) in ((cx, cz + R), (cx - R, cz), (cx + R, cz)):
            b.set(x, y, z, 'iron_bars'); b.set(x, y + 1, z, 'iron_bars')
    door(b, cx, 0, cz + R, 'south', 'dark_oak')
    # 1층: 양조 탁자 + 용암 가마솥
    alchemy_table(b, cx - 3, 0, cz - 4, 5)
    b.set(cx + 3, 0, cz - 3, 'lava_cauldron'); b.set(cx + 4, 0, cz - 2, 'water_cauldron[level=3]')
    b.set(cx - 4, 0, cz + 2, 'crying_obsidian'); b.set(cx - 4, 1, cz + 2, 'amethyst_cluster[facing=up,waterlogged=false]')
    b.set(cx + 4, 0, cz + 2, 'obsidian'); b.set(cx + 4, 1, cz + 2, 'brewing_stand[has_bottle_0=true,has_bottle_1=true,has_bottle_2=false]')
    # 사다리
    for y in range(0, 21):
        b.set(cx, y, cz - R + 1, st('ladder', facing='south', waterlogged=False))
    for y in (7, 14):
        b.set(cx, y, cz - R + 1, st('ladder', facing='south', waterlogged=False))
    # 2층: 책장 고리 + 독서대
    for (x, z) in ring(cx, cz, R - 1):
        if (x + z) % 3 and abs(x - cx) + abs(z - cz) > 3 and not (x == cx and z < cz):
            b.set(x, 8, z, 'bookshelf'); b.set(x, 9, z, 'chiseled_bookshelf[facing=north,slot_0_occupied=true,slot_1_occupied=false,slot_2_occupied=true,slot_3_occupied=false,slot_4_occupied=true,slot_5_occupied=false]' if (x * z) % 4 == 0 else 'bookshelf')
    b.set(cx, 8, cz, st('lectern', facing='south', has_book=False, powered=False))
    b.set(cx + 2, 8, cz + 1, 'amethyst_block'); b.set(cx + 2, 9, cz + 1, 'amethyst_cluster[facing=up,waterlogged=false]')
    # 3층: 증류 가마솥 줄
    alchemy_table(b, cx - 2, 15, cz + 2, 4)
    b.set(cx - 3, 15, cz - 2, 'lava_cauldron')
    # 꼭대기 관측 고리 + 유황 연기
    for (x, z) in ring(cx, cz, R + 1):
        b.set(x, 21, z, slab('polished_blackstone'))
    for (x, z) in ring(cx, cz, R):
        if (x + z) % 2 == 0:
            b.set(x, 22, z, 'polished_blackstone_wall')
    for (x, z) in disk(cx, cz, R - 1):
        b.set(x, 21, z, 'smooth_basalt')
    b.set(cx + 3, 22, cz + 3, 'hay_block[axis=y]')
    b.set(cx + 3, 23, cz + 3, st('campfire', facing='north', lit=True, signal_fire=True, waterlogged=False))
    b.set(cx - 3, 22, cz - 2, 'amethyst_block'); b.set(cx - 3, 23, cz - 2, 'amethyst_cluster[facing=up,waterlogged=false]')
    # 옆 실험실(동쪽 낮은 건물)
    X0, X1, Z0, Z1 = cx + R, cx + R + 11, cz - 4, cz + 7
    foundation(b, X0, Z0, X1, Z1, 2, FOUND, FLOOR)
    walls(b, X0, Z0, X1, Z1, 0, 5, WALL, corner=BASE)
    plaster_band(b, X0, Z0, X1, Z1, 0, 1)
    opening(b, X0, 0, cz - 1, X0, 2, cz + 1)
    door(b, X0 + 6, 0, Z1, 'south', 'dark_oak')
    windows(b, X0, Z0, X1, Z1, 2, 3, pane='iron_bars')
    alchemy_table(b, X0 + 2, 0, Z0 + 1, 6)
    for x in (X0 + 2, X0 + 5, X0 + 8):
        b.set(x, 0, Z1 - 2, 'cauldron')
    fill(b, X1 - 1, 0, Z0 + 1, X1 - 1, 2, Z0 + 3, 'bookshelf')
    tile_roof(b, X0, Z0, X1, Z1, 6, axis='x', over=1, keep=lambda x, y, z: b.rng.random() < 0.8)
    boom(b, cx - R, 12, cz + 2, 4.5, debris=14)
    return done(b, cx, cz + R + 1, 0.25, (cx - R, cz - R, X1, Z1, 0.25), magma=3)


def v9_kitchen(seed=9):
    """요리 공간(새): 공동 취사장. 지붕 덮인 북쪽 부엌(화덕·훈연기·도마)과 열린 안뜰에 모닥불 위 가마솥 6,
    둘레 돌 걸상과 탁자, 항아리 더미, 물 우물. 동쪽 기둥 줄 일부 쓰러짐."""
    b = Build('화산 공동 취사장', seed)
    X0, X1, Z0, Z1 = 0, 23, 0, 21
    foundation(b, X0, Z0, X1, Z1, 2, FOUND, FLOOR)
    # 둘레 낮은 벽(높이 3) + 북쪽 부엌 건물(높이 7)
    walls(b, X0, Z0, X1, Z1, 0, 3, WALL2, corner=BASE)
    plaster_band(b, X0, Z0, X1, Z1, 0, 0)
    opening(b, 10, 0, Z1, 13, 2, Z1)
    opening(b, X1, 0, 9, X1, 2, 11)
    walls(b, X0, Z0, X1, 7, 0, 7, WALL, corner=BASE)
    plaster_band(b, X0, Z0, X1, 7, 0, 1)
    for x in range(2, X1 - 1, 4):
        opening(b, x, 0, 7, x + 1, 3, 7, arch=ARCH)
    fill(b, 1, 0, 1, X1 - 1, 0, 1, 'polished_blackstone')
    for x in range(1, X1, 3):
        b.set(x, 0, 1, 'smoker[facing=south,lit=true]' if x % 2 else 'furnace[facing=south,lit=false]')
    for x in range(1, X1):
        b.set(x, 0, 3, 'polished_diorite' if x % 4 else 'crafting_table')
    amphorae(b, [(1, 0, 5), (1, 0, 6), (1, 1, 5), (22, 0, 5), (22, 0, 6)])
    tile_roof(b, X0, Z0, X1, 7, 8, axis='x', over=1)
    for x in range(2, X1 - 1, 5):
        b.set(x, 1, 1, 'polished_blackstone')
        chimney(b, x, 1, 2, 13, {'polished_blackstone': 2, 'blackstone': 1})
    # 안뜰 가마솥 6
    for (x, z) in [(5, 11), (11, 11), (17, 11), (5, 16), (11, 16), (17, 16)]:
        cook_spot(b, x, 0, z, soup=(x + z) % 2 == 0)
        for (dx, dz) in ((-2, 0), (2, 0)):
            b.set(x + dx, 0, z + dz, stairs('polished_tuff', 'east' if dx < 0 else 'west'))
    # 탁자(동쪽 줄)
    for z in range(10, 19, 4):
        b.set(21, 0, z, 'polished_tuff_wall'); b.set(21, 1, z, slab('polished_tuff'))
    # 우물
    for (x, z) in ring(3, 19, 1):
        b.set(x, 0, z, 'polished_tuff_wall')
    b.set(3, -1, 19, WATER); b.set(3, 0, 19, None)
    for y in (1, 2):
        b.set(2, y, 19, 'polished_tuff_wall'); b.set(4, y, 19, 'polished_tuff_wall')
    fill(b, 2, 3, 19, 4, 3, 19, slab('polished_blackstone'))
    b.set(3, 2, 19, chain()); b.set(3, 1, 19, None)
    # 동쪽 기둥 줄(일부 쓰러짐)
    for z in range(9, 21, 3):
        h = 5 if b.rng.random() < 0.6 else 2
        column(b, 20, z, 0, h, SHAFT, base=BASE, cap=CAP if h == 5 else None)
    boom(b, 22, 6, 2, 3.5, debris=8)
    return done(b, 12, Z1, 0.25, (0, 0, 23, 21, 0.2), magma=3)


def v10_baths(seed=10):
    """목욕탕(새): 온천물을 받는 큰 탕(물), 둘레 현무암 회랑, 뒤 둥근 지붕(반쯤 무너진 돔) 아래 뜨거운 탕(마그마 바닥 둘레),
    탈의실 벽감, 앞 출입 회랑."""
    b = Build('화산 목욕탕', seed)
    X0, X1, Z0, Z1 = 0, 29, 0, 25
    foundation(b, X0, Z0, X1, Z1, 3, FOUND, FLOOR)
    walls(b, X0, Z0, X1, Z1, 0, 6, WALL, corner=BASE)
    plaster_band(b, X0, Z0, X1, Z1, 0, 2)
    opening(b, 13, 0, Z1, 16, 4, Z1, arch=ARCH)
    # 큰 탕(남쪽 안뜰): 땅 아래로 2칸
    for x in range(5, 25):
        for z in range(13, 22):
            edge = x in (5, 24) or z in (13, 21)
            b.set(x, -3, z, 'polished_tuff')
            b.set(x, -2, z, 'polished_tuff' if edge else WATER)
            b.set(x, -1, z, 'polished_tuff' if edge else WATER)
    for x in range(5, 25):
        for z in (13, 21):
            b.set(x, 0, z, slab('polished_tuff'))
    for z in range(13, 22):
        for x in (5, 24):
            b.set(x, 0, z, slab('polished_tuff'))
    for x in (5, 24):
        for z in range(15, 21, 2):
            b.set(x + (1 if x == 5 else -1), -1, z, stairs('polished_tuff', 'east' if x == 5 else 'west'))
    # 회랑
    pts = [(x, 11) for x in range(3, 28, 4)] + [(3, z) for z in range(14, 24, 4)] + [(26, z) for z in range(14, 24, 4)]
    colonnade(b, pts, 0, 5)
    for x in range(1, 29):
        b.set(x, 5, 11, 'polished_tuff')
    # 돔 방(북쪽): 뜨거운 탕
    walls(b, 6, 1, 23, 10, 0, 7, WALL)
    opening(b, 13, 0, 10, 16, 3, 10, arch=ARCH)
    for x in range(10, 20):
        for z in range(3, 8):
            edge = x in (10, 19) or z in (3, 7)
            b.set(x, -1, z, 'polished_blackstone' if edge else WATER)
            b.set(x, -2, z, 'magma_block')
    for x in range(10, 20):
        for z in (3, 7):
            b.set(x, 0, z, slab('polished_blackstone'))
    fill(b, 6, 8, 1, 23, 8, 10, slab('polished_tuff'))
    dome(b, 14.5, 8, 5.5, 5, {'tuff': 3, 'cracked_deepslate_tiles': 2})
    for (x, z) in disk(14.5, 5.5, 1):
        b.set(x, 13, z, None)
    # 탈의실 벽감(서쪽 벽 안)
    for z in range(13, 24, 3):
        b.set(1, 1, z, 'polished_tuff'); b.set(1, 2, z, slab('polished_tuff', 'top'))
        b.set(2, 0, z, stairs('polished_tuff', 'west'))
    # 김(신호 모닥불은 돔 구멍 아래 연기)
    b.set(14, 0, 1, 'hay_block[axis=y]'); b.set(14, 1, 1, st('campfire', facing='north', lit=True, signal_fire=True, waterlogged=False))
    boom(b, 20, 12, 4, 5, debris=16)
    ragged(b, X0, Z0, X1, Z1, 2, 0.35)
    return done(b, 15, Z1, 0.25, (0, 0, 29, 25, 0.15), magma=2)


# ================= 화산 곳곳 10종 =================
def s1_house_blast(seed=11):
    """작은 2층 집, 지붕 모서리에 화산탄을 맞아 크게 뚫림. 붉은 벽 아랫단, 덧문 창, 마당 담."""
    b = Build('폭발 맞은 집', seed)
    X0, X1, Z0, Z1 = 0, 13, 0, 11
    foundation(b, X0 - 3, Z0 - 2, X1 + 3, Z1 + 4, 2, FOUND, FLOOR)
    walls(b, X0, Z0, X1, Z1, 0, 8, WALL, corner=BASE)
    plaster_band(b, X0, Z0, X1, Z1, 0, 2)
    fill(b, 1, 4, 1, X1 - 1, 4, Z1 - 1, 'spruce_planks')
    door(b, 6, 0, Z1, 'south', 'spruce')
    windows(b, X0, Z0, X1, Z1, 2, 3, pane='iron_bars')
    windows(b, X0, Z0, X1, Z1, 6, 3, pane='iron_bars')
    for x in range(X0 - 3, X1 + 4):
        if x % 3:
            b.set(x, 0, Z1 + 4, 'cobbled_deepslate_wall')
    tile_roof(b, X0, Z0, X1, Z1, 9, axis='x', over=1)
    cook_spot(b, 2, 0, 2, soup=False)
    boom(b, 11, 10, 2, 5.5, debris=16)
    return done(b, 6, Z1 + 4, 0.4, (-3, -2, 16, 15, 0.2), magma=2)


def s2_house_buried(seed=12):
    """화산재에 1층이 반쯤 묻힌 2층 집. 재 언덕이 바깥으로 낮아지고, 2층 창으로 드나듦."""
    b = Build('재에 묻힌 집', seed)
    X0, X1, Z0, Z1 = 0, 15, 0, 13
    foundation(b, X0, Z0, X1, Z1, 2, FOUND, FLOOR)
    walls(b, X0, Z0, X1, Z1, 0, 10, WALL, corner=BASE)
    plaster_band(b, X0, Z0, X1, Z1, 0, 2)
    fill(b, 1, 4, 1, X1 - 1, 4, Z1 - 1, 'spruce_planks')
    windows(b, X0, Z0, X1, Z1, 7, 3, pane='iron_bars')
    opening(b, 7, 6, Z1, 8, 8, Z1)
    tile_roof(b, X0, Z0, X1, Z1, 11, axis='x', over=1, keep=lambda x, y, z: not (x <= 4 and b.rng.random() < 0.8))
    for x in range(-6, X1 + 7):
        for z in range(-6, Z1 + 7):
            inside = X0 <= x <= X1 and Z0 <= z <= Z1
            if inside and not (x in (X0, X1) or z in (Z0, Z1)):
                h = 3 if b.rng.random() < 0.6 else 2
            elif inside:
                continue
            else:
                dx = max(X0 - x, x - X1, 0); dz = max(Z0 - z, z - Z1, 0)
                h = int(round(4.5 - 0.8 * math.hypot(dx, dz) + b.rng.uniform(-0.6, 0.6)))
            for y in range(0, max(0, h)):
                if (x, y, z) not in b.b:
                    b.set(x, y, z, M(b, {'gray_concrete_powder': 3, 'light_gray_concrete_powder': 2, 'tuff': 2})())
                if (x, -1, z) not in b.b:
                    b.set(x, -1, z, 'tuff')
    return done(b, 7, Z1 + 6, 0.2)


def s3_colonnade(seed=13):
    """열주 잔해: 현무암 기둥 10개 줄(높이 10), 들보 조각, 셋은 쓰러지고 하나는 반쯤 부러짐."""
    b = Build('열주 잔해', seed)
    foundation(b, 0, 0, 22, 13, 2, FOUND, {'polished_tuff': 2, 'smooth_basalt': 2, 'cracked_deepslate_tiles': 1})
    fallen = b.rng.sample(range(10), 3)
    half = b.rng.choice([i for i in range(10) if i not in fallen])
    for i in range(10):
        x = 1 + i * 2 + (1 if i > 4 else 0)
        if i in fallen:
            b.set(x, 0, 6, BASE)
            d = b.rng.choice([1, -1])
            for k in range(1, 7):
                b.set(x, 0, 6 + d * k, 'polished_basalt[axis=z]' if k % 2 else 'basalt[axis=z]')
            b.set(x, 0, 6 + d * 7, CAP)
        else:
            h = 4 if i == half else 10
            column(b, x, 6, 0, h, SHAFT, base=BASE, cap=CAP if i != half else None)
    for i in range(9):
        x = 1 + i * 2 + (1 if i > 4 else 0)
        x2 = 1 + (i + 1) * 2 + (1 if i + 1 > 4 else 0)
        if (x, 9, 6) in b.b and (x2, 9, 6) in b.b:
            for xx in range(x, x2 + 1):
                b.set(xx, 10, 6, 'polished_tuff')
    return done(b, 11, 13, 0.25, (0, 0, 22, 13, 0.3), magma=2)


def s4_aqueduct(seed=14):
    """수도교 조각: 두꺼운 기둥 7개·아치, 위 물길 홈, 가운데 두 칸이 무너짐, 아래 잔해."""
    b = Build('수도교 잔해', seed)
    L, D = 33, 4
    for x in range(0, L + 1):
        for z in range(0, D + 1):
            b.set(x, -2, z, 'cobbled_deepslate')
    piers = list(range(0, L + 1, 6))
    for px in piers:
        fill(b, px, 0, 0, px + 1, 9, D, WALL)
    for x in range(0, L + 1):
        for z in range(0, D + 1):
            b.set(x, 10, z, M(b, WALL)())
        for z in (0, D):
            b.set(x, 11, z, 'polished_tuff')
        for z in range(1, D):
            b.set(x, 11, z, None)
        if x not in piers and x - 1 not in piers:
            k = x % 6
            if k in (2, 5):
                fac = 'west' if k == 2 else 'east'
                for z in range(0, D + 1):
                    b.set(x, 9, z, stairs(ARCH, fac, 'top'))
    gap = b.rng.choice([2, 3])
    clear(b, gap * 6 + 2, 9, 0, gap * 6 + 5, 11, D)
    for k in range(9):
        b.set(gap * 6 + b.rng.randint(0, 7), 0, b.rng.randint(-2, D + 2), b.rng.choice(DEBRIS))
    return done(b, L // 2, D, 0.2, (0, 0, L, D, 0.3))


def s5_tomb(seed=15):
    """길가 무덤(제단형): 세 단 받침 위 비석 제단, 둘레 낮은 담과 항아리, 초."""
    b = Build('길가 무덤', seed)
    foundation(b, 0, 0, 10, 10, 2, FOUND, {'polished_tuff': 2, 'smooth_basalt': 1})
    for x in range(0, 11):
        for z in range(0, 11):
            if (x in (0, 10) or z in (0, 10)) and not (z == 10 and x in (4, 5, 6)):
                b.set(x, 0, z, 'polished_tuff_wall')
    fill(b, 2, 0, 2, 8, 0, 7, 'polished_tuff')
    fill(b, 3, 1, 3, 7, 2, 6, 'tuff')
    fill(b, 4, 3, 3, 6, 4, 5, 'polished_tuff')
    b.set(5, 1, 7, 'chiseled_tuff'); b.set(5, 2, 7, 'chiseled_tuff')
    fill(b, 3, 3, 6, 7, 3, 6, slab('polished_tuff'))
    b.set(5, 5, 4, CAP); b.set(5, 6, 4, 'polished_basalt[axis=y]')
    b.set(3, 3, 6, candle(2)); b.set(7, 3, 6, candle(3))
    fill(b, 4, 1, 2, 6, 2, 2, 'red_terracotta')
    amphorae(b, [(1, 0, 1), (9, 0, 1), (1, 0, 9)])
    return done(b, 5, 10, 0.25, (0, 0, 10, 10, 0.3))


def s6_crater(seed=16):
    """화산탄 떨어진 자리: 반쯤 날아간 집 모서리, 검은 돌 둘레와 가운데 마그마, 박힌 큰 화산탄."""
    b = Build('화산탄 자리', seed)
    foundation(b, 0, 0, 11, 11, 2, FOUND, FLOOR)
    walls(b, 0, 0, 11, 11, 0, 6, WALL, corner=BASE)
    plaster_band(b, 0, 0, 11, 11, 0, 2)
    boom(b, 11, 2, 11, 7, debris=24)
    cx, cz = 16, 16
    for (x, z) in disk(cx, cz, 8):
        d = math.hypot(x - cx, z - cz)
        b.set(x, -2, z, 'blackstone')
        if d <= 2.2:
            b.set(x, -1, z, 'magma_block'); b.set(x, -2, z, 'magma_block')
        elif b.rng.random() < 0.8 - d * 0.05:
            b.set(x, -1, z, M(b, {'blackstone': 3, 'basalt[axis=y]': 2, 'tuff': 1})())
        else:
            b.set(x, -1, z, 'tuff')
    for (x, y, z) in [(x, y, z) for x in range(14, 19) for z in range(14, 19) for y in range(0, 4)
                      if math.hypot(x - 16, (y - 0.5) * 1.2, z - 16) <= 2.3]:
        b.set(x, y, z, M(b, {'blackstone': 2, 'basalt[axis=y]': 1, 'polished_blackstone': 1})())
    for (x, z) in ring(cx, cz, 6):
        if b.rng.random() < 0.4:
            b.set(x, 0, z, b.rng.choice(['blackstone', slab('blackstone'), 'basalt[axis=y]']))
    return done(b, 6, 11, 0.3)


def s7_fountain(seed=17):
    """길가 분수와 작은 신단: 돌 수조(마른 재), 얼굴 돌 기둥 둘, 옆 붉은 벽감에 초."""
    b = Build('길가 분수', seed)
    foundation(b, 0, 0, 10, 7, 2, FOUND, {'polished_tuff': 2, 'smooth_basalt': 1})
    for x in range(0, 8):
        for z in range(2, 7):
            if x in (0, 7) or z in (2, 6):
                b.set(x, 0, z, 'polished_tuff')
    fill(b, 1, 0, 3, 6, 0, 5, 'light_gray_concrete_powder')
    b.set(3, 0, 4, 'gray_concrete_powder')
    for x in (2, 5):
        b.set(x, 0, 1, 'polished_tuff'); b.set(x, 1, 1, 'chiseled_tuff'); b.set(x, 2, 1, 'polished_basalt[axis=y]')
        b.set(x, 3, 1, slab('polished_tuff')); b.set(x, 1, 2, 'polished_tuff_wall')
    fill(b, 2, 3, 1, 5, 3, 1, slab('polished_tuff'))
    fill(b, 9, 0, 1, 10, 3, 1, 'red_terracotta'); fill(b, 9, 4, 1, 10, 4, 1, slab('polished_blackstone'))
    b.set(9, 1, 2, slab('polished_tuff', 'top')); b.set(10, 1, 2, slab('polished_tuff', 'top'))
    b.set(9, 0, 2, 'polished_tuff'); b.set(10, 0, 2, 'polished_tuff'); b.set(9, 2, 2, candle(2))
    return done(b, 4, 7, 0.15)


def s8_tower_stump(seed=18):
    """무너진 감시탑: 둥근 탑 그루터기(반지름 5, 높이 10–15), 한쪽이 폭발로 뜯김, 안쪽 사다리·바닥."""
    b = Build('무너진 감시탑', seed)
    cx = cz = 6
    fill(b, -3, -1, -3, 15, -1, 17, {'cobbled_deepslate': 2, 'tuff': 2, 'gravel': 1})
    for (x, z) in disk(cx, cz, 5):
        b.set(x, -2, z, 'cobbled_deepslate'); b.set(x, -1, z, 'cobbled_deepslate')
    for (x, z) in ring(cx, cz, 5):
        top = 15 - int(abs(x - cx) + abs(z - cz) > 5) * 3
        for y in range(0, top):
            b.set(x, y, z, M(b, WALL2)() if y % 5 else 'polished_blackstone')
    clear(b, cx, 0, cz + 5, cx, 1, cz + 5)
    for y in (4, 9):
        for (x, z) in ((cx - 5, cz), (cx + 5, cz)):
            b.set(x, y, z, 'iron_bars'); b.set(x, y + 1, z, 'iron_bars')
    for (x, z) in disk(cx, cz, 4):
        b.set(x, 7, z, 'spruce_planks')
    for y in range(0, 12):
        b.set(cx, y, cz - 4, st('ladder', facing='south', waterlogged=False))
    b.set(cx, 7, cz - 4, st('ladder', facing='south', waterlogged=False))
    boom(b, cx + 4, 12, cz - 3, 5, debris=16)
    ragged(b, 1, 1, 11, 11, 2, 0.5)
    return done(b, cx, cz + 5, 0.25, (0, 0, 12, 12, 0.3), magma=2)


def s9_horrea(seed=19):
    """곡물 창고: 긴 건물(안쪽 짙은 나무 기둥 줄), 지붕 가운데가 내려앉음, 건초·통 더미, 앞 짐 내리는 단."""
    b = Build('곡물 창고', seed)
    X0, X1, Z0, Z1 = 0, 25, 0, 11
    foundation(b, X0, Z0, X1, Z1 + 2, 2, FOUND, {'cobbled_deepslate': 2, 'tuff': 1, 'gravel': 1})
    walls(b, X0, Z0, X1, Z1, 0, 6, WALL, corner=BASE)
    plaster_band(b, X0, Z0, X1, Z1, 0, 1)
    for x in (6, 12, 19):
        opening(b, x, 0, Z1, x + 1, 3, Z1)
    windows(b, X0, Z0, X1, Z1, 4, 2, pane='iron_bars')
    for x in range(3, 24, 4):
        column(b, x, 6, 0, 7, {'stripped_dark_oak_log[axis=y]': 3, 'dark_oak_log[axis=y]': 1})
    for x in range(1, 25):
        b.set(x, 7, 6, 'stripped_dark_oak_log[axis=x]')
    for (x, z) in [(1, 1), (1, 2), (2, 1), (22, 1), (23, 1), (23, 2), (22, 9), (2, 9), (3, 9)]:
        b.set(x, 0, z, 'hay_block[axis=y]')
    b.set(1, 1, 1, 'hay_block[axis=y]'); b.set(23, 1, 1, 'hay_block[axis=y]')
    barrels(b, [(10, 0, 1), (11, 0, 1), (10, 1, 1), (15, 0, 1)])
    fill(b, 5, 0, Z1 + 1, 20, 0, Z1 + 2, slab('polished_tuff'))
    tile_roof(b, X0, Z0, X1, Z1, 7, axis='x', over=1,
              keep=lambda x, y, z: not (9 <= x <= 16 and b.rng.random() < 0.85))
    for k in range(10):
        b.set(b.rng.randint(9, 16), 0, b.rng.randint(1, 10), b.rng.choice([stairs(ROOF, 'north'), slab(ROOF), 'basalt[axis=x]']))
    return done(b, 12, Z1 + 2, 0.3, (0, 0, 25, 13, 0.2))


def s10_winepress(seed=20):
    """포도주 압착장: 돌담 마당, 나무 들보 압착기 둘, 땅에 묻힌 큰 항아리 줄, 작은 저장 칸."""
    b = Build('포도주 압착장', seed)
    X0, X1, Z0, Z1 = 0, 17, 0, 13
    foundation(b, X0, Z0, X1, Z1, 2, FOUND, {'polished_tuff': 1, 'cobbled_deepslate': 1, 'tuff': 1})
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            if x in (X0, X1) or z in (Z0, Z1):
                for y in range(0, b.rng.randint(1, 3)):
                    b.set(x, y, z, M(b, WALL2)())
    clear(b, 7, 0, Z1, 9, 2, Z1)
    for zc in (3, 9):
        column(b, 2, zc - 2, 0, 5, WALL); column(b, 2, zc + 2, 0, 5, WALL)
        for z in range(zc - 3, zc + 4):
            b.set(2, 5, z, 'stripped_dark_oak_log[axis=z]')
        fill(b, 1, 0, zc - 1, 3, 0, zc + 1, slab('smooth_stone'))
        b.set(2, 0, zc, 'cauldron')
    for x in (7, 9, 11):
        for z in (3, 5, 7):
            b.set(x, -1, z, 'cauldron')
    amphorae(b, [(13, 0, 9), (14, 0, 9), (13, 0, 10), (14, 1, 9)])
    walls(b, 12, 0, 17, 5, 0, 4, WALL)
    flat_roof(b, 12, 0, 17, 5, 5, slab('polished_tuff'))
    opening(b, 14, 0, 5, 15, 2, 5)
    barrels(b, [(13, 0, 1), (14, 0, 1), (16, 0, 1), (16, 1, 1)])
    return done(b, 8, Z1, 0.25, (0, 0, 17, 13, 0.2))


DESIGNS = [
    ('vol_v1_trade', '화산 중턱 1. 교역소(시장 회랑) — 무역', v1_trade),
    ('vol_v2_shop_food', '화산 중턱 2. 음식 판매대 — 상점', v2_shop_food),
    ('vol_v3_shop_bakery', '화산 중턱 3. 빵집·방앗간 — 상점', v3_shop_bakery),
    ('vol_v4_temple', '화산 중턱 4. 신전', v4_temple),
    ('vol_v5_domus', '화산 중턱 5. 저택(아트리움)', v5_domus),
    ('vol_v6_gate', '화산 중턱 6. 성문', v6_gate),
    ('vol_v7_smithy', '화산 중턱 7. 대장간 — 대장간', v7_smithy),
    ('vol_v8_alchemy', '화산 중턱 8. 연금술 연구소 — 연금술', v8_alchemy),
    ('vol_v9_kitchen', '화산 중턱 9. 공동 취사장 — 요리', v9_kitchen),
    ('vol_v10_baths', '화산 중턱 10. 목욕탕(온천)', v10_baths),
    ('vol_s1_house_blast', '화산 곳곳 1. 폭발 맞은 집', s1_house_blast),
    ('vol_s2_house_buried', '화산 곳곳 2. 재에 묻힌 집', s2_house_buried),
    ('vol_s3_colonnade', '화산 곳곳 3. 열주 잔해', s3_colonnade),
    ('vol_s4_aqueduct', '화산 곳곳 4. 수도교 잔해', s4_aqueduct),
    ('vol_s5_tomb', '화산 곳곳 5. 길가 무덤', s5_tomb),
    ('vol_s6_crater', '화산 곳곳 6. 화산탄 떨어진 자리', s6_crater),
    ('vol_s7_fountain', '화산 곳곳 7. 길가 분수·신단', s7_fountain),
    ('vol_s8_tower_stump', '화산 곳곳 8. 무너진 감시탑', s8_tower_stump),
    ('vol_s9_horrea', '화산 곳곳 9. 곡물 창고', s9_horrea),
    ('vol_s10_winepress', '화산 곳곳 10. 포도주 압착장', s10_winepress),
]
