"""바람마을 건물 10종 더(12/04 사용자 "건물 종류가 너무 적다, 최소 15가지").

하늘 신전(wind_sky)·마추픽추 돌집(maya)과 같은 양식: 돌쌓기(받침돌·흰 띠), 사다리꼴 문·창, 가파른 초가, 동쪽 해·서쪽 달 박공 무늬,
창끝 장식(창 기둥), 녹슨 구리 띠·작은 하늘 탑(하늘 탑), 둥근 단·해 묶는 돌(해·달 제단).
앞(문) = 남쪽(+z), 앞 끝 z = -1, 바닥 y = 0.
"""
import math
from kit2 import Build, stairs, slab, st, door, ladder, forge, smith_tools, alchemy_table, barrels, cook_spot, chimney  # noqa: F401
from maya import STONE, stone_house, sun_stone, mini_sky_tower, _emblem


def _spear_post(b, x, z, y0, h=3):
    for y in range(y0, y0 + h):
        b.set(x, y, z, 'stone_brick_wall')
    b.set(x, y0 + h, z, 'end_rod[facing=up]')


def _pave(b, x0, x1, z0, z1, y=-1):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b.set(x, y, z, 'polished_andesite' if (x * 3 + z) % 4 else 'smooth_stone')


def _porch(b, x0, x1, z0, z1, h):
    """앞 돌기둥 회랑(기둥 4칸 간격, 흰 머리돌, 평지붕 반블록 + 처마 초가)."""
    _pave(b, x0, x1, z0, z1)
    for x in range(x0, x1 + 1, 4):
        for y in range(0, h):
            b.set(x, y, z1, 'polished_andesite' if y == 0 else ('calcite' if y == h - 1 else 'stone_bricks'))
    if (x1 - x0) % 4:
        for y in range(0, h):
            b.set(x1, y, z1, 'polished_andesite' if y == 0 else ('calcite' if y == h - 1 else 'stone_bricks'))
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b.set(x, h, z, 'smooth_stone')
        b.set(x, h + 1, z1, slab('smooth_stone'))


# 1 교역소
def wv_trade(seed=1421):
    b = Build('바람 교역소', seed)
    stone_house(b, -8, 0, -14, W=17, L=9, h=5)
    _porch(b, -8, 8, -5, -1, 5)
    barrels(b, [(-7, 0, -4), (-6, 0, -4), (7, 0, -4)])
    b.set(6, 0, -4, 'hay_block'); b.set(-5, 0, -4, st('chest', facing='south', type='single', waterlogged=False))
    for x in (-8, 8):
        _spear_post(b, x, -1, 6, 2)
    return b


# 2 대장간
def wv_smithy(seed=1422):
    b = Build('바람 대장간', seed)
    stone_house(b, -9, 0, -12, W=11, L=9, h=5)
    _pave(b, 2, 9, -12, -1)
    for (x, z) in ((2, -1), (9, -1), (9, -12), (2, -12)):                # 옆 대장간 뜰 기둥 + 지붕
        for y in range(0, 5):
            b.set(x, y, z, 'polished_andesite' if y == 0 else 'stone_bricks')
    for x in range(2, 10):
        for z in range(-12, 0):
            b.set(x, 5, z, slab('smooth_stone'))
    forge(b, 7, 0, -10)
    chimney(b, 8, -11, 1, 7, 'stone_bricks')                              # 굴뚝(지붕 위로)
    b.set(5, 0, -6, 'anvil[facing=east]'); smith_tools(b, 3, 0, -10, 'east')
    b.set(4, 0, -3, st('chest', facing='south', type='single', waterlogged=False))
    _spear_post(b, 9, -1, 5, 2)
    return b


# 3 부엌집(진흙 화덕)
def wv_kitchen(seed=1423):
    b = Build('바람 부엌집', seed)
    stone_house(b, -6, 0, -11, W=11, L=9, h=4)
    _pave(b, -6, 4, -2, -1)
    cx, cz = 8, -6                                                        # 둥근 진흙 화덕
    for y in range(0, 4):
        r = 2.6 - 0.5 * max(0, y - 1)
        for x in range(cx - 3, cx + 4):
            for z in range(cz - 3, cz + 4):
                if math.hypot(x - cx, z - cz) <= r:
                    b.set(x, y, z, 'mud_bricks' if y < 3 else 'packed_mud')
    b.set(cx, 0, cz + 2, None); b.set(cx, 0, cz + 1, 'magma_block')
    b.set(cx, 1, cz + 2, 'mud_brick_slab[type=bottom,waterlogged=false]')
    b.set(cx, 4, cz, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
    b.b = {k: v for k, v in b.b.items() if v is not None}
    cook_spot(b, -4, 0, -1)
    b.set(3, 0, -10, st('smoker', facing='south', lit=False))
    return b


# 4 약초 연구소
def wv_alchemy(seed=1424):
    b = Build('바람 약초 연구소', seed)
    stone_house(b, -5, 0, -15, W=11, L=9, h=5)
    for i, z in enumerate((-5, -3)):                                       # 앞 약초 계단밭 두 줄
        for x in range(-5, 6):
            b.set(x, i, z, 'polished_andesite' if x in (-5, 5) else 'dirt')
            b.set(x, i, z + 1, 'polished_andesite' if x in (-5, 5) else 'dirt')
            if abs(x) < 5:
                b.set(x, i + 1, z, ('fern', 'allium', 'azure_bluet', 'cornflower', 'lily_of_the_valley')[(x + i) % 5])
    for x in range(-5, 6):
        b.set(x, 0, -2, 'polished_andesite'); b.set(x, 0, -1, 'polished_andesite')
    for z in range(-6, -1):
        b.set(0, 0, z, 'polished_andesite')
    for z in (-6, -5, -4, -3):                                            # 가운데 길
        for y in (0, 1, 2):
            if (0, y, z) in b.b and y > 0:
                b.b.pop((0, y, z))
    alchemy_table(b, 2, 0, -14, 3)
    b.set(-3, 0, -14, st('brewing_stand', has_bottle_0=True, has_bottle_1=False, has_bottle_2=True))
    _spear_post(b, -5, -1, 1, 2); _spear_post(b, 5, -1, 1, 2)
    return b


# 5 상점(앞 진열 창)
def wv_shop(seed=1425):
    b = Build('바람 상점', seed)
    stone_house(b, -5, 0, -9, W=11, L=8, h=4)
    for x in (-3, -2, 2, 3):                                              # 앞 진열 창(돌 판매대)
        b.set(x, 1, -2, None)
        b.set(x, 0, -2, slab('polished_andesite', 'top'))
    b.b = {k: v for k, v in b.b.items() if v is not None}
    for x in (-3, 3):
        b.set(x, 1, -2, st('decorated_pot', facing='south', cracked=False, waterlogged=False))
    _pave(b, -6, 6, -1, -1)
    barrels(b, [(-6, 0, -1), (6, 0, -1)])
    b.set(-4, 0, -8, st('barrel', facing='up', open=False))
    return b


# 6 곡물 창고(둥근 돌 창고 셋 + 고깔 초가)
def _qollqa(b, cx, cz, y0, R=3, h=4):
    for x in range(cx - R - 1, cx + R + 2):
        for z in range(cz - R - 1, cz + R + 2):
            r = math.hypot(x - cx, z - cz)
            if r <= R + 0.4:
                b.set(x, y0 - 1, z, 'polished_andesite')
                for y in range(y0, y0 + h):
                    if r > R - 0.6:
                        b.set(x, y, z, 'calcite' if y == y0 + h - 1 else ('polished_andesite' if y == y0 else b.pick(STONE)))
                b.set(x, y0 + h, z, 'dark_oak_planks' if r <= R - 0.6 else 'hay_block')
    for k in range(1, R + 3):                                             # 고깔 초가(꽉 채움)
        rr = R + 1.2 - k * 0.9
        if rr < 0.4:
            break
        for x in range(cx - R - 1, cx + R + 2):
            for z in range(cz - R - 1, cz + R + 2):
                if math.hypot(x - cx, z - cz) <= rr:
                    b.set(x, y0 + h + k, z, 'hay_block')
        top = y0 + h + k
    b.set(cx, top + 1, cz, 'stone_brick_wall'); b.set(cx, top + 2, cz, 'end_rod[facing=up]')
    door(b, cx, y0, cz + R, 'south', 'dark_oak')
    b.set(cx, y0 + 2, cz + R, 'chiseled_stone_bricks')
    for (x, z) in ((cx - 1, cz - 1), (cx + 1, cz - 1)):
        b.set(x, y0, z, 'hay_block')
    b.set(cx - 1, y0, cz, st('barrel', facing='up', open=False))


def wv_granary(seed=1426):
    b = Build('바람 곡물 창고', seed)
    for x in range(-15, 16):                                              # 돌 단(2칸)
        for z in range(-12, -1):
            b.set(x, 0, z, b.pick(STONE) if z in (-12, -2) or x in (-15, 15) else 'dirt')
            b.set(x, 1, z, 'grass_block[snowy=false]')
    for x in (-1, 0, 1):                                                   # 앞 돌계단 2단
        b.set(x, 0, -1, stairs('stone_brick', 'north'))
        b.set(x, 1, -2, stairs('stone_brick', 'north')); b.set(x, 0, -2, 'stone_bricks')
    for z in range(-11, -2):
        b.set(0, 1, z, 'polished_andesite')
    for cx in (-9, 0, 9):
        _qollqa(b, cx, -7, 2)
    for z in (-3,):
        for x in range(-9, 10):
            b.set(x, 1, z, 'polished_andesite') if (x, 1, z) in b.b else None
    return b


# 7 마을 문(사다리꼴 돌문 + 짧은 돌담 + 해·달 무늬)
def wv_gate(seed=1427):
    b = Build('바람 마을 문', seed)
    for x in range(-12, 13):
        for z in (-3, -2):
            for y in range(0, 9):
                hy = y
                if abs(x) <= 2 and hy <= 3 or abs(x) <= 1 and hy <= 5:
                    continue
                if abs(x) > 6 and hy > 3:
                    continue
                if abs(x) == 6 and hy > 7:
                    continue
                b.set(x, y, z, 'chiseled_stone_bricks' if hy == 6 and abs(x) <= 3 else ('polished_andesite' if y == 0 else ('calcite' if y == 3 and abs(x) > 6 else b.pick(STONE))))
            b.set(x, -1, z, 'polished_andesite')
        if abs(x) > 6:
            b.set(x, 4, -3, slab('polished_andesite')); b.set(x, 4, -2, slab('polished_andesite'))
    for x in range(-6, 7):
        b.set(x, 9, -3, slab('polished_andesite')); b.set(x, 9, -2, slab('polished_andesite'))
    _emblem(b, -4, 6, -2, 'moon'); _emblem(b, 4, 6, -2, 'sun')
    for x in (-12, 12):
        _spear_post(b, x, -2, 4, 3)
    for x in (-6, 6):
        _spear_post(b, x, -2, 10, 2)
    for x in range(-2, 3):
        for z in range(-6, 0):
            b.set(x, -1, z, 'smooth_stone')
    return b


# 8 바람 망루(큰 하늘 탑 + 둘레 창 기둥 4)
def wv_watchtower(seed=1428):
    b = Build('바람 망루', seed)
    for x in range(-7, 8):
        for z in range(-15, 0):
            if math.hypot(x, z + 7) <= 7.4:
                b.set(x, -1, z, 'polished_andesite' if int(math.hypot(x, z + 7)) % 3 else 'calcite')
    mini_sky_tower(b, 0, 0, -7, H=22)
    for (dx, dz) in ((5, 5), (-5, 5), (5, -5), (-5, -5)):
        x, z = dx, -7 + dz
        for y in range(0, 6):
            b.set(x, y, z, 'calcite' if y % 2 else 'polished_diorite')
        b.set(x, 6, z, 'end_rod[facing=up]')
    return b


# 9 물길 샘(잉카식 계단 수반 3단)
def wv_fountain(seed=1429):
    b = Build('바람 물길 샘', seed)
    for i in range(3):
        y = 2 - i                                                         # 북쪽이 높음
        z0, z1 = -14 + 4 * i, -11 + 4 * i
        for x in range(-4, 5):
            for z in range(z0 - 1, z1 + 2):
                for yy in range(-1, y + 1):
                    b.set(x, yy, z, b.pick(STONE) if yy < y or x in (-4, 4) or z in (z0 - 1, z1 + 1) else 'polished_andesite')
        for x in range(-3, 4):
            for z in range(z0, z1 + 1):
                b.set(x, y, z, 'water[level=0]')
                b.set(x, y - 1, z, 'polished_andesite')
    for x in range(-4, 5):
        for z in range(-2, 0):
            b.set(x, -1, z, 'polished_andesite')
    sun_stone(b, 0, 3, -16)
    for x in range(-2, 3):
        for z in range(-17, -15):
            for yy in range(-1, 3):
                if (x, yy, z) not in b.b:
                    b.set(x, yy, z, b.pick(STONE))
    for (x, z) in ((-4, -2), (4, -2)):
        _spear_post(b, x, z, 0, 2)
    return b


# 10 달 관측소(둥근 돌벽 집, 사다리꼴 창 둘, 가운데 달 돌, 열린 지붕 둘레 성가퀴)
def wv_observatory(seed=1430):
    b = Build('바람 달 관측소', seed)
    cz, R = -8, 6
    for x in range(-R - 1, R + 2):
        for z in range(cz - R - 1, cz + R + 2):
            r = math.hypot(x, z - cz)
            if r > R + 0.4:
                continue
            b.set(x, -1, z, 'polished_andesite')
            if r > R - 0.6:
                for y in range(0, 7):
                    b.set(x, y, z, 'polished_andesite' if y == 0 else ('calcite' if y == 6 else b.pick(STONE)))
                if (x + z) % 2 == 0:
                    b.set(x, 7, z, 'stone_brick_wall')
            else:
                b.set(x, -1, z, 'lapis_block' if (r > 2.5 and math.hypot(x + 1.5, z - cz - 1) > 2.8) else ('calcite' if r > 1.5 else 'chiseled_stone_bricks'))
    door(b, 0, 0, cz + R, 'south', 'dark_oak'); b.set(0, 2, cz + R, 'chiseled_stone_bricks')
    for (x, z) in ((R, cz), (-R, cz), (0, cz - R)):                       # 사다리꼴 창(동·서·북)
        b.set(x, 2, z, 'glass_pane'); b.set(x, 3, z, 'glass_pane'); b.set(x, 4, z, 'chiseled_stone_bricks')
    b.set(0, 0, cz, 'calcite'); b.set(0, 1, cz, 'calcite'); b.set(0, 2, cz, 'sea_lantern')
    for (x, z) in ((3, cz - 3), (-3, cz - 3)):
        b.set(x, 0, z, 'amethyst_cluster[facing=up,waterlogged=false]')
    b.set(4, 0, cz + 2, 'lectern[facing=west,has_book=false,powered=false]')
    for k in range(5):                                                    # 동쪽 벽 안 돌계단 → 벽 위 성가퀴 길
        x, z = R - 2, cz - 2 + k
    _spear_post(b, R + 1, cz + R, 0, 3); _spear_post(b, -R - 1, cz + R, 0, 3)
    return b


DESIGNS = [
    ('maya_trade', '바람 교역소(돌기둥 회랑)', wv_trade),
    ('maya_smithy', '바람 대장간(옆 대장간 뜰·굴뚝)', wv_smithy),
    ('maya_kitchen', '바람 부엌집(둥근 진흙 화덕)', wv_kitchen),
    ('maya_alchemy', '바람 약초 연구소(앞 약초 계단밭)', wv_alchemy),
    ('maya_shop', '바람 상점(앞 진열 창)', wv_shop),
    ('maya_granary', '바람 곡물 창고(둥근 돌 창고 셋)', wv_granary),
    ('maya_gate', '바람 마을 문(사다리꼴 돌문·해달 무늬)', wv_gate),
    ('maya_watchtower', '바람 망루(하늘 탑·창 기둥 4)', wv_watchtower),
    ('maya_fountain', '바람 물길 샘(계단 수반 3단)', wv_fountain),
    ('maya_observatory', '바람 달 관측소(둥근 돌집·달 돌)', wv_observatory),
]
