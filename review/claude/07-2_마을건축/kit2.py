"""마을 건축물 2차 공통 도구 (kit.py 위에 더함).

- 돌리기·붙여 넣기(여러 건물을 한 구역으로 묶을 때)
- 목조 뼈대 벽(기둥·들보 + 회벽), 창(덧문·꽃상자), 굴뚝 연기, 간판(깃발·매단 간판)
- 기능 소품: 가마솥 요리 자리, 대장간 화덕, 연금술 탁자
좌표 규칙은 kit.py와 같다. +X 동, +Z 남(앞), y=-1 땅 윗면, 원점 = 붙일 때 발 칸.
"""
import math
from kit import (Build, st, stairs, slab, log, ladder, lantern, chain, candle, trapdoor, name_of, props_of, FULL,  # noqa: F401
                 foundation, fill, clear, walls, band, door, opening, windows, gable, hip, flat_roof, column, disk,
                 ring, cylinder, dome, pipe, explode, collapse_above, ash, ground_ash, M)
import schemlib

# 시안 그림 색 더하기(그림에서 보라색으로 나오지 않게)
schemlib.COL.update({
    'white_terracotta': (206, 176, 160), 'calcite': (222, 222, 214), 'stripped_oak_log': (176, 140, 86),
    'oak_planks': (162, 130, 78), 'oak_log': (100, 80, 50), 'stripped_dark_oak_log': (96, 72, 44),
    'dark_oak_planks': (66, 44, 26), 'spruce_log': (60, 42, 26), 'mangrove_planks': (118, 54, 48),
    'mangrove_stairs': (118, 54, 48), 'mangrove_slab': (118, 54, 48), 'cobbled_deepslate': (78, 78, 82),
    'deepslate_tiles': (58, 58, 62), 'cracked_deepslate_tiles': (66, 64, 64), 'polished_blackstone': (54, 48, 56),
    'smooth_basalt': (72, 72, 78), 'polished_tuff': (100, 106, 98), 'pale_oak_planks': (226, 214, 206),
    'barrel': (130, 96, 56), 'bookshelf': (140, 100, 60), 'chiseled_bookshelf': (140, 100, 60),
    'brewing_stand': (200, 180, 60), 'smoker': (90, 80, 70), 'blast_furnace': (90, 90, 96), 'furnace': (110, 110, 110),
    'amethyst_cluster': (170, 120, 220), 'water_cauldron': (60, 100, 200), 'lectern': (150, 110, 70),
    'decorated_pot': (170, 100, 70), 'yellow_wool': (240, 200, 60), 'red_wool': (170, 40, 40), 'blue_wool': (60, 70, 170),
    'green_wool': (80, 110, 40), 'brown_wool': (114, 72, 40), 'black_wool': (30, 30, 34), 'gray_wool': (70, 72, 76), 'light_gray_wool': (150, 150, 146),
    'orange_wool': (230, 120, 30), 'dirt': (120, 86, 58), 'coarse_dirt': (110, 80, 56), 'podzol': (100, 70, 40), 'red_bed': (170, 40, 40), 'white_bed': (230, 230, 230), 'moss_block': (90, 120, 50), 'rooted_dirt': (130, 96, 70), 'wheat': (214, 186, 80), 'carrots': (230, 130, 40), 'potatoes': (150, 170, 70), 'beetroots': (150, 50, 60),
    'farmland': (110, 74, 44), 'carved_pumpkin': (220, 130, 30), 'flowering_azalea': (120, 150, 80), 'allium': (180, 110, 220), 'poppy': (200, 40, 40), 'dandelion': (240, 220, 60), 'cornflower': (80, 110, 220), 'oxeye_daisy': (236, 236, 220),
    'azure_bluet': (210, 220, 236), 'short_grass': (90, 140, 60), 'spruce_fence_gate': (100, 74, 42), 'oak_leaves': (60, 110, 40), 'white_wool': (234, 236, 236), 'cyan_wool': (40, 140, 150), 'hay_block': (200, 170, 50),
})

NESW = ['north', 'east', 'south', 'west']


# ---------------- 돌리기 ----------------
def rot_state(s, k):
    """블록 상태를 시계 방향 90°×k 돌린다(위에서 볼 때)."""
    k %= 4
    if not k or '[' not in s:
        return s
    nm, pr = name_of(s), props_of(s)
    out = {}
    for key, v in pr.items():
        if key == 'facing' and v in NESW:
            v = NESW[(NESW.index(v) + k) % 4]
        elif key == 'axis' and v in ('x', 'z') and k % 2:
            v = 'z' if v == 'x' else 'x'
        elif key == 'rotation':
            v = str((int(v) + 4 * k) % 16)
        if key in NESW:
            key = NESW[(NESW.index(key) + k) % 4]
        out[key] = v
    return nm + '[' + ','.join(f'{a}={out[a]}' for a in sorted(out)) + ']'


def rot_xz(x, z, k):
    for _ in range(k % 4):
        x, z = -z, x
    return x, z


def paste(dst, src, dx, dy, dz, k=0, replace=True):
    """src 건물을 시계 k번 돌려 (dx,dy,dz)에 붙인다. replace=False면 빈 칸에만."""
    for (x, y, z), s in src.b.items():
        rx, rz = rot_xz(x, z, k)
        p = (rx + dx, y + dy, rz + dz)
        if replace or p not in dst.b:
            dst.b[p] = rot_state(s, k)


# ---------------- 창·문·간판 ----------------
FACE_OUT = {'south': (0, 1), 'north': (0, -1), 'east': (1, 0), 'west': (-1, 0)}
SIDE = {'south': (1, 0), 'north': (1, 0), 'east': (0, 1), 'west': (0, 1)}


def win(b, x, y, z, face, h=1, pane='glass_pane', shutter=None, box=None, w=1):
    """벽면 (x,y,z)에서 바깥이 face 인 창. w칸 폭(옆 방향으로), h칸 높이.
    shutter: 덧문 나무(열린 다락문을 창 양옆 바깥에), box: 꽃상자 나무(창 아래 바깥 다락문 + 화분)."""
    ox, oz = FACE_OUT[face]
    sx, sz = SIDE[face]
    for i in range(w):
        for dy in range(h):
            b.set(x + sx * i, y + dy, z + sz * i, pane)
    if shutter:
        for i in (-1, w):
            q = (x + sx * i + ox, None, z + sz * i + oz)
            for dy in range(h):
                b.set(q[0], y + dy, q[2], st(f'{shutter}_trapdoor', facing=face, half='bottom', open=True,
                                             powered=False, waterlogged=False))
    if box:
        for i in range(w):
            qx, qz = x + sx * i + ox, z + sz * i + oz
            if (qx, y - 1, qz) not in b.b:
                b.set(qx, y - 1, qz, st(f'{box}_trapdoor', facing=face, half='top', open=False, powered=False, waterlogged=False))
                if (qx, y, qz) not in b.b:
                    b.set(qx, y, qz, b.rng.choice(['potted_red_tulip', 'potted_poppy', 'potted_azure_bluet',
                                                   'potted_oxeye_daisy', 'potted_fern', 'potted_cornflower']))


def banner(b, x, y, z, face, color):
    b.set(x, y, z, st(f'{color}_wall_banner', facing=face))


def hang_sign(b, x, y, z, face, wood='spruce'):
    """벽(x,y,z 바깥면)에서 face쪽으로 튀어나온 들보 끝에 매단 간판."""
    ox, oz = FACE_OUT[face]
    ax = 'z' if oz else 'x'
    b.set(x + ox, y, z + oz, log(f'stripped_{wood}_log', ax))
    b.set(x + 2 * ox, y, z + 2 * oz, log(f'stripped_{wood}_log', ax))
    rot = {'south': 0, 'west': 4, 'north': 8, 'east': 12}[face]
    # 간판 면이 길과 나란하게(들보와 같은 방향)
    rot = (rot + 4) % 16
    b.set(x + 2 * ox, y - 1, z + 2 * oz, st(f'{wood}_hanging_sign', attached=False, rotation=rot, waterlogged=False))


def smoke(b, x, y, z, base='cobblestone'):
    """굴뚝 꼭대기 연기(건초 위 신호 모닥불)."""
    b.set(x, y, z, 'hay_block[axis=y]')
    b.set(x, y + 1, z, st('campfire', facing='north', lit=True, signal_fire=True, waterlogged=False))


def chimney(b, x, z, y0, y1, mat='cobblestone', cap=None):
    for y in range(y0, y1 + 1):
        b.set(x, y, z, M(b, mat)())
    smoke(b, x, y1 + 1, z)
    if cap:
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y1 + 1, z + dz) not in b.b:
                b.set(x + dx, y1 + 1, z + dz, cap)


# ---------------- 목조 뼈대 ----------------
def frame_walls(b, x0, z0, x1, z1, y0, y1, post, infill, every=3, plate=True, sill=True):
    """둘레 벽을 목조 뼈대로: 모서리·every칸마다 세운 기둥, 아래(땅 들보)·위(도리) 가로 들보, 나머지는 회벽."""
    inf = M(b, infill)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if not (x in (x0, x1) or z in (z0, z1)):
                continue
            along_x = z in (z0, z1)
            t = (x - x0) if along_x else (z - z0)
            corner = x in (x0, x1) and z in (z0, z1)
            is_post = corner or t % every == 0 or (along_x and x == x1) or (not along_x and z == z1)
            for y in range(y0, y1 + 1):
                if is_post:
                    b.set(x, y, z, log(post, 'y'))
                elif (y == y0 and sill) or (y == y1 and plate):
                    b.set(x, y, z, log(post, 'x' if along_x else 'z'))
                else:
                    b.set(x, y, z, inf())


def floor(b, x0, z0, x1, z1, y, mat, joist=None):
    """안쪽 바닥판(둘레 벽 안). joist: 둘레 벽면 높이 y에 가로 들보 끝이 보이게."""
    fill(b, x0, y, z0, x1, y, z1, mat)


def ladder_up(b, x, z, y0, y1, facing):
    for y in range(y0, y1 + 1):
        b.set(x, y, z, ladder(facing))


# ---------------- 기능 소품 ----------------
def cook_spot(b, x, y, z, soup=True):
    """가마솥 요리 자리: 아래 모닥불, 위 가마솥(국물), 옆 훈제기."""
    b.set(x, y, z, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
    b.set(x, y + 1, z, 'water_cauldron[level=3]' if soup else 'cauldron')


def forge(b, x, y, z, mat='polished_blackstone', fire='magma_block'):
    """대장간 화덕 3×3: 둘레 돌, 가운데 불(마그마/모닥불), 뒤 굴뚝은 따로."""
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            b.set(x + dx, y, z + dz, M(b, mat)())
    b.set(x, y, z, fire)
    b.set(x, y + 1, z, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False)) if fire == 'magma_block' else None
    for dx, dz in ((-1, 0), (1, 0), (0, -1)):
        b.set(x + dx, y + 1, z + dz, M(b, mat)())


def smith_tools(b, x, y, z, face='north'):
    """모루·숫돌·대장장이 작업대·물통(담금질)"""
    b.set(x, y, z, st('anvil', facing='east' if face in ('north', 'south') else 'north'))
    b.set(x + 2, y, z, 'smithing_table')
    b.set(x + 3, y, z, st('grindstone', face='floor', facing=face))
    b.set(x - 2, y, z, 'water_cauldron[level=3]')


def alchemy_table(b, x, y, z, n=3):
    """연금술 탁자: 양조대·가마솥·화분·초를 한 줄로."""
    items = ['brewing_stand[has_bottle_0=true,has_bottle_1=false,has_bottle_2=true]', 'water_cauldron[level=2]',
             'brewing_stand[has_bottle_0=false,has_bottle_1=true,has_bottle_2=true]', 'flower_pot', 'decorated_pot[cracked=false,facing=north,waterlogged=false]']
    for i in range(n):
        b.set(x + i, y, z, items[i % len(items)])


def barrels(b, pts, open_=False):
    for (x, y, z) in pts:
        b.set(x, y, z, st('barrel', facing=b.rng.choice(['up', 'north', 'east']), open=open_))


def crates(b, x, z, y=0, n=4, mats=('barrel', 'hay_block', 'spruce_planks', 'chest')):
    pts = [(x, z), (x + 1, z), (x, z + 1), (x + 1, z + 1), (x + 2, z)][:n]
    for i, (a, c) in enumerate(pts):
        m = b.rng.choice(mats)
        if m == 'barrel':
            b.set(a, y, c, st('barrel', facing='up', open=False))
        elif m == 'chest':
            b.set(a, y, c, st('chest', facing='south', type='single', waterlogged=False))
        elif m == 'hay_block':
            b.set(a, y, c, 'hay_block[axis=y]')
        else:
            b.set(a, y, c, m)
    if n >= 2:
        b.set(x, y + 1, z, st('barrel', facing='up', open=False))


def no_brick(b, label):
    red = {'bricks', 'brick_stairs', 'brick_slab', 'brick_wall'}
    bad = sorted({name_of(s) for s in b.b.values() if name_of(s) in red})
    assert not bad, f'{label}: 붉은 벽돌이 남음 {bad}'


# 22-0(12/21) 설원 산장 그림 색(눈·가문비·짙은 참나무 지붕)
schemlib.COL.update({'snow': (240, 246, 248), 'snow_block': (240, 246, 248), 'packed_ice': (150, 180, 230), 'bee_nest': (200, 160, 60),
                     'spruce_planks': (114, 84, 48), 'spruce_stairs': (114, 84, 48), 'spruce_slab': (114, 84, 48), 'spruce_fence': (100, 74, 42),
                     'spruce_trapdoor': (100, 74, 42), 'stripped_spruce_log': (115, 89, 52), 'dark_oak_stairs': (66, 44, 26), 'dark_oak_slab': (66, 44, 26),
                     'brown_terracotta': (77, 51, 36), 'bell': (220, 180, 60), 'brown_carpet': (114, 72, 40), 'moss_carpet': (90, 120, 50),
                     'bone_block': (226, 222, 200), 'andesite': (136, 136, 136), 'tuff': (108, 108, 100), 'packed_mud': (142, 106, 79),
                     'black_concrete': (8, 10, 15), 'andesite_slab': (136, 136, 136), 'cobblestone_slab': (120, 120, 120)})
schemlib.COL.update({'grass_block': (120, 160, 80), 'dirt': (134, 96, 67), 'coarse_dirt': (119, 85, 59), 'gravel': (130, 124, 122), 'short_grass': (110, 150, 70)})   # 22-0 세계 그림(잔디 자홍 없앰)
schemlib.COL.update({'smooth_basalt': (72, 72, 78), 'dead_tube_coral_block': (130, 123, 119), 'light_gray_concrete': (125, 125, 115), 'gray_concrete': (54, 57, 61), 'gray_concrete_powder': (76, 81, 84), 'light_gray_concrete_powder': (154, 154, 148), 'gravel': (130, 124, 122)})   # 22-1 화산 재 그림 색
schemlib.COL.update({'chest': (160, 110, 50), 'composter': (110, 80, 45), 'pumpkin': (215, 130, 30), 'melon': (110, 150, 40), 'potted_poppy': (200, 40, 40), 'potted_dandelion': (240, 220, 50), 'potted_azure_bluet': (220, 230, 240), 'water': (60, 100, 220), 'light_blue_wool': (80, 175, 220), 'campfire': (230, 120, 30), 'water_cauldron': (70, 70, 75), 'carved_pumpkin': (215, 130, 30)})   # 22-2 소품 그림 색
schemlib.COL.update({'podzol': (90, 63, 30), 'packed_mud': (142, 106, 79), 'dirt_path': (148, 122, 65), 'coarse_dirt': (119, 85, 59), 'red_wool': (160, 40, 35), 'white_wool': (234, 236, 236), 'yellow_wool': (248, 197, 39), 'oak_fence': (162, 130, 78), 'oak_trapdoor': (162, 130, 78), 'oak_slab': (162, 130, 78), 'oak_stairs': (162, 130, 78), 'oak_fence_gate': (162, 130, 78), 'stripped_oak_log': (177, 144, 86), 'wheat': (220, 190, 80), 'carrots': (230, 130, 40), 'potatoes': (190, 170, 80), 'farmland': (100, 70, 40)})   # 22-2 소품·오솔길 그림 색
schemlib.COL.update({'mud_bricks': (137, 104, 79), 'mud_brick_stairs': (137, 104, 79), 'mud_brick_slab': (137, 104, 79), 'deepslate_bricks': (70, 70, 72), 'deepslate_brick_stairs': (70, 70, 72), 'deepslate_brick_slab': (70, 70, 72), 'stone_bricks': (122, 121, 122), 'bricks': (150, 97, 83), 'brick_stairs': (150, 97, 83), 'brick_slab': (150, 97, 83), 'blue_wool': (53, 57, 157), 'blue_carpet': (53, 57, 157), 'green_wool': (84, 109, 27), 'green_carpet': (84, 109, 27), 'brown_wool': (114, 71, 40), 'brown_carpet': (114, 71, 40), 'black_wool': (20, 21, 25), 'red_carpet': (160, 40, 35), 'orange_carpet': (240, 118, 19), 'acacia_log': (103, 96, 86), 'acacia_planks': (168, 90, 50), 'acacia_fence': (168, 90, 50), 'spruce_log': (58, 37, 16), 'spruce_planks': (114, 84, 48), 'spruce_fence': (114, 84, 48), 'mangrove_planks': (117, 54, 48), 'mangrove_log': (84, 66, 36), 'mangrove_slab': (117, 54, 48), 'dark_oak_log': (60, 46, 26), 'dark_oak_planks': (66, 43, 20), 'dark_oak_fence': (66, 43, 20), 'dark_oak_slab': (66, 43, 20), 'sandstone': (216, 203, 155)})   # 22-3 반복 건물 그림 색
for _lv, _c in (('', (192, 107, 79)), ('exposed_', (161, 125, 103)), ('weathered_', (108, 153, 110)), ('oxidized_', (82, 162, 132))):
    for _b in ('copper', 'copper_block', 'cut_copper', 'cut_copper_stairs', 'cut_copper_slab', 'copper_grate', 'copper_bars', 'chiseled_copper', 'lightning_rod', 'copper_chain', 'copper_trapdoor', 'copper_door', 'copper_lantern'):
        schemlib.COL['waxed_' + _lv + _b] = _c; schemlib.COL[_lv + _b] = _c   # 22-3 구리 녹 단계 색
