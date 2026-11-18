"""경유 구조물 2차 15종(1차 5종×2와 겹치지 않게). 길가에서 쉬어 가거나 길을 알려 주는 중세풍 작은 구조물.
모두 남쪽(+Z)이 길 쪽, 원점 = 앞 가운데 땅 위.
"""
import math
from kit2 import (Build, st, stairs, slab, log, lantern, chain, candle, name_of, fill, clear, walls, door, column, disk,
                  ring, cylinder, M, banner, cook_spot, barrels, crates)
from lobby import roof, STONE, WATER, GRASS

MOSS = {'stone_bricks': 3, 'mossy_stone_bricks': 2, 'cracked_stone_bricks': 1, 'cobblestone': 1}


def ground(b, x0, z0, x1, z1, top='coarse_dirt'):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b.set(x, -2, z, 'dirt')
            b.set(x, -1, z, M(b, top)() if not isinstance(top, str) else top)


def done(b, ox, oz):
    b.connect()
    b.shift(-ox, -oz)
    return b


def w1_signpost(seed=701):
    """갈림길 이정표: 돌 받침 위 굵은 기둥, 네 방향 화살 판(벽 표지판), 꼭대기 등, 둘레 돌 둘레석."""
    b = Build('갈림길 이정표', seed)
    ground(b, -3, -3, 3, 3, {'coarse_dirt': 2, 'gravel': 1, 'cobblestone': 1})
    fill(b, -1, 0, -1, 1, 0, 1, 'cobblestone')
    for y in range(1, 7):
        b.set(0, y, 0, 'stripped_spruce_log[axis=y]')
    for (y, face, dx, dz) in ((5, 'east', 1, 0), (5, 'west', -1, 0), (4, 'south', 0, 1), (3, 'north', 0, -1)):
        b.set(dx, y, dz, st('spruce_wall_sign', facing=face, waterlogged=False))
    b.set(0, 7, 0, 'spruce_slab[type=bottom,waterlogged=false]'); b.set(0, 8, 0, lantern(False))
    for (x, z) in ring(0, 0, 3):
        if (x + z) % 2 == 0:
            b.set(x, 0, z, 'cobblestone_slab[type=bottom,waterlogged=false]')
    return done(b, 0, 3)


def w2_well(seed=702):
    """길가 우물: 둥근 돌 둘레(물), 나무 기둥 둘과 지붕, 두레박 사슬과 통, 옆 물통·걸상."""
    b = Build('길가 우물', seed)
    ground(b, -4, -4, 4, 5, {'coarse_dirt': 2, 'cobblestone': 2, 'gravel': 1})
    for (x, z) in disk(0, 0, 2):
        for y in (-4, -3, -2, -1):
            b.set(x, y, z, 'stone_bricks')
    for (x, z) in disk(0, 0, 1):
        for y in (-3, -2, -1):
            b.set(x, y, z, WATER)
    for (x, z) in ring(0, 0, 2):
        b.set(x, 0, z, M(b, MOSS)())
    for x in (-2, 2):
        for y in range(1, 5):
            b.set(x, y, 0, 'spruce_log[axis=y]')
    for x in range(-2, 3):
        b.set(x, 5, 0, 'spruce_log[axis=x]')
    roof(b, -2, -1, 2, 1, 5, 'spruce', 'x', ends=1, eaves=1)
    b.set(0, 4, 0, chain()); b.set(0, 3, 0, chain()); b.set(0, 2, 0, 'barrel[facing=up,open=false]') if False else b.set(0, 2, 0, chain())
    b.set(0, 1, 0, 'cauldron')
    b.set(3, 0, 3, 'water_cauldron[level=3]'); b.set(-3, 0, 3, stairs('spruce', 'north'))
    return done(b, 0, 5)


def w3_pavilion(seed=703):
    """여행자 쉼터 정자: 돌 바닥 단, 기둥 6, 모임지붕, 안 걸상 둘과 탁자, 매단 등."""
    b = Build('여행자 쉼터 정자', seed)
    ground(b, -5, -4, 5, 4, 'coarse_dirt')
    fill(b, -4, 0, -3, 4, 0, 3, 'polished_andesite')
    for (x, z) in ((-4, -3), (0, -3), (4, -3), (-4, 3), (0, 3), (4, 3)):
        for y in range(1, 5):
            b.set(x, y, z, 'stripped_spruce_log[axis=y]')
    for x in range(-4, 5):
        b.set(x, 5, -3, 'spruce_log[axis=x]'); b.set(x, 5, 3, 'spruce_log[axis=x]')
    for z in range(-3, 4):
        b.set(-4, 5, z, 'spruce_log[axis=z]'); b.set(4, 5, z, 'spruce_log[axis=z]')
    from kit import hip
    hip(b, -4, -3, 4, 3, 6, 'spruce', corner='spruce_planks', over=1)
    for x in (-2, 2):
        b.set(x, 1, -2, stairs('spruce', 'north'))
    b.set(0, 1, 0, 'spruce_fence'); b.set(0, 2, 0, slab('spruce'))
    b.set(0, 4, 0, chain()); b.set(0, 3, 0, lantern(True))
    for x in range(-3, 4):
        b.set(x, 4, 0, 'spruce_log[axis=x]') if x != 0 else None
    b.set(0, 5, 0, 'spruce_planks')
    for x in range(-3, 4):
        b.set(x, 5, 0, 'spruce_log[axis=x]')
    return done(b, 0, 4)


def w4_camp(seed=704):
    """야영지: 돌로 두른 모닥불, 통나무 걸상 셋, 천막 둘(천 + 막대), 짐 상자, 매단 냄비."""
    b = Build('여행자 야영지', seed)
    ground(b, -7, -6, 7, 5, {'coarse_dirt': 2, 'grass_block[snowy=false]': 3, 'podzol[snowy=false]': 1})
    for (x, z) in ring(0, 0, 1):
        b.set(x, 0, z, 'cobblestone_slab[type=bottom,waterlogged=false]')
    b.set(0, 0, 0, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
    for x in (-1, 1):
        b.set(x, 1, 0, 'spruce_fence'); b.set(x, 2, 0, 'spruce_fence')
    b.set(0, 2, 0, 'spruce_fence'); b.set(0, 1, 0, chain()) if False else None
    for (x, z, ax) in ((-3, 0, 'z'), (3, 0, 'z'), (0, 3, 'x')):
        b.set(x, 0, z, f'stripped_spruce_log[axis={ax}]')
    for (tx, tz) in ((-5, -4), (4, -4)):
        for k in range(3):
            for z in range(tz - 1, tz + 2):
                b.set(tx - (2 - k), k, z, 'white_wool' if (tx + z) % 2 else 'brown_wool')
                b.set(tx + (2 - k), k, z, 'white_wool' if (tx + z) % 2 else 'brown_wool')
        for z in range(tz - 1, tz + 2):
            b.set(tx, 3, z, 'spruce_fence')
    crates(b, 5, 2, n=3, mats=('barrel', 'chest'))
    return done(b, 0, 5)


def w5_stone_bridge(seed=705):
    """작은 돌 아치 다리: 시냇물(가운데 물 3칸)을 건너는 폭 4 아치 다리, 난간 담, 양 끝 등 기둥."""
    b = Build('작은 돌 아치 다리', seed)
    L = 15
    for x in range(-2, 3):
        for z in range(-L // 2 - 1, L // 2 + 2):
            b.set(x, -3, z, 'stone')
    for x in range(-6, 7):
        for z in (-1, 0, 1):
            b.set(x, -1, z, WATER); b.set(x, -2, z, WATER); b.set(x, -3, z, 'gravel')
    for z in range(-L // 2, L // 2 + 1):
        h = max(0, 2 - abs(z) // 3)
        for x in range(-2, 3):
            for y in range(-1, h):
                if not (abs(z) <= 1 and y < 1):
                    b.set(x, y, z, M(b, MOSS)())
            b.set(x, h, z, 'stone_brick_slab[type=bottom,waterlogged=false]' if abs(z) % 3 == 2 else 'stone_bricks')
        for x in (-2, 2):
            b.set(x, h + 1, z, 'stone_brick_wall')
    for x in range(-2, 3):
        b.set(x, 0, 0, stairs('stone_brick', 'north', 'top')) if False else None
    for (x, z) in ((-2, -L // 2), (2, -L // 2), (-2, L // 2), (2, L // 2)):
        b.set(x, 2, z, lantern(False))
    return done(b, 0, L // 2 + 1)


def w6_plank_bridge(seed=706):
    """나무 다리: 통나무 다리발 위 판자 다리(폭 3, 길이 17), 밧줄 같은 사슬 난간, 다리 아래 물."""
    b = Build('나무 다리', seed)
    for x in range(-5, 6):
        for z in range(-8, 9):
            b.set(x, -3, z, 'gravel')
            if abs(z) <= 5:
                b.set(x, -1, z, WATER); b.set(x, -2, z, WATER)
            else:
                b.set(x, -1, z, 'coarse_dirt'); b.set(x, -2, z, 'dirt')
    for z in range(-8, 9):
        for x in (-1, 0, 1):
            b.set(x, 0, z, 'spruce_planks' if (z + x) % 4 else 'stripped_spruce_log[axis=z]')
        for x in (-2, 2):
            if z % 4 == 0:
                for y in range(-2, 3):
                    b.set(x, y, z, 'spruce_log[axis=y]')
            else:
                b.set(x, 2, z, 'spruce_fence')
            b.set(x, 0, z, 'spruce_slab[type=top,waterlogged=false]')
    return done(b, 0, 8)


def w7_statue(seed=707):
    """길가 성상: 세 단 돌 받침 위 망토 두른 기사 상(돌·안산암), 칼을 짚은 모습, 앞 꽃과 초."""
    b = Build('길가 기사 성상', seed)
    ground(b, -3, -3, 3, 3, {'cobblestone': 2, 'coarse_dirt': 1})
    fill(b, -2, 0, -2, 2, 0, 2, 'stone_bricks')
    fill(b, -1, 1, -1, 1, 2, 1, 'polished_andesite')
    b.set(0, 2, 1, 'chiseled_stone_bricks')
    # 상: 다리·몸·어깨·머리
    for (x, y) in ((-1, 3), (1, 3), (-1, 4), (1, 4)):
        b.set(x, y, 0, 'stone')
    fill(b, -1, 5, 0, 1, 7, 0, 'andesite')
    fill(b, -1, 5, -1, 1, 7, -1, 'stone')          # 망토
    b.set(-2, 7, 0, 'andesite'); b.set(2, 7, 0, 'andesite')
    b.set(0, 8, 0, 'polished_andesite'); b.set(0, 9, 0, 'stone_brick_slab[type=bottom,waterlogged=false]')
    b.set(0, 4, 1, 'iron_bars'); b.set(0, 3, 1, 'iron_bars'); b.set(0, 5, 1, 'stone_button[face=wall,facing=south,powered=false]') if False else None
    for (x, s_) in ((-2, 'potted_poppy'), (2, candle(3)), (-1, candle(1))):
        b.set(x, 1, 2, s_)
    return done(b, 0, 3)


def w8_cairn(seed=708):
    """돌무덤 케른: 크기 다른 돌을 쌓은 원뿔 더미 둘, 사이 작은 표석, 둘레 이끼."""
    b = Build('돌무덤 케른', seed)
    ground(b, -5, -3, 5, 3, {'grass_block[snowy=false]': 3, 'gravel': 1})
    for (cx, h) in ((-2, 5), (3, 3)):
        for y in range(h):
            r = max(0, (h - y) // 2)
            for (x, z) in disk(cx, 0, r):
                b.set(x, y, z, M(b, {'cobblestone': 3, 'mossy_cobblestone': 2, 'andesite': 1, 'stone': 1})())
        b.set(cx, h, 0, 'cobblestone_slab[type=bottom,waterlogged=false]')
    b.set(0, 0, 1, 'chiseled_stone_bricks'); b.set(0, 1, 1, candle(2))
    for x in range(-4, 5):
        if x % 3 == 0:
            b.set(x, 0, 2, 'moss_carpet')
    return done(b, 0, 3)


def w9_ruin_arch(seed=709):
    """폐허 아치 문: 길을 가로지르는 무너진 돌 아치(높이 9), 한쪽 기둥 반쯤 무너짐, 덩굴·이끼, 흩어진 돌."""
    b = Build('폐허 아치 문', seed)
    ground(b, -6, -2, 6, 2, {'coarse_dirt': 2, 'gravel': 1, 'cobblestone': 1})
    for x in (-4, -3, 3, 4):
        for z in (-1, 0, 1):
            top = 9 if x < 0 else 6
            for y in range(0, top):
                b.set(x, y, z, M(b, MOSS)())
    for x in range(-2, 1):
        for z in (-1, 0, 1):
            b.set(x, 8, z, M(b, MOSS)())
    b.set(-2, 7, 0, stairs('stone_brick', 'west', 'top')); b.set(-2, 7, -1, stairs('stone_brick', 'west', 'top')); b.set(-2, 7, 1, stairs('stone_brick', 'west', 'top'))
    for (x, z) in ((2, 1), (1, -1), (5, 2), (-1, 2)):
        b.set(x, 0, z, b.rng.choice(['mossy_cobblestone', 'cracked_stone_bricks', 'stone_brick_slab[type=bottom,waterlogged=false]']))
    b.vines(8, max_len=4, y_min=2)
    return done(b, 0, 2)


def w10_coach_stop(seed=710):
    """마차 정류장: 한쪽 지붕 대기 쉼터(걸상), 바퀴 하나 빠진 짐마차, 말 매는 기둥, 시간표 판."""
    b = Build('마차 정류장', seed)
    ground(b, -7, -4, 7, 4, {'coarse_dirt': 2, 'cobblestone': 1})
    for (x, z) in ((-6, -3), (-1, -3), (-6, 0), (-1, 0)):
        for y in range(0, 4 if z < 0 else 3):
            b.set(x, y, z, 'spruce_log[axis=y]')
    for x in range(-7, 1):
        b.set(x, 4, -3, 'spruce_slab[type=bottom,waterlogged=false]'); b.set(x, 3, -2, 'spruce_slab[type=top,waterlogged=false]')
        b.set(x, 3, -1, 'spruce_slab[type=top,waterlogged=false]'); b.set(x, 3, 0, 'spruce_slab[type=bottom,waterlogged=false]')
        b.set(x, 3, -3, 'spruce_planks')
    for x in range(-5, -1):
        b.set(x, 0, -2, stairs('spruce', 'north'))
    b.set(-3, 2, -4, st('spruce_wall_sign', facing='north', waterlogged=False)) if False else None
    for x in range(-5, -1):
        b.set(x, 1, -3, 'spruce_planks') if x == -3 else None
    # 짐마차
    for x in range(2, 7):
        for z in (0, 1):
            b.set(x, 1, z, 'spruce_planks')
    for (x, z) in ((2, -1), (6, -1), (2, 2)):
        b.set(x, 0, z, 'stripped_dark_oak_log[axis=z]'); b.set(x, 1, z, 'stripped_dark_oak_log[axis=z]')
    b.set(6, 0, 2, 'stripped_dark_oak_log[axis=x]')
    b.set(3, 2, 0, 'hay_block[axis=y]'); b.set(5, 2, 1, 'barrel[facing=up,open=false]')
    for x in (-6, 0):
        b.set(x, 0, 3, 'spruce_fence'); b.set(x, 1, 3, 'spruce_fence')
    return done(b, 0, 4)


def w11_pilgrim_altar(seed=711):
    """순례자 제단: 돌 계단 단 위 제단 탁자, 초 여럿, 뒤 돌 벽판과 창살 창, 둘레 꽃."""
    b = Build('순례자 제단', seed)
    ground(b, -4, -3, 4, 3, {'grass_block[snowy=false]': 2, 'cobblestone': 1})
    fill(b, -3, 0, -2, 3, 0, 2, 'stone_bricks')
    for x in range(-2, 3):
        b.set(x, 0, 3, stairs('stone_brick', 'north'))
    fill(b, -1, 1, -1, 1, 1, -1, 'chiseled_stone_bricks')
    fill(b, -3, 1, -2, 3, 5, -2, MOSS)
    b.set(0, 3, -2, 'iron_bars'); b.set(0, 4, -2, 'iron_bars')
    fill(b, -3, 6, -2, 3, 6, -2, 'stone_brick_slab[type=bottom,waterlogged=false]')
    for (x, n) in ((-1, 3), (0, 4), (1, 2)):
        b.set(x, 2, -1, candle(n))
    for x in (-3, 3):
        b.set(x, 1, 2, 'potted_white_tulip')
    return done(b, 0, 3)


def w12_checkpoint(seed=712):
    """검문 초소: 길 양쪽 뾰족 목책, 가운데 들어올리는 나무 차단봉, 작은 초소(1층·창), 깃발, 횃불."""
    b = Build('검문 초소', seed)
    ground(b, -9, -3, 9, 4, {'coarse_dirt': 2, 'gravel': 1})
    for x in list(range(-9, -2)) + list(range(3, 10)):
        for y in range(0, 3):
            b.set(x, y, 0, 'spruce_log[axis=y]')
        b.set(x, 3, 0, 'spruce_fence')
    b.set(-2, 0, 0, 'spruce_log[axis=y]'); b.set(-2, 1, 0, 'spruce_log[axis=y]')
    for x in range(-1, 3):
        b.set(x, 1, 0, 'stripped_spruce_log[axis=x]')
    walls(b, 4, -3, 8, -1, 0, 3, 'spruce_planks', corner=log('spruce_log'))
    clear(b, 6, 0, -1, 6, 1, -1)
    door(b, 6, 0, -1, 'south', 'spruce') if False else None
    b.set(4, 2, -2, 'glass_pane')
    roof(b, 4, -3, 8, -1, 4, 'spruce', 'x', ends=0, eaves=1, gable_mat='spruce_planks')
    banner(b, -4, 2, 1, 'south', 'blue'); banner(b, 4, 2, 1, 'south', 'blue')
    for x in (-3, 3):
        b.set(x, 0, 2, 'cobblestone_wall'); b.set(x, 1, 2, 'cobblestone_wall')
        b.set(x, 2, 2, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
    return done(b, 0, 4)


def w13_stone_circle(seed=713):
    """거석 고리: 키 다른 선돌 9개를 둥글게, 둘 위에 가로 돌을 얹은 문, 가운데 낮은 제단 돌."""
    b = Build('거석 고리', seed)
    ground(b, -9, -9, 9, 9, {'grass_block[snowy=false]': 4, 'gravel': 1})
    for i in range(9):
        a = i * 2 * math.pi / 9
        x, z = int(round(7 * math.cos(a))), int(round(7 * math.sin(a)))
        h = b.rng.randint(3, 6)
        for y in range(h):
            b.set(x, y, z, M(b, {'stone': 3, 'andesite': 2, 'mossy_cobblestone': 1})())
    # 가로 돌(남쪽 두 선돌 사이)
    xs = sorted([(int(round(7 * math.cos(i * 2 * math.pi / 9))), int(round(7 * math.sin(i * 2 * math.pi / 9)))) for i in range(9)],
                key=lambda p: -p[1])[:2]
    (x1, z1), (x2, z2) = xs
    for (x, z) in xs:
        for y in range(0, 6):
            b.set(x, y, z, 'stone')
    for x in range(min(x1, x2), max(x1, x2) + 1):
        b.set(x, 6, max(z1, z2), 'stone')
    fill(b, -1, 0, -1, 1, 0, 0, 'smooth_stone')
    b.set(0, 1, 0, candle(2))
    return done(b, 0, 9)


def w14_hut(seed=714):
    """여행자 오두막: 돌 굴뚝 달린 작은 통나무 집(문·창·덧문), 앞 처마 아래 걸상, 옆 장작더미."""
    b = Build('여행자 오두막', seed)
    ground(b, -6, -5, 6, 5, {'coarse_dirt': 1, 'grass_block[snowy=false]': 2})
    walls(b, -4, -4, 4, 2, 0, 4, 'spruce_log[axis=y]', corner='stripped_spruce_log[axis=y]')
    fill(b, -3, -1, -3, 3, -1, 1, 'spruce_planks')
    for z in range(-4, 3):
        for x in (-4, 4):
            pass
    clear(b, 0, 0, 2, 0, 1, 2); door(b, 0, 0, 2, 'south', 'spruce')
    for x in (-2, 2):
        b.set(x, 2, 2, 'glass_pane')
        b.set(x - 1, 2, 3, st('spruce_trapdoor', facing='south', half='bottom', open=True, powered=False, waterlogged=False))
        b.set(x + 1, 2, 3, st('spruce_trapdoor', facing='south', half='bottom', open=True, powered=False, waterlogged=False))
    roof(b, -4, -4, 4, 2, 5, 'spruce', 'x', ends=1, eaves=1, gable_mat='spruce_planks')
    for y in range(0, 10):
        b.set(-4, y, -2, 'cobblestone')
    b.set(-4, 10, -2, 'hay_block[axis=y]'); b.set(-4, 11, -2, st('campfire', facing='north', lit=True, signal_fire=True, waterlogged=False))
    b.set(-2, 0, 4, stairs('spruce', 'north')); b.set(2, 0, 4, stairs('spruce', 'north'))
    for z in (-3, -2, -1):
        for y in (0, 1):
            b.set(5, y, z, 'spruce_log[axis=x]')
    return done(b, 0, 5)


def w15_waterwheel(seed=715):
    """물레방아: 돌 둑 사이 물길, 물에 반쯤 잠긴 큰 나무 바퀴(지름 11), 옆 작은 방앗간(돌 아랫단·나무 윗단)."""
    b = Build('물레방아', seed)
    for x in range(-9, 10):
        for z in range(-5, 7):
            b.set(x, -3, z, 'stone')
            if -2 <= z <= 1:
                b.set(x, -1, z, WATER); b.set(x, -2, z, WATER)
            else:
                b.set(x, -1, z, 'coarse_dirt' if z > 1 else 'grass_block[snowy=false]'); b.set(x, -2, z, 'dirt')
    for x in range(-9, 10):
        b.set(x, -1, -3, 'cobblestone'); b.set(x, -1, 2, 'cobblestone')
    # 바퀴(X·Y 평면, z=-1)
    cx, cy = -1, 3
    for (u, v) in ring(cx, cy, 5):
        if v >= -2:
            b.set(u, v, -1, 'stripped_spruce_log[axis=z]' if (u + v) % 2 else 'spruce_planks')
    for k in range(-4, 5):
        if cy + k >= -2:
            b.set(cx, cy + k, -1, 'spruce_fence')
        b.set(cx + k, cy, -1, 'spruce_fence')
    b.set(cx, cy, -1, 'spruce_log[axis=z]'); b.set(cx, cy, 0, 'spruce_log[axis=z]'); b.set(cx, cy, 1, 'spruce_log[axis=z]')
    # 방앗간
    X0, Z0 = -6, 2
    walls(b, X0, Z0, X0 + 10, Z0 + 4, 0, 6, 'spruce_planks', corner='spruce_log[axis=y]')
    for x in range(X0, X0 + 11):
        for z in range(Z0, Z0 + 5):
            if x in (X0, X0 + 10) or z in (Z0, Z0 + 4):
                b.set(x, 0, z, 'cobblestone'); b.set(x, 1, z, 'cobblestone')
    for x in range(X0 + 1, X0 + 10):
        for z in range(Z0 + 1, Z0 + 4):
            b.set(x, -1, z, 'spruce_planks')
    clear(b, X0 + 7, 0, Z0 + 4, X0 + 7, 1, Z0 + 4); door(b, X0 + 7, 0, Z0 + 4, 'south', 'spruce')
    b.set(X0 + 3, 3, Z0 + 4, 'glass_pane')
    roof(b, X0, Z0, X0 + 10, Z0 + 4, 7, 'spruce', 'x', ends=1, eaves=1, gable_mat='spruce_planks')
    b.set(X0 + 2, 0, Z0 + 2, 'grindstone[face=floor,facing=north]'); b.set(X0 + 4, 0, Z0 + 2, 'hay_block[axis=y]')
    return done(b, 0, 6)


DESIGNS = [
    ('way2_w1_signpost', '경유 2차 1. 갈림길 이정표', w1_signpost),
    ('way2_w2_well', '경유 2차 2. 길가 우물', w2_well),
    ('way2_w3_pavilion', '경유 2차 3. 여행자 쉼터 정자', w3_pavilion),
    ('way2_w4_camp', '경유 2차 4. 여행자 야영지', w4_camp),
    ('way2_w5_stone_bridge', '경유 2차 5. 작은 돌 아치 다리', w5_stone_bridge),
    ('way2_w6_plank_bridge', '경유 2차 6. 나무 다리', w6_plank_bridge),
    ('way2_w7_statue', '경유 2차 7. 길가 기사 성상', w7_statue),
    ('way2_w8_cairn', '경유 2차 8. 돌무덤 케른', w8_cairn),
    ('way2_w9_ruin_arch', '경유 2차 9. 폐허 아치 문', w9_ruin_arch),
    ('way2_w10_coach_stop', '경유 2차 10. 마차 정류장', w10_coach_stop),
    ('way2_w11_pilgrim_altar', '경유 2차 11. 순례자 제단', w11_pilgrim_altar),
    ('way2_w12_checkpoint', '경유 2차 12. 검문 초소', w12_checkpoint),
    ('way2_w13_stone_circle', '경유 2차 13. 거석 고리', w13_stone_circle),
    ('way2_w14_hut', '경유 2차 14. 여행자 오두막', w14_hut),
    ('way2_w15_waterwheel', '경유 2차 15. 물레방아', w15_waterwheel),
]
