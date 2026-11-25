"""바람마을 새 컨셉(11/25 사용자): 아즈텍 신화 + 메소아메리카 테노치티틀란 모티브 — 시안 블록 모형 4종.
사용자 검토용(아직 맵·설계도 폴더에 넣지 않음). 실행: python -I aztec_mock.py → out/*.png, out/시안_모음.png

A. 쌍둥이 신전(템플로 마요르 모티브): 탈루드-타블레로 4단 기단 + 앞 쌍둥이 계단(난간 끝 깃털뱀 머리) + 꼭대기 두 사당(비·물 = 파랑·흰, 해·전쟁 = 빨강·흰)
B. 바람신 원형 신전(에에카틀-케찰코아틀): 네모 2단 기단 위 둥근 단 + 둥근 사당, 원뿔 초가 지붕, 뱀 입 모양 문(송곳니), 몸통을 감는 뱀 띠
C. 칼풀리(마을 단위) 집 마당: 흙벽돌 단층집 셋 + 마당 담, 초가 박공지붕 + 치남파(물 위 밭)와 운하·통나무배
D. 구기장(틀라치틀리): I자 경기장, 비스듬한 옆벽, 양쪽 벽 가운데 돌 고리
특정 게임·영화의 건물을 베끼지 않고 역사 건축의 일반 양식만 쓴다.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '07-2_마을건축'))
sys.path.insert(0, os.path.join(HERE, '..', '07-1_경유구조물'))
from kit2 import Build, st, stairs, slab, door  # noqa: E402
from kit import disk, ring, render  # noqa: E402
import schemlib as _sl  # noqa: E402

_sl.COL.update({'calcite': (226, 224, 218), 'red_terracotta': (150, 64, 50), 'light_blue_terracotta': (114, 110, 138),
                'cyan_terracotta': (88, 92, 92), 'packed_mud': (142, 106, 80), 'mud_bricks': (138, 104, 78), 'hay_block': (200, 170, 50),
                'green_terracotta': (76, 84, 42), 'smooth_sandstone': (220, 206, 160), 'water': (60, 100, 200),
                'farmland': (110, 74, 44), 'wheat': (214, 186, 80), 'pointed_dripstone': (150, 120, 100), 'gold_block': (240, 200, 60),
                'lime_terracotta': (104, 118, 52), 'orange_terracotta': (160, 84, 36), 'yellow_terracotta': (186, 132, 36),
                'obsidian': (20, 18, 30), 'jungle_log': (90, 70, 40), 'stripped_jungle_log': (170, 130, 90), 'bamboo_block': (120, 140, 40),
                'cactus': (80, 130, 50), 'jungle_leaves': (50, 120, 30), 'jungle_slab': (160, 115, 80), 'carrots': (230, 130, 40), 'mud_brick_slab': (138, 104, 78), 'potted_cactus': (80, 130, 50), 'grindstone': (140, 140, 140), 'dripstone_block': (134, 108, 92), 'mud_brick_wall': (138, 104, 78), 'smooth_stone': (160, 160, 160)})

WHITE = 'calcite'
PLAST = 'smooth_sandstone'          # 석회 회반죽(밝은 미색)
RED = 'red_terracotta'
BLUE = 'light_blue_terracotta'
JADE = 'green_terracotta'


def talud_tablero(b, x0, z0, x1, z1, y, h=4, panel=RED, skip=None):
    """한 단: 아래 1칸 비스듬한 탈루드(바깥 향한 계단) + 위 h-1칸 수직 타블레로(테두리 띠 안에 색 판). skip(x,z) = 계단 자리."""
    skip = skip or (lambda x, z: False)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            for yy in range(y, y + h):
                if skip(x, z):
                    continue
                if not edge:
                    b.set(x, yy, z, PLAST)
                    continue
                if yy == y:
                    f = 'west' if x == x0 else 'east' if x == x1 else 'north' if z == z0 else 'south'
                    b.set(x, yy, z, stairs('smooth_sandstone', {'west': 'east', 'east': 'west', 'north': 'south', 'south': 'north'}[f]))
                elif yy in (y + 1, y + h - 1):
                    b.set(x, yy, z, WHITE)                                   # 타블레로 테두리
                else:
                    b.set(x, yy, z, panel)                                   # 움푹한 색 판
    # 위 마감(단 윗면)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if not skip(x, z):
                b.set(x, y + h - 1, z, PLAST if not (x in (x0, x1) or z in (z0, z1)) else WHITE)


def serpent_head(b, x, y, z, face='south'):
    """깃털뱀 머리(계단 난간 끝): 비취색 머리 2×2×2 + 흰 송곳니 + 붉은 혀(남쪽 보는 기준)."""
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                b.set(x + dx, y + dy, z + dz, JADE)
    b.set(x, y, z + 2, stairs('calcite' if False else 'smooth_sandstone', 'north', 'top'))
    b.set(x + 1, y, z + 2, stairs('smooth_sandstone', 'north', 'top'))
    b.set(x, y + 1, z + 2, JADE); b.set(x + 1, y + 1, z + 2, JADE)
    b.set(x, y + 2, z, 'lime_terracotta'); b.set(x + 1, y + 2, z, 'lime_terracotta')   # 깃털 볏
    b.set(x, y + 2, z + 1, st('green_wool')) if False else None


def a_twin_temple(seed=1):
    b = Build('쌍둥이 신전', seed)
    W, L = 41, 33
    x0, z0 = -W // 2, -L
    tiers = 4
    stairs_x = [(-8, -2), (2, 8)]                                           # 쌍둥이 계단(폭 7)
    for t in range(tiers):
        a, c = x0 + 3 * t, z0 + 3 * t
        bx1, bz1 = x0 + W - 1 - 3 * t, -1 - 3 * t
        y = 4 * t
        talud_tablero(b, a, c, bx1, bz1, y, 4, RED if t % 2 == 0 else BLUE)
    topy = 4 * tiers
    # 앞(남) 계단: 땅에서 꼭대기까지 곧게, 양옆 흰 난간(알파르다)
    run = topy
    for (sx0, sx1) in stairs_x:
        for k in range(run):
            z = -1 - k
            y = k
            for x in range(sx0, sx1 + 1):
                b.set(x, y, z, stairs('smooth_sandstone', 'north'))
                for yy in range(y + 1, y + 4):
                    if (x, yy, z) in b.b:
                        b.b.pop((x, yy, z))
            for x in (sx0 - 1, sx1 + 1):
                b.set(x, y, z, WHITE); b.set(x, y + 1, z, slab('smooth_sandstone'))
        serpent_head(b, sx0 - 1, 0, 0) if False else None
        for x in (sx0 - 2, sx1):
            pass
        for hx in (sx0 - 1, sx1):
            for dx in (0, 1):
                for dy in (0, 1):
                    b.set(hx + dx - (1 if hx == sx1 else 0) * 0, dy, 0, JADE)
            b.set(hx, 2, 0, 'lime_terracotta')
            b.set(hx, 0, 1, stairs('smooth_sandstone', 'north', 'top'))
    # 꼭대기 두 사당
    ty = topy
    for (cx, col, roof) in ((-5, BLUE, 'light_blue'), (5, RED, 'red')):
        for x in range(cx - 4, cx + 5):
            for z in range(-L + 14, -L + 22):
                edge = x in (cx - 4, cx + 4) or z in (-L + 14, -L + 21)
                for yy in range(ty, ty + 6):
                    if edge:
                        band = (yy - ty) in (2, 4)
                        b.set(x, yy, z, col if band else WHITE)
                    else:
                        b.set(x, yy, z, None)
                b.set(x, ty + 6, z, WHITE)
        for x in range(cx - 4, cx + 5, 2):                                   # 지붕 위 톱니 장식(알메나)
            for z in (-L + 14, -L + 21):
                b.set(x, ty + 7, z, col); b.set(x, ty + 8, z, WHITE)
        for yy in (ty, ty + 1):
            b.set(cx, yy, -L + 21, None); b.set(cx - 1, yy, -L + 21, None)
        b.set(cx, ty + 2, -L + 21, None); b.set(cx - 1, ty + 2, -L + 21, None)
        b.set(cx - 1, ty + 3, -L + 22, st('lantern', hanging=False, waterlogged=False)) if False else None
        b.set(cx - 2, ty, -L + 23, st('campfire', facing='south', lit=True, signal_fire=False, waterlogged=False))
        b.set(cx + 1, ty, -L + 23, st('campfire', facing='south', lit=True, signal_fire=False, waterlogged=False))
    return b


def b_wind_temple(seed=2):
    """바람신 원형 신전."""
    b = Build('바람신 원형 신전', seed)
    talud_tablero(b, -10, -21, 10, -1, 0, 4, RED, skip=lambda x, z: -2 <= x <= 2 and z >= -5)
    talud_tablero(b, -7, -18, 7, -4, 4, 3, BLUE, skip=lambda x, z: -2 <= x <= 2 and z >= -5)
    for k in range(7):                                                      # 앞 계단
        for x in range(-2, 3):
            b.set(x, k, -1 - k, stairs('smooth_sandstone', 'north'))
            for yy in range(k + 1, k + 4):
                b.b.pop((x, yy, -1 - k), None)
        for x in (-3, 3):
            b.set(x, k, -1 - k, WHITE)
    cx, cz, y = 0, -11, 7
    for (x, z) in disk(cx, cz, 6):                                           # 둥근 단(탈루드)
        b.set(x, y, z, PLAST)
    for (x, z) in ring(cx, cz, 6):
        b.set(x, y, z, WHITE)
    y += 1
    for yy in range(y, y + 6):                                              # 둥근 사당 벽 + 몸통 감는 뱀 띠(나선)
        for (x, z) in ring(cx, cz, 4):
            a = (math.atan2(z - cz, x - cx) + math.pi) / (2 * math.pi)
            spiral = abs(((yy - y) / 6.0 - a) % 1.0) < 0.12
            b.set(x, yy, z, JADE if spiral else (RED if yy == y else WHITE))
        for (x, z) in disk(cx, cz, 3):
            b.set(x, yy, z, None)
    for (x, z) in disk(cx, cz, 3):
        b.set(x, y - 1, z, PLAST)
    roof_y = y + 6                                                          # 원뿔 초가 지붕(돌돌 감긴 뱀처럼 층마다 테)
    for k, r in enumerate((6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 0)):
        pts = [(cx, cz)] if r == 0 else list(disk(cx, cz, r))
        for (x, z) in pts:
            b.set(x, roof_y + k, z, 'hay_block' if k % 3 else 'dripstone_block')
    b.set(cx, roof_y + 12, cz, 'gold_block')
    # 뱀 입 문(남): 문 칸 + 위·옆 비취 머리 + 위 송곳니(뾰족 석순 아래로)
    dz = cz + 4
    for yy in (y, y + 1, y + 2):
        b.set(cx, yy, dz, None)
    for (x, yy) in ((cx - 1, y), (cx - 1, y + 1), (cx - 1, y + 2), (cx + 1, y), (cx + 1, y + 1), (cx + 1, y + 2), (cx - 1, y + 3), (cx, y + 3), (cx + 1, y + 3)):
        b.set(x, yy, dz + 1, JADE)
    for x in (cx - 2, cx + 2):
        b.set(x, y + 3, dz + 1, 'lime_terracotta')
    b.set(cx, y + 2, dz + 1, st('pointed_dripstone', thickness='tip', vertical_direction='down', waterlogged=False))
    b.set(cx, y + 4, dz + 1, 'lime_terracotta')
    for (x, yy) in ((cx - 1, y + 4), (cx + 1, y + 4)):
        b.set(x, yy, dz + 1, WHITE)                                          # 눈
    return b


def c_calpulli(seed=3):
    b = Build('칼풀리 집 마당 + 치남파', seed)
    for x in range(-12, 13):                                                # 마당 담(흙벽돌, 낮게)
        for z in (-24, 0):
            if not (z == 0 and -1 <= x <= 1):
                b.set(x, 0, z, 'packed_mud'); b.set(x, 1, z, slab('mud_brick'))
    for z in range(-24, 1):
        for x in (-12, 12):
            b.set(x, 0, z, 'packed_mud'); b.set(x, 1, z, slab('mud_brick'))
    houses = [(-11, -23, -4, -15, 'south'), (4, -23, 11, -15, 'south'), (-11, -11, -5, -5, 'east')]
    for (x0, z0, x1, z1, face) in houses:
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                b.set(x, -1, z, 'packed_mud')
                edge = x in (x0, x1) or z in (z0, z1)
                for yy in range(0, 4):
                    b.set(x, yy, z, ('mud_bricks' if yy < 3 else PLAST) if edge else None)
        # 초가 박공지붕(동서 용마루)
        h = (z1 - z0) // 2 + 1
        for k in range(h + 1):
            for x in range(x0 - 1, x1 + 2):
                for z in (z0 - 1 + k, z1 + 1 - k):
                    b.set(x, 4 + k, z, 'hay_block')
            for z in range(z0 + k, z1 - k + 1):
                for x in (x0, x1):
                    if k < h:
                        b.set(x, 4 + k, z, 'mud_bricks')
        if face == 'south':
            mx = (x0 + x1) // 2
            b.set(mx, 0, z1, None); b.set(mx, 1, z1, None)
            door(b, mx, 0, z1, 'south', 'jungle')
        else:
            mz = (z0 + z1) // 2
            b.set(x1, 0, mz, None); b.set(x1, 1, mz, None)
            door(b, x1, 0, mz, 'east', 'jungle')
    for (x, z) in ((2, -8), (6, -6), (-2, -3)):                            # 마당 선인장 화분·맷돌
        b.set(x, 0, z, 'potted_cactus')
    b.set(0, 0, -10, 'grindstone[face=floor,facing=north]')
    # 치남파: 동쪽 바깥 운하 + 물 위 밭(버드나무 말뚝)
    for x in range(14, 30):                                                  # 운하(물 2칸, 물 위 밭은 1칸 높게)
        for z in range(-26, 3):
            b.set(x, 0, z, st('water', level=0)); b.set(x, -1, z, st('water', level=0)); b.set(x, -2, z, 'mud')
    for (x0, x1) in ((16, 20), (23, 27)):
        for x in range(x0, x1 + 1):
            for z in range(-24, 1):
                b.set(x, -1, z, 'mud'); b.set(x, 0, z, 'farmland[moisture=7]' if x0 < x < x1 else 'mud')
                if x0 < x < x1:
                    b.set(x, 1, z, 'wheat[age=7]' if (z // 3) % 2 else 'carrots[age=7]')
        for z in range(-24, 1, 4):
            for x in (x0, x1):
                b.set(x, 1, z, 'stripped_jungle_log[axis=y]'); b.set(x, 2, z, 'jungle_leaves[distance=7,persistent=true,waterlogged=false]')
    for x in range(21, 22):                                                  # 통나무배
        for z in range(-12, -6):
            b.set(x, 1, z, slab('jungle'))
    return b


def d_ballcourt(seed=4):
    b = Build('구기장', seed)
    for x in range(-14, 15):
        for z in range(-40, 1):
            inI = (abs(x) <= 4 and -34 <= z <= -6) or (abs(x) <= 10 and (-40 <= z <= -35 or -5 <= z <= 0))
            b.set(x, -1, z, PLAST if inI else 'packed_mud')
    for side in (-1, 1):                                                     # 비스듬한 옆벽 + 위 벽
        for z in range(-34, -5):
            for k in range(3):
                x = side * (5 + k)
                b.set(x, k, z, stairs('smooth_sandstone', 'east' if side < 0 else 'west'))
                for yy in range(0, k):
                    b.set(x, yy, z, PLAST)
            for k in range(3, 7):
                b.set(side * 8, k, z, WHITE if k == 6 else RED)
                b.set(side * 9, k, z, WHITE); b.set(side * 9, k - 3, z, PLAST)
            for yy in range(0, 3):
                b.set(side * 9, yy, z, PLAST); b.set(side * 8, yy, z, PLAST)
        # 돌 고리(가운데, 벽에 세운 둥근 테)
        x = side * 7
        for (dy, dz) in ((0, -1), (0, 1), (1, -1), (1, 1), (-1, 0) if False else (2, 0), (2, -1), (2, 1), (0, 0)):
            pass
        for (dy, dz) in ((4, -21), (5, -21), (6, -20), (6, -19), (5, -18), (4, -18), (3, -19), (3, -20)):
            b.set(x, dy, dz, 'smooth_stone')
    for x in range(-14, 15):                                                 # 양 끝 관람 단
        for z in (-40, 0):
            b.set(x, 0, z, PLAST); b.set(x, 1, z, slab('smooth_sandstone'))
    return b


DESIGNS = [('az_a_twin_temple', '바람마을 시안 A. 쌍둥이 신전(템플로 마요르 모티브)', a_twin_temple),
           ('az_b_wind_temple', '바람마을 시안 B. 바람신 원형 신전(에에카틀)', b_wind_temple),
           ('az_c_calpulli', '바람마을 시안 C. 칼풀리 집 마당 + 치남파(물 위 밭)', c_calpulli),
           ('az_d_ballcourt', '바람마을 시안 D. 구기장(틀라치틀리)', d_ballcourt)]

if __name__ == '__main__':
    out = os.path.join(HERE, 'out'); os.makedirs(out, exist_ok=True)
    from PIL import Image
    ims = []
    for key, title, fn in DESIGNS:
        b = fn()
        b.b = {k: v for k, v in b.b.items() if v is not None}
        b.connect()
        (x0, y0, z0), (x1, y1, z1) = b.bounds()
        big = max(x1 - x0, z1 - z0)
        a = 13 if big <= 24 else 10 if big <= 40 else 8
        p = os.path.join(out, key + '.png')
        render(b.b, p, f'{title}  {x1 - x0 + 1}×{z1 - z0 + 1}×높이 {y1 + 1}', a=a)
        ims.append(Image.open(p).convert('RGB'))
        print(key, (x1 - x0 + 1, y1 + 1, z1 - z0 + 1), len(b.b))
    W = max(i.width for i in ims)
    sh = Image.new('RGB', (W, sum(i.height for i in ims)), 'white')
    y = 0
    for i in ims:
        sh.paste(i, (0, y)); y += i.height
    sh.save(os.path.join(out, '시안_모음.png'))
