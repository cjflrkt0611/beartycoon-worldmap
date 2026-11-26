"""10-1 바람마을 아즈텍(테노치티틀란 모티브) 건축물 설계 묶음 bt_az_* (2026-11-25 사용자 "추천안대로 제작").

출발 시안: review/claude/10-1_바람마을_아즈텍시안/aztec_mock.py (A 쌍둥이 신전·B 바람신 원형 신전·C 칼풀리 집 마당·D 구기장).
역사 건축의 일반 양식(탈루드-타블레로 단, 쌍둥이 계단, 둥근 바람신 사당, 흙벽돌·초가 집, 치남파)만 쓰고
특정 게임·영화 건물을 옮기지 않는다. 해골 벽·제물 장면 같은 잔혹한 요소는 넣지 않는다. 자작나무 계열 쓰지 않음.

좌표: +X 동, +Z 남(앞), y=-1 땅 윗면, 원점 = 앞(남쪽) 가운데 땅 위. 정문은 남쪽.

실행(모두 python -I -X utf8 -B <이 파일> <모드>):
  snap [key...]    : 규칙(rules.apply_rules)까지 적용해 Editing/10-1/snap/<key>.pkl
  check            : 스냅숏마다 check09.check + climbcheck.report → QA/10-1/검사.json
  schem [key...]   : Editing/10-1/schem/bt_<key>.schem + 26.2 이름·속성 검사 + 왕복 → QA/10-1/설계도.json
  pics [key...]    : Preview/10-1/<key>.png(등각) + <key>_정면도.png + az_모음.png
"""
import sys
sys.dont_write_bytecode = True
import math, os, json, pickle, time  # noqa: E402

REV = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\review\claude'
sys.path.insert(0, os.path.join(REV, '07-2_마을건축'))
sys.path.insert(0, os.path.join(REV, '07-1_경유구조물'))
from kit2 import Build, st, stairs, slab, log, door, M, name_of, paste, chimney, forge  # noqa: E402
from kit import disk, ring  # noqa: E402
import schemlib as _sl  # noqa: E402

WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # CLI작업장
SNAP = os.path.join(WS, 'Editing', '10-1', 'snap')
SCHEM = os.path.join(WS, 'Editing', '10-1', 'schem')
QA = os.path.join(WS, 'QA', '10-1')
PRE = os.path.join(WS, 'Preview', '10-1')
JAR = r'C:\Users\처리\AppData\Roaming\.minecraft\versions\26.2\26.2.jar'
PROPS = os.path.join(REV, '07-1_경유구조물', '블록속성_26.2_학원수도원팔레트.json')
GROUP = '바람(아즈텍)'

_sl.COL.update({'calcite': (226, 224, 218), 'red_terracotta': (150, 64, 50), 'light_blue_terracotta': (114, 110, 138),
                'packed_mud': (142, 106, 80), 'mud_bricks': (138, 104, 78), 'hay_block': (200, 170, 50),
                'green_terracotta': (76, 84, 42), 'lime_terracotta': (104, 118, 52), 'smooth_sandstone': (220, 206, 160),
                'water': (60, 100, 200), 'farmland': (110, 74, 44), 'gold_block': (240, 200, 60),
                'orange_terracotta': (160, 84, 36), 'yellow_terracotta': (186, 132, 36), 'black_terracotta': (37, 23, 16),
                'brown_terracotta': (77, 51, 36), 'white_terracotta': (210, 178, 161), 'obsidian': (20, 18, 30),
                'crying_obsidian': (40, 10, 70), 'jungle_log': (90, 70, 40), 'stripped_jungle_log': (170, 130, 90),
                'jungle_planks': (160, 115, 80), 'jungle_slab': (160, 115, 80), 'jungle_stairs': (160, 115, 80),
                'jungle_fence': (160, 115, 80), 'jungle_trapdoor': (150, 108, 74), 'jungle_door': (150, 108, 74),
                'jungle_leaves': (50, 120, 30), 'cactus': (80, 130, 50), 'sand': (219, 207, 163),
                'mud_brick_slab': (138, 104, 78), 'mud_brick_stairs': (138, 104, 78), 'mud_brick_wall': (138, 104, 78),
                'potted_cactus': (80, 130, 50), 'grindstone': (140, 140, 140), 'dripstone_block': (134, 108, 92),
                'pointed_dripstone': (150, 120, 100), 'tuff_bricks': (98, 100, 92), 'polished_tuff': (100, 106, 98),
                'chiseled_tuff': (112, 116, 104), 'tuff_brick_wall': (98, 100, 92), 'cut_copper': (190, 110, 80),
                'copper_block': (192, 107, 79), 'exposed_copper': (160, 120, 96), 'smooth_stone': (160, 160, 160),
                'smooth_stone_slab': (160, 160, 160), 'composter': (120, 80, 40), 'note_block': (110, 74, 50),
                'target': (220, 190, 170), 'cocoa': (140, 80, 30), 'hanging_roots': (160, 120, 90),
                'brown_wool': (114, 72, 40), 'white_wool': (234, 236, 236), 'mud': (70, 60, 60), 'dirt': (120, 86, 58),
                'grass_block': (100, 150, 70), 'pumpkin': (210, 120, 30), 'melon': (110, 150, 40), 'potatoes': (150, 170, 70),
                'red_carpet': (170, 40, 40), 'yellow_carpet': (240, 200, 60), 'lime_carpet': (110, 180, 40),
                'decorated_pot': (170, 100, 70), 'azalea': (90, 130, 50), 'flowering_azalea': (120, 140, 90),
                'dark_oak_log': (60, 46, 30), 'dark_oak_planks': (66, 44, 26), 'dark_oak_slab': (66, 44, 26),
                'bamboo_block': (120, 140, 40), 'lectern': (150, 110, 70), 'cartography_table': (110, 80, 60),
                'loom': (150, 120, 90), 'smoker': (90, 80, 70), 'blast_furnace': (90, 90, 96), 'anvil': (70, 70, 74),
                'smithing_table': (60, 50, 50), 'magma_block': (190, 80, 30), 'cauldron': (70, 70, 74),
                'water_cauldron': (60, 100, 200), 'brewing_stand': (200, 180, 60), 'flower_pot': (130, 70, 50)})

WHITE = 'calcite'
PLAST = 'smooth_sandstone'          # 석회 회반죽(미색)
RED = 'red_terracotta'
BLUE = 'light_blue_terracotta'
JADE = 'green_terracotta'
LIME = 'lime_terracotta'
GOLD = 'gold_block'
MUD = 'packed_mud'
MUDB = 'mud_bricks'
HAY = 'hay_block[axis=y]'
JPL = 'jungle_planks'
TUFB = 'tuff_bricks'
PTUF = 'polished_tuff'
FENCE = 'jungle_fence'


def JLOG(a='y'):
    return f'jungle_log[axis={a}]'


def SJLOG(a='y'):
    return f'stripped_jungle_log[axis={a}]'


def DLOG(a='y'):
    return f'dark_oak_log[axis={a}]'


def LEAF(k='jungle'):
    return f'{k}_leaves[distance=7,persistent=true,waterlogged=false]'


CAMP = 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]'
WATER = 'water[level=0]'
OUT = {'south': (0, 1), 'north': (0, -1), 'east': (1, 0), 'west': (-1, 0)}
INWARD = {'west': 'east', 'east': 'west', 'north': 'south', 'south': 'north'}


# ====================================================================== 공통 도구
def tt(b, x0, z0, x1, z1, y, h, panel=RED, near=None, core=PLAST, gold=7, cornice=True, faces=None):
    """탈루드-타블레로 한 단. 맨 아래 바깥 테 = 안쪽으로 오르는 계단(비스듬한 탈루드), 그 위 흰 테두리 안 색 판.
    h>=6 : 흰 테 + 한 칸 들어간 색 판(움푹) + 흰 테 + 위 마감, 위 테 밖으로 거꾸로 계단 처마(cornice)
    h 4–5: 색 판이 면과 같은 높이, h 3: 탈루드 + 색 띠 + 마감. 속은 core 로 꽉 채움(B21).
    near(x,z): 계단 자리 옆이면 흰 기둥으로 판을 닫음. faces: 처마·판을 낼 면(기본 네 면)."""
    near = near or (lambda x, z: False)
    faces = faces or ('north', 'south', 'east', 'west')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            d = min(x - x0, x1 - x, z - z0, z1 - z)
            side = 'west' if x == x0 else 'east' if x == x1 else 'north' if z == z0 else 'south' if z == z1 else None
            corner = (x in (x0, x1)) and (z in (z0, z1))
            t = (x - x0) if z in (z0, z1) else (z - z0)
            L = (x1 - x0) if z in (z0, z1) else (z1 - z0)
            post = corner or t % 8 == 0 or t == L or near(x + 1, z) or near(x - 1, z) or near(x, z + 1) or near(x, z - 1)
            for yy in range(y, y + h):
                r = yy - y
                s = core
                if d == 0:
                    if r == 0:
                        s = PLAST if corner else stairs('smooth_sandstone', INWARD[side])
                    elif r == h - 1:
                        s = WHITE
                    elif h >= 6:
                        if r in (1, h - 2) or post:
                            s = WHITE
                        else:                                            # 색 판(면과 같은 높이 — 위에서 본 그림·눈높이 모두 보이게)
                            s = panel
                            if gold and r == h // 2 and t % gold == gold // 2:
                                s = GOLD
                    else:
                        s = WHITE if post else panel
                b.set(x, yy, z, s)
    if cornice and h >= 6:
        yy = y + h - 2
        for x in range(x0, x1 + 1):
            for (z, f) in ((z0 - 1, 'south'), (z1 + 1, 'north')):
                sd = 'north' if z < z0 else 'south'
                if sd in faces and not near(x, z0 if z < z0 else z1) and x not in (x0, x1):
                    b.set(x, yy, z, stairs('smooth_sandstone', f, 'top'))
        for z in range(z0, z1 + 1):
            for (x, f) in ((x0 - 1, 'east'), (x1 + 1, 'west')):
                sd = 'west' if x < x0 else 'east'
                if sd in faces and not near(x0 if x < x0 else x1, z) and z not in (z0, z1):
                    b.set(x, yy, z, stairs('smooth_sandstone', f, 'top'))


def ground(b, x0, z0, x1, z1, mat=PLAST, depth=1):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(-depth, 0):
                if (x, y, z) not in b.b:
                    b.set(x, y, z, mat)


def serpent(b, x, y, z, face='south', size=2):
    """깃털뱀 머리. size 2 = 깃털 목도리(5×5) + 벌린 입(3폭, 송곳니·혀·눈·볏), size 1 = 한 칸 폭 난간 끝 머리.
    (x,y,z) = 목도리 가운데 밑. face 쪽으로 입을 벌림."""
    h = Build('h', 0)
    if size >= 2:
        for u in range(-2, 3):
            for yy in range(0, 5):
                if abs(u) == 2 and yy == 4:
                    continue
                h.set(u, yy, 0, LIME if (u + yy) % 2 else JADE)
        h.set(0, 4, 0, GOLD)
        for v in (1, 2, 3, 4):
            for u in (-1, 0, 1):
                h.set(u, 0, v, JADE)
                h.set(u, 2, v, JADE)
                if v < 4:
                    h.set(u, 3, v, JADE)
        for u in (-1, 0, 1):
            h.set(u, 1, 1, RED)
        for u in (-1, 1):
            h.set(u, 1, 4, stairs('smooth_sandstone', 'south', 'top'))       # 송곳니
        h.set(0, 1, 2, 'red_carpet')                                          # 혀
        h.set(-1, 3, 3, WHITE); h.set(1, 3, 3, WHITE)                         # 눈
        for v in (1, 2):
            h.set(0, 4, v, LIME)                                              # 볏
        h.set(0, 3, 4, stairs('smooth_sandstone', 'south'))                   # 콧등
    else:
        h.set(0, 0, 0, JADE); h.set(0, 0, 1, JADE)
        h.set(0, 1, 0, JADE); h.set(0, 1, 1, stairs('smooth_sandstone', 'south', 'top'))
        h.set(0, 2, 0, LIME); h.set(0, 2, 1, JADE)
    k = {'south': 0, 'west': 1, 'north': 2, 'east': 3}[face]
    paste(b, h, x, y, z, k)


def front_stairs(b, cx, hw, z_start, y_top, alf=1, mat='smooth_sandstone', heads=1, rail=WHITE, clear_to=None):
    """남쪽에서 북쪽으로 오르는 곧은 계단(폭 2hw+1) + 양옆 난간(alfarda, alf 칸 폭) + 난간 끝 뱀 머리.
    단 k: 높이 k, z = z_start - k. 아래는 꽉 채움, 위는 비움."""
    top = clear_to if clear_to is not None else y_top + 6
    for k in range(0, y_top + 1):
        z = z_start - k
        for x in range(cx - hw - alf, cx + hw + alf + 1):
            for yy in range(-1, k):
                b.set(x, yy, z, PLAST)
            inner = abs(x - cx) <= hw
            if inner:
                b.set(x, k, z, stairs(mat, 'north'))
                for yy in range(k + 1, top + 1):
                    b.set(x, yy, z, None)
            else:
                b.set(x, k, z, rail)
                b.set(x, k + 1, z, stairs(mat, 'north'))
                for yy in range(k + 2, top + 1):
                    b.set(x, yy, z, None)
    if heads:
        for sgn in (-1, 1):
            hx = cx + sgn * (hw + (alf + 1) // 2) if alf > 1 else cx + sgn * (hw + 1)
            if heads >= 2:
                serpent(b, hx, 0, z_start + 1, 'south', 2)
            else:
                serpent(b, hx, 0, z_start + 1, 'south', 1)


def thatch(b, x0, z0, x1, z1, y, axis='x', over=1, gable=MUDB, ridge=None):
    """초가 박공지붕(건초 블록 한 칸씩 들여 쌓기) + 박공 벽 + 용마루 통나무. axis='x' 면 용마루가 동서."""
    if axis == 'x':
        c0, c1, a0, a1 = z0 - over, z1 + over, x0 - over, x1 + over
    else:
        c0, c1, a0, a1 = x0 - over, x1 + over, z0 - over, z1 + over
    k = 0
    while c0 + k <= c1 - k:
        lo, hi = c0 + k, c1 - k
        for a in range(a0, a1 + 1):
            for c in ((lo, hi) if lo != hi else (lo,)):
                p = (a, y + k, c) if axis == 'x' else (c, y + k, a)
                b.set(*p, HAY)
            if lo + 1 <= hi - 1:
                for c in range(lo + 1, hi):
                    p = (a, y + k, c) if axis == 'x' else (c, y + k, a)
                    if a in ((x0, x1) if axis == 'x' else (z0, z1)) and (z0 <= c <= z1 if axis == 'x' else x0 <= c <= x1):
                        b.set(*p, gable)
        k += 1
    ytop = y + k - 1
    if hi - lo <= 1:
        pass
    rr = ridge or (DLOG('x') if axis == 'x' else DLOG('z'))
    lo_c = c0 + k - 1
    for a in range(a0, a1 + 1):
        p = (a, ytop + 1, lo_c) if axis == 'x' else (lo_c, ytop + 1, a)
        if c1 - c0 + 1 > 2 and (c1 - c0) % 2 == 0:
            b.set(*p, rr)
    return ytop


def merlons(b, x0, z0, x1, z1, y, col=WHITE, alt=None, step=2):
    """평지붕 둘레 톱니 장식(알메나): step 칸마다 2칸 높이 톱니, 사이는 한 칸."""
    i = 0
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if not (x in (x0, x1) or z in (z0, z1)):
                continue
            t = (x - x0) + (z - z0)
            b.set(x, y, z, col)
            if t % step == 0:
                b.set(x, y + 1, z, alt or col)
            i += 1


def mud_walls(b, x0, z0, x1, z1, y0, h, band_col=RED, plaster=False):
    """흙벽: 맨 아래 다진 진흙, 벽 진흙 벽돌(회반죽이면 미색), 모서리 정글 통나무 기둥, 맨 위 흰 띠(+색 줄)."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if not (x in (x0, x1) or z in (z0, z1)):
                continue
            corner = x in (x0, x1) and z in (z0, z1)
            for yy in range(y0, y0 + h):
                r = yy - y0
                if corner:
                    s = JLOG()
                elif r == 0:
                    s = MUD
                elif r == h - 1:
                    s = WHITE
                elif r == h - 2 and band_col and h >= 4:
                    s = band_col
                else:
                    s = PLAST if plaster else MUDB
                b.set(x, yy, z, s)


def floor_fill(b, x0, z0, x1, z1, y, mat=MUD):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b.set(x, y, z, mat)


def clear_in(b, x0, z0, x1, z1, y0, y1):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(y0, y1 + 1):
                b.set(x, y, z, None)


def put_door(b, x, y, z, face, wood='jungle', lintel=True):
    door(b, x, y, z, face, wood)
    if lintel:
        a = 'x' if face in ('north', 'south') else 'z'
        b.set(x, y + 2, z, JLOG(a))
    dx, dz = OUT[face]
    for yy in (y, y + 1):
        b.set(x + dx, yy, z + dz, None)
        b.set(x - dx, yy, z - dz, None)
    if (x + dx, y - 1, z + dz) not in b.b:
        b.set(x + dx, y - 1, z + dz, MUD)


def place_if_free(b, pts):
    for (x, y, z, s) in pts:
        if (x, y, z) not in b.b and (x, y - 1, z) in b.b:
            b.set(x, y, z, s)


def bed(b, x, y, z, face='north', col='red'):
    """머리 쪽이 face. (x,y,z) = 머리."""
    dx, dz = OUT[face]
    b.set(x, y, z, st(f'{col}_bed', facing=face, occupied=False, part='head'))
    b.set(x - dx, y, z - dz, st(f'{col}_bed', facing=face, occupied=False, part='foot'))


def finish(b):
    """앞 가장자리를 z=0, 동서 가운데를 x=0 으로."""
    xs = [p[0] for p in b.b]
    zmax = max(p[2] for p in b.b)
    ox = (min(xs) + max(xs)) // 2
    b.connect()
    b.shift(-ox, -zmax)
    return b


# ====================================================================== 1. 쌍둥이 신전
def shrine_house(b, cx, z0, z1, hw, y, h, col, gold_dots=False):
    """꼭대기 사당(템플로 마요르 모티브): 흰 벽 + 색 띠 + 위 세로 줄무늬, 넓은 앞 문, 평지붕 위 두 단 + 톱니 볏."""
    x0, x1 = cx - hw, cx + hw
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            b.set(x, y - 1, z, PLAST)
            for yy in range(y, y + h):
                r = yy - y
                if not edge:
                    b.set(x, yy, z, None)
                    continue
                t = (x - x0) if z in (z0, z1) else (z - z0)
                if r == 0:
                    s = PTUF
                elif r == h // 2 - 1:
                    s = col
                elif r >= h // 2:
                    s = col if (t // 2) % 2 else WHITE
                else:
                    s = WHITE
                b.set(x, yy, z, s)
    # 넓은 앞 문(3폭 4높이) + 문틀 정글 통나무 인방 + 문 양옆 비취 기둥
    for x in range(cx - 1, cx + 2):
        for yy in range(y, y + 4):
            b.set(x, yy, z1, None)
        b.set(x, y + 4, z1, JLOG('x'))
    for x in (cx - 2, cx + 2):
        for yy in range(y, y + 4):
            b.set(x, yy, z1, JADE)
    yr = y + h
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b.set(x, yr, z, PLAST)
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            b.set(x, yr + 1, z, col if (x in (x0 + 1, x1 - 1) or z in (z0 + 1, z1 - 1)) else WHITE)
    for x in range(x0 + 2, x1 - 1):
        for z in range(z0 + 2, z1 - 1):
            b.set(x, yr + 2, z, WHITE)
    for x in range(x0 + 2, x1 - 1):                                       # 톱니 볏(앞뒤)
        for z in (z0 + 2, z1 - 2):
            if (x - x0) % 2 == 0:
                b.set(x, yr + 3, z, col)
                b.set(x, yr + 4, z, GOLD if (gold_dots and (x - cx) % 4 == 0) else WHITE)
    for z in range(z0 + 3, z1 - 2):
        for x in (x0 + 2, x1 - 2):
            if (z - z0) % 2 == 1:
                b.set(x, yr + 3, z, col)
    # 안: 뒤 벽 앞 단(제단) + 그림 벽(색 판) + 장식 항아리·초 (잔혹한 요소 없음)
    for x in range(cx - 2, cx + 3):
        b.set(x, y, z0 + 1, PTUF)
        b.set(x, y + 1, z0 + 1, slab('polished_tuff'))
    b.set(cx, y + 2, z0 + 1, 'decorated_pot[cracked=false,facing=south,waterlogged=false]')
    for x in (cx - 2, cx + 2):
        b.set(x, y + 2, z0 + 1, st('candle', candles=3, lit=True, waterlogged=False))
    for x in range(cx - 3, cx + 4):
        for yy in (y + 2, y + 3):
            b.set(x, yy, z0, col if (x + yy) % 2 else GOLD if x == cx and yy == y + 3 else WHITE)


def twin_temple(seed=101):
    b = Build('쌍둥이 신전', seed)
    X0, X1, ZN, ZS = -40, 40, -69, -1
    T, H = 5, 6
    SC = (-12, 12)
    SW, ALF = 4, 3
    TOP = T * H - 1                                                           # 꼭대기 단 윗면 y=29, 발 칸 30

    def chan(x, z):
        return any(abs(x - c) <= SW + ALF for c in SC) and z >= -TOP

    for t in range(T):
        x0, x1 = X0 + 4 * t, X1 - 4 * t
        z0, z1 = ZN + 4 * t, ZS - 6 * t
        tt(b, x0, z0, x1, z1, H * t, H, RED if t % 2 == 0 else BLUE, near=chan, gold=8)
    ground(b, X0 - 1, ZN - 1, X1 + 1, 1)
    for c in SC:                                                             # 쌍둥이 계단(폭 9, 난간 3)
        front_stairs(b, c, SW, 0, TOP, alf=ALF, heads=2, clear_to=TOP + 3)
        for x in list(range(c - SW - ALF, c - SW)) + list(range(c + SW + 1, c + SW + ALF + 1)):   # 난간 꼭대기 네모 받침(다도)
            for z in (-TOP, -TOP - 1):
                for yy in range(TOP - 1, TOP + 3):
                    b.set(x, yy, z, RED if yy == TOP + 1 else WHITE)
            b.set(x, TOP + 3, -TOP, WHITE)
    tx0, tx1, tz0, tz1 = X0 + 16, X1 - 16, ZN + 16, ZS - 24                  # 꼭대기 마당 x -24..24, z -53..-25
    for (cx, col, gd) in ((-12, BLUE, False), (12, RED, True)):              # 왼쪽 비의 신(파랑·흰), 오른쪽 해의 신(빨강·흰)
        shrine_house(b, cx, tz0 + 3, tz0 + 14, 7, TOP + 1, 8, col, gd)
        for dx in (-4, 4):                                                   # 사당 앞 화로 둘
            b.set(cx + dx, TOP + 1, tz0 + 17, CAMP)
    for x in range(tx0 + 1, tx1):                                            # 꼭대기 마당 둘레 낮은 담(바깥 쪽만, 계단 자리 비움)
        for z in (tz0,):
            b.set(x, TOP + 1, z, WHITE)
    for z in range(tz0, tz1 + 1):
        for x in (tx0, tx1):
            b.set(x, TOP + 1, z, WHITE if z % 2 else RED)
    for x in range(-4, 5):                                                   # 두 계단 사이 가운데 등줄기 위 작은 단
        for z in range(tz1 - 3, tz1 + 1):
            b.set(x, TOP + 1, z, PLAST)
    b.set(0, TOP + 2, tz1 - 2, 'decorated_pot[cracked=false,facing=south,waterlogged=false]')
    for (x, z) in ((X0 - 1, 1), (X1 + 1, 1)):                                # 기단 앞 모서리 뱀 머리(밖을 봄)
        pass
    serpent(b, X0 + 6, 0, ZS + 1, 'south', 2)
    serpent(b, X1 - 6, 0, ZS + 1, 'south', 2)
    return finish(b)


# ====================================================================== 2. 바람신 원형 신전
def serpent_door(b, cx, cz, y, face, r):
    """원형 사당 벽(반지름 r)의 face 쪽에 뱀이 벌린 입 모양 문: 3폭 3높이 구멍 + 바깥 턱·송곳니·눈·볏 + 바닥 붉은 혀."""
    dx, dz = OUT[face]
    sx, sz = abs(dz), abs(dx)
    wx, wz = cx + dx * r, cz + dz * r
    ox, oz = wx + dx, wz + dz
    for k in (-1, 0, 1):
        for yy in (y, y + 1, y + 2):
            b.set(wx + sx * k, yy, wz + sz * k, None)
            b.set(wx - dx + sx * k, yy, wz - dz + sz * k, None)
    for k in (-2, 2):
        for yy in range(y, y + 4):
            b.set(ox + sx * k, yy, oz + sz * k, JADE)
    for k in (-2, -1, 0, 1, 2):
        b.set(ox + sx * k, y + 3, oz + sz * k, JADE)
        b.set(ox + sx * k, y + 4, oz + sz * k, LIME if abs(k) != 1 else WHITE)
        b.set(ox + sx * k, y - 1, oz + sz * k, RED)
        b.set(wx + sx * k, y - 1, wz + sz * k, RED)
    b.set(ox, y + 5, oz, LIME)
    b.set(ox - sx, y + 5, oz - sz, JADE); b.set(ox + sx, y + 5, oz + sz, JADE)
    for k in (-1, 1):
        b.set(ox + sx * k, y + 2, oz + sz * k, st('pointed_dripstone', thickness='tip', vertical_direction='down', waterlogged=False))


def wind_temple(seed=102):
    b = Build('바람신 원형 신전', seed)
    sk = lambda x, z: -3 <= x <= 3 and z >= -6                               # noqa: E731
    tt(b, -12, -24, 12, 0, 0, 4, RED, near=sk)
    tt(b, -9, -21, 9, -3, 4, 3, BLUE, near=sk)
    ground(b, -13, -25, 13, 4)
    cx, cz = 0, -12
    for (x, z) in disk(cx, cz, 8):                                           # 둥근 단(높이 2: y7 흰 테, y7 윗면)
        b.set(x, 7, z, PLAST)
    for (x, z) in ring(cx, cz, 8):
        b.set(x, 7, z, WHITE)
    for (x, z) in ring(cx, cz, 9):
        if (x, 6, z) in b.b and (x, 7, z) not in b.b:
            pass
    front_stairs(b, 0, 2, 3, 7, alf=1, heads=1, clear_to=9)                  # 남쪽 계단 → 둥근 단
    y = 8
    R = 5
    for yy in range(y, y + 9):                                               # 둥근 사당 벽 + 몸을 감는 뱀 띠(나선)
        for (x, z) in ring(cx, cz, R):
            a = (math.atan2(z - cz, x - cx) + math.pi) / (2 * math.pi)
            ph = ((yy - y) / 9.0 - a) % 1.0
            if yy == y:
                s = RED
            elif yy == y + 8:
                s = WHITE
            elif ph < 0.09:
                s = JADE
            elif ph < 0.12:
                s = LIME
            else:
                s = WHITE
            b.set(x, yy, z, s)
        for (x, z) in disk(cx, cz, R - 1):
            b.set(x, yy, z, None)
    for (x, z) in disk(cx, cz, R - 1):
        b.set(x, y - 1, z, PLAST)
    serpent_door(b, cx, cz, y, 'south', R)
    serpent_door(b, cx, cz, y, 'east', R)                                    # 해 뜨는 쪽(동) 문 장식
    yr = y + 9                                                               # 사당 천장 + 원뿔 초가 지붕(층마다 테 = 똬리 튼 뱀)
    for (x, z) in disk(cx, cz, R):
        b.set(x, yr, z, PLAST)
    for k, r in enumerate((7, 6, 6, 5, 5, 4, 3, 3, 2, 1, 0)):
        pts = [(cx, cz)] if r == 0 else list(disk(cx, cz, r))
        for (x, z) in pts:
            b.set(x, yr + 1 + k, z, HAY if k % 3 else 'dripstone_block')
    b.set(cx, yr + 12, cz, GOLD)
    # 안: 가운데 바람 제단(둥근 단 + 깃털 장식 항아리), 벽 앞 초
    b.set(cx, y, cz, PTUF); b.set(cx, y + 1, cz, 'decorated_pot[cracked=false,facing=south,waterlogged=false]')
    for (x, z) in ((cx - 1, cz), (cx + 1, cz), (cx, cz - 1)):
        b.set(x, y, z, slab('polished_tuff'))
    for (x, z) in ((cx - 3, cz - 2), (cx + 3, cz - 2), (cx - 2, cz - 3), (cx + 2, cz - 3)):
        b.set(x, y, z, st('candle', candles=2, lit=True, waterlogged=False))
    return finish(b)


# ====================================================================== 3. 대시장
def market(seed=103):
    """틀라텔롤코 대시장 모티브: 기둥 회랑(깊이 4)으로 둘러싼 네모 광장 + 가운데 판매 단. 증축 규칙이 마디를 이어 붙임."""
    b = Build('대시장', seed)
    X0, X1, Z0, Z1 = -13, 13, -29, 0
    ground(b, X0, Z0, X1, Z1, PLAST)
    for x in range(X0, X1 + 1):                                              # 회랑 바닥 = 붉은 칠 줄
        for z in range(Z0, Z1 + 1):
            inner = X0 + 4 < x < X1 - 4 and Z0 + 4 < z < Z1 - 4
            b.set(x, -1, z, PLAST if inner else (RED if (x + z) % 7 == 0 else PLAST))
    # 뒤(북) 벽: 막힌 흙벽(가게 뒤), 나머지 바깥 줄 = 기둥
    for x in range(X0, X1 + 1):
        for yy in range(0, 5):
            b.set(x, yy, Z0, MUDB if yy not in (0, 4) else (MUD if yy == 0 else WHITE))
    for (x0, z0, x1, z1) in ((X0, Z0, X1, Z1), (X0 + 4, Z0 + 4, X1 - 4, Z1 - 4)):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if not (x in (x0, x1) or z in (z0, z1)):
                    continue
                t = (x - x0) if z in (z0, z1) else (z - z0)
                if t % 3 == 0 or (x in (x0, x1) and z in (z0, z1)):
                    for yy in range(0, 5):
                        b.set(x, yy, z, PTUF if yy == 0 else (WHITE if yy == 4 else PLAST if yy % 2 else RED))
    for x in range(X0, X1 + 1):                                              # 회랑 평지붕 + 둘레 톱니
        for z in range(Z0, Z1 + 1):
            inner = X0 + 4 < x < X1 - 4 and Z0 + 4 < z < Z1 - 4
            if not inner:
                b.set(x, 5, z, PLAST)
    merlons(b, X0, Z0, X1, Z1, 6, WHITE, RED, step=3)
    for x in range(X0 + 4, X1 - 3):
        for z in (Z0 + 4, Z1 - 4):
            b.set(x, 6, z, BLUE if x % 2 else WHITE)
    for z in range(Z0 + 4, Z1 - 3):
        for x in (X0 + 4, X1 - 4):
            b.set(x, 6, z, BLUE if z % 2 else WHITE)
    for x in (-1, 0, 1):                                                     # 정문(남): 바깥 줄 가운데 높은 문틀
        for yy in range(0, 5):
            b.set(x, yy, Z1, None)
    for x in (-2, 2):
        for yy in range(0, 7):
            b.set(x, yy, Z1, PTUF if yy == 0 else JADE if yy in (5, 6) else WHITE)
    for x in range(-2, 3):
        b.set(x, 7, Z1, WHITE); b.set(x, 8, Z1, GOLD if x == 0 else RED)
    # 가운데 판매 단(탈루드-타블레로 2단) + 그늘막
    tt(b, -6, -20, 6, -10, 0, 3, RED)
    for (zs, sg, f) in ((-8, -1, 'north'), (-22, 1, 'south')):              # 단 위로 오르는 계단(남·북, 단 높이 3: 발 칸 3)
        for k in range(3):
            z = zs + sg * k
            for xx in (-1, 0, 1):
                for yy in range(-1, k):
                    b.set(xx, yy, z, PLAST)
                b.set(xx, k, z, stairs('smooth_sandstone', f))
                for yy in range(k + 1, 6):
                    b.set(xx, yy, z, None)
    for (x, z) in ((-5, -19), (5, -19), (-5, -11), (5, -11)):                # 그늘막 기둥 + 흰 천 지붕
        for yy in range(3, 6):
            b.set(x, yy, z, FENCE)
    for x in range(-5, 6):
        for z in range(-19, -10):
            b.set(x, 6, z, 'white_wool' if (x + z) % 2 else 'yellow_wool' if abs(x) == 5 or z in (-19, -11) else 'white_wool')
    goods = ['barrel[facing=up,open=true]', 'decorated_pot[cracked=false,facing=south,waterlogged=false]', HAY,
             'composter[level=7]', 'pumpkin', 'melon', 'barrel[facing=up,open=false]', 'brown_wool']
    for i, x in enumerate(range(-4, 5, 2)):
        b.set(x, 3, -17, goods[i % len(goods)])
        b.set(x, 3, -13, goods[(i + 3) % len(goods)])
    for x in range(-4, 5):
        b.set(x, 3, -15, 'yellow_carpet' if x % 2 else 'red_carpet')
    # 회랑 가게 칸(뒤 벽 앞): 칸막이 울타리 + 물건
    for x in range(X0 + 1, X1):
        z = Z0 + 1
        k = (x - X0) % 5
        if k == 0:
            b.set(x, 0, z, FENCE); b.set(x, 0, z + 1, FENCE)
        else:
            b.set(x, 0, z, goods[(x * 3) % len(goods)])
    for z in range(Z0 + 6, Z1 - 5, 5):                                       # 동서 회랑 깔개·바구니
        for x in (X0 + 2, X1 - 2):
            b.set(x, 0, z, 'barrel[facing=up,open=true]')
            b.set(x, 0, z + 1, 'lime_carpet')
    return finish(b)


# ====================================================================== 4–8. 특수 건축물(상점·요리·대장간·연금술)
def adobe_room(b, x0, z0, x1, z1, h=4, roof='thatch', axis='x', door_x=None, door_face='south', band=RED, plaster=False):
    """흙벽돌 방 하나: 바닥 다진 진흙, 벽, 정글 문(인방), 지붕(초가 박공 또는 평지붕+톱니). 반환: 지붕 꼭대기 y."""
    floor_fill(b, x0, z0, x1, z1, -1, MUD)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b.set(x, -2, z, 'dirt')
    mud_walls(b, x0, z0, x1, z1, 0, h, band, plaster)
    clear_in(b, x0 + 1, z0 + 1, x1 - 1, z1 - 1, 0, h - 1)
    if door_face == 'south':
        put_door(b, door_x if door_x is not None else (x0 + x1) // 2, 0, z1, 'south')
    if roof == 'thatch':
        top = thatch(b, x0, z0, x1, z1, h, axis)
        if axis == 'x':                                                      # 지붕 밑 들보(정글 통나무)
            for x in range(x0 + 1, x1):
                b.set(x, h - 1, (z0 + z1) // 2, None) if False else None
        return top
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b.set(x, h, z, PLAST)
    merlons(b, x0, z0, x1, z1, h + 1, WHITE, band or WHITE, step=2)
    return h + 2


def awning(b, x0, x1, z0, z1, y):
    """앞 그늘막: 정글 울타리 기둥 + 정글 반블록 지붕."""
    for x in (x0, x1):
        for yy in range(0, y):
            b.set(x, yy, z1, FENCE)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b.set(x, y, z, slab('jungle', 'bottom'))
    for x in range(x0, x1 + 1):
        b.set(x, y, z1, JLOG('x'))


def shop_obsidian(seed=104):
    b = Build('흑요석 공예 가게', seed)
    adobe_room(b, -4, -11, 4, -3, 4, 'thatch', 'x')
    awning(b, -4, 4, -2, 0, 3)
    for x in range(-4, 5):
        for z in range(-2, 1):
            b.set(x, -1, z, MUD)
    for x in (-3, -2, 2, 3):                                                # 앞 진열대: 정글 반블록 위 흑요석 칼·거울
        b.set(x, 0, -1, slab('jungle', 'top'))
        b.set(x, 1, -1, 'obsidian' if x % 2 else 'crying_obsidian')
    for x in (-3, -2, -1, 1, 2, 3):                                         # 안: 뒤 벽 선반(흑요석 거울) + 작업대
        b.set(x, 0, -10, JPL)
        b.set(x, 1, -10, 'obsidian' if x % 2 else slab('polished_blackstone'))
    for z in (-8, -7):
        b.set(-3, 0, z, 'stonecutter[facing=east]' if z == -8 else 'grindstone[face=floor,facing=east]')
        b.set(3, 0, z, st('chest', facing='west', type='single', waterlogged=False) if z == -8 else 'barrel[facing=up,open=false]')
    for (x, y, z) in ((-4, 2, -7), (4, 2, -7)):                              # 벽에 건 흑요석 거울
        b.set(x, y, z, 'obsidian')
    return finish(b)


def shop_cacao(seed=105):
    b = Build('카카오 가게', seed)
    adobe_room(b, -4, -11, 4, -3, 4, 'thatch', 'x', band=BLUE)
    awning(b, -4, 4, -2, 0, 3)
    for x in range(-4, 5):
        for z in range(-2, 1):
            b.set(x, -1, z, MUD)
    for (x, s) in ((-3, 'barrel[facing=up,open=true]'), (-2, 'composter[level=7]'), (2, 'composter[level=4]'), (3, 'barrel[facing=up,open=true]')):
        b.set(x, 0, -1, s)                                                  # 앞 바구니(통·퇴비통 = 엮은 바구니)
    for x in range(-3, 4):                                                   # 안: 자루(갈색 양털)·항아리·통
        b.set(x, 0, -10, 'brown_wool' if x % 2 else 'barrel[facing=up,open=false]')
    for x in (-3, -1, 1, 3):
        b.set(x, 1, -10, 'brown_wool' if x in (-3, 3) else 'decorated_pot[cracked=false,facing=south,waterlogged=false]')
    for z in (-8, -7):
        b.set(-3, 0, z, 'brown_wool')
        b.set(3, 0, z, 'decorated_pot[cracked=false,facing=west,waterlogged=false]')
    b.set(-3, 0, -6, 'grindstone[face=floor,facing=east]')                   # 카카오 가는 맷돌
    for (x, z) in ((-5, -1), (5, -1)):                                       # 그늘막 옆 카카오 나무 기둥 + 열매
        for yy in range(0, 3):
            b.set(x, yy, z, JLOG())
        b.set(x, -1, z, MUD)
    b.set(-6, 1, -1, 'cocoa[age=2,facing=east]')
    b.set(6, 1, -1, 'cocoa[age=2,facing=west]')
    b.set(-5, 1, 0, 'cocoa[age=1,facing=north]')
    b.set(5, 1, 0, 'cocoa[age=2,facing=north]')
    return finish(b)


def kitchen(seed=106):
    b = Build('옥수수 부엌', seed)
    adobe_room(b, -5, -13, 5, -2, 4, 'thatch', 'x', band='orange_terracotta')
    for x in range(-5, 6):
        for z in range(-1, 1):
            b.set(x, -1, z, MUD)
    for (hx, hz) in ((-2, -8), (2, -8)):                                     # 둥근 화덕(흙 돌 셋 + 불) + 위 코말(평판)
        b.set(hx, 0, hz, CAMP)
        for (dx, dz) in ((-1, 0), (1, 0), (0, -1)):
            b.set(hx + dx, 0, hz + dz, MUDB)
        b.set(hx, 1, hz, slab('smooth_stone', 'bottom'))
        top = max(y for (x, y, z) in b.b if x == hx and z == hz - 1)
        chimney(b, hx, hz - 1, 1, top + 1, MUDB)                             # 화덕 뒤 흙 굴뚝 → 초가 위로(요리: 여러 개 허용)
    for x in (-4, -3):                                                       # 맷돌(메타테) 둘
        b.set(x, 0, -11, 'grindstone[face=floor,facing=south]')
    b.set(4, 0, -12, 'smoker[facing=west,lit=false]')
    for x in (3, 4):
        b.set(x, 0, -11, HAY)                                                # 옥수수 단
    b.set(4, 1, -11, HAY)
    for z in (-6, -5):                                                       # 물 항아리·통
        b.set(-4, 0, z, 'decorated_pot[cracked=false,facing=east,waterlogged=false]')
        b.set(4, 0, z, 'water_cauldron[level=3]' if z == -6 else 'barrel[facing=up,open=false]')
    for x in (-1, 0, 1):                                                     # 가운데 낮은 상(정글 반블록)
        b.set(x, 0, -5, slab('jungle', 'top'))
    return finish(b)


def smithy(seed=107):
    b = Build('구리·흑요석 공방', seed)
    floor_fill(b, -5, -13, 5, -2, -1, PTUF)
    for x in range(-5, 6):
        for z in range(-13, -1):
            b.set(x, -2, z, 'dirt')
    for x in range(-5, 6):                                                   # 벽: 아래 응회암 벽돌 2줄, 위 흙벽돌, 흰 띠
        for z in range(-13, -1):
            if not (x in (-5, 5) or z in (-13, -2)):
                continue
            for yy in range(0, 5):
                corner = x in (-5, 5) and z in (-13, -2)
                b.set(x, yy, z, PTUF if corner else TUFB if yy < 2 else (WHITE if yy == 4 else 'copper_block' if yy == 3 and (x + z) % 4 == 0 else MUDB))
    clear_in(b, -4, -12, 4, -3, 0, 4)
    put_door(b, 0, 0, -2, 'south')
    for x in range(-5, 6):
        for z in range(-13, -1):
            b.set(x, 5, z, PLAST)
    merlons(b, -5, -13, 5, -2, 6, WHITE, 'cut_copper', step=2)
    forge(b, -2, 0, -10, mat=TUFB)
    chimney(b, -2, -11, 1, 7, TUFB)                                          # 대장간: 굴뚝 여러 개 허용
    b.set(3, 0, -11, 'blast_furnace[facing=south,lit=false]')
    chimney(b, 3, -12, 1, 7, TUFB)
    b.set(1, 0, -7, 'anvil[facing=east]')
    b.set(3, 0, -8, 'smithing_table')
    b.set(3, 0, -7, 'grindstone[face=floor,facing=west]')
    b.set(-4, 0, -6, 'water_cauldron[level=3]')
    for z in (-5, -4):                                                       # 구리 덩이·흑요석 쌓기
        b.set(4, 0, z, 'cut_copper' if z == -5 else 'obsidian')
        b.set(-4, 0, z, st('chest', facing='east', type='single', waterlogged=False) if z == -5 else 'exposed_copper')
    return finish(b)


def alchemy(seed=108):
    b = Build('약초 치료사 집', seed)
    adobe_room(b, -4, -11, 4, -2, 4, 'thatch', 'x', band=JADE)
    for x in range(-4, 5):
        for z in range(-1, 1):
            b.set(x, -1, z, 'grass_block[snowy=false]')
    for x in range(-3, 4):                                                   # 지붕 밑 약초 걸이 들보 + 매단 뿌리
        b.set(x, 3, -7, JLOG('x'))
        if x % 2:
            b.set(x, 2, -7, 'hanging_roots[waterlogged=false]')
    for x in (-3, -2, -1):                                                   # 약 탁자
        b.set(x, 0, -10, slab('jungle', 'top'))
    b.set(-3, 1, -10, 'brewing_stand[has_bottle_0=true,has_bottle_1=false,has_bottle_2=true]')
    b.set(-1, 1, -10, 'flower_pot')
    b.set(2, 0, -10, 'water_cauldron[level=2]')
    b.set(3, 0, -10, 'decorated_pot[cracked=false,facing=south,waterlogged=false]')
    for (x, z, s) in ((-3, -5, 'potted_azure_bluet'), (3, -5, 'potted_red_tulip'), (3, -4, 'potted_fern'), (-3, -4, 'potted_cornflower')):
        b.set(x, 0, z, s)
    bed(b, 3, 0, -8, 'north', 'white')
    for (x, s) in ((-4, 'poppy'), (-3, 'azure_bluet'), (-2, 'allium'), (2, 'cornflower'), (3, 'oxeye_daisy'), (4, 'dandelion')):
        b.set(x, 0, 0, s)                                                    # 앞 약초밭
    return finish(b)


# ====================================================================== 9. 귀족 저택
def palace(seed=109):
    b = Build('귀족 저택', seed)
    X0, X1, Z0, Z1 = -17, 17, -29, 0
    sk = lambda x, z: -2 <= x <= 2 and z >= -1                               # noqa: E731
    tt(b, X0, Z0, X1, Z1, 0, 2, RED, near=sk)
    ground(b, X0, Z0, X1, Z1)
    for xx in range(-2, 3):
        b.set(xx, 0, 1, stairs('smooth_sandstone', 'north'))
        b.set(xx, 1, 0, stairs('smooth_sandstone', 'north'))
        b.set(xx, -1, 1, PLAST)
    Y = 2
    ox0, ox1, oz0, oz1 = -16, 16, -28, -1
    cx0, cx1, cz0, cz1 = -8, 8, -20, -9                                      # 안뜰
    for x in range(ox0, ox1 + 1):
        for z in range(oz0, oz1 + 1):
            court = cx0 < x < cx1 and cz0 < z < cz1
            b.set(x, Y - 1, z, PLAST if not court else 'grass_block[snowy=false]' if (x + z) % 3 else PLAST)
            outer = x in (ox0, ox1) or z in (oz0, oz1)
            courtw = (x in (cx0, cx1) and cz0 <= z <= cz1) or (z in (cz0, cz1) and cx0 <= x <= cx1)
            part = (z < cz0 and x in (-6, 6)) or (z > cz1 and x in (-3, 3)) or ((x < cx0 or x > cx1) and z in (cz0, cz1))
            for yy in range(Y, Y + 5):
                r = yy - Y
                if outer or courtw or part:
                    s = WHITE if r == 4 else RED if r == 3 and (outer or courtw) else PTUF if r == 0 and outer else PLAST
                    b.set(x, yy, z, s)
                else:
                    b.set(x, yy, z, None)
            if not court:
                b.set(x, Y + 5, z, PLAST)
    merlons(b, ox0, oz0, ox1, oz1, Y + 6, WHITE, RED, step=2)
    for x in range(cx0, cx1 + 1):
        for z in (cz0, cz1):
            b.set(x, Y + 6, z, BLUE if x % 2 else WHITE)
    for z in range(cz0, cz1 + 1):
        for x in (cx0, cx1):
            b.set(x, Y + 6, z, BLUE if z % 2 else WHITE)
    for x in range(-2, 3):                                                   # 남쪽 들어가는 홀(문 없는 넓은 입구) + 안뜰 쪽 입구
        for yy in range(Y, Y + 3):
            b.set(x, yy, oz1, None) if abs(x) <= 1 else None
            b.set(x, yy, cz1, None) if abs(x) <= 1 else None
    for x in (-2, 2):
        for yy in range(Y, Y + 4):
            b.set(x, yy, 0, PTUF if yy == Y else JADE if yy == Y + 3 else WHITE)
    for (x, z, f) in ((0, cz0, 'north'), (-7, cz0, 'north'), (7, cz0, 'north'), (cx0, -15, 'west'), (cx1, -15, 'east'),
                      (-5, cz1, 'south'), (5, cz1, 'south')):
        put_door(b, x, Y, z, {'north': 'south', 'south': 'north', 'west': 'east', 'east': 'west'}[f] if False else
                 ('north' if f == 'north' else 'south' if f == 'south' else 'west' if f == 'west' else 'east'), lintel=True)
    for x in range(-2, 3):                                                   # 안뜰 연못(가운데) + 흰 테
        for z in range(-16, -12):
            b.set(x, Y - 1, z, WATER if abs(x) <= 1 and -15 <= z <= -14 else WHITE)
    for x in range(-1, 2):
        for z in range(-15, -13):
            b.set(x, Y - 2, z, WHITE)
    for (x, z, s) in ((-6, -18, 'flowering_azalea'), (6, -18, 'azalea'), (-6, -11, 'azalea'), (6, -11, 'flowering_azalea'),
                      (-4, -18, 'poppy'), (4, -18, 'cornflower'), (-4, -11, 'allium'), (4, -11, 'dandelion')):
        b.set(x, Y - 1, z, 'grass_block[snowy=false]')
        b.set(x, Y, z, s)
    # 북쪽 가운데 높은 접견실(지붕이 둘레보다 2칸 높고 톱니 볏) + 남쪽 문루(입구 위 한 단 높은 지붕) — 넓고 낮은 판처럼 보이지 않게(B16)
    for (hx0, hz0, hx1, hz1, top, col) in ((-6, -28, 6, cz0, Y + 7, BLUE), (-3, -8, 3, -1, Y + 6, RED)):
        for x in range(hx0, hx1 + 1):
            for z in range(hz0, hz1 + 1):
                edge = x in (hx0, hx1) or z in (hz0, hz1)
                for yy in range(Y + 5, top + 1):
                    if edge:
                        b.set(x, yy, z, col if yy == top - 1 else WHITE)
                    elif top == Y + 7:
                        b.set(x, yy, z, None)                                 # 접견실은 천장까지 트인 높은 방
                    else:
                        b.set(x, yy, z, PLAST)
                b.set(x, top + 1, z, PLAST)
        merlons(b, hx0, hz0, hx1, hz1, top + 2, WHITE, col, step=2)
        b.set((hx0 + hx1) // 2, top + 3, hz1, GOLD)
    # 방 살림
    for (x, z) in ((-13, -26), (13, -26)):
        bed(b, x, Y, z, 'north', 'red' if x < 0 else 'blue')
    place_if_free(b, [(-15, Y, -27, st('chest', facing='south', type='single', waterlogged=False)), (15, Y, -27, 'loom[facing=south]'),
                      (-3, Y, -27, 'bookshelf'), (-2, Y, -27, 'lectern[facing=south,has_book=false,powered=false]'), (2, Y, -27, 'bookshelf'),
                      (3, Y, -27, 'cartography_table'), (-14, Y, -14, 'barrel[facing=up,open=false]'), (14, Y, -14, 'barrel[facing=up,open=false]'),
                      (-15, Y, -12, 'decorated_pot[cracked=false,facing=east,waterlogged=false]'),
                      (15, Y, -12, 'decorated_pot[cracked=false,facing=west,waterlogged=false]'),
                      (-14, Y, -3, 'crafting_table'), (14, Y, -3, 'smoker[facing=west,lit=false]'), (-12, Y, -3, 'loom[facing=south]'),
                      (12, Y, -3, 'barrel[facing=up,open=false]')])
    bed(b, -14, Y, -17, 'north', 'white'); bed(b, 14, Y, -17, 'north', 'white')
    return finish(b)


# ====================================================================== 10. 학당(칼메칵)
def calmecac(seed=110):
    b = Build('학당 칼메칵', seed)
    sk = lambda x, z: -3 <= x <= 3 and z >= -2                               # noqa: E731
    tt(b, -13, -19, 13, 0, 0, 3, BLUE, near=sk)
    ground(b, -13, -19, 13, 2)
    for k in range(3):
        for xx in range(-2, 3):
            for yy in range(-1, k):
                b.set(xx, yy, 2 - k, PLAST)
            b.set(xx, k, 2 - k, stairs('smooth_sandstone', 'north'))
            for yy in range(k + 1, 3):
                b.set(xx, yy, 2 - k, None)
        b.set(-3, k, 2 - k, WHITE); b.set(3, k, 2 - k, WHITE)
    Y = 3
    x0, x1, z0, z1 = -11, 11, -16, -6
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1) or x == 0
            for yy in range(Y, Y + 6):
                r = yy - Y
                b.set(x, yy, z, (PTUF if r == 0 else WHITE if r == 5 else RED if r == 4 else PLAST) if edge else None)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 4):
            b.set(x, Y + 6, z, PLAST)
    merlons(b, x0, z0, x1, z1 + 3, Y + 7, WHITE, RED, step=2)
    for x in range(x0, x1 + 1, 3):                                           # 앞 회랑 기둥
        for yy in range(Y, Y + 6):
            b.set(x, yy, z1 + 3, PTUF if yy == Y else WHITE if yy == Y + 5 else PLAST)
    for x in (x0, x1):
        for yy in range(Y, Y + 6):
            b.set(x, yy, z1 + 3, PTUF if yy == Y else PLAST)
    put_door(b, -6, Y, z1, 'south')
    put_door(b, 6, Y, z1, 'south')
    # 서쪽 방 = 글방(책장·독서대·지도대), 동쪽 방 = 숙소(침대·상자)
    for x in range(-10, -1):
        b.set(x, Y, z0 + 1, 'bookshelf' if x % 3 else 'chiseled_bookshelf[facing=south,slot_0_occupied=false,slot_1_occupied=false,slot_2_occupied=false,slot_3_occupied=false,slot_4_occupied=false,slot_5_occupied=false]')
    for x in (-8, -4):
        b.set(x, Y, -11, 'lectern[facing=south,has_book=false,powered=false]')
    b.set(-10, Y, -9, 'cartography_table')
    for x in (2, 4, 8, 10):
        bed(b, x, Y, z0 + 2, 'north', 'white')
    for x in (3, 9):
        b.set(x, Y, z0 + 1, st('chest', facing='south', type='single', waterlogged=False))
    return finish(b)


# ====================================================================== 11. 젊은이 집(텔포치칼리)
def telpochcalli(seed=111):
    b = Build('젊은이 집 텔포치칼리', seed)
    adobe_room(b, -10, -13, 10, -1, 6, 'flat', band=RED)
    for x in range(-10, 11):
        b.set(x, -1, 0, MUD)
    for (x, z) in ((-8, -11), (-6, -11), (6, -11), (8, -11)):                 # 북 벽 앞 훈련 과녁·짚단
        b.set(x, 0, z, HAY)
        b.set(x, 1, z, 'target')
    for x in (-2, 0, 2):                                                     # 큰 북(소리 블록) 셋
        b.set(x, 0, -11, 'note_block[instrument=basedrum,note=0,powered=false]')
    for z in range(-9, -3, 2):                                               # 긴 의자(정글 계단)
        b.set(-9, 0, z, stairs('jungle', 'west'))
        b.set(9, 0, z, stairs('jungle', 'east'))
    for x in (-5, 5):
        b.set(x, 0, -12, 'barrel[facing=up,open=false]')
    return finish(b)


# ====================================================================== 12. 구기장
def ballcourt(seed=112):
    b = Build('구기장', seed)
    X = 15
    for x in range(-X, X + 1):
        for z in range(-44, 1):
            inI = (abs(x) <= 4 and -36 <= z <= -8) or (abs(x) <= X - 1 and (-43 <= z <= -37 or -7 <= z <= -1))
            b.set(x, -1, z, PLAST if inI else MUD)
            b.set(x, -2, z, 'dirt')
    for z in (-22,):                                                          # 가운데 줄 + 표식 돌
        for x in range(-4, 5):
            b.set(x, -1, z, RED)
    for (x, z) in ((0, -22), (0, -14), (0, -30)):
        b.set(x, -1, z, 'chiseled_tuff')
    for sd in (-1, 1):                                                        # 옆 구조: 비스듬한 벤치 3단 + 수직 벽 + 위 관람 마루
        for z in range(-36, -7):
            for k in range(3):
                x = sd * (5 + k)
                for yy in range(0, k):
                    b.set(x, yy, z, PLAST)
                b.set(x, k, z, stairs('smooth_sandstone', 'east' if sd < 0 else 'west'))
            for xx in range(8, X + 1):
                x = sd * xx
                for yy in range(0, 7):
                    if xx == 8 and 3 <= yy <= 5:
                        s = RED if yy == 4 else WHITE
                    elif yy == 6:
                        s = WHITE if xx in (8, X) else PLAST
                    elif xx == X:
                        s = PTUF if yy == 0 else (BLUE if 2 <= yy <= 4 else WHITE)
                    else:
                        s = PLAST
                    b.set(x, yy, z, s)
            b.set(sd * X, 7, z, WHITE if z % 2 else slab('smooth_sandstone'))
        x = sd * 7                                                            # 돌 고리(벽 가운데, 3×3 테)
        for (yy, zz) in ((3, -23), (3, -22), (3, -21), (5, -23), (5, -22), (5, -21), (4, -23), (4, -21)):
            b.set(x, yy, zz, PTUF)
        b.set(x, 2, -22, stairs('smooth_sandstone', 'east' if sd < 0 else 'west'))
        for k in range(6):                                                    # 관람 마루로 오르는 계단(남쪽 끝 바깥, 북으로 오름)
            xx = sd * 11
            for xw in (xx, xx + sd):
                for yy in range(0, k):
                    b.set(xw, yy, -1 - k, PLAST)
                b.set(xw, k, -1 - k, stairs('smooth_sandstone', 'north'))
        for xw in (sd * 11, sd * 12):
            for zz in (-7,):
                for yy in range(0, 6):
                    b.set(xw, yy, zz, PLAST)
    for x in range(-X, X + 1):                                                # 양 끝 낮은 관람 단
        for z in (-44, 0):
            if abs(x) in (10, 11, 12) and z == 0:
                continue
            b.set(x, 0, z, PLAST); b.set(x, 1, z, slab('smooth_sandstone'))
    for x in (-1, 0, 1):                                                      # 남쪽 끝 들어가는 자리
        b.set(x, 0, 0, None); b.set(x, 1, 0, None)
    tt(b, -3, -43, 3, -39, 0, 3, RED)                                         # 북쪽 끝 작은 제단 단
    b.set(-2, 3, -41, CAMP); b.set(2, 3, -41, CAMP)
    return finish(b)


# ====================================================================== 13–15. 집
def house(b, x0, z0, x1, z1, h=3, axis='x', door_x=None, band=RED, furnish=True, door_face='south'):
    floor_fill(b, x0, z0, x1, z1, -1, MUD)
    mud_walls(b, x0, z0, x1, z1, 0, h, band)
    clear_in(b, x0 + 1, z0 + 1, x1 - 1, z1 - 1, 0, h - 1)
    if door_face == 'south':
        dx = door_x if door_x is not None else (x0 + x1) // 2
        put_door(b, dx, 0, z1, 'south')
    else:
        dz = (z0 + z1) // 2
        put_door(b, x1 if door_face == 'east' else x0, 0, dz, door_face)
    top = thatch(b, x0, z0, x1, z1, h, axis)
    if furnish:
        bed(b, x0 + 1, 0, z0 + 2, 'north', b.rng.choice(['red', 'white', 'yellow']))
        place_if_free(b, [(x1 - 1, 0, z0 + 1, st('chest', facing='west', type='single', waterlogged=False)),
                          (x1 - 1, 0, z0 + 2, 'barrel[facing=up,open=false]'),
                          (x0 + 2, 0, z0 + 1, 'grindstone[face=floor,facing=south]'),
                          (x1 - 1, 0, z1 - 1, 'decorated_pot[cracked=false,facing=west,waterlogged=false]')])
    return top


def cactus_fence(b, pts):
    for (x, z) in pts:
        b.set(x, -1, z, 'sand')
        b.set(x, 0, z, 'cactus')
        b.set(x, 1, z, 'cactus')


def house_s(seed=113):
    b = Build('작은 흙벽돌 집', seed)
    house(b, -4, -7, 4, 0, 3, 'x')
    cactus_fence(b, [(-6, z) for z in range(-7, 1, 2)])
    return finish(b)


def house_m(seed=114):
    b = Build('중간 흙벽돌 집', seed)
    house(b, -6, -9, 6, 0, 3, 'x', band=BLUE)
    for x in (-5, -4, -3):                                                    # 안 칸막이 + 부엌 구석
        pass
    for z in range(-8, 0):
        b.set(2, 0, z, MUDB if z not in (-5, -4) else None)
        b.set(2, 1, z, MUDB if z not in (-5, -4) else None)
        b.set(2, 2, z, MUDB)
    b.set(2, 2, -5, JLOG('z')); b.set(2, 2, -4, JLOG('z'))
    place_if_free(b, [(4, 0, -8, 'smoker[facing=south,lit=false]'), (5, 0, -8, 'barrel[facing=up,open=false]'),
                      (5, 0, -2, HAY), (3, 0, -8, 'crafting_table')])
    bed(b, -1, 0, -7, 'north', 'white')
    cactus_fence(b, [(x, 2) for x in range(-6, 7, 2) if abs(x) > 1])
    for x in range(-6, 7):
        if abs(x) > 1 and (x, 0, 2) not in b.b:
            pass
    return finish(b)


def granary_round(b, cx, cz, r=2, h=3):
    """둥근 흙 곡물 항아리(쿠엑스코마테): 흙벽 원통 + 초가 뚜껑."""
    for (x, z) in disk(cx, cz, r):
        b.set(x, -1, z, MUD)
        for yy in range(0, h):
            b.set(x, yy, z, MUDB if (x, z) in set(ring(cx, cz, r)) else HAY)
    for k, rr in enumerate((r + 1, r, max(0, r - 1))):
        for (x, z) in (disk(cx, cz, rr) if rr else [(cx, cz)]):
            b.set(x, h + k, z, HAY)


def house_yard(seed=115):
    """시안 C: 칼풀리 집 마당 — 흙벽돌 집 셋이 마당을 둘러싸고, 낮은 마당 담 + 선인장 담, 곡물 항아리, 맷돌, 작은 집안 제단."""
    b = Build('칼풀리 마당 집', seed)
    for x in range(-12, 13):
        for z in range(-24, 1):
            b.set(x, -1, z, MUD if (x * 7 + z * 3) % 11 else 'coarse_dirt')
    for x in range(-12, 13):                                                 # 마당 담(다진 진흙 + 흙벽돌 반블록)
        for z in (-24, 0):
            if not (z == 0 and -1 <= x <= 1):
                b.set(x, 0, z, MUD); b.set(x, 1, z, slab('mud_brick'))
    for z in range(-24, 1):
        for x in (-12, 12):
            b.set(x, 0, z, MUD); b.set(x, 1, z, slab('mud_brick'))
    house(b, -11, -23, -4, -16, 3, 'x', band=RED)
    house(b, 4, -23, 11, -16, 3, 'x', band=BLUE)
    house(b, -11, -11, -5, -5, 3, 'z', band=JADE, door_face='east')
    granary_round(b, 8, -8, 2, 3)
    for x in (2, 3):
        b.set(x, 0, -11, 'grindstone[face=floor,facing=south]')
    for x in range(-1, 2):                                                   # 마당 가운데 작은 집안 제단(2단)
        for z in range(-13, -11):
            b.set(x, 0, z, PLAST)
    b.set(0, 1, -13, WHITE); b.set(0, 2, -13, 'decorated_pot[cracked=false,facing=south,waterlogged=false]')
    b.set(-1, 1, -12, st('candle', candles=2, lit=True, waterlogged=False)); b.set(1, 1, -12, st('candle', candles=2, lit=True, waterlogged=False))
    cactus_fence(b, [(14, z) for z in range(-24, 1, 2)])
    for (x, z) in ((5, -3), (8, -3), (-3, -3)):
        b.set(x, 0, z, 'potted_cactus')
    return finish(b)


# ====================================================================== 16. 치남파
def chinampa(seed=116):
    b = Build('치남파 물 위 밭', seed)
    X0, X1, Z0, Z1 = -15, 14, -29, 0
    fields = [(-12, -7), (-3, 2), (6, 11)]
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            b.set(x, -3, z, 'mud')
            bank = x in (X0, X1) or z in (Z0, Z1)
            infield = any(a <= x <= c for (a, c) in fields) and Z0 + 3 <= z <= Z1 - 3
            if bank:
                b.set(x, -2, z, 'mud'); b.set(x, -1, z, 'grass_block[snowy=false]')
            elif infield:
                b.set(x, -2, z, 'mud'); b.set(x, -1, z, 'dirt')
            else:
                b.set(x, -2, z, WATER); b.set(x, -1, z, WATER)
    crops = ['wheat[age=7]', 'carrots[age=7]', 'potatoes[age=7]', 'beetroots[age=3]']
    for i, (a, c) in enumerate(fields):
        for x in range(a, c + 1):
            for z in range(Z0 + 3, Z1 - 2):
                edge = x in (a, c) or z in (Z0 + 3, Z1 - 3)
                if edge:
                    b.set(x, 0, z, 'mud')
                else:
                    b.set(x, 0, z, 'farmland[moisture=7]')
                    band_ = ((z - Z0) // 5 + i) % 5
                    if band_ == 4:
                        b.set(x, 0, z, 'dirt')
                        if (x + z) % 2 == 0:
                            b.set(x, 1, z, 'pumpkin')
                    else:
                        b.set(x, 1, z, crops[band_])
        for z in range(Z0 + 3, Z1 - 2, 5):                                   # 가장자리 말뚝 나무(버드나무 대신 정글 잎)
            for x in (a, c):
                b.set(x, 1, z, SJLOG()); b.set(x, 2, z, SJLOG()); b.set(x, 3, z, LEAF())
                for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if (x + dx, 2, z + dz) not in b.b and b.rng.random() < 0.6:
                        b.set(x + dx, 3, z + dz, LEAF())
    for x in range(X0 + 1, X1):                                              # 밭 사이 나무 다리(가운데)
        if (x, 0, -14) not in b.b:
            b.set(x, -1, -14, JPL)
    for z in range(-20, -15):                                                # 통나무배 둘
        b.set(-5, -1, z, slab('jungle', 'bottom').replace('waterlogged=false', 'waterlogged=true'))
    b.set(-5, -1, -21, stairs('jungle', 'north').replace('waterlogged=false', 'waterlogged=true'))
    b.set(-5, -1, -15, stairs('jungle', 'south').replace('waterlogged=false', 'waterlogged=true'))
    for z in range(-9, -5):
        b.set(4, -1, z, slab('dark_oak', 'bottom').replace('waterlogged=false', 'waterlogged=true'))
    b.set(4, -1, -10, stairs('dark_oak', 'north').replace('waterlogged=false', 'waterlogged=true'))
    b.set(4, -1, -5, stairs('dark_oak', 'south').replace('waterlogged=false', 'waterlogged=true'))
    b.set(-11, 1, -24, HAY); b.set(-10, 1, -24, 'composter[level=3]')
    return finish(b)


# ====================================================================== 17. 둑길 다리
def causeway(seed=117):
    b = Build('둑길 다리', seed)
    Z0, Z1 = -39, 0
    G0, G1 = -24, -16                                                         # 가운데 배 지나는 틈
    for z in range(Z0, Z1 + 1):
        gap = G0 <= z <= G1
        for x in range(-3, 4):
            if not gap:
                for yy in range(-2, 2):
                    b.set(x, yy, z, TUFB if abs(x) == 3 else PTUF if yy < 1 else TUFB)
                b.set(x, 2, z, PLAST if abs(x) < 3 else TUFB)
            if abs(x) == 3:
                b.set(x, 3, z, st('tuff_brick_wall') if not gap else FENCE)
        if gap:
            for x in range(-2, 3):
                b.set(x, 2, z, JPL if z % 3 else SJLOG('x'))
            for x in (-3, 3):
                b.set(x, 2, z, SJLOG('z'))
    for z in (G0 - 1, G1 + 1):                                                # 들어 올리는 다리 양 끝 기둥 + 사슬
        for x in (-3, 3):
            b.set(x, 3, z, JLOG())
            b.set(x, 4, z, JLOG())
            b.set(x, 5, z, 'lantern[hanging=false,waterlogged=false]')
    for z in range(Z0, Z1 + 1, 6):                                            # 둑길 바닥 붉은 칠 줄
        if not (G0 <= z <= G1):
            for x in range(-2, 3):
                b.set(x, 2, z, RED)
    return finish(b)


# ====================================================================== 18. 수로
def aqueduct(seed=118):
    b = Build('수로', seed)
    X0, X1 = -20, 20
    for x in range(X0, X1 + 1):
        pier = (x - X0) % 4 == 0
        for z in range(-4, 1):
            b.set(x, -1, z, PTUF)
            for yy in range(0, 5):
                if pier or yy >= 4:
                    b.set(x, yy, z, PTUF if yy == 0 else TUFB if pier and yy < 4 else PLAST)
            if not pier:
                k = (x - X0) % 4
                b.set(x, 3, z, stairs('smooth_sandstone', 'west', 'top') if k == 1 else stairs('smooth_sandstone', 'east', 'top') if k == 3 else PLAST)
            b.set(x, 5, z, PLAST)
            b.set(x, 6, z, WATER if z in (-3, -1) else WHITE)
            if z in (-4, 0):
                b.set(x, 7, z, WHITE if x % 3 else BLUE)
    for x in (X0, X1):                                                       # 양 끝 막음(물이 새지 않게)
        for z in (-3, -1):
            b.set(x, 6, z, PTUF)
    return finish(b)


# ====================================================================== 19. 독수리·재규어 망루
def warrior_tower(seed=119):
    b = Build('독수리·재규어 망루', seed)
    sk = lambda x, z: -2 <= x <= 2 and z >= -1                               # noqa: E731
    tt(b, -5, -10, 5, 0, 0, 4, RED, near=sk)
    ground(b, -5, -10, 5, 4)
    front_stairs(b, 0, 1, 3, 3, alf=1, heads=1, clear_to=6)
    Y = 4
    x0, x1, z0, z1 = -3, 3, -8, -2
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            corner = x in (x0, x1) and z in (z0, z1)
            for yy in range(Y, Y + 12):
                r = yy - Y
                if not edge:
                    b.set(x, yy, z, None)
                    continue
                if corner:
                    s = PTUF
                elif r < 6:                                                   # 아래 반: 재규어(노랑 + 검은 점)
                    s = 'black_terracotta' if (x * 3 + z * 5 + r * 7) % 9 == 0 else 'yellow_terracotta'
                elif r == 6:
                    s = WHITE
                else:                                                         # 위 반: 독수리(흰 + 갈색 깃 줄)
                    s = 'brown_terracotta' if (r % 2 == 0 and (x + z) % 2 == 0) else WHITE
                b.set(x, yy, z, s)
    for x in range(x0 + 1, x1):                                               # 가운데 층 바닥(y=9, 발 칸 10)
        for z in range(z0 + 1, z1):
            b.set(x, 9, z, JPL)
    put_door(b, 0, Y, z1, 'south')
    for x in range(-4, 5):                                                    # 꼭대기 망대 바닥(밖으로 1칸) + 성가퀴
        for z in range(-9, -0):
            b.set(x, 16, z, PLAST)
    merlons(b, -4, -9, 4, -1, 17, WHITE, RED, step=2)
    for (x, z) in ((-4, -9), (4, -9), (-4, -1), (4, -1)):                     # 망대 지붕 기둥 + 평지붕 + 볏
        for yy in range(17, 20):
            b.set(x, yy, z, JLOG())
    for x in range(-4, 5):
        for z in range(-9, 0):
            b.set(x, 20, z, JPL if (x in (-4, 4) or z in (-9, -1)) else HAY)
    for x in range(-3, 4, 2):
        b.set(x, 21, -5, GOLD if x == 0 else WHITE)
    for yy in range(Y, 17):                                                   # 곧은 사다리(북쪽 안벽, 1층 → 망대)
        b.set(0, yy, -7, st('ladder', facing='south', waterlogged=False))
    b.set(0, 17, -7, None)
    place_if_free(b, [(-2, Y, -7, 'barrel[facing=up,open=false]'), (2, Y, -7, st('chest', facing='south', type='single', waterlogged=False)),
                      (-2, 10, -3, HAY), (2, 10, -7, 'barrel[facing=up,open=false]')])
    return finish(b)


# ====================================================================== 20. 곡물 창고
def granary(seed=120):
    b = Build('곡물 창고', seed)
    x0, x1, z0, z1 = -5, 5, -9, -2
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b.set(x, -1, z, MUD)
            pier = (x - x0) % 3 == 0 and z in (z0, z1, (z0 + z1) // 2) or (x == x1 and z in (z0, z1, (z0 + z1) // 2))
            if pier:
                b.set(x, 0, z, TUFB)
            b.set(x, 1, z, JPL)                                              # 높은 바닥(발 칸 2)
    mud_walls(b, x0, z0, x1, z1, 2, 4, 'yellow_terracotta')
    clear_in(b, x0 + 1, z0 + 1, x1 - 1, z1 - 1, 2, 5)
    put_door(b, 0, 2, z1, 'south')
    for (yy, z) in ((0, 0), (1, -1)):                                        # 문 앞 계단 2단
        for xx in (-1, 0, 1):
            b.set(xx, -1, z, MUD)
            for y2 in range(0, yy):
                b.set(xx, y2, z, MUD)
            b.set(xx, yy, z, stairs('mud_brick', 'north'))
    for (x, z) in ((-1, -1), (1, -1)):
        b.set(x, 1, z, MUD)
    thatch(b, x0, z0, x1, z1, 6, 'x')
    for x in range(-4, 5):                                                   # 안: 짚단·통·퇴비통(곡식 바구니)
        b.set(x, 2, z0 + 1, HAY if x % 2 else 'barrel[facing=up,open=false]')
    for x in (-4, -3, 3, 4):
        b.set(x, 3, z0 + 1, HAY)
        b.set(x, 2, z0 + 2, 'composter[level=8]')
    return finish(b)


# ====================================================================== 21. 증기 목욕집(테마스칼)
def temazcal(seed=121):
    b = Build('증기 목욕집 테마스칼', seed)
    cx, cz = 0, -4
    R = 4
    for x in range(cx - R - 1, cx + R + 2):
        for z in range(cz - R - 1, cz + R + 2):
            b.set(x, -1, z, MUD)
            for yy in range(0, R + 1):
                d = math.sqrt((x - cx) ** 2 + (z - cz) ** 2 + (yy * 1.05) ** 2)
                if d <= R + 0.5:
                    b.set(x, yy, z, None if d < R - 0.5 else (MUD if yy == 0 else MUDB if (x + yy + z) % 4 else 'packed_mud'))
    for yy in (0, 1):                                                        # 작은 문(남, 문짝 없이 2칸 높이)
        b.set(cx, yy, cz + R, None)
        b.set(cx, yy, cz + R - 1, None)
    b.set(cx, 2, cz + R, JLOG('x'))
    b.set(cx - 1, 2, cz + R, MUDB); b.set(cx + 1, 2, cz + R, MUDB)
    b.set(cx, -1, cz + R + 1, MUD)
    b.set(cx, 0, cz - 2, 'magma_block')                                      # 달군 돌 + 물 항아리
    b.set(cx - 1, 0, cz - 2, 'water_cauldron[level=3]')
    b.set(cx + 1, 0, cz - 2, 'smooth_stone')
    for (x, z) in ((cx - 2, cz), (cx + 2, cz)):
        b.set(x, 0, z, slab('mud_brick', 'bottom'))
    for yy in range(0, 2):                                                   # 동쪽 불 때는 아궁이(바깥)
        for z in (cz - 1, cz, cz + 1):
            b.set(cx + R + 1, yy, z, MUDB)
    b.set(cx + R + 2, 0, cz, CAMP)
    b.set(cx + R + 2, -1, cz, MUD)
    b.set(cx + R + 1, 2, cz, slab('mud_brick'))
    return finish(b)


# ====================================================================== 22. 작은 단 사당
def shrine(seed=122):
    b = Build('작은 단 사당', seed)
    sk = lambda x, z: -2 <= x <= 2 and z >= -3                               # noqa: E731
    tt(b, -5, -10, 5, 0, 0, 3, RED, near=sk)
    tt(b, -3, -8, 3, -2, 3, 2, BLUE, near=sk)
    ground(b, -5, -10, 5, 3)
    front_stairs(b, 0, 1, 3, 4, alf=1, heads=1, clear_to=6)
    Y = 5
    x0, x1, z0, z1 = -2, 2, -7, -3
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            for yy in range(Y, Y + 3):
                b.set(x, yy, z, (WHITE if yy != Y + 1 else RED) if edge else None)
            b.set(x, Y + 3, z, PLAST)
    for yy in (Y, Y + 1):
        b.set(0, yy, z1, None)
    b.set(0, Y + 2, z1, JLOG('x'))
    for x in range(x0, x1 + 1, 2):
        b.set(x, Y + 4, z0, WHITE); b.set(x, Y + 4, z1, WHITE)
    b.set(0, Y + 4, -5, GOLD)
    b.set(0, Y, z0 + 1, 'decorated_pot[cracked=false,facing=south,waterlogged=false]')
    b.set(-1, Y, z0 + 1, st('candle', candles=3, lit=True, waterlogged=False))
    b.set(1, Y, z0 + 1, st('candle', candles=3, lit=True, waterlogged=False))
    return finish(b)


# ====================================================================== 23. 뱀 담 문
def gate(seed=123):
    b = Build('뱀 담 문', seed)
    X = 12
    for x in range(-X, X + 1):
        for z in range(-5, 1):
            b.set(x, -1, z, PLAST)
        gatecol = abs(x) <= 2
        for yy in range(0, 7):
            for z in (-3, -2):
                if gatecol and yy <= 4:
                    continue
                s = WHITE if yy in (0, 6) else PLAST
                b.set(x, yy, z, s)
        if not gatecol:
            b.set(x, 0, -4, stairs('smooth_sandstone', 'south'))
            b.set(x, 0, -1, stairs('smooth_sandstone', 'north'))
        for z in (-4, -1):                                                    # 몸을 따라 굽이치는 뱀 띠(양면)
            if gatecol:
                continue
            yy = 3 + round(1.2 * math.sin(x * math.pi / 5))
            q = (x, yy, -3 if z == -4 else -2)
            b.set(*q, JADE)
            b.set(q[0], yy + 1, q[2], LIME if x % 2 else JADE)
    for x in range(-X, X + 1, 2):                                             # 위 톱니(계단꼴)
        for z in (-3, -2):
            b.set(x, 7, z, WHITE)
            if x % 4 == 0:
                b.set(x, 8, z, RED)
    for x in range(-3, 4):                                                   # 문 인방(정글 통나무 + 흰 판) + 문 위 깃털뱀 머리
        for z in (-3, -2):
            b.set(x, 5, z, JLOG('x') if abs(x) <= 2 else PLAST)
    for x in (-3, 3):
        for yy in range(0, 5):
            for z in (-4, -3, -2, -1):
                b.set(x, yy, z, PTUF if yy == 0 else JADE if yy == 4 else WHITE)
    serpent(b, 0, 6, -1, 'south', 1)
    for x in (-8, -5, 5, 8):                                                 # 담 앞(남) 뱀 머리
        serpent(b, x, 1, -1, 'south', 1)
    return finish(b)


DESIGNS = [
    ('az_twin_temple', '바람(아즈텍) 1. 쌍둥이 신전', twin_temple),
    ('az_wind_temple', '바람(아즈텍) 2. 바람신 신전', wind_temple),
    ('az_market', '바람(아즈텍) 3. 대시장 — 무역', market),
    ('az_shop_obsidian', '바람(아즈텍) 4. 흑요석 공예 가게 — 상점', shop_obsidian),
    ('az_shop_cacao', '바람(아즈텍) 5. 카카오 가게 — 상점', shop_cacao),
    ('az_kitchen', '바람(아즈텍) 6. 옥수수 부엌 — 요리', kitchen),
    ('az_smithy', '바람(아즈텍) 7. 구리·흑요석 공방 — 대장간', smithy),
    ('az_alchemy', '바람(아즈텍) 8. 약초 치료사 집 — 연금술', alchemy),
    ('az_palace', '바람(아즈텍) 9. 귀족 저택', palace),
    ('az_calmecac', '바람(아즈텍) 10. 학당(칼메칵)', calmecac),
    ('az_telpochcalli', '바람(아즈텍) 11. 젊은이 집', telpochcalli),
    ('az_ballcourt', '바람(아즈텍) 12. 구기장', ballcourt),
    ('az_house_s', '바람(아즈텍) 13. 작은 집', house_s),
    ('az_house_m', '바람(아즈텍) 14. 중간 집', house_m),
    ('az_house_yard', '바람(아즈텍) 15. 마당 집', house_yard),
    ('az_chinampa', '바람(아즈텍) 16. 물 위 밭(치남파)', chinampa),
    ('az_causeway', '바람(아즈텍) 17. 둑길 다리', causeway),
    ('az_aqueduct', '바람(아즈텍) 18. 수로 조각', aqueduct),
    ('az_warrior_tower', '바람(아즈텍) 19. 독수리·재규어 망루', warrior_tower),
    ('az_granary', '바람(아즈텍) 20. 곡물 창고', granary),
    ('az_temazcal', '바람(아즈텍) 21. 증기 목욕집', temazcal),
    ('az_shrine', '바람(아즈텍) 22. 작은 단 사당', shrine),
    ('az_gate', '바람(아즈텍) 23. 뱀 담 문', gate),
]


# ====================================================================== 파이프라인
def norm(b):
    for k_, v_ in list(b.b.items()):
        if v_ is None:
            del b.b[k_]
            continue
        if '[' not in v_ and (v_ in ('basalt', 'polished_basalt', 'hay_block', 'bone_block') or v_.endswith(('_log', '_wood', '_stem'))):
            b.b[k_] = v_ + '[axis=y]'
    return b


def center_door(b):
    """증축(마디 이어 붙임)으로 남쪽 정문이 정면 가운데에서 벗어나면 가운데 줄로 옮긴다(대칭 면 = 문도 대칭, QUALITY_BAR 27행).
    정면 폭이 짝수면 가운데 줄이 없어 그대로 둔다. 반환: 옮긴 문 수."""
    import symcheck
    F = symcheck.facade(b.b, 'south')
    if not F:
        return 0
    c = symcheck._axis(F)
    if c != int(c):
        return 0
    c = int(c)
    n = 0
    for (x, y, z), s in list(b.b.items()):
        if s and '_door' in s and 'half=lower' in s and 'facing=south' in s and x != c:
            if (c, y, z) not in b.b or (c, y + 1, z) not in b.b:
                continue
            for dy in (0, 1, 2):
                nb = b.b.get((x - 1, y + dy, z)) if x - 1 != c else b.b.get((x + 1, y + dy, z))
                b.b[(x, y + dy, z)] = nb or MUDB
            put_door(b, c, y, z, 'south')
            n += 1
    return n


def enlarge_x(b, factor=1.5):
    """특수 건축물 1.5배 증축을 동서(용마루 방향)로만: enlarge.best_seam·stretch 를 x 축에만 건다.
    (기본 enlarge 는 남북으로도 늘려 초가 용마루가 두 줄로 겹쳤음.) 반환: enlarge 와 같은 꼴 또는 None."""
    import enlarge
    for tol in (0.06, 0.10, 0.14, 0.20):
        r, L = enlarge.best_seam(b.b, 'x', tol)
        if r:
            break
    if not r:
        return None
    _, a, p, d, sp = r
    reps = max(1, int(round(L * (factor - 1) / p)))
    b.b = enlarge.stretch(b.b, 'x', a, p, reps)
    for q in b.floating():
        b.b.pop(q, None)
    return [('x', a, p, reps, round(d, 3))]


def build(key, title, fn):
    import rules
    import leakcheck
    import enlarge
    b = fn()
    norm(b)
    g1 = leakcheck.repair_half_gaps(b)
    pre = None
    moved = 0
    if rules.special_of(title):                                              # 증축을 먼저 하고 문을 가운데로 → 규칙에는 같은 증축 결과를 넘김
        pre = enlarge_x(b) or enlarge.enlarge(b)
        moved = center_door(b)
    orig = enlarge.enlarge
    if pre is not None:
        enlarge.enlarge = lambda bb, factor=1.5: pre
    try:
        rr = rules.apply_rules(b, title, key)
    finally:
        enlarge.enlarge = orig
    rr['문 가운데로'] = moved
    norm(b)
    g2 = leakcheck.repair_half_gaps(b)
    norm(b)
    rr['반칸틈 보수(전·후)'] = [g1, g2]
    return b, rr


def _sel(args):
    only = set(args)
    return [d for d in DESIGNS if not only or d[0] in only]


def cmd_snap(args):
    os.makedirs(SNAP, exist_ok=True)
    for key, title, fn in _sel(args):
        t = time.time()
        b, rr = build(key, title, fn)
        pickle.dump({'g': GROUP, 'key': key, 'title': title, 'b': dict(b.b), 'rules': rr}, open(os.path.join(SNAP, key + '.pkl'), 'wb'))
        (x0, y0, z0), (x1, y1, z1) = b.bounds()
        print(key, '크기', [x1 - x0 + 1, z1 - z0 + 1, y1 + 1], '블록', len(b.b), f'{time.time() - t:.1f}s', rr, flush=True)


def cmd_check(args):
    import check09
    import climbcheck
    os.makedirs(QA, exist_ok=True)
    outp = os.path.join(QA, '검사.json')
    res = json.load(open(outp, encoding='utf-8')) if os.path.exists(outp) and args else {}
    for key, title, fn in _sel(args):
        d = pickle.load(open(os.path.join(SNAP, key + '.pkl'), 'rb'))
        B = d['b']
        t = time.time()
        try:
            r = check09.check(B, key)
        except Exception as e:
            r = {'오류': repr(e)}
        if r.get('큰배치'):                                                   # 큰 설계도 나머지 항목을 직접 잰다(10-1)
            import leakcheck
            import rules
            bb = Build('c', 1); bb.b = B
            r['뜬블록'] = len(bb.floating())
            r['반칸틈'] = len(leakcheck.half_gaps(B))
            b2 = Build('c', 1); b2.b = dict(B)
            r['어두운층'] = rules.light_rule(b2, key)
            r['창없는방'] = len(check09.no_window_rooms(B))
            r['굴뚝'] = len(rules.chimney_tops(bb))
        try:
            c = climbcheck.report(B, rooms_too=len(B) <= 60000)
            r['오르기'] = {k: (len(v) if isinstance(v, list) else v) for k, v in c.items()}
            r['오르기예'] = {k: v[:3] for k, v in c.items() if isinstance(v, list) and v}
        except Exception as e:
            r['오르기'] = {'오류': repr(e)}
        xs = [p[0] for p in B]; ys = [p[1] for p in B]; zs = [p[2] for p in B]
        r['크기(동서·남북·높이)'] = [max(xs) - min(xs) + 1, max(zs) - min(zs) + 1, max(ys) + 1]
        r['제목'] = title; r['규칙'] = d.get('rules')
        res[key] = r
        print(key, f'{time.time() - t:.1f}s', {a: v for a, v in r.items() if a not in ('원형', '규칙', '제목')}, flush=True)
        json.dump(res, open(outp, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, default=str)


def _props():
    real = json.load(open(PROPS, encoding='utf-8'))
    WOODS = ['oak', 'spruce', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'pale_oak', 'bamboo', 'crimson', 'warped']
    COLORS = ['white', 'orange', 'magenta', 'light_blue', 'yellow', 'lime', 'pink', 'gray', 'light_gray', 'cyan', 'purple',
              'blue', 'brown', 'green', 'red', 'black']
    for w in WOODS:
        for suf, src in (('_hanging_sign', 'spruce_hanging_sign'), ('_wall_sign', 'spruce_wall_sign'), ('_sign', 'spruce_sign')):
            if src in real:
                real.setdefault(w + suf, real[src])
        for suf in ('_door', '_stairs', '_slab', '_fence', '_trapdoor', '_fence_gate'):
            if 'spruce' + suf in real:
                real.setdefault(w + suf, real['spruce' + suf])
    for c in COLORS:
        real.setdefault(c + '_bed', [['facing', 'occupied', 'part']])
    p = os.path.join(QA, '_속성기준.json')
    os.makedirs(QA, exist_ok=True)
    json.dump(real, open(p, 'w', encoding='utf-8'))
    return p


def cmd_schem(args):
    os.makedirs(SCHEM, exist_ok=True)
    props = _props()
    outp = os.path.join(QA, '설계도.json')
    res = json.load(open(outp, encoding='utf-8')) if os.path.exists(outp) and args else {}
    allst = set()
    for key, title, fn in _sel(args):
        d = pickle.load(open(os.path.join(SNAP, key + '.pkl'), 'rb'))
        b = Build(title.split('. ', 1)[-1], 1)
        b.b = dict(d['b'])
        errs = _sl.validate(list(b.b.values()), JAR, props)
        path = os.path.join(SCHEM, 'bt_' + key + '.schem')
        W, H, L, npal = b.save_schem(path)
        same = _sl.read_schem(path) == {k: _sl.bare(v) for k, v in b.b.items()}
        allst |= set(b.b.values())
        res[key] = {'설계도': path, '크기(가로X·높이·세로Z)': [W, H, L], '팔레트': npal, '이름속성오류': errs, '왕복일치': same}
        print(key, [W, H, L], '오류', len(errs), errs[:4], '왕복', same, flush=True)
    json.dump(res, open(outp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def cmd_pics(args):
    import render09
    from PIL import Image, ImageDraw
    os.makedirs(PRE, exist_ok=True)
    ims = []
    for key, title, fn in _sel(args):
        d = pickle.load(open(os.path.join(SNAP, key + '.pkl'), 'rb'))
        B = d['b']
        xs = [p[0] for p in B]; ys = [p[1] for p in B]; zs = [p[2] for p in B]
        W, L, Hh = max(xs) - min(xs) + 1, max(zs) - min(zs) + 1, max(ys) + 1
        big = max(W, L)
        a = 13 if big <= 24 else 10 if big <= 40 else 7 if big <= 70 else 5
        p = os.path.join(PRE, key + '.png')
        _sl.render(B, p, f'{title}  {W}×{L}×높이 {Hh}', a=a)
        render09.elev_sheet(B, os.path.join(PRE, key + '_정면도.png'), f'{title}  {W}×{L}×높이 {Hh}')
        print(key, 'png', flush=True)
    if args:
        return
    for key, title, fn in DESIGNS:
        p = os.path.join(PRE, key + '.png')
        im = Image.open(p).convert('RGB')
        im.thumbnail((900, 700))
        ims.append(im)
    cols = 4
    cw = max(i.width for i in ims); ch = max(i.height for i in ims)
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new('RGB', (cw * cols, ch * rows), 'white')
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * cw, (i // cols) * ch))
    sheet.save(os.path.join(PRE, 'az_모음.png'))
    print('모음', sheet.size)


if __name__ == '__main__':
    mode, rest = sys.argv[1], sys.argv[2:]
    {'snap': cmd_snap, 'check': cmd_check, 'schem': cmd_schem, 'pics': cmd_pics}[mode](rest)
