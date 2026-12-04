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
from kit2 import Build, stairs, slab, st, door, ladder  # noqa: F401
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
# 14-1(12/04 사용자 "최근 건물도 신전과 같은 모티브로, 신전과 어울리게"): 하늘 신전(wind_sky)과 같은 돌·흰 띠·녹슨 구리,
# 동쪽 박공 해 무늬·서쪽 박공 달 무늬(해·달 제단), 용마루 끝 창끝 장식(창 기둥), 작은 하늘 탑(하늘 탑), 둥근 사당(제단).
def _emblem(b, x, y, z, kind):
    """박공벽에 박는 해(금·주황 십자) / 달(청금석 + 흰 테) 무늬. 칸이 이미 벽일 때만 바꿈."""
    c, arm = ('gold_block', 'orange_terracotta') if kind == 'sun' else ('lapis_block', 'calcite')
    if (x, y, z) in b.b:
        b.set(x, y, z, c)
    for dy, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if (x, y + dy, z + dz) in b.b and 'hay' not in b.b[(x, y + dy, z + dz)]:
            b.set(x, y + dy, z + dz, arm)


def stone_house(b, x0, y0, z0, W=9, L=7, h=4):
    """돌집: 돌쌓기 벽(아래 받침돌·위 흰 띠), 사다리꼴 문(남), 사다리꼴 창, 가파른 초가 박공(동서 용마루),
    동쪽 박공 해 무늬·서쪽 박공 달 무늬, 용마루 양 끝 창끝 장식."""
    for x in range(x0, x0 + W):
        for z in range(z0, z0 + L):
            b.set(x, y0 - 1, z, 'polished_andesite')
            if x in (x0, x0 + W - 1) or z in (z0, z0 + L - 1):
                corner = x in (x0, x0 + W - 1) and z in (z0, z0 + L - 1)
                for y in range(y0, y0 + h):
                    m = 'polished_andesite' if y == y0 else ('calcite' if y == y0 + h - 1 else b.pick(STONE))
                    b.set(x, y, z, 'chiseled_stone_bricks' if corner and y > y0 else m)
    mx, zf = x0 + W // 2, z0 + L - 1
    door(b, mx, y0, zf, 'south', 'dark_oak')
    for dx in (-1, 1):                                                   # 사다리꼴 문틀: 양옆 다듬은 돌, 위 좁은 상인방
        b.set(mx + dx, y0, zf, 'polished_andesite'); b.set(mx + dx, y0 + 1, zf, 'polished_andesite')
        b.set(mx + dx, y0 + 2, zf, 'chiseled_stone_bricks')
    b.set(mx, y0 + 2, zf, 'chiseled_stone_bricks')
    for wx in (x0 + 2, x0 + W - 3):
        if abs(wx - mx) >= 2:
            b.set(wx, y0 + 1, zf, 'glass_pane'); b.set(wx, y0 + 2, zf, 'chiseled_stone_bricks')
    for wz in range(z0 + 2, z0 + L - 2, 3):                              # 옆벽 사다리꼴 창
        for wx in (x0, x0 + W - 1):
            b.set(wx, y0 + 1, wz, 'glass_pane'); b.set(wx, y0 + 2, wz, 'chiseled_stone_bricks')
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
    ytop = y0 + h + (half * 3) // 2
    zc = z0 + L // 2
    _emblem(b, x0 + W - 1, y0 + h + 1, zc, 'sun')
    _emblem(b, x0, y0 + h + 1, zc, 'moon')
    for x in (x0 - 1, x0 + W):                                           # 창끝 장식(용마루 양 끝)
        if (x, ytop, zc) in b.b:
            b.set(x, ytop + 1, zc, 'stone_brick_wall'); b.set(x, ytop + 2, zc, 'end_rod[facing=up]')
    for x in range(x0 + 1, x0 + W - 1):                                 # 천장(초가 속 막음)
        for z in range(z0 + 1, z0 + L - 1):
            b.set(x, y0 + h, z, 'dark_oak_planks')
    b.set(x0 + 1, y0, z0 + 1, 'crafting_table'); b.set(x0 + W - 2, y0, z0 + 1, st('barrel', facing='up', open=False))
    b.set(x0 + 1, y0, z0 + 2, st('red_bed', facing='north', occupied=False, part='head'))
    b.set(x0 + 1, y0, z0 + 3, st('red_bed', facing='north', occupied=False, part='foot'))
    b.set(x0 + W - 2, y0 + h - 1, z0 + 1, st('lantern', hanging=True, waterlogged=False))


def sun_stone(b, x, y, z):
    """마당의 해 묶는 돌(작은 인티와타나 꼴): 3×3 받침 + 깎은 기둥 + 꺾인 턱."""
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            b.set(x + dx, y, z + dz, 'polished_andesite')
    b.set(x, y + 1, z, 'chiseled_stone_bricks'); b.set(x, y + 2, z, 'polished_andesite')
    b.set(x + 1, y + 1, z, stairs('polished_andesite', 'west')); b.set(x, y + 1, z - 1, 'gold_block')


def mini_sky_tower(b, tx, y0, tz, H=14):
    """작은 하늘 탑(망루): 반지름 3 둥근 돌탑, 남쪽 문, 안 사다리(북쪽 벽), 꼭대기 단 + 창끝 첨탑 4·녹슨 구리 띠."""
    for x in range(tx - 3, tx + 4):
        for z in range(tz - 3, tz + 4):
            r = math.hypot(x - tx, z - tz)
            if r > 3.3:
                continue
            b.set(x, y0 - 1, z, 'polished_andesite')
            for y in range(y0, y0 + H):
                if r > 1.6:
                    band = y in (y0 + 5, y0 + 10)
                    b.set(x, y, z, 'waxed_oxidized_cut_copper' if band else b.pick({'stone_bricks': 3, 'mossy_stone_bricks': 2, 'polished_andesite': 1}))
            b.set(x, y0 + H, z, 'polished_andesite' if r > 1.6 else 'smooth_stone')
    for y in range(y0, y0 + 3):                                          # 남쪽 문
        b.b.pop((tx, y, tz + 2), None); b.b.pop((tx, y, tz + 3), None)
    b.set(tx, y0 + 3, tz + 3, 'chiseled_stone_bricks')
    for y in range(y0, y0 + H + 1):                                      # 사다리(북쪽 벽에 붙음) + 꼭대기 바닥 구멍
        b.set(tx, y, tz - 1, ladder('south'))
    for (dx, dz) in ((2, 0), (-2, 0)):                                   # 좁은 창
        for y in (y0 + 7, y0 + 8):
            b.b.pop((tx + dx, y, tz + dz), None)
    for x in range(tx - 3, tx + 4):                                      # 꼭대기 성가퀴
        for z in range(tz - 3, tz + 4):
            r = math.hypot(x - tx, z - tz)
            if 2.4 < r <= 3.3 and (x + z) % 2 == 0:
                b.set(x, y0 + H + 1, z, 'stone_brick_wall')
    for (dx, dz) in ((2, 2), (-2, 2), (2, -2), (-2, -2)):
        b.set(tx + dx, y0 + H + 1, tz + dz, 'chiseled_stone_bricks'); b.set(tx + dx, y0 + H + 2, tz + dz, 'stone_brick_wall')
        b.set(tx + dx, y0 + H + 3, tz + dz, 'end_rod[facing=up]')


def maya_house_s(seed=1311):
    b = Build('마추픽추 작은 돌집', seed); stone_house(b, -4, 0, -7, W=9, L=7, h=4); return b


def maya_house_m(seed=1312):
    b = Build('마추픽추 중간 돌집', seed); stone_house(b, -6, 0, -9, W=13, L=9, h=5); return b


def maya_house_l(seed=1313):
    """마당 돌집: 2채를 ㄱ자로 이은 마당 집 + 낮은 돌담 + 마당 가운데 해 묶는 돌."""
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
    for x in range(-10, 14):                                             # 마당 바닥
        for z in range(-8, 0):
            b.set(x, -1, z, 'polished_andesite' if (x + z) % 3 else 'smooth_stone')
    sun_stone(b, -3, 0, -4)
    for (x, z) in ((-11, 0), (14, 0)):                                   # 담 끝 창끝 기둥(14-2: 담 모서리 위로 옮김 — 옛 자리는 담 안쪽 대각선이라 떠 있었음)
        b.set(x, 2, z, 'stone_brick_wall'); b.set(x, 3, z, 'end_rod[facing=up]')
    return b


def maya_terrace(seed=1314):
    """계단밭 마을: 3단 계단밭 + 돌집 3채 + 맨 위 단 작은 하늘 탑(망루)."""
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
    mini_sky_tower(b, 11, 9, -28, H=14)                                  # 맨 위 단 동쪽 작은 하늘 탑
    return b


def maya_shrine(seed=1315):
    """하늘 사당: 해·달 제단을 줄인 둥근 2단 단(반지름 9·6, 축 계단) + 바닥 반은 햇살·반은 초승달 무늬
    + 가운데 창 모양 기둥(창끝 빛) + 둘레 빛 기둥 4 + 북쪽 작은 돌 감실."""
    b = Build('하늘 사당', seed)
    cz = -11
    levels = [(9, 2), (6, 2)]
    prev = -1
    tops = []
    for (R, hgt) in levels:
        topy = prev + hgt
        for x in range(-R - 1, R + 2):
            for z in range(cz - R - 1, cz + R + 2):
                r = math.hypot(x, z - cz)
                if r <= R + 0.5:
                    for y in range(prev + 1, topy + 1):
                        b.set(x, y, z, 'polished_andesite' if r > R - 0.6 else 'stone_bricks')
        for (ax, az, f) in ((1, 0, 'west'), (-1, 0, 'east'), (0, 1, 'north'), (0, -1, 'south')):
            for j in range(hgt):
                d = R + 1 + j
                y = topy - j
                for w in (-1, 0, 1):
                    x, z = ax * d + (az != 0) * w, cz + az * d + (ax != 0) * w
                    b.set(x, y, z, stairs('stone_brick', f))
                    for yy in range(prev + 1, y):
                        b.set(x, yy, z, 'stone_bricks')
                    for yy in range(y + 1, y + 4):
                        b.b.pop((x, yy, z), None)
        tops.append((R, topy))
        prev = topy
    (RA, ya), (RB, yb) = tops
    for x in range(-RB, RB + 1):
        for z in range(cz - RB, cz + RB + 1):
            r = math.hypot(x, z - cz)
            if r > RB - 0.6:
                continue
            if x > 0:                                                    # 동쪽 반: 햇살
                ray = int((math.atan2(z - cz, x) + math.pi) / (2 * math.pi) * 16) % 2 == 0
                m = 'yellow_terracotta' if ray else 'calcite'
            elif x < 0:                                                  # 서쪽 반: 초승달
                m = 'lapis_block' if (r > 2.5 and math.hypot(x + 2, z - cz - 1) > 3.2) else 'blue_terracotta'
            else:
                m = 'chiseled_stone_bricks'
            b.set(x, yb, z, m)
    for x in range(-RA, RA + 1):
        for z in range(cz - RA, cz + RA + 1):
            r = math.hypot(x, z - cz)
            if RB + 0.5 < r <= RA - 0.6:
                b.set(x, ya, z, 'smooth_stone' if int(r) % 2 else 'calcite')
    top = yb + 14                                                        # 가운데 창 모양 기둥
    for y in range(yb + 1, top):
        frac = (y - yb) / 14
        cells = [(dx, dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)] if frac < 0.5 else ([(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)] if frac < 0.8 else [(0, 0)])
        for dx, dz in cells:
            b.set(dx, y, cz + dz, 'chiseled_stone_bricks' if (y - yb) % 5 == 0 else ('calcite' if (y // 2) % 2 else 'polished_diorite'))
    b.set(0, top, cz, 'end_rod[facing=up]')
    for i in range(4):                                                   # 빛 기둥 4(대각)
        a = math.radians(45 + 90 * i)
        x, z = round(7.5 * math.cos(a)), cz + round(7.5 * math.sin(a))
        for y in range(ya + 1, ya + 4):
            b.set(x, y, z, 'calcite')
        b.set(x, ya + 4, z, 'shroomlight' if x > 0 else 'sea_lantern')
    b.b = {k: v for k, v in b.b.items() if v is not None}
    return b


DESIGNS = [
    ('maya_great_temple', '바람신 대신전 — 마야·마추픽추(중앙 고원 65%, 세계 5062 241 1780 에 정북으로) [14-1 폐기: 바람 하늘 신전으로 바뀜]', maya_great_temple),
    ('maya_house_s', '마추픽추 작은 돌집(해·달 박공 무늬·창끝 장식)', maya_house_s),
    ('maya_house_m', '마추픽추 중간 돌집(해·달 박공 무늬·창끝 장식)', maya_house_m),
    ('maya_house_l', '마추픽추 마당 돌집(해 묶는 돌 마당)', maya_house_l),
    ('maya_terrace', '마추픽추 계단밭 마을(작은 하늘 탑)', maya_terrace),
    ('maya_shrine', '하늘 사당(해·달 둥근 단·창 기둥)', maya_shrine),
]
