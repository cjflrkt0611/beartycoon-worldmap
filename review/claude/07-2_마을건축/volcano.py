"""화산 폐마을(모티브: 폼페이 + 중세) 16종.
중턱 마을 6종(교역 1·상점 2 포함) + 화산 곳곳 10종. 모두 남쪽(+Z)이 앞, 원점 = 앞쪽 가운데 땅 위.
"""
from kit import *  # noqa: F401,F403
from kit import (Build, st, stairs, slab, log, lantern, chain, candle, trapdoor, name_of, foundation, fill, clear,
                 walls, band, door, opening, windows, gable, hip, flat_roof, column, disk, ring, cylinder, dome,
                 explode, collapse_above, ash, ground_ash, finish, M)

WALL = {'stone_bricks': 5, 'cracked_stone_bricks': 4, 'tuff_bricks': 2}
WALL2 = {'cracked_stone_bricks': 5, 'stone_bricks': 3, 'tuff_bricks': 1, 'cobblestone': 1}
RED = {'red_terracotta': 4, 'terracotta': 1}
FLOOR = {'polished_andesite': 3, 'tuff_bricks': 2, 'stone_bricks': 1}
TILE = 'brick'          # 기와(붉은 벽돌 계단)
SHAFT = {'polished_tuff': 4, 'tuff': 1}
CAP = 'chiseled_tuff'


def ragged(b, x0, z0, x1, z1, drop, chance=0.5):
    """둘레 벽 윗부분을 들쭉날쭉 무너뜨린다."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if not (x in (x0, x1) or z in (z0, z1)):
                continue
            if b.rng.random() > chance:
                continue
            col = sorted(p[1] for p in b.b if p[0] == x and p[2] == z and p[1] >= 0)
            for _ in range(b.rng.randint(1, drop)):
                if not col:
                    break
                y = col.pop()
                if (x, y + 1, z) in b.b:
                    break
                b.b.pop((x, y, z), None)


def shop_counter(b, x0, x1, z, y, dolia=()):
    """앞 판매대(L자 아님 간단형). dolia: 큰 항아리(가마솥) 자리 x."""
    for x in range(x0, x1 + 1):
        b.set(x, y, z, 'cauldron' if x in dolia else 'polished_diorite')


def done(b, ox, oz, ash_c=0.3, ground=None):
    collapse_above(b)
    if ground:
        ground_ash(b, *ground)
    ash(b, ash_c)
    b.connect()
    b.shift(-ox, -oz)
    return b


# ================= 중턱 마을 6종 =================
def v1_trade(seed=1):
    """교역소(시장 회랑): 네모 안뜰을 기둥 회랑이 두르고, 양옆에 가게 칸, 가운데 둥근 정자 터, 남쪽 아치 문."""
    b = Build('화산 교역소', seed)
    X0, X1, Z0, Z1 = 0, 20, 0, 16
    foundation(b, X0, Z0, X1, Z1, 2, 'cobblestone', FLOOR)
    walls(b, X0, Z0, X1, Z1, 0, 5, WALL, corner='tuff_bricks')
    band(b, X0, Z0, X1, Z1, 0, RED)
    # 남쪽 아치 문(가운데 3칸)
    opening(b, 9, 0, Z1, 11, 3, Z1, arch='stone_brick')
    fill(b, 8, 6, Z1, 12, 6, Z1, 'chiseled_tuff_bricks')
    # 가게 칸: 동·서쪽 벽 안쪽에 칸막이 벽 4칸씩, 안뜰 쪽으로 열림
    for xs, xi in ((range(1, 5), 4), (range(16, 20), 16)):
        for zc in (1, 5, 9, 13):
            for x in xs:
                for y in range(0, 4):
                    b.set(x, y, zc - 1 if zc > 1 else 0, M(b, WALL)())
            # 가게 앞 판매대
            b.set(xi, 0, zc + 1, 'polished_diorite')
        for x in xs:  # 가게 지붕(평지붕)
            for z in range(1, Z1):
                b.set(x, 4, z, slab('tuff_brick', 'top'))
    # 회랑 기둥(안뜰 둘레)
    for x in range(6, 15, 2):
        for z in (3, 13):
            column(b, x, z, 0, 4, SHAFT, base='tuff_bricks', cap=CAP)
    for z in range(5, 13, 2):
        for x in (6, 14):
            column(b, x, z, 0, 4, SHAFT, base='tuff_bricks', cap=CAP)
    # 회랑 들보 일부
    for x in range(6, 15):
        b.set(x, 4, 3, 'tuff_bricks'); b.set(x, 4, 13, 'tuff_bricks')
    # 가운데 둥근 정자 터(받침 + 기둥 그루터기 6)
    for (x, z) in disk(10, 8, 3):
        b.set(x, 0, z, 'smooth_stone_slab[type=bottom,waterlogged=false]')
    for (x, z) in [(10, 5), (13, 7), (13, 9), (10, 11), (7, 9), (7, 7)]:
        column(b, x, z, 0, b.rng.randint(1, 3), SHAFT, base='tuff_bricks')
    b.set(10, 1, 8, 'smithing_table')         # 저울대
    # 짐: 건초·판자 상자
    for (x, z) in [(2, 3), (3, 3), (2, 7), (18, 11), (18, 15), (17, 15)]:
        b.set(x, 0, z, b.rng.choice(['hay_block', 'spruce_planks', 'composter[level=0]']))
    for (x, z) in [(2, 3), (18, 15)]:
        b.set(x, 1, z, 'hay_block')
    # 지붕(박공 기와)은 북쪽 줄만 남음
    gable(b, 0, 0, 20, 2, 6, TILE, axis='x', over=0, gable_mat=WALL,
          keep=lambda x, y, z: b.rng.random() < 0.8)
    explode(b, 17, 5, 3, 4, debris=14, magma=0)
    ragged(b, X0, Z0, X1, Z1, 3, 0.5)
    return done(b, 10, Z1, 0.3, (0, 0, 20, 16, 0.25))


def v2_shop_food(seed=2):
    """상점: 길가 음식 판매대(폼페이 테르모폴리움). 앞쪽 L자 대리석 판매대에 큰 항아리 3개, 뒤 부엌, 2층 발코니."""
    b = Build('화산 음식 판매대', seed)
    X0, X1, Z0, Z1 = 0, 10, 0, 8
    foundation(b, X0, Z0, X1, Z1, 2, 'cobblestone', FLOOR)
    walls(b, X0, Z0, X1, Z1, 0, 4, WALL)
    band(b, X0, Z0, X1, Z1, 0, RED)
    clear(b, 1, 0, Z1, 9, 3, Z1)               # 길 쪽은 통째로 열림
    for x in (0, 10):
        b.set(x, 4, Z1, 'tuff_bricks')
    fill(b, 0, 4, Z1, 10, 4, Z1, 'stone_bricks')  # 앞 들보
    # L자 판매대
    shop_counter(b, 1, 6, 6, 0, dolia=(2, 4))
    b.set(6, 0, 5, 'polished_diorite'); b.set(6, 0, 4, 'cauldron')
    for x in (1, 3, 5):
        b.set(x, 1, 6, b.rng.choice(['flower_pot', 'potted_dead_bush', candle(1)]))
    # 가게 신단(라라리움): 뒷벽 붉은 벽감에 초
    b.set(5, 1, 0, 'red_terracotta'); b.set(5, 2, 0, 'chiseled_tuff_bricks'); b.set(5, 2, 1, candle(2))
    b.set(5, 1, 1, slab('tuff_brick', 'top'))
    # 안쪽 칸막이 + 부엌 화덕
    for z in range(1, 4):
        b.set(7, 0, z, M(b, WALL)()); b.set(7, 1, z, M(b, WALL)())
    fill(b, 8, 0, 1, 9, 1, 1, 'bricks'); b.set(9, 2, 1, 'bricks')
    b.set(8, 0, 2, 'cauldron')
    # 2층 바닥 + 발코니
    fill(b, 1, 4, 1, 9, 4, 5, 'spruce_planks')
    for x in range(0, 11):
        b.set(x, 4, Z1 + 1, slab('spruce'))
        if x % 2 == 0:
            b.set(x, 5, Z1 + 1, 'spruce_fence')
    walls(b, X0, Z0, X1, 5, 5, 7, WALL)
    windows(b, X0, Z0, X1, 5, 6, 3, pane='iron_bars')
    gable(b, 0, 0, 10, 5, 8, TILE, axis='x', over=1, gable_mat=WALL,
          keep=lambda x, y, z: not (x > 6 and b.rng.random() < 0.7))
    ragged(b, X0, Z0, X1, 5, 2, 0.3)
    return done(b, 5, Z1, 0.3)


def v3_shop_bakery(seed=3):
    """상점: 빵집·방앗간(폼페이 제빵소). 모래시계 모양 맷돌 3개, 벽돌 화덕, 앞 판매 칸."""
    b = Build('화산 빵집', seed)
    X0, X1, Z0, Z1 = 0, 12, 0, 10
    foundation(b, X0, Z0, X1, Z1, 2, 'cobblestone', {'tuff_bricks': 2, 'polished_andesite': 2, 'cobblestone': 1})
    walls(b, X0, Z0, X1, Z1, 0, 5, WALL)
    band(b, X0, Z0, X1, Z1, 0, RED)
    # 앞 판매 칸(서쪽 4칸) + 출입문
    for z in range(6, Z1):
        b.set(4, 0, z, M(b, WALL)()); b.set(4, 1, z, M(b, WALL)()); b.set(4, 2, z, M(b, WALL)())
    clear(b, 1, 0, Z1, 3, 2, Z1)
    shop_counter(b, 1, 3, Z1, 0)
    b.set(2, 1, Z1, 'flower_pot')
    opening(b, 7, 0, Z1, 8, 2, Z1)
    # 맷돌(현무암 받침 + 위 모래시계)
    for (x, z) in [(6, 5), (9, 5), (6, 2)]:
        b.set(x, 0, z, 'polished_basalt[axis=y]'); b.set(x, 1, z, 'tuff_brick_wall'); b.set(x, 2, z, 'basalt[axis=y]')
    # 벽돌 화덕(뒤 동쪽)
    fill(b, 9, 0, 1, 11, 2, 3, 'bricks')
    clear(b, 10, 0, 3, 10, 1, 3)
    b.set(10, 3, 2, 'bricks'); b.set(10, 4, 2, 'bricks'); b.set(10, 5, 2, 'bricks'); b.set(10, 6, 2, 'bricks')
    b.set(11, 3, 1, slab('brick')); b.set(9, 3, 1, slab('brick'))
    # 반죽대·자루
    b.set(1, 0, 1, 'crafting_table'); b.set(2, 0, 1, 'hay_block'); b.set(1, 0, 2, 'hay_block')
    hip(b, 0, 0, 12, 10, 6, TILE, corner='bricks', over=0,
        keep=lambda x, y, z: b.rng.random() < 0.55 and not (z < 5 and x < 6))
    explode(b, 3, 4, 2, 3, debris=8)
    ragged(b, X0, Z0, X1, Z1, 2, 0.4)
    return done(b, 4, Z1, 0.35)


def v4_temple(seed=4):
    """신전: 3단 높은 기단, 앞 계단, 앞 기둥 6 + 옆 기둥, 안쪽 성소. 지붕은 거의 없고 기둥 하나는 쓰러짐."""
    b = Build('화산 신전', seed)
    X0, X1, Z0, Z1 = 0, 12, 0, 18
    foundation(b, X0, Z0, X1, Z1, 2, 'cobblestone')
    # 기단(높이 3): 앞은 계단
    for y in range(0, 3):
        for x in range(X0, X1 + 1):
            for z in range(Z0, Z1 - 3 + y + 1 if False else Z1 - 3 + 1):
                b.set(x, y, z, M(b, {'tuff_bricks': 4, 'stone_bricks': 2, 'cracked_stone_bricks': 2})())
    for k in range(3):
        for x in range(2, X1 - 1):
            b.set(x, k, Z1 - 2 + k, stairs('tuff_brick', 'north'))
            for y in range(0, k):
                b.set(x, y, Z1 - 2 + k, 'tuff_bricks')
    # 기단 윗면 바닥
    fill(b, 1, 2, 1, X1 - 1, 2, Z1 - 4, {'polished_andesite': 3, 'chiseled_tuff_bricks': 1, 'tuff_bricks': 2})
    # 앞 기둥 6 + 옆 기둥
    for x in (1, 3, 5, 7, 9, 11):
        column(b, x, Z1 - 4, 3, 7, SHAFT, base='tuff_bricks', cap=CAP)
    for z in range(Z1 - 6, 8, -2):
        for x in (1, 11):
            column(b, x, z, 3, 7, SHAFT, base='tuff_bricks', cap=CAP)
    # 성소 벽(뒤쪽)
    walls(b, 2, 1, 10, 8, 3, 9, WALL)
    opening(b, 5, 3, 8, 7, 6, 8, arch='stone_brick')
    b.set(6, 3, 2, 'chiseled_tuff_bricks'); b.set(6, 4, 2, 'chiseled_tuff_bricks'); b.set(6, 5, 2, candle(4))
    # 처마 들보와 남은 지붕 조각
    for x in range(1, 12):
        b.set(x, 10, Z1 - 4, 'tuff_bricks')
    gable(b, 1, 1, 11, Z1 - 4, 10, TILE, axis='z', over=0, gable_mat=WALL,
          keep=lambda x, y, z: z < 6 and b.rng.random() < 0.75)
    # 앞 제단
    b.set(6, 0, Z1 + 2, 'chiseled_tuff_bricks'); b.set(6, 1, Z1 + 2, slab('tuff_brick'))
    explode(b, 9, 9, 10, 4, debris=16)
    # 쓰러진 기둥: 기단 옆 땅에 누운 기둥 마디
    for k in range(5):
        b.set(X1 + 2, 0, 9 + k, 'polished_tuff' if k % 2 else 'tuff')
    b.set(X1 + 2, 0, 15, CAP)
    return done(b, 6, Z1, 0.3, (0, 0, 12, 18, 0.2))


def v5_domus(seed=5):
    """저택: 남쪽 좁은 현관 → 가운데 아트리움(빗물 수조) → 뒤 정원 기둥 회랑. 앞쪽은 2층, 서쪽은 폭발로 무너짐."""
    b = Build('화산 저택', seed)
    X0, X1, Z0, Z1 = 0, 16, 0, 14
    foundation(b, X0, Z0, X1, Z1, 2, 'cobblestone', FLOOR)
    walls(b, X0, Z0, X1, Z1, 0, 4, WALL)
    band(b, X0, Z0, X1, Z1, 0, RED)
    door(b, 8, 0, Z1, 'south', 'dark_oak')
    b.set(8, 2, Z1, 'chiseled_tuff_bricks')
    # 앞 방들(가게 2칸 포함: 길 쪽으로 열림)
    for x in (4, 7, 9, 12):
        for z in range(10, Z1):
            for y in range(0, 4):
                b.set(x, y, z, M(b, WALL)())
    clear(b, 1, 0, Z1, 3, 2, Z1); clear(b, 13, 0, Z1, 15, 2, Z1)
    # 아트리움 둘레 방 벽
    walls(b, 4, 4, 12, 10, 0, 3, WALL)
    opening(b, 8, 0, 10, 8, 2, 10)
    opening(b, 7, 0, 4, 9, 2, 4)
    # 빗물 수조(바닥 한 칸 낮음 = 땅 높이 아래로 판 홈은 못 하니 둘레 턱)
    for (x, z) in [(x, z) for x in range(6, 11) for z in range(6, 9)]:
        if x in (6, 10) or z in (6, 8):
            b.set(x, 0, z, slab('tuff_brick'))
    b.set(8, -1, 7, 'chiseled_tuff_bricks')
    # 아트리움 지붕: 가운데가 뚫린 모임지붕
    hip(b, 4, 4, 12, 10, 4, TILE, corner='bricks', over=1,
        keep=lambda x, y, z: not (6 <= x <= 10 and 6 <= z <= 8) and y <= 5)
    # 뒤 정원 기둥 회랑
    for x in range(2, 15, 3):
        column(b, x, 2, 0, 4, SHAFT, base='tuff_bricks', cap=CAP)
    for x in range(2, 15):
        b.set(x, 4, 2, slab('tuff_brick'))
    # 앞쪽 2층
    walls(b, X0, 10, X1, Z1, 5, 8, WALL)
    fill(b, 1, 4, 11, X1 - 1, 4, Z1 - 1, 'spruce_planks')
    windows(b, X0, 10, X1, Z1, 6, 3, pane='iron_bars')
    gable(b, 0, 10, 16, 14, 9, TILE, axis='x', over=1, gable_mat=WALL,
          keep=lambda x, y, z: b.rng.random() < 0.85)
    explode(b, 2, 4, 9, 5, debris=16)
    ragged(b, X0, Z0, X1, Z1, 2, 0.35)
    return done(b, 8, Z1, 0.3, (0, 0, 16, 14, 0.2))


def v6_gate(seed=6):
    """성문: 네모 탑 2개 + 가운데 아치 통로 + 위 성가퀴 길, 양옆 성벽 그루터기. 동쪽 탑 꼭대기는 날아감."""
    b = Build('화산 성문', seed)
    foundation(b, -2, 0, 18, 6, 3, 'cobblestone')
    for (x0, x1) in ((0, 5), (11, 16)):
        walls(b, x0, 0, x1, 6, 0, 9, WALL, corner='tuff_bricks')
        fill(b, x0 + 1, 0, 1, x1 - 1, 0, 5, 'cobblestone')
        fill(b, x0 + 1, 5, 1, x1 - 1, 5, 5, 'spruce_planks')
        for y in (3, 7):
            for (x, z) in [((x0 + x1) // 2, 0), ((x0 + x1) // 2, 6), (x0, 3), (x1, 3)]:
                b.set(x, y, z, 'iron_bars'); b.set(x, y + 1, z, 'iron_bars')
        for x in range(x0, x1 + 1):
            for z in (0, 6):
                if x % 2 == 0:
                    b.set(x, 10, z, 'tuff_brick_wall')
        for z in range(0, 7):
            for x in (x0, x1):
                if z % 2 == 0:
                    b.set(x, 10, z, 'tuff_brick_wall')
    # 가운데 통로 벽 + 아치
    fill(b, 6, 0, 0, 10, 7, 6, WALL)
    clear(b, 7, 0, 0, 9, 4, 6)
    for z in range(0, 7):
        b.set(7, 4, z, stairs('stone_brick', 'west', 'top')); b.set(9, 4, z, stairs('stone_brick', 'east', 'top'))
    for x in range(6, 11):
        b.set(x, 8, 0, 'tuff_brick_wall' if x % 2 == 0 else None); b.set(x, 8, 6, 'tuff_brick_wall' if x % 2 == 0 else None)
    b.set(8, 5, 6, 'chiseled_tuff_bricks')
    b.set(8, 3, 3, lantern(True)); b.set(8, 4, 3, chain())
    b.set(8, 4, 3, None); b.set(8, 4, 3, chain()); b.set(8, 5, 3, 'stone_bricks')
    # 성벽 그루터기
    for x in list(range(-2, 0)) + list(range(17, 19)):
        for y in range(0, b.rng.randint(3, 6)):
            for z in (2, 3, 4):
                b.set(x, y, z, M(b, WALL2)())
    explode(b, 15, 9, 2, 4, debris=14)
    ragged(b, -2, 2, 18, 4, 2, 0.4)
    return done(b, 8, 6, 0.25)


# ================= 화산 곳곳 10종 =================
def s1_house_blast(seed=11):
    """작은 집, 지붕 모서리에 화산탄을 맞아 크게 뚫림."""
    b = Build('폭발 맞은 작은 집', seed)
    foundation(b, 0, 0, 6, 6, 2, 'cobblestone', FLOOR)
    walls(b, 0, 0, 6, 6, 0, 4, WALL)
    band(b, 0, 0, 6, 6, 0, RED)
    door(b, 3, 0, 6, 'south', 'spruce')
    windows(b, 0, 0, 6, 6, 2, 3, pane='iron_bars')
    gable(b, 0, 0, 6, 6, 5, TILE, axis='x', over=1, gable_mat=WALL)
    explode(b, 5, 6, 1, 3.5, debris=12)
    return done(b, 3, 6, 0.4, (-2, -2, 8, 8, 0.0))


def s2_house_buried(seed=12):
    """화산재에 1층이 반쯤 묻힌 2층 집. 2층 창으로 드나듦."""
    b = Build('재에 묻힌 집', seed)
    foundation(b, 0, 0, 8, 6, 2, 'cobblestone', FLOOR)
    walls(b, 0, 0, 8, 6, 0, 7, WALL)
    band(b, 0, 0, 8, 6, 0, RED)
    fill(b, 1, 3, 1, 7, 3, 5, 'spruce_planks')
    windows(b, 0, 0, 8, 6, 5, 3, pane='iron_bars')
    opening(b, 4, 4, 6, 4, 5, 6)
    gable(b, 0, 0, 8, 6, 8, TILE, axis='x', over=1, gable_mat=WALL,
          keep=lambda x, y, z: not (x <= 2 and b.rng.random() < 0.8))
    # 재 언덕: 집 둘레를 높이 1–3으로 덮음(바깥으로 낮아짐)
    import math as _m
    for x in range(-4, 13):
        for z in range(-4, 11):
            inside = 0 <= x <= 8 and 0 <= z <= 6
            if inside and not (x in (0, 8) or z in (0, 6)):
                h = 2 if b.rng.random() < 0.6 else 1
            elif inside:
                continue
            else:
                dx = max(0 - x, x - 8, 0); dz = max(0 - z, z - 6, 0)
                h = int(round(3.2 - 0.75 * _m.hypot(dx, dz) + b.rng.uniform(-0.6, 0.6)))
            for y in range(0, max(0, h)):
                if (x, y, z) not in b.b:
                    b.set(x, y, z, M(b, {'gray_concrete_powder': 3, 'light_gray_concrete_powder': 2, 'tuff': 1})())
    return done(b, 4, 6, 0.2)


def s3_colonnade(seed=13):
    """열주 잔해: 기둥 7개 줄, 들보 조각, 둘은 쓰러지고 하나는 반쯤 부러짐."""
    b = Build('열주 잔해', seed)
    foundation(b, 0, 0, 14, 4, 2, 'cobblestone', {'polished_andesite': 2, 'tuff_bricks': 2, 'cracked_stone_bricks': 1})
    fallen = b.rng.sample(range(7), 2)
    half = b.rng.choice([i for i in range(7) if i not in fallen])
    for i in range(7):
        x = 1 + i * 2
        if i in fallen:
            b.set(x, 0, 2, 'tuff_bricks')
            d = b.rng.choice([1, -1])
            for k in range(1, 6):
                b.set(x, 0, 2 + d * k, 'polished_tuff' if k % 2 else 'tuff')
            b.set(x, 0, 2 + d * 6, CAP)
        else:
            h = 3 if i == half else 7
            column(b, x, 2, 0, h, SHAFT, base='tuff_bricks', cap=CAP if i != half else None)
    for i in range(6):
        x = 1 + i * 2
        if (x, 6, 2) in b.b and (x + 2, 6, 2) in b.b:
            for xx in range(x, x + 3):
                b.set(xx, 7, 2, 'tuff_bricks')
    return done(b, 7, 4, 0.25)


def s4_aqueduct(seed=14):
    """수도교 조각: 기둥 5개·아치, 위 물길 홈, 가운데 한 칸이 무너짐."""
    b = Build('수도교 잔해', seed)
    L = 20
    for x in range(0, L + 1):
        for z in range(0, 3):
            b.set(x, -2, z, 'cobblestone')
    piers = list(range(0, L + 1, 5))
    for px in piers:
        fill(b, px, 0, 0, px, 6, 2, WALL)
    for x in range(0, L + 1):
        for z in range(0, 3):
            b.set(x, 7, z, M(b, WALL)())
        b.set(x, 8, 0, 'tuff_bricks'); b.set(x, 8, 2, 'tuff_bricks')
        if x not in piers:
            k = min(x % 5, 5 - x % 5)
            if k == 1:
                fac = 'west' if x % 5 == 1 else 'east'
                for z in range(0, 3):
                    b.set(x, 6, z, stairs('stone_brick', fac, 'top'))
    gap = b.rng.choice([1, 2])
    clear(b, gap * 5 + 1, 6, 0, gap * 5 + 4, 8, 2)
    for k in range(5):
        b.set(gap * 5 + b.rng.randint(1, 4), 0, b.rng.randint(-1, 3), b.rng.choice(['cracked_stone_bricks', slab('stone_brick'), 'tuff_bricks']))
    return done(b, L // 2, 2, 0.2)


def s5_tomb(seed=15):
    """길가 무덤(제단형): 두 단 받침 위 비석 제단, 둘레 낮은 담, 초."""
    b = Build('길가 무덤', seed)
    foundation(b, 0, 0, 6, 6, 2, 'cobblestone', {'tuff_bricks': 2, 'polished_andesite': 1})
    for x in range(0, 7):
        for z in range(0, 7):
            if x in (0, 6) or z in (0, 6):
                if not (z == 6 and x == 3):
                    b.set(x, 0, z, 'tuff_brick_wall')
    fill(b, 2, 0, 2, 4, 0, 4, 'tuff_bricks')
    fill(b, 2, 1, 2, 4, 2, 3, 'polished_tuff')
    b.set(3, 1, 4, 'chiseled_tuff_bricks'); b.set(3, 2, 4, 'chiseled_tuff_bricks')
    fill(b, 2, 3, 2, 4, 3, 3, slab('tuff_brick'))
    b.set(3, 4, 2, CAP)
    b.set(2, 1, 4, candle(2)); b.set(4, 1, 4, candle(1))
    return done(b, 3, 6, 0.25)


def s6_crater(seed=16):
    """화산탄 떨어진 자리: 검은 돌 둘레와 가운데 마그마, 반쯤 날아간 집 모서리, 박힌 화산탄."""
    b = Build('화산탄 자리', seed)
    # 집 모서리(ㄱ자 벽)
    foundation(b, 0, 0, 7, 7, 2, 'cobblestone', FLOOR)
    walls(b, 0, 0, 7, 7, 0, 4, WALL)
    band(b, 0, 0, 7, 7, 0, RED)
    explode(b, 7, 1, 7, 5, debris=18, magma=0)
    # 둘레 그을린 땅·마그마
    cx, cz = 9, 9
    for (x, z) in disk(cx, cz, 4):
        d = ((x - cx) ** 2 + (z - cz) ** 2) ** 0.5
        if d <= 1.5:
            b.set(x, -1, z, 'magma_block'); b.set(x, -2, z, 'magma_block')
        elif b.rng.random() < 0.8:
            b.set(x, -1, z, M(b, {'blackstone': 3, 'basalt[axis=y]': 2, 'tuff': 1})())
    # 박힌 화산탄(검은 바위 덩어리)
    for (x, y, z) in [(9, 0, 9), (10, 0, 9), (9, 0, 10), (10, 0, 10), (9, 1, 9), (10, 1, 10), (9, 1, 10)]:
        b.set(x, y, z, M(b, {'blackstone': 2, 'basalt[axis=y]': 1, 'polished_blackstone': 1})())
    for (x, z) in ring(cx, cz, 3):
        if b.rng.random() < 0.35:
            b.set(x, 0, z, b.rng.choice(['blackstone', slab('blackstone'), 'basalt[axis=y]']))
    return done(b, 4, 7, 0.3)


def s7_fountain(seed=17):
    """길가 분수와 작은 신단: 돌 수조(마른 재), 얼굴 돌 기둥, 옆 벽감에 초."""
    b = Build('길가 분수', seed)
    foundation(b, 0, 0, 6, 4, 2, 'cobblestone', {'polished_andesite': 2, 'tuff_bricks': 1})
    for x in range(0, 5):
        for z in range(1, 4):
            if x in (0, 4) or z in (1, 3):
                b.set(x, 0, z, 'tuff_bricks')
    for x in range(1, 4):
        b.set(x, 0, 2, 'light_gray_concrete_powder')
    b.set(2, 0, 0, 'polished_tuff'); b.set(2, 1, 0, 'chiseled_tuff'); b.set(2, 2, 0, slab('tuff_brick'))
    b.set(2, 1, 1, 'tuff_brick_wall')
    # 옆 신단
    fill(b, 6, 0, 1, 6, 2, 1, 'red_terracotta'); b.set(6, 3, 1, stairs('brick', 'south'))
    b.set(6, 1, 2, slab('tuff_brick', 'top')); b.set(6, 0, 2, 'tuff_bricks'); b.set(6, 2, 2, candle(1))
    return done(b, 2, 4, 0.15)


def s8_tower_stump(seed=18):
    """무너진 감시탑: 둥근 탑 그루터기(높이 6–10), 한쪽이 폭발로 뜯김, 안쪽 사다리."""
    b = Build('무너진 감시탑', seed)
    for (x, z) in disk(3, 3, 3):
        b.set(x, -2, z, 'cobblestone'); b.set(x, -1, z, 'cobblestone')
    for (x, z) in ring(3, 3, 3):
        top = 10 - int(abs(x - 3) + abs(z - 3) > 3) * 2
        for y in range(0, top):
            b.set(x, y, z, M(b, WALL2)())
    clear(b, 3, 0, 6, 3, 1, 6)
    for y in (3, 6):
        b.set(0, y, 3, 'iron_bars'); b.set(6, y, 3, 'iron_bars')
    fill(b, 1, 5, 1, 5, 5, 5, 'spruce_planks')
    for (x, z) in disk(3, 3, 1):
        b.set(x, 5, z, 'spruce_planks')
    for y in range(0, 5):
        b.set(3, y, 1, st('ladder', facing='south', waterlogged=False))
    b.set(3, 5, 1, None)
    explode(b, 5, 8, 1, 3.5, debris=12)
    ragged(b, 0, 0, 6, 6, 2, 0.5)
    return done(b, 3, 6, 0.25)


def s9_horrea(seed=19):
    """곡물 창고: 긴 건물, 안쪽 기둥 줄, 지붕 가운데가 내려앉음, 건초 더미."""
    b = Build('곡물 창고', seed)
    foundation(b, 0, 0, 14, 6, 2, 'cobblestone', {'cobblestone': 2, 'tuff_bricks': 1, 'gravel': 1})
    walls(b, 0, 0, 14, 6, 0, 4, WALL)
    for x in (4, 7, 10):
        opening(b, x, 0, 6, x, 2, 6)
    windows(b, 0, 0, 14, 6, 3, 2, pane='iron_bars')
    for x in range(2, 14, 3):
        column(b, x, 3, 0, 5, {'stripped_dark_oak_log[axis=y]': 3, 'dark_oak_log[axis=y]': 1})
    for x in range(1, 14):
        b.set(x, 5, 3, 'stripped_dark_oak_log[axis=x]')
    for (x, z) in [(1, 1), (1, 2), (2, 1), (12, 1), (13, 1), (13, 2), (12, 5)]:
        b.set(x, 0, z, 'hay_block')
    b.set(1, 1, 1, 'hay_block'); b.set(13, 1, 1, 'hay_block')
    gable(b, 0, 0, 14, 6, 5, TILE, axis='x', over=1, gable_mat=WALL,
          keep=lambda x, y, z: not (5 <= x <= 9 and b.rng.random() < 0.85))
    for k in range(6):
        b.set(b.rng.randint(5, 9), 0, b.rng.randint(1, 5), b.rng.choice([stairs('brick', 'north'), slab('brick'), 'basalt[axis=x]']))
    return done(b, 7, 6, 0.3)


def s10_winepress(seed=20):
    """포도주 압착장: 돌담 마당, 나무 들보 압착기, 땅에 묻힌 큰 항아리 줄, 작은 저장 칸."""
    b = Build('포도주 압착장', seed)
    foundation(b, 0, 0, 10, 8, 2, 'cobblestone', {'polished_andesite': 1, 'cobblestone': 1, 'tuff_bricks': 1})
    for x in range(0, 11):
        for z in range(0, 9):
            if x in (0, 10) or z in (0, 8):
                for y in range(0, b.rng.randint(1, 3)):
                    b.set(x, y, z, M(b, WALL2)())
    clear(b, 4, 0, 8, 5, 2, 8)
    # 압착기: 돌 기둥 둘 + 긴 들보 + 받침판
    column(b, 2, 2, 0, 4, WALL); column(b, 2, 6, 0, 4, WALL)
    for z in range(1, 8):
        b.set(2, 4, z, 'stripped_dark_oak_log[axis=z]')
    fill(b, 1, 0, 3, 3, 0, 5, 'smooth_stone_slab[type=bottom,waterlogged=false]')
    b.set(2, 0, 4, 'cauldron')
    # 묻힌 항아리 줄
    for x in (6, 8):
        for z in (2, 4, 6):
            b.set(x, -1, z, 'cauldron')
    # 저장 칸
    walls(b, 7, 0, 10, 2, 0, 3, WALL)
    flat_roof(b, 7, 0, 10, 2, 4, slab('tuff_brick'))
    opening(b, 8, 0, 2, 8, 1, 2)
    return done(b, 5, 8, 0.25)


DESIGNS = [
    ('vol_v1_trade', '화산 중턱 1. 교역소(시장 회랑) — 무역', v1_trade),
    ('vol_v2_shop_food', '화산 중턱 2. 음식 판매대 — 상점', v2_shop_food),
    ('vol_v3_shop_bakery', '화산 중턱 3. 빵집·방앗간 — 상점', v3_shop_bakery),
    ('vol_v4_temple', '화산 중턱 4. 신전', v4_temple),
    ('vol_v5_domus', '화산 중턱 5. 저택(아트리움)', v5_domus),
    ('vol_v6_gate', '화산 중턱 6. 성문', v6_gate),
    ('vol_s1_house_blast', '화산 곳곳 1. 폭발 맞은 작은 집', s1_house_blast),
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
