"""16-0 늪마을: 물 위 장대 마을 집 8채 생성기(늪 양식). 07-2 마을건축 도구(kit·schemlib·lobby8.place_roof·rules)를 읽기만 해서 쓴다.

좌표(집마다): 몸체 x 0..w-1, z 0..l-1, y=0 = 바닥 윗면(설 자리), 바닥 블록 y=-1. +X 동, +Z 남.
- 마루(둘레 테라스)는 y=-1 판자, 가장자리에 울타리. 장대·물 사다리·널판 길 이음은 세계 조립(c1)에서 붙인다.
- 규칙(rules.apply_rules: 굴뚝·대칭·계단/사다리·창 다시 내기·광원·통행·갇힌 칸)을 거치려고 둘레에 가짜 땅(dirt, y=-1)을 잠깐 깔고, 규칙 뒤 걷는다.
- 블록 엔티티가 필요한 것(상자·통·침대·독서대·화로·간판·깃발)은 쓰지 않는다. 자작 계열 없음.
"""
import sys, math, random
R07 = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\review\claude\07-2_마을건축'
sys.path.insert(0, R07)
import kit2                                                   # noqa: E402  (schemlib 경로도 kit 이 넣음)
from kit2 import Build, st, stairs, slab, door, name_of        # noqa: E402
import lobby8 as L8                                           # noqa: E402
import rules                                                  # noqa: E402
import schemlib                                               # noqa: E402
schemlib.COL.update({'deepslate_tile_stairs': (58, 58, 62), 'deepslate_tile_slab': (58, 58, 62), 'mud_bricks': (137, 104, 79),
                     'mud_brick_stairs': (137, 104, 79), 'mud_brick_slab': (137, 104, 79), 'bamboo_mosaic': (190, 168, 80),
                     'bamboo_mosaic_stairs': (190, 168, 80), 'bamboo_mosaic_slab': (190, 168, 80), 'mossy_cobblestone': (100, 118, 90),
                     'moss_carpet': (90, 120, 50), 'spruce_planks': (115, 85, 49), 'spruce_slab': (115, 85, 49), 'spruce_stairs': (115, 85, 49),
                     'stripped_spruce_log': (116, 90, 52), 'stripped_dark_oak_log': (96, 72, 44), 'dark_oak_log': (60, 46, 26),
                     'dark_oak_stairs': (66, 44, 26), 'dark_oak_slab': (66, 44, 26), 'spruce_fence': (100, 74, 42), 'dark_oak_fence': (66, 44, 26),
                     'cobweb': (220, 220, 220), 'cartography_table': (100, 80, 60), 'fletching_table': (180, 160, 110), 'loom': (150, 120, 90),
                     'composter': (110, 80, 40), 'cauldron': (70, 70, 74), 'water_cauldron': (60, 100, 200), 'crafting_table': (130, 100, 60),
                     'green_carpet': (80, 110, 40), 'brown_carpet': (114, 72, 40), 'red_carpet': (160, 40, 40), 'potted_fern': (90, 120, 60),
                     'flower_pot': (120, 70, 50), 'dried_kelp_block': (50, 58, 40), 'hay_block': (200, 170, 50), 'candle': (230, 220, 180),
                     'water': (55, 95, 200), 'mud': (60, 57, 61), 'ladder': (150, 120, 70), 'spruce_door': (100, 74, 42), 'dark_oak_door': (66, 44, 26),
                     'spruce_trapdoor': (100, 74, 42), 'dark_oak_trapdoor': (66, 44, 26), 'lantern': (245, 205, 110), 'iron_chain': (60, 60, 66),
                     'bookshelf': (140, 100, 60), 'spruce_pressure_plate': (115, 85, 49), 'smithing_table': (60, 50, 60), 'grass_block': (100, 160, 60), 'glass_pane': (170, 200, 215), 'moss_block': (90, 120, 50)})
FULLS = {'dark_oak': 'dark_oak_planks', 'spruce': 'spruce_planks', 'deepslate_tile': 'deepslate_tiles', 'mud_brick': 'mud_bricks', 'bamboo_mosaic': 'bamboo_mosaic'}
LAN = st('lantern', hanging=False, waterlogged=False); LANH = st('lantern', hanging=True, waterlogged=False)
def LOG(m, a='y'): return st(m, axis=a)
def fence(m): return st(m+'_fence', east=False, north=False, south=False, west=False, waterlogged=False)
def candle(n): return st('candle', candles=n, lit=False, waterlogged=False)


def roof(b, S, rmat):
    """lobby8.place_roof(반 칸 단위 윗면 지도) + 꽉 찬 블록 이름 바로잡기(심층암 타일·진흙 벽돌·대나무 모자이크)."""
    top = L8.place_roof(b, S, rmat)
    bad = rmat+'_planks'
    if FULLS[rmat] != bad:
        for k, v in list(b.b.items()):
            if v == bad: b.b[k] = FULLS[rmat]
    return top


def Sgen(x0, z0, x1, z1, h, kind, p=2, axis='x', over=1, extra=None):
    """지붕 윗면 지도. 벽 줄(d=over)에서 윗면 = h+½(아래 반블록), 처마는 그보다 p 낮게.
    kind: gable(용마루 axis), hip(모임), pyr(뾰족 모임), shed(한쪽 경사, 동쪽이 높음), gambrel(꺾인 박공: 처마 쪽 가파름 3 → 위 완만 1),
    salt(엇박공: 북쪽 짧고 가파름 p, 남쪽 길고 완만 1)."""
    S = {}
    a0, a1, c0, c1 = x0-over, x1+over, z0-over, z1+over
    for x in range(a0, a1+1):
        for z in range(c0, c1+1):
            dz = min(z-c0, c1-z); dx = min(x-a0, a1-x)
            if kind == 'gable': d = dz if axis == 'x' else dx; s = 2*h+1+p*(d-over)
            elif kind == 'hip': d = min(dx, dz); s = 2*h+1+p*(d-over)
            elif kind == 'pyr': d = min(dx, dz); s = 2*h+1+p*(d-over)
            elif kind == 'shed': d = x-a0; s = 2*h+1+p*(d-over)
            elif kind == 'gambrel':
                d = dz if axis == 'x' else dx
                k = d-over; s = 2*h+2+(4*k if k <= 2 else 8+2*(k-2)) if k >= 0 else 2*h   # 짝수 반 칸만(반블록 없이 계단·블록): 가파른 두 칸 뒤 45°
            elif kind == 'salt':
                s = min(2*h+1+p*(z-c0-over), 2*h+1+1*(c1-z-over))
            S[(x, z)] = s
    if extra: extra(S)
    return S


def gable_fill(b, x0, z0, x1, z1, y_from, top, mat):
    """몸체 둘레 벽 줄에서 벽 위~지붕 밑을 벽 재질로 메움(박공·한쪽 경사의 높은 벽)."""
    for x in range(x0, x1+1):
        for z in range(z0, z1+1):
            if not (x in (x0, x1) or z in (z0, z1)): continue
            t = top.get((x, z))
            if t is None: continue
            for y in range(y_from, t):
                if (x, y, z) not in b.b: b.set(x, y, z, mat)


def frame_walls(b, x0, z0, x1, z1, y0, h, wall, post, beam=None, base=None, every=4):
    """뼈대 벽: 모서리·every 칸마다 세운 기둥(post, 세로) + 벽 채움(wall) + 맨 위 가로 들보(beam) + 맨 밑 한 줄(base)."""
    for y in range(y0, y0+h):
        for x in range(x0, x1+1):
            for z in range(z0, z1+1):
                if not (x in (x0, x1) or z in (z0, z1)): continue
                cor = x in (x0, x1) and z in (z0, z1)
                along = (x-x0) if z in (z0, z1) else (z-z0)
                mid = (along % every == 0) and not cor and along not in (0,) and (x1-x0 if z in (z0, z1) else z1-z0)-along >= 2
                if cor or mid: b.set(x, y, z, LOG(post, 'y'))
                elif beam and y == y0+h-1: b.set(x, y, z, LOG(beam, 'x' if z in (z0, z1) else 'z'))
                elif base and y == y0: b.set(x, y, z, base)
                else: b.set(x, y, z, wall)


def floor(b, x0, z0, x1, z1, y, mat):
    for x in range(x0, x1+1):
        for z in range(z0, z1+1): b.set(x, y, z, mat)


def porch(b, w, l, P, mat, rail, rim_mat=None):
    """몸체 둘레 마루(y=-1). P = 북·남·서·동 폭. 반환: 마루 칸, 가장자리 칸."""
    xa, xb, za, zb = -P['w'], w-1+P['e'], -P['n'], l-1+P['s']
    cells, rim = [], []
    for x in range(xa, xb+1):
        for z in range(za, zb+1):
            if 0 <= x < w and 0 <= z < l: continue
            edge = x in (xa, xb) or z in (za, zb)
            b.set(x, -1, z, rim_mat if (edge and rim_mat) else mat); cells.append((x, z))
            if edge:
                rim.append((x, z))
                sides = [P[k] for k, on in (('w', x == xa), ('e', x == xb), ('n', z == za), ('s', z == zb)) if on]
                if rail and min(sides) >= 2: b.set(x, 0, z, fence(rail))      # 난간은 폭 2칸 마루에만(1칸 마루는 걸어 돌 수 있게 트임)
    return cells, rim, (xa, za, xb, zb)


def fake_ground(b, box, r=3):
    xa, za, xb, zb = box
    for x in range(xa-r, xb+r+1):
        for z in range(za-r, zb+r+1):
            if (x, -1, z) not in b.b: b.set(x, -1, z, 'dirt')


def seal(b, box):
    """껍데기(벽·바닥·지붕)만 있을 때 반 칸 틈 보수(07-2 leakcheck). 가구·계단을 넣기 전에 해야 집 안 의자·계단 둘레를 메우지 않는다."""
    import leakcheck
    fake_ground(b, box)
    r = leakcheck.repair_half_gaps(b)
    for k, v in list(b.b.items()):
        if v == 'dirt': b.b.pop(k)
    b._seal = r


def finish(b, title, key, box):
    import leakcheck
    fake_ground(b, box)
    rr = rules.apply_rules(b, title, key)
    rr['반칸틈보수'] = (getattr(b, '_seal', None), leakcheck.repair_half_gaps(b))
    for k, v in list(b.b.items()):
        if v == 'dirt' or (k[1] < -1): b.b.pop(k)                          # 가짜 땅·땅속 보수 걷음
    b.connect()
    return rr


# ---------------------------------------------------------------- 집 8채
def h1():
    """필사 공방(장로 집, 2층): 13×11, 아래층 진흙 벽돌+짙은 참나무 뼈대, 위층은 남·북으로 한 칸 내민 가문비 판자, 심층암 타일 박공 + 남쪽 십자 박공."""
    b = Build('늪 1. 필사 공방', 1601); w, l = 13, 11
    floor(b, 0, 0, w-1, l-1, -1, 'spruce_planks')
    cells, rim, box = porch(b, w, l, dict(n=1, s=1, w=2, e=2), 'spruce_planks', 'spruce', rim_mat=LOG('stripped_spruce_log', 'x'))
    frame_walls(b, 0, 0, w-1, l-1, 0, 4, 'mud_bricks', 'dark_oak_log', beam='stripped_dark_oak_log', base='mossy_cobblestone', every=4)
    floor(b, 0, -1, w-1, l, 4, 'dark_oak_planks')                       # 위층 바닥(남북 한 칸 내밈)
    for x in range(1, w-1, 3):                                         # 내민 층 까치발
        b.set(x, 3, -1, stairs('dark_oak', 'south', 'top')); b.set(x, 3, l, stairs('dark_oak', 'north', 'top'))
    frame_walls(b, 0, -1, w-1, l, 5, 4, 'spruce_planks', 'stripped_spruce_log', beam='dark_oak_log', every=4)
    def cross(S):                                                       # 남쪽 십자 박공(가운데 x=6, 반폭 3)
        c = 6
        for x in range(c-4, c+5):
            for z in range(4, l+2):
                d = min(x-(c-4), (c+4)-x); s = 2*9+1+2*(d-1)
                if s > S.get((x, z), -99): S[(x, z)] = s
    S = Sgen(0, -1, w-1, l, 9, 'gable', p=2, axis='x', extra=cross)
    top = roof(b, S, 'deepslate_tile')
    gable_fill(b, 0, -1, w-1, l, 9, top, 'spruce_planks')
    seal(b, box)
    # 안: 아래층 = 필사실(책장 벽·긴 책상·의자), 동쪽 곧은 계단으로 위층
    for z in range(1, l-1):
        if z not in (5,): b.set(1, 0, z, 'bookshelf'); b.set(1, 1, z, 'bookshelf') if z % 3 else None
    for x in range(4, 8):
        b.set(x, 0, 4, LOG('stripped_spruce_log', 'x')); b.set(x, 0, 6, LOG('stripped_spruce_log', 'x'))
        b.set(x, 0, 3, stairs('spruce', 'north')) if x % 2 else None
        b.set(x, 1, 4, candle(2)) if x == 5 else None
    b.set(6, 1, 6, LAN)
    for i in range(5):                                                  # 계단: 동쪽 벽 안쪽, 남(z=8)→북(z=4)으로 오름
        b.set(w-2, i, 8-i, stairs('spruce', 'north'))
    for z in range(5, 9): b.set(w-2, 4, z, None)                        # 계단 위 위층 바닥 구멍(머리 칸)
    for z in range(6, 9): b.set(w-3, 4, z, None)
    door(b, 0, 0, 5, 'west', 'dark_oak')
    # 위층: 장로 방(카펫·지도 탁자·베틀·책장)
    for x in range(2, 6):
        for z in range(2, 5): b.set(x, 5, z, 'green_carpet')
    b.set(1, 5, 1, 'cartography_table'); b.set(2, 5, 1, 'loom[facing=south]'); b.set(1, 5, 8, 'bookshelf'); b.set(1, 6, 8, 'bookshelf')
    b.set(4, 5, 8, 'red_carpet'); b.set(5, 5, 8, 'red_carpet')
    rr = finish(b, '늪 필사 공방', 'swamp_scriptorium', box)
    return b, dict(w=w, l=l, P=dict(n=1, s=1, w=2, e=2), rim=rim, box=box, rules=rr)


def h2():
    """북쪽 물가 집: 9×8, 가문비 판자+짙은 참나무 기둥, 짙은 참나무 박공(동서 용마루, 45°)."""
    b = Build('늪 2. 북쪽 물가 집', 1602); w, l = 9, 8
    floor(b, 0, 0, w-1, l-1, -1, 'spruce_planks')
    cells, rim, box = porch(b, w, l, dict(n=1, s=1, w=2, e=1), 'spruce_planks', 'spruce')
    frame_walls(b, 0, 0, w-1, l-1, 0, 4, 'spruce_planks', 'dark_oak_log', beam='stripped_spruce_log', every=4)
    S = Sgen(0, 0, w-1, l-1, 4, 'gable', p=2, axis='x')
    top = roof(b, S, 'dark_oak'); gable_fill(b, 0, 0, w-1, l-1, 4, top, 'spruce_planks')
    seal(b, box)
    b.set(1, 0, 1, 'crafting_table'); b.set(2, 0, 1, 'composter[level=3]'); b.set(w-2, 0, 1, 'cauldron')
    b.set(w-2, 0, l-2, 'red_carpet'); b.set(w-3, 0, l-2, 'red_carpet')
    b.set(4, 0, 4, fence('spruce')); b.set(4, 1, 4, LAN); b.set(3, 0, 4, stairs('spruce', 'east')); b.set(5, 0, 4, stairs('spruce', 'west'))
    door(b, 0, 0, 3, 'west', 'spruce')
    rr = finish(b, '늪 물가 집', 'swamp_house_n', box)
    return b, dict(w=w, l=l, P=dict(n=1, s=1, w=2, e=1), rim=rim, box=box, rules=rr)


def h3():
    """먼 물 위 집(어부): 10×9, 진흙 벽돌 벽+짙은 참나무 기둥, 이끼 낀 조약돌 밑줄, 대나무 모자이크(갈대 이엉 느낌) 모임지붕."""
    b = Build('늪 3. 먼 물 위 집', 1603); w, l = 10, 9
    floor(b, 0, 0, w-1, l-1, -1, 'spruce_planks')
    cells, rim, box = porch(b, w, l, dict(n=2, s=1, w=1, e=1), 'spruce_planks', 'dark_oak')
    frame_walls(b, 0, 0, w-1, l-1, 0, 4, 'mud_bricks', 'dark_oak_log', base='mossy_cobblestone', every=3)
    S = Sgen(0, 0, w-1, l-1, 4, 'hip', p=2)
    top = roof(b, S, 'bamboo_mosaic'); gable_fill(b, 0, 0, w-1, l-1, 4, top, 'mud_bricks')
    seal(b, box)
    b.set(1, 0, l-2, 'hay_block[axis=x]'); b.set(2, 0, l-2, 'hay_block[axis=x]'); b.set(1, 1, l-2, 'dried_kelp_block')
    b.set(w-2, 0, 1, 'fletching_table'); b.set(w-2, 0, l-2, 'water_cauldron[level=3]')
    b.set(5, 0, 5, LOG('stripped_spruce_log', 'z')); b.set(5, 1, 5, LAN); b.set(4, 0, 5, stairs('spruce', 'east'))
    for x in (1, w-2): b.set(x, 3, 4, 'cobweb')                         # 걸어 둔 그물
    door(b, 4, 0, 0, 'north', 'dark_oak')
    rr = finish(b, '늪 어부 집', 'swamp_house_far', box)
    return b, dict(w=w, l=l, P=dict(n=2, s=1, w=1, e=1), rim=rim, box=box, rules=rr)


def h4():
    """나루 집: 7×9, 가로 가문비 통나무 벽(통나무집), 가문비 한쪽 경사 지붕(동쪽 물 쪽이 높음), 동쪽 물 위 나루."""
    b = Build('늪 4. 나루 집', 1604); w, l = 7, 9; h = 4
    floor(b, 0, 0, w-1, l-1, -1, 'spruce_planks')
    cells, rim, box = porch(b, w, l, dict(n=1, s=1, w=2, e=2), 'spruce_planks', 'spruce')
    for y in range(0, h):
        for x in range(w):
            for z in range(l):
                if x in (0, w-1) and z in (0, l-1): b.set(x, y, z, LOG('stripped_spruce_log', 'y'))
                elif z in (0, l-1): b.set(x, y, z, LOG('spruce_log', 'x'))
                elif x in (0, w-1): b.set(x, y, z, LOG('spruce_log', 'z'))
    S = Sgen(0, 0, w-1, l-1, h, 'shed', p=1)
    top = roof(b, S, 'spruce'); gable_fill(b, 0, 0, w-1, l-1, h, top, 'spruce_planks')
    seal(b, box)
    door(b, 0, 0, 4, 'west', 'spruce')
    b.set(1, 0, 1, 'smithing_table'); b.set(1, 0, l-2, 'composter[level=0]'); b.set(w-2, 0, l-2, 'crafting_table')
    b.set(3, 0, 4, fence('spruce')); b.set(3, 1, 4, LAN); b.set(3, 0, 3, stairs('spruce', 'south'))
    b.set(w-2, 3, 1, 'cobweb'); b.set(w-2, 3, l-2, 'cobweb')
    rr = finish(b, '늪 나루 집', 'swamp_ferry', box)
    return b, dict(w=w, l=l, P=dict(n=1, s=1, w=2, e=2), rim=rim, box=box, rules=rr)


def h5():
    """섬 북쪽 집: 10×7, 짙은 참나무 판자 벽+가문비 기둥, 이끼 낀 조약돌 밑줄, 낮은 떼(이끼) 지붕."""
    b = Build('늪 5. 섬 북쪽 집', 1605); w, l = 10, 7; h = 4
    floor(b, 0, 0, w-1, l-1, -1, 'spruce_planks')
    cells, rim, box = porch(b, w, l, dict(n=1, s=2, w=1, e=1), 'spruce_planks', 'dark_oak')
    frame_walls(b, 0, 0, w-1, l-1, 0, h, 'dark_oak_planks', 'spruce_log', base='mossy_cobblestone', every=3)
    rng = random.Random(5)
    top = {}
    for x in range(-1, w+1):
        for z in range(-1, l+1):
            d = min(z+1, l-z)
            if d == 0:
                b.set(x, h-1, z, slab('dark_oak', 'bottom')); top[(x, z)] = h-1; continue
            ty = h-1+(d+2)//2
            for y in range(h, ty+1):
                b.set(x, y, z, 'moss_block' if y == ty else 'dark_oak_planks')
            top[(x, z)] = ty
            if rng.random() < 0.35: b.set(x, ty+1, z, 'moss_carpet')
    seal(b, box)
    door(b, 4, 0, l-1, 'south', 'dark_oak')
    b.set(1, 0, 1, 'loom[facing=south]'); b.set(w-2, 0, 1, 'crafting_table'); b.set(w-2, 0, l-2, 'composter[level=5]')
    b.set(4, 0, 3, LOG('stripped_dark_oak_log', 'x')); b.set(5, 0, 3, LOG('stripped_dark_oak_log', 'x')); b.set(4, 1, 3, LAN)
    b.set(4, 0, 2, stairs('dark_oak', 'south')); b.set(5, 0, 4, stairs('dark_oak', 'north'))
    rr = finish(b, '늪 섬 집', 'swamp_house_isle', box)
    return b, dict(w=w, l=l, P=dict(n=1, s=2, w=1, e=1), rim=rim, box=box, rules=rr)


def h6():
    """남쪽 물굽이 집: 7×7, 키 큰 집(벽 5), 아래 2줄 진흙 벽돌·위 가문비 판자, 진흙 벽돌 뾰족 모임지붕 + 꼭대기 등."""
    b = Build('늪 6. 남쪽 물굽이 집', 1606); w, l = 7, 7; h = 5
    floor(b, 0, 0, w-1, l-1, -1, 'spruce_planks')
    cells, rim, box = porch(b, w, l, dict(n=1, s=1, w=1, e=2), 'spruce_planks', 'spruce')
    frame_walls(b, 0, 0, w-1, l-1, 0, h, 'spruce_planks', 'dark_oak_log', every=6)
    for x in range(w):
        for z in range(l):
            for y in (0, 1):
                if (x in (0, w-1) or z in (0, l-1)) and not (x in (0, w-1) and z in (0, l-1)) and b.b.get((x, y, z)) == 'spruce_planks':
                    b.set(x, y, z, 'mud_bricks')
    S = Sgen(0, 0, w-1, l-1, h, 'pyr', p=3)
    top = roof(b, S, 'mud_brick'); gable_fill(b, 0, 0, w-1, l-1, h, top, 'spruce_planks')
    seal(b, box)
    px, pz = 3, 3; ty = top[(px, pz)]
    b.set(px, ty, pz, 'mud_bricks'); b.set(px, ty+1, pz, fence('dark_oak')); b.set(px, ty+2, pz, LAN)
    b.set(1, 0, 1, 'crafting_table'); b.set(1, 0, 5, 'red_carpet'); b.set(2, 0, 5, 'red_carpet'); b.set(5, 0, 1, 'cauldron')
    b.set(3, 0, 3, 'potted_fern')
    door(b, w-1, 0, 3, 'east', 'spruce')
    rr = finish(b, '늪 물굽이 집', 'swamp_house_bend', box)
    return b, dict(w=w, l=l, P=dict(n=1, s=1, w=1, e=2), rim=rim, box=box, rules=rr)


def h7():
    """학원 쪽 물굽이 집: 8×10, 짙은 참나무 뼈대+가문비 판자, 꺾인 박공(맨사드) 짙은 참나무 지붕(남북 용마루), 높은 천장 한 칸 방."""
    b = Build('늪 7. 학원 쪽 물굽이 집', 1607); w, l = 8, 10; h = 4
    floor(b, 0, 0, w-1, l-1, -1, 'spruce_planks')
    cells, rim, box = porch(b, w, l, dict(n=1, s=1, w=2, e=1), 'spruce_planks', 'dark_oak')
    frame_walls(b, 0, 0, w-1, l-1, 0, h, 'spruce_planks', 'dark_oak_log', beam='dark_oak_log', base='mud_bricks', every=3)
    S = Sgen(0, 0, w-1, l-1, h, 'gambrel', axis='z')
    top = roof(b, S, 'dark_oak'); gable_fill(b, 0, 0, w-1, l-1, h, top, 'spruce_planks')
    seal(b, box)
    door(b, 3, 0, 0, 'north', 'dark_oak', hinge='left'); door(b, 4, 0, 0, 'north', 'dark_oak', hinge='right')   # 가운데 두 짝 문(대칭 면)
    b.set(1, 0, 1, 'crafting_table'); b.set(1, 0, l-2, 'cauldron'); b.set(1, 0, 4, 'bookshelf')
    b.set(3, 0, 5, LOG('stripped_spruce_log', 'z')); b.set(3, 0, 6, LOG('stripped_spruce_log', 'z')); b.set(3, 1, 5, LAN)
    b.set(2, 0, 5, stairs('spruce', 'east')); b.set(2, 0, 6, stairs('spruce', 'east'))
    b.set(w-2, 0, l-2, 'brown_carpet'); b.set(w-2, 0, l-3, 'brown_carpet'); b.set(w-2, 0, 1, 'hay_block[axis=y]')
    rr = finish(b, '늪 학원 쪽 집', 'swamp_house_academy', box)
    return b, dict(w=w, l=l, P=dict(n=1, s=1, w=2, e=1), rim=rim, box=box, rules=rr)


def h8():
    """그물 창고: 6×8, 낮은 창고(벽 3), 짙은 참나무 판자 벽+가문비 기둥, 서쪽 넓은 입구, 가문비 엇박공(북 짧고 가파름) 지붕, 안에 그물."""
    b = Build('늪 8. 그물 창고', 1608); w, l = 6, 8; h = 3
    floor(b, 0, 0, w-1, l-1, -1, 'dark_oak_planks')
    cells, rim, box = porch(b, w, l, dict(n=1, s=1, w=2, e=1), 'spruce_planks', 'spruce')
    frame_walls(b, 0, 0, w-1, l-1, 0, h, 'dark_oak_planks', 'spruce_log', every=9)
    for z in (0, l-1):
        for x in (2, 3): b.set(x, 1, z, 'glass_pane')                  # 낮은 띠창(창 높이 1칸 양식)
    S = Sgen(0, 0, w-1, l-1, h, 'salt', p=2)
    top = roof(b, S, 'spruce'); gable_fill(b, 0, 0, w-1, l-1, h, top, 'dark_oak_planks')
    seal(b, box)
    for z in range(1, l-1):
        b.set(w-2, h-1, z, 'cobweb') if z % 2 else None                # 걸어 말리는 그물
    b.set(1, 0, l-2, 'hay_block[axis=x]'); b.set(2, 0, l-2, 'dried_kelp_block'); b.set(w-2, 0, 1, 'dried_kelp_block'); b.set(w-2, 1, 1, 'cobweb')
    b.set(w-2, 0, l-2, 'composter[level=0]'); b.set(2, 0, 1, LOG('stripped_spruce_log', 'x')); b.set(2, 1, 1, LAN)
    door(b, 0, 0, 3, 'west', 'spruce', hinge='left'); door(b, 0, 0, 4, 'west', 'spruce', hinge='right')   # 넓은 두 짝 문
    rr = finish(b, '늪 그물 창고', 'swamp_netshed', box)
    return b, dict(w=w, l=l, P=dict(n=1, s=1, w=2, e=1), rim=rim, box=box, rules=rr)


ALL = [h1, h2, h3, h4, h5, h6, h7, h8]

if __name__ == '__main__':
    import pickle, json, os, time
    from pathlib import Path
    OUT = Path(__file__).parent/'집스냅숏'; OUT.mkdir(exist_ok=True)
    for i, fn in enumerate(ALL):
        t = time.time(); b, meta = fn()
        pickle.dump({'key': f'h{i+1}', 'title': b.name, 'b': dict(b.b), 'meta': {k: v for k, v in meta.items() if k != 'rules'}, 'rules': meta['rules']},
                    open(OUT/f'h{i+1}.pkl', 'wb'))
        print(b.name, len(b.b), f'{time.time()-t:.1f}s', meta['rules'], flush=True)
