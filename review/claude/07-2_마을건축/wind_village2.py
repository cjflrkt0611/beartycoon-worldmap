"""바람마을 건물 10종 더 · 2차(12/04 사용자 "건축물 10종 더 만들어줘") → 바람 묶음 26종.

wind_village(1차 10종)와 같은 양식: 돌쌓기(받침돌·흰 띠), 사다리꼴 문·창, 가파른 초가, 해·달 무늬, 창끝 장식(창 기둥),
녹슨 구리 띠(하늘 탑), 둥근 단·햇살 바닥(해·달 제단). 모티브만 빌린 독자 디자인.
앞(문) = 남쪽(+z), 앞 끝 z = -1, 바닥 y = 0.
"""
import math
from kit2 import Build, stairs, slab, st, door, ladder
from maya import STONE, stone_house, sun_stone, mini_sky_tower, _emblem
from wind_village import _spear_post, _pave, _porch


def _wall_course(b, x, y, z, y0, h):
    b.set(x, y, z, 'polished_andesite' if y == y0 else ('calcite' if y == y0 + h - 1 else b.pick(STONE)))


# 1 여관(2층, 안 돌계단)
def wv_inn(seed=1431):
    b = Build('바람 여관', seed)
    x0, z0, W, L, h = -7, -11, 15, 9, 9
    stone_house(b, x0, 0, z0, W=W, L=L, h=h)
    for x in range(x0 + 1, x0 + W - 1):                                    # 2층 바닥
        for z in range(z0 + 1, z0 + L - 1):
            b.set(x, 4, z, 'dark_oak_planks')
    xs, zz = x0 + 3, z0 + 1
    for i in range(5):                                                    # 북쪽 벽을 따라 동쪽으로 오르는 돌계단
        b.set(xs + i, i, zz, stairs('stone_brick', 'east'))          # 계단 밑은 비움(밑 채움을 벽으로 보고 창이 뚫림)
    for i in range(0, 4):
        b.b.pop((xs + i, 4, zz), None)
    for x in range(xs, xs + 4):                                           # 계단 구멍 난간(2층)
        b.set(x, 5, zz + 1, 'stone_brick_wall')
    b.set(xs - 1, 5, zz, 'stone_brick_wall'); b.set(xs - 1, 5, zz + 1, 'stone_brick_wall')
    for x in (x0 + 9, x0 + 11, x0 + 13):                                  # 2층 침대 3
        b.set(x, 5, z0 + 1, st('red_bed', facing='north', occupied=False, part='head'))
        b.set(x, 5, z0 + 2, st('red_bed', facing='north', occupied=False, part='foot'))
    b.set(x0 + 1, 5, z0 + 6, st('barrel', facing='up', open=False))
    zf = z0 + L - 1
    for wx in (x0 + 2, x0 + 5, x0 + W - 6, x0 + W - 3):                   # 2층 창
        b.set(wx, 6, zf, 'glass_pane'); b.set(wx, 7, zf, 'chiseled_stone_bricks')
    for wz in (z0 + 3, z0 + 5):
        for wx in (x0, x0 + W - 1):
            b.set(wx, 6, wz, 'glass_pane'); b.set(wx, 7, wz, 'chiseled_stone_bricks')
    for x in range(x0 + 2, x0 + 7):                                       # 1층 긴 식탁
        b.set(x, 0, z0 + 5, slab('polished_andesite', 'top'))
    _pave(b, x0, x0 + W - 1, -2, -1)
    for x in (x0, x0 + W - 1):
        _spear_post(b, x, -1, 0, 3)
    return b


# 2 장로 회관(긴 돌집 + 앞 회랑 + 긴 회의 탁자)
def wv_hall(seed=1432):
    b = Build('바람 장로 회관', seed)
    stone_house(b, -9, 0, -14, W=19, L=11, h=6)
    _porch(b, -9, 9, -3, -1, 5)
    for x in range(-5, 6):
        b.set(x, 0, -9, slab('polished_andesite', 'top'))
    for x in range(-5, 6, 2):
        b.set(x, 0, -10, stairs('dark_oak', 'south')); b.set(x, 0, -8, stairs('dark_oak', 'north'))
    b.set(0, 0, -12, 'chiseled_stone_bricks'); b.set(0, 1, -12, 'gold_block')              # 상석 뒤 해 돌
    for x in (-9, 9):
        _spear_post(b, x, 0, 6, 2)
    return b


# 3 직조 공방(돌집 + 옆 베틀 헛간 + 색실 건조대)
def wv_weaver(seed=1433):
    b = Build('바람 직조 공방', seed)
    stone_house(b, -9, 0, -10, W=11, L=8, h=4)
    _pave(b, 3, 9, -10, -2)
    for (x, z) in ((3, -2), (9, -2), (9, -10), (3, -10)):
        for y in range(0, 4):
            b.set(x, y, z, 'polished_andesite' if y == 0 else 'stone_bricks')
    for x in range(3, 10):
        for z in range(-10, -1):
            b.set(x, 4, z, slab('smooth_stone'))
    for x in (4, 6, 8):
        b.set(x, 0, -9, 'loom[facing=south]')
    for y in range(0, 3):
        b.set(3, y, -5, 'stone_brick_wall'); b.set(9, y, -5, 'stone_brick_wall')
    for x in range(3, 10):                                                # 건조대 들보 + 색실 타래
        b.set(x, 3, -5, 'stripped_dark_oak_log[axis=x]')
    for x, c in zip(range(4, 9), ('light_blue', 'yellow', 'orange', 'red', 'white')):
        b.set(x, 2, -5, f'{c}_wool')
    for (x, z, c) in ((5, -7, 'light_blue'), (6, -7, 'yellow'), (7, -7, 'light_blue'), (5, -3, 'orange'), (7, -3, 'orange')):
        b.set(x, 0, z, f'{c}_carpet')
    _spear_post(b, -9, -2, 0, 2)
    return b


# 4 도자기 공방(돌집 + 병 모양 가마 + 항아리 선반)
def wv_pottery(seed=1434):
    b = Build('바람 도자기 공방', seed)
    stone_house(b, -4, 0, -10, W=9, L=8, h=4)
    cx, cz = -10, -7
    for x in range(cx - 4, cx + 5):
        for z in range(cz - 4, cz + 5):
            r = math.hypot(x - cx, z - cz)
            if r > 3.4:
                continue
            b.set(x, -1, z, 'bricks')
            for y in range(0, 9):
                R = 3.3 if y < 4 else max(1.6, 3.3 - (y - 3) * 0.55)
                if R - 1.0 < r <= R:
                    b.set(x, y, z, 'bricks' if y < 7 else 'mud_bricks')
    for y in range(0, 2):                                                 # 가마 아궁이(남)
        b.b.pop((cx, y, cz + 3), None)
    b.set(cx, 2, cz + 3, 'chiseled_stone_bricks')
    b.set(cx, 0, cz - 1, st('blast_furnace', facing='south', lit=False))
    b.set(cx, 0, cz, 'magma_block')
    for x in range(6, 10):                                                # 항아리 선반
        for z in (-9, -5):
            b.set(x, 0, z, 'polished_andesite')
            if x % 2 == 0:
                b.set(x, 1, z, st('decorated_pot', facing='south', cracked=False, waterlogged=False))
            else:
                b.set(x, 1, z, 'flower_pot')
    b.set(7, 0, -7, 'clay'); b.set(8, 0, -7, 'clay'); b.set(8, 1, -7, 'clay')
    _pave(b, -6, 9, -2, -1)
    return b


# 5 라마 우리(둥근 돌담 우리 + 고깔 초가 쉼터 + 물 구유)
def wv_llama(seed=1435):
    b = Build('바람 라마 우리', seed)
    cz, A, Bz = -9, 11, 8
    for x in range(-A - 1, A + 2):
        for z in range(cz - Bz - 1, cz + Bz + 2):
            e = (x / A) ** 2 + ((z - cz) / Bz) ** 2
            if e <= 1.0:
                b.set(x, -1, z, 'grass_block[snowy=false]' if e < 0.82 else 'polished_andesite')
                if e >= 0.82:
                    b.set(x, 0, z, b.pick(STONE)); b.set(x, 1, z, 'stone_brick_wall')
    for x in (-1, 0, 1):                                                  # 남쪽 문(나무 문짝 셋)
        for z in range(cz + Bz - 2, cz + Bz + 2):
            if (x, 0, z) in b.b:
                b.b.pop((x, 1, z), None)
                b.set(x, 0, z, 'dark_oak_fence_gate[facing=south,in_wall=false,open=false,powered=false]')
    for (x, z) in ((-4, -15), (4, -15), (-4, -12), (4, -12)):             # 북쪽 쉼터
        for y in range(0, 3):
            b.set(x, y, z, 'stone_brick_wall' if y else 'polished_andesite')
    for x in range(-5, 6):
        for z in range(-16, -10):
            b.set(x, 3, z, 'hay_block')
    for x in range(-3, 4):
        for z in range(-15, -11):
            b.set(x, 4, z, 'hay_block')
    b.set(0, 5, -13, 'stone_brick_wall'); b.set(0, 6, -13, 'end_rod[facing=up]')
    for (x, z) in ((-7, -9), (-7, -8)):
        b.set(x, 0, z, 'water_cauldron[level=3]')
    for (x, y, z) in ((6, 0, -7), (7, 0, -7), (6, 1, -7), (6, 0, -6)):
        b.set(x, y, z, 'hay_block[axis=y]')
    _spear_post(b, -2, cz + Bz + 1, 0, 2); _spear_post(b, 2, cz + Bz + 1, 0, 2)
    return b


# 6 바람 서고(책장 돌집 + 붙은 읽기 탑)
def wv_library(seed=1436):
    b = Build('바람 서고', seed)
    x0, z0, W, L = -6, -12, 13, 10
    stone_house(b, x0, 0, z0, W=W, L=L, h=6)
    for k in ((x0 + 1, 0, z0 + 2), (x0 + 1, 0, z0 + 3), (x0 + 1, 0, z0 + 1)):
        b.b.pop(k, None)
    for x in range(x0 + 1, x0 + W - 1):                                   # 북벽 책장
        for y in range(0, 3):
            b.set(x, y, z0 + 1, 'bookshelf')
    for z in (z0 + 3, z0 + 4, z0 + 6, z0 + 7):                            # 옆벽 책장(창 자리 빼고)
        for y in range(0, 3):
            b.set(x0 + 1, y, z, 'bookshelf'); b.set(x0 + W - 2, y, z, 'bookshelf')
    b.set(0, 0, z0 + 5, 'lectern[facing=south,has_book=false,powered=false]')
    for x in (-2, 2):
        b.set(x, 0, z0 + 5, slab('polished_andesite', 'top'))
    mini_sky_tower(b, x0 + W + 5, 0, z0 + 5, H=12)                         # 집 벽과 두 칸 띄움
    _pave(b, x0, x0 + W + 8, -2, -1)
    for z in range(z0 + 9, -2):
        b.set(x0 + W + 5, -1, z, 'polished_andesite')
    return b


# 7 활공 발판(2단 돌 단 + 북쪽으로 내민 나무 발판 + 바람 깃)
def wv_glider(seed=1437):
    b = Build('바람 활공 발판', seed)
    def block(x0, x1, z0, z1, y0, y1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                for y in range(y0, y1 + 1):
                    edge = x in (x0, x1) or z in (z0, z1)
                    if edge:
                        b.set(x, y, z, 'polished_andesite' if y == y0 else ('calcite' if y == y1 else b.pick(STONE)))
                    else:
                        b.set(x, y, z, 'smooth_stone' if y == y1 else 'stone')
    block(-7, 7, -16, -4, 0, 2)
    block(-4, 4, -15, -9, 3, 5)
    for x in (-1, 0, 1):                                                  # 앞 계단(땅 → 1단 → 2단)
        for i in range(3):
            b.set(x, i, -1 - i, stairs('stone_brick', 'north'))
            for y in range(i):
                b.set(x, y, -1 - i, 'stone_bricks')
        for i in range(3):
            b.set(x, 3 + i, -6 - i, stairs('stone_brick', 'north'))
            for y in range(3, 3 + i):
                b.set(x, y, -6 - i, 'stone_bricks')
    for z in range(-23, -15):                                             # 내민 발판(북쪽 끝 열림)
        for x in (-1, 0, 1):
            b.set(x, 5, z, 'dark_oak_planks')
        for x in (-2, 2):
            b.set(x, 5, z, 'polished_andesite'); b.set(x, 6, z, 'stone_brick_wall')
    for z in range(-20, -15):
        for x in (-1, 0, 1):
            b.set(x, 4, z, stairs('stone_brick', 'south', 'top'))
    for (x, z) in ((-4, -9), (4, -9), (-4, -15), (4, -15)):               # 바람 깃 기둥
        for y in range(6, 10):
            b.set(x, y, z, 'stone_brick_wall')
        b.set(x, 10, z, 'end_rod[facing=up]')
        for y, c in ((9, 'light_blue_wool'), (8, 'white_wool')):
            b.set(x + (1 if x > 0 else -1), y, z, c)
    for (x, z) in ((-7, -4), (7, -4)):
        _spear_post(b, x, z, 3, 2)
    return b


# 8 콘도르 석상(둥근 2단 받침 위 날개 편 큰 새)
def wv_condor(seed=1438):
    b = Build('바람 콘도르 석상', seed)
    cz = -8
    for x in range(-7, 8):
        for z in range(cz - 7, cz + 8):
            r = math.hypot(x, z - cz)
            if r <= 6.4:
                b.set(x, -1, z, 'polished_andesite' if int(r) % 3 else 'calcite')
                b.set(x, 0, z, 'polished_andesite' if r > 5.5 else 'smooth_stone')
            if r <= 3.6:
                for y in (1, 2):
                    b.set(x, y, z, 'calcite' if r > 2.6 and y == 2 else ('polished_andesite' if r > 2.6 else 'stone'))
    for x in (-1, 1):                                                     # 다리
        b.set(x, 3, cz, 'polished_blackstone'); b.set(x, 3, cz + 1, 'polished_blackstone_slab[type=bottom,waterlogged=false]')
    for x in range(-3, 4):                                                # 몸통
        for y in range(4, 11):
            for z in range(cz - 3, cz + 3):
                if (x / 2.3) ** 2 + ((y - 7) / 3.4) ** 2 + ((z - cz + 0.5) / 2.3) ** 2 <= 1:
                    b.set(x, y, z, 'polished_blackstone_bricks')
    for x in range(-2, 3):                                                # 흰 목도리
        for z in range(cz - 2, cz + 2):
            if math.hypot(x, z - cz + 0.5) <= 1.8:
                b.set(x, 10, z, 'calcite')
    b.set(0, 11, cz, 'polished_blackstone'); b.set(0, 11, cz + 1, 'polished_blackstone')
    for z in (cz + 1, cz + 2):                                            # 머리 + 굽은 부리
        b.set(0, 12, z, 'red_terracotta')
    b.set(0, 12, cz + 3, 'bone_block'); b.set(0, 11, cz + 3, 'bone_block')
    for s in (-1, 1):                                                     # 날개(안쪽 두껍게, 끝으로 갈수록 얇게)
        for ax in range(2, 15):
            x = s * ax
            top = 9 + min(ax, 9) // 3
            bot = top - max(1, 4 - (ax - 2) // 3)
            depth = 3 if ax < 6 else (2 if ax < 11 else 1)
            for y in range(bot, top + 1):
                for dz in range(depth):
                    b.set(x, y, cz - dz, 'calcite' if y == bot and ax > 4 and dz == 0 else 'blackstone')
            if ax >= 11 and ax % 2:                                       # 날개 끝 깃털 손가락
                b.set(x, top + 1, cz, 'blackstone')
    for z in (cz - 3, cz - 4):                                            # 꼬리
        for x in (-1, 0, 1):
            b.set(x, 5, z, 'blackstone')
    for (x, z) in ((-6, cz + 4), (6, cz + 4)):
        _spear_post(b, x, z, 1, 2)
    return b


# 9 해 광장(햇살 바닥 광장 + 둘레 2단 앉음 단, 네 면 가운데 들머리. 땅을 파지 않음: 설치 때 흙에 묻히지 않게)
def wv_sunplaza(seed=1439):
    b = Build('바람 해 광장', seed)
    cz = -11
    for x in range(-10, 11):
        for z in range(cz - 10, cz + 11):
            d = max(abs(x), abs(z - cz))
            gate_ = min(abs(x), abs(z - cz)) <= 1
            r = math.hypot(x, z - cz)
            a = math.degrees(math.atan2(z - cz, x)) % 30
            if d <= 7 or gate_:
                if r <= 1.5:
                    m = 'gold_block'
                elif 5.6 <= r <= 6.4:
                    m = 'calcite'
                elif r < 5.6 and (a < 5 or a > 25):
                    m = 'yellow_terracotta' if r < 3.5 else 'orange_terracotta'
                else:
                    m = 'smooth_stone' if (x + z) % 2 else 'polished_andesite'
                b.set(x, -1, z, m)
            elif d == 8:
                b.set(x, -1, z, 'polished_andesite'); b.set(x, 0, z, 'calcite')
            elif d == 9:
                b.set(x, -1, z, 'polished_andesite'); b.set(x, 0, z, b.pick(STONE)); b.set(x, 1, z, 'calcite')
            else:
                b.set(x, -1, z, 'polished_andesite'); b.set(x, 0, z, b.pick(STONE)); b.set(x, 1, z, b.pick(STONE))
                b.set(x, 2, z, slab('polished_andesite'))
    for (x, z) in ((-10, cz - 10), (10, cz - 10), (-10, cz + 10), (10, cz + 10)):
        _spear_post(b, x, z, 3, 3)
    for (ax, az) in ((1, 0), (-1, 0), (0, 1), (0, -1)):                   # 들머리 양옆 창끝 기둥
        for w in (-2, 2):
            X, Z = ax * 10 + (az != 0) * w, cz + az * 10 + (ax != 0) * w
            _spear_post(b, X, Z, 3, 1)
    for (x, z) in ((-7, cz - 7), (7, cz - 7), (-7, cz + 7), (7, cz + 7)):
        b.set(x, 0, z, 'polished_andesite'); b.set(x, 1, z, st('lantern', hanging=False, waterlogged=False))
    return b


# 10 바람 종탑(네모 돌탑 + 열린 종루 + 종 + 고깔 초가)
def wv_belltower(seed=1440):
    b = Build('바람 종탑', seed)
    x0, x1, z0, z1, H = -3, 3, -9, -3, 12
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b.set(x, -1, z, 'polished_andesite')
            edge = x in (x0, x1) or z in (z0, z1)
            corner = x in (x0, x1) and z in (z0, z1)
            if edge:
                for y in range(0, H):
                    m = 'waxed_oxidized_cut_copper' if y in (5, 9) else ('polished_andesite' if y == 0 else b.pick(STONE))
                    b.set(x, y, z, 'chiseled_stone_bricks' if corner and y > 0 else m)
            b.set(x, H, z, 'polished_andesite' if edge else 'dark_oak_planks')
            if corner:
                for y in range(H + 1, H + 4):
                    b.set(x, y, z, 'chiseled_stone_bricks')
            elif edge:
                b.set(x, H + 1, z, 'stone_brick_wall')
    door(b, 0, 0, z1, 'south', 'dark_oak'); b.set(0, 2, z1, 'chiseled_stone_bricks')
    for dx in (-1, 1):
        b.set(dx, 2, z1, 'chiseled_stone_bricks')
    for y in range(0, H + 1):                                             # 안 사다리(북벽)
        b.set(0, y, z0 + 1, ladder('south'))
    for (x, z) in ((x0, -6), (x1, -6), (0, z0)):                          # 좁은 창
        for y in (3, 7):
            if (x, y, z) in b.b and not (x == 0 and z == z0 + 1):
                b.set(x, y, z, 'glass_pane')
    for x in range(x0, x1 + 1):                                           # 종루 지붕 + 고깔 초가
        for z in range(z0, z1 + 1):
            b.set(x, H + 4, z, 'polished_andesite')
    for k in range(1, 5):
        for x in range(x0 + k - 1, x1 - k + 2):
            for z in range(z0 + k - 1, z1 - k + 2):
                b.set(x, H + 4 + k, z, 'hay_block')
    b.set(0, H + 9, -6, 'stone_brick_wall'); b.set(0, H + 10, -6, 'end_rod[facing=up]')
    b.set(0, H + 3, -6, 'bell[attachment=ceiling,facing=south,powered=false]')
    _emblem(b, x1, H + 4, -6, 'sun'); _emblem(b, x0, H + 4, -6, 'moon')
    _pave(b, -2, 2, -2, -1)
    return b


DESIGNS = [
    ('maya_inn', '바람 여관(2층·안 돌계단)', wv_inn),
    ('maya_hall', '바람 장로 회관(앞 회랑·긴 탁자)', wv_hall),
    ('maya_weaver', '바람 직조 공방(베틀 헛간·색실 건조대)', wv_weaver),
    ('maya_pottery', '바람 도자기 공방(병 모양 가마)', wv_pottery),
    ('maya_llama', '바람 라마 우리(둥근 돌담·쉼터)', wv_llama),
    ('maya_library', '바람 서고(책장 돌집·읽기 탑)', wv_library),
    ('maya_glider', '바람 활공 발판(내민 나무 발판)', wv_glider),
    ('maya_condor', '바람 똬리 뱀 석상(초록, 혀 없음)', __import__('wind_serpent').sp_coiled_final),   # 14-2(12/04): 콘도르 → 똬리 뱀(옛 wv_condor 함수는 남김)
    ('maya_sunplaza', '바람 해 광장(햇살 바닥·둘레 앉음 단)', wv_sunplaza),
    ('maya_belltower', '바람 종탑(열린 종루·종)', wv_belltower),
]
