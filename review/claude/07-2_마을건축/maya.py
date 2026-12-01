"""바람마을 새 양식(12/01 사용자 "마야문명·마추픽추 느낌이 강한 석재 건축물, 신전은 주변에 물가, 가장 큰 고원 중앙 60–70%").

maya_great_temple : 바람신 대신전 — 중앙 고원(정본 지면 240↑) 윤곽을 따라 겹겹이 오르는 석축 5단 성역 + 꼭대기 마야 피라미드.
  * 고원 넓이 207,677칸의 65%(134,074칸)를 신전 기단이 덮음. 모양은 정본 높이(CLI작업장/Editing/13-0/H.npy)에서 만든다.
  * **설치 기준**: 이 설계도의 (0,0,0) = 세계 (5062, 241, 1780), 돌리지 않음(정북). 기단 밑은 4칸 기초(고원 238–244 들쭉날쭉 메움).
  * 속은 비움(석축 벽 2칸·윗면 2칸): 칸 수를 줄이고, 설치하면 밑 고원 지형이 그대로 받침.
  * 물: 기단 바깥 해자(폭 12, 깊이 3), 2단 윗면 물길(폭 2), 꼭대기 단 피라미드 둘레 반사 연못(폭 16, 둑길 4곳).
  * 피라미드: 밑변 150, 9단(단 높이 7, 모서리 들임), 동·서 가파른 큰 계단(폭 11, 앞으로 튀어나옴, 양옆 난간 돌),
    꼭대기 사당(22×14, 돌 지붕 + 구멍 뚫린 지붕 볏, 안 제단·불), 단 계단: 동서남북 축마다 석축을 가르는 돌계단.
maya_house_s/m/l, maya_terrace, maya_shrine : 마을 돌집(마추픽추 돌쌓기·사다리꼴 문·창·가파른 초가 박공), 계단밭 마을, 마야 사당.
"""
import math, os
import numpy as np
from kit2 import Build, stairs, slab, st, door  # noqa: F401
from kit import render  # noqa: F401

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
STONE = {'polished_andesite': 5, 'andesite': 3, 'stone_bricks': 2, 'tuff': 1, 'polished_tuff': 1, 'cobblestone': 1}
PAVE = {'polished_andesite': 4, 'stone_bricks': 3, 'smooth_stone': 2, 'mossy_stone_bricks': 1}
ORIGIN = (5062, 241, 1780)


def _plateau():
    from scipy import ndimage as ndi
    H = np.load(os.path.join(ROOT, 'CLI작업장', 'Editing', '13-0', 'H.npy'))
    lab, n = ndi.label(H >= 240)
    big = 1 + int(np.argmax(ndi.sum(np.ones_like(H), lab, range(1, n + 1))))
    P = ndi.binary_fill_holes(lab == big)
    dist = ndi.distance_transform_edt(P)
    area = int(P.sum())
    r0 = 0
    while (dist > r0).sum() > 0.65 * area:
        r0 += 1
    return H, P, dist, r0, 4200, 1000


def maya_great_temple(seed=1301):
    b = Build('바람신 대신전', seed)
    B = b.b
    H, P, dist, r0, X0, Z0 = _plateau()
    ox, oz = ORIGIN[0] - X0, ORIGIN[2] - Z0
    NT, TS, TH = 5, 14, 8
    PYR, PT, PH = 150, 9, 7
    lvl = np.full(H.shape, -1, np.int16)
    for k in range(NT):
        lvl[dist > r0 + k * TS] = k
    moat = (dist > r0 - 12) & (dist <= r0) & P
    canal = (lvl == 1) & (dist > r0 + TS + 4) & (dist <= r0 + TS + 6)
    zs, xs = np.nonzero((lvl >= 0) | moat)
    pick = lambda w: b.pick(w)
    half = PYR // 2
    pool_in, pool_out = half + 6, half + 22
    for z, x in zip(zs, xs):
        X, Z = x - ox, z - oz
        cheb = max(abs(X), abs(Z))
        axis = abs(X) <= 5 or abs(Z) <= 5
        if moat[z, x] and not axis:
            for y in range(-3, 0):
                B[(X, y, Z)] = 'water[level=0]'
            B[(X, -4, Z)] = 'mud'
            for y in range(-3, 0):                                       # 해자 바깥벽(고원 쪽)
                pass
            continue
        if moat[z, x]:                                                   # 해자 둑길(축)
            for y in range(-4, 0):
                B[(X, y, Z)] = pick(STONE)
            B[(X, -1, Z)] = 'smooth_stone'
            continue
        k = int(lvl[z, x])
        top = (k + 1) * TH - 1
        edge = any(lvl[z + dz, x + dx] < k for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if edge:                                                         # 석축 벽(2칸 두께는 다음 칸이 채움)
            for y in range(-4, top + 1):
                B[(X, y, Z)] = 'mossy_stone_bricks' if (X * 7 + y * 3 + Z * 5) % 23 == 0 else pick(STONE)
            B[(X, top + 1, Z)] = slab('polished_andesite')               # 석축 위 갓돌
            continue
        inner_edge = any(lvl[z + 2 * dz, x + 2 * dx] < k for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if inner_edge:
            for y in range(-4, top + 1):
                B[(X, y, Z)] = pick(STONE)
        for y in range(top - 1, top + 1):                                 # 윗면 2칸
            B[(X, y, Z)] = pick(STONE)
        for y in range(-4, -1):                                           # 기초
            B[(X, y, Z)] = 'stone'
        if canal[z, x] and not axis:
            B[(X, top, Z)] = 'water[level=0]'
            continue
        if k == NT - 1 and pool_in < cheb <= pool_out and not axis:
            B[(X, top, Z)] = 'water[level=0]'; B[(X, top - 1, Z)] = 'polished_andesite'; B[(X, top - 2, Z)] = 'polished_andesite'
            continue
        if k == NT - 1 and pool_in - 1 <= cheb <= pool_in and not axis or k == NT - 1 and cheb == pool_out + 1 and not axis:
            B[(X, top + 1, Z)] = slab('smooth_stone')                     # 연못 테 갓돌
        if axis:
            B[(X, top, Z)] = 'smooth_stone'
        else:
            B[(X, top, Z)] = 'moss_block' if (X * 13 + Z * 7) % 17 == 0 else ('grass_block[snowy=false]' if (X * 5 + Z * 11) % 9 == 0 else pick(PAVE))
    # 축마다 석축을 가르는 돌계단(4방): 각 단 경계에서 TH 칸 오르는 계단(폭 7)
    for k in range(1, NT):
        for (ax, az) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            # 단 경계를 축 위에서 찾음
            t = 0
            while True:
                X, Z = ax * t, az * t
                x, z = X + ox, Z + oz
                if not (0 <= z < H.shape[0] and 0 <= x < H.shape[1]) or lvl[z, x] < k:
                    break
                t += 1
            if t == 0:
                continue
            ybase = k * TH - 1
            for s in range(TH):                                          # 바깥에서 안으로 오름: 경계 바깥 s칸에서 시작
                d = t + TH - 1 - s                                       # 경계 밖으로 내민 계단
                for w in range(-3, 4):
                    X = ax * d + (az != 0) * w
                    Z = az * d + (ax != 0) * w
                    y = ybase + s - TH + 1
                    f = {(1, 0): 'west', (-1, 0): 'east', (0, 1): 'north', (0, -1): 'south'}[(ax, az)]
                    B[(X, y, Z)] = stairs('stone_brick', f)
                    for yy in range(y - 3, y):
                        if (X, yy, Z) not in B or 'water' in B[(X, yy, Z)]:
                            B[(X, yy, Z)] = 'stone_bricks'
                    for yy in range(y + 1, y + 4):
                        B.pop((X, yy, Z), None)
                for w in (-4, 4):                                        # 계단 양옆 난간 돌
                    X = ax * d + (az != 0) * w
                    Z = az * d + (ax != 0) * w
                    y = ybase + s - TH + 1
                    B[(X, y, Z)] = 'polished_andesite'; B[(X, y + 1, Z)] = 'polished_andesite_slab[type=bottom,waterlogged=false]'
    # 피라미드
    base = NT * TH
    for t in range(PT):
        s = half - t * 6
        for X in range(-s, s + 1):
            for Z in range(-s, s + 1):
                rim = max(abs(X), abs(Z)) >= s - 1
                corner = abs(X) >= s - 1 and abs(Z) >= s - 1
                for y in range(base + t * PH, base + (t + 1) * PH):
                    if corner and y == base + (t + 1) * PH - 1:
                        continue                                         # 모서리 들임
                    if rim or y == base + (t + 1) * PH - 1 or y == base + t * PH:
                        band = (y - base - t * PH) in (PH - 2,)
                        B[(X, y, Z)] = 'calcite' if band else ('smooth_stone' if rim and y % 2 else 'stone_bricks' if rim else 'polished_andesite')
    ytop = base + PT * PH
    L = ytop - base                                                      # 동·서 큰 계단(폭 11, 앞으로 튀어나옴)
    for side in (-1, 1):
        for k in range(L + 1):
            X = side * (half + 6 - k * (half + 6 - 12) // L)
            y = base + k
            for Z in range(-6, 7):
                if abs(Z) <= 5:
                    B[(X, y, Z)] = stairs('smooth_stone', 'east' if side < 0 else 'west')
                    for yy in range(y + 1, y + 5):
                        if (X, yy, Z) in B and abs(X) > 12:
                            B.pop((X, yy, Z))
                else:
                    B[(X, y, Z)] = 'calcite'; B[(X, y + 1, Z)] = 'calcite'
                for yy in range(base, y):
                    if (X, yy, Z) not in B:
                        B[(X, yy, Z)] = 'stone_bricks'
        # 계단 아래 깃털뱀 머리
        hx = side * (half + 7)
        for Z in (-6, 6):
            for dx in (0, side):
                for dy in (0, 1):
                    B[(hx + dx, base + dy, Z)] = 'green_terracotta'
            B[(hx + side, base, Z)] = 'calcite'
    # 꼭대기 사당(22×14) + 지붕 볏
    for X in range(-11, 12):
        for Z in range(-7, 8):
            edge = abs(X) == 11 or abs(Z) == 7
            for y in range(ytop, ytop + 8):
                B[(X, y, Z)] = ('red_terracotta' if y == ytop + 6 else 'calcite') if edge else None
            B[(X, ytop - 1, Z)] = 'polished_andesite'
            B[(X, ytop + 8, Z)] = 'smooth_stone'
            B[(X, ytop + 9, Z)] = slab('smooth_stone') if edge else 'smooth_stone'
    for side in (-1, 1):                                                 # 동서 문 3칸(사다리꼴: 위 좁게)
        for Z in (-1, 0, 1):
            for y in range(ytop, ytop + 4):
                B.pop((side * 11, y, Z), None)
        B.pop((side * 11, ytop + 4, 0), None)
    for y in range(ytop + 10, ytop + 18):                                # 구멍 뚫린 지붕 볏
        for X in range(-9, 10):
            if not ((X + y) % 3 == 0 and y < ytop + 17):
                B[(X, y, 0)] = 'calcite'
    for X in (-2, -1, 0, 1, 2):
        B[(X, ytop, 0)] = 'chiseled_stone_bricks'
    B[(0, ytop + 1, 0)] = st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False)
    for (X, Z) in ((-8, -5), (8, -5), (-8, 5), (8, 5)):
        B[(X, ytop + 7, Z)] = st('lantern', hanging=True, waterlogged=False)
    b.b = {k: v for k, v in B.items() if v is not None}
    b.name = '바람신 대신전(마야·마추픽추)'
    return b


# ------------------------------------------------------------------ 마을 돌집
def stone_house(b, x0, y0, z0, W=9, L=7, h=4):
    """돌집: 돌쌓기 벽, 사다리꼴 문(남, 위가 좁은 2단), 사다리꼴 창(벽감), 가파른 초가 박공(동서 용마루), 박공벽 돌."""
    for x in range(x0, x0 + W):
        for z in range(z0, z0 + L):
            b.set(x, y0 - 1, z, 'polished_andesite')
            if x in (x0, x0 + W - 1) or z in (z0, z0 + L - 1):
                for y in range(y0, y0 + h):
                    b.set(x, y, z, b.pick(STONE))
    mx, zf = x0 + W // 2, z0 + L - 1
    door(b, mx, y0, zf, 'south', 'dark_oak')
    b.set(mx, y0 + 2, zf, 'chiseled_tuff')
    for wx in (x0 + 2, x0 + W - 3):
        b.set(wx, y0 + 1, zf, 'glass_pane'); b.set(wx, y0 + 2, zf, 'chiseled_tuff')
    half = L // 2 + 1
    for k in range(half + 1):
        yk = y0 + h + (k * 3) // 2
        for kk in range(2 if k < half else 1):
            for x in range(x0 - 1, x0 + W + 1):
                for z in (z0 - 1 + k, z0 + L - k):
                    b.set(x, yk + kk, z, 'hay_block')
        for z in range(z0 + k, z0 + L - k):
            for x in (x0, x0 + W - 1):
                for yy in range(y0 + h, yk + 1):
                    b.set(x, yy, z, b.pick(STONE))
    for x in range(x0 + 1, x0 + W - 1):                                 # 천장(초가 속 막음)
        for z in range(z0 + 1, z0 + L - 1):
            b.set(x, y0 + h, z, 'dark_oak_planks')
    b.set(x0 + 1, y0, z0 + 1, 'crafting_table'); b.set(x0 + W - 2, y0, z0 + 1, st('barrel', facing='up', open=False))
    b.set(x0 + 1, y0, z0 + 2, st('red_bed', facing='north', occupied=False, part='head'))
    b.set(x0 + 1, y0, z0 + 3, st('red_bed', facing='north', occupied=False, part='foot'))


def maya_house_s(seed=1311):
    b = Build('마추픽추 작은 돌집', seed); stone_house(b, -4, 0, -7, W=9, L=7, h=4); return b


def maya_house_m(seed=1312):
    b = Build('마추픽추 중간 돌집', seed); stone_house(b, -6, 0, -9, W=13, L=9, h=5); return b


def maya_house_l(seed=1313):
    """큰 돌집: 2채를 ㄱ자로 이은 마당 집 + 낮은 돌담."""
    b = Build('마추픽추 마당 돌집', seed)
    stone_house(b, -10, 0, -18, W=13, L=9, h=5)
    stone_house(b, 4, 0, -18, W=9, L=13, h=5)
    for x in range(-11, 15):
        for z in (0,):
            if abs(x - 2) > 1:
                b.set(x, 0, z, b.pick(STONE)); b.set(x, 1, z, slab('polished_andesite'))
    for z in range(-8, 1):
        for x in (-11, 14):
            b.set(x, 0, z, b.pick(STONE)); b.set(x, 1, z, slab('polished_andesite'))
    return b


def maya_terrace(seed=1314):
    b = Build('마추픽추 계단밭 마을', seed)
    for i in range(3):
        y, z1 = 3 * i, -12 * i
        for x in range(-16, 17):
            for z in range(z1 - 11, z1 + 1):
                for yy in range((y + 3 if i else 0) - (3 + 3 * i), (y + 3 if i else 0)):
                    b.set(x, yy, z, b.pick(STONE) if (z in (z1, z1 - 11) or x in (-16, 16)) else 'dirt')
                b.set(x, (y + 3 if i else 0) - 1, z, 'grass_block[snowy=false]')
    for i, (x, w) in enumerate(((-14, 9), (2, 11), (-6, 9))):
        y = 3 * i + (3 if i else 0)
        stone_house(b, x, y, -12 * i - 9, W=w, L=7, h=4)
    for i in range(3):
        y = 3 * i + (3 if i else 0)
        for x in (range(8, 16) if i == 0 else range(-16, -9)):
            for z in range(-12 * i - 4, -12 * i - 1):
                b.set(x, y - 1, z, 'farmland[moisture=7]'); b.set(x, y, z, 'wheat[age=7]' if (x + z) % 3 else 'potatoes[age=7]')
    stand = [0, 6, 9]
    for i in range(1, 3):                                                # 단 사이 돌계단(가운데, 아래 단 위에 놓여 위 단 앞 석축으로 오름)
        ya, yb, edge = stand[i - 1], stand[i], -12 * i
        dy = yb - ya
        for s_ in range(dy):
            z = edge + dy - s_
            y = ya + s_
            for x in (-1, 0):
                b.set(x, y, z, stairs('stone_brick', 'north'))
                for yy in range(y + 1, y + 4):
                    b.b.pop((x, yy, z), None)
            for x in (-2, 1):
                b.set(x, y, z, 'polished_andesite')
        for x in (-1, 0):                                                # 위 단 앞 석축 꼭대기 칸 비움(올라설 자리)
            for yy in (yb, yb + 1):
                b.b.pop((x, yy, edge), None)
    return b


def maya_shrine(seed=1315):
    b = Build('마야 사당', seed)
    for t in range(3):
        s = 10 - 2 * t
        for x in range(-s, s + 1):
            for z in range(-s - 6, s - 6 + 1):
                for y in range(3 * t, 3 * t + 3):
                    edge = max(abs(x), abs(z + 6)) == s
                    b.set(x, y, z, ('calcite' if y % 3 == 2 else 'smooth_stone') if edge else 'stone_bricks')
    for k in range(9):
        for x in (-1, 0, 1):
            b.set(x, k, 4 - k, stairs('smooth_stone', 'north'))
            for yy in range(k + 1, k + 4):
                b.b.pop((x, yy, 4 - k), None)
        for x in (-2, 2):
            b.set(x, k, 4 - k, 'calcite')
    y0 = 9
    for x in range(-3, 4):
        for z in range(-9, -2):
            edge = x in (-3, 3) or z in (-9, -3)
            for y in range(y0, y0 + 4):
                b.set(x, y, z, 'calcite' if edge else None)
            b.set(x, y0 + 4, z, 'smooth_stone')
            b.set(x, y0 + 5, z, slab('smooth_stone') if edge else 'smooth_stone')
    b.set(0, y0, -3, None); b.set(0, y0 + 1, -3, None); b.set(0, y0 + 2, -3, 'red_terracotta')
    for y in range(y0 + 6, y0 + 11):
        for x in range(-3, 4):
            if not ((x + y) % 2 == 0 and y < y0 + 10):
                b.set(x, y, -6, 'calcite')
    b.set(0, y0, -7, 'chiseled_stone_bricks'); b.set(0, y0 + 1, -7, st('candle', candles=3, lit=True, waterlogged=False))
    b.b = {k: v for k, v in b.b.items() if v is not None}
    return b


DESIGNS = [
    ('maya_great_temple', '바람신 대신전 — 마야·마추픽추(중앙 고원 65%, 세계 5062 241 1780 에 정북으로)', maya_great_temple),
    ('maya_house_s', '마추픽추 작은 돌집', maya_house_s),
    ('maya_house_m', '마추픽추 중간 돌집', maya_house_m),
    ('maya_house_l', '마추픽추 마당 돌집', maya_house_l),
    ('maya_terrace', '마추픽추 계단밭 마을', maya_terrace),
    ('maya_shrine', '마야 사당', maya_shrine),
]
