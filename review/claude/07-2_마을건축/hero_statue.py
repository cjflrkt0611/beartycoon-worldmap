"""칼을 뽑아 하늘로 뻗은 용사의 동상(11/20 사용자 "젤다 왕국의 눈물 지저 동상처럼, 사방향으로").

원작 캐릭터를 옮기지 않은 이 맵의 용사: 투구·흉갑·어깨 갑옷, 등 뒤로 흐르는 망토, 오른손 칼을 수직으로 하늘을 향해 치켜들고
왼손엔 둥근 방패. 지저 석상처럼 어둡고 오래된 돌(심층암·응회암, 군데군데 이끼), 칼날만 밝은 돌로 하늘을 가리킴.
- 받침: 팔각 3단 계단 단 + 명판 + 네 귀 돌 화로
- 높이 약 45칸(받침 6 + 석상 약 26 + 칼 약 13)
- 네 방향: 정면(칼을 든 쪽이 보는 쪽)이 남·동·북·서. 원점 = 받침 가운데 땅 위.
"""
import math
from kit2 import Build, st, stairs, slab, name_of, paste, rot_xz
from ruins3 import nz
import schemlib as _sl
_sl.COL.update({'polished_deepslate': (72, 72, 74), 'deepslate_tiles': (58, 58, 62), 'tuff': (110, 110, 100),
                'polished_tuff': (100, 106, 98), 'moss_block': (89, 109, 45), 'polished_diorite': (200, 200, 200),
                'smooth_quartz': (235, 230, 222), 'gold_block': (240, 200, 50), 'chiseled_tuff_bricks': (98, 102, 92)})

BODY = 'polished_deepslate'
ARMOR = 'deepslate_tiles'
CLOTH = 'tuff'
BLADE = 'smooth_quartz'


def capsule(b, p0, p1, r, mat, rough=0.0):
    x0, y0, z0 = p0; x1, y1, z1 = p1
    L2 = (x1 - x0) ** 2 + (y1 - y0) ** 2 + (z1 - z0) ** 2
    for x in range(int(min(x0, x1) - r - 1), int(max(x0, x1) + r + 2)):
        for y in range(int(min(y0, y1) - r - 1), int(max(y0, y1) + r + 2)):
            for z in range(int(min(z0, z1) - r - 1), int(max(z0, z1) + r + 2)):
                t = 0 if L2 == 0 else max(0, min(1, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0) + (z - z0) * (z1 - z0)) / L2))
                px, py, pz = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t
                if (x - px) ** 2 + (y - py) ** 2 + (z - pz) ** 2 <= (r + rough * nz(b, x * 1.0 + y, z * 1.0, 3, 70)) ** 2:
                    b.set(x, y, z, mat() if callable(mat) else mat)


def ellipsoid(b, c, rx, ry, rz, mat):
    cx, cy, cz = c
    for x in range(int(cx - rx - 1), int(cx + rx + 2)):
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for z in range(int(cz - rz - 1), int(cz + rz + 2)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2 <= 1:
                    b.set(x, y, z, mat() if callable(mat) else mat)


def weather(b, keep=(BLADE, 'gold_block', 'polished_diorite', 'polished_blackstone')):
    """오래된 석상: 윗면 이끼 얼룩, 군데군데 응회암 덩어리."""
    for (x, y, z), s in list(b.b.items()):
        if s in keep or y < 6:
            continue
        n = nz(b, x * 1.0 + y * 0.5, z * 1.0 - y * 0.3, 4, 71)
        if (x, y + 1, z) not in b.b and n > 0.35:
            b.set(x, y, z, 'moss_block')
        elif n < -0.6 and s == BODY:
            b.set(x, y, z, 'polished_tuff')


def statue_south(seed=880):
    b = Build('용사의 동상', seed)
    # ---- 받침: 팔각 3단 + 명판 + 화로 ----
    for k, (r, h) in enumerate(((13, 2), (11, 2), (9, 2))):
        y0 = 2 * k
        for x in range(-r, r + 1):
            for z in range(-r, r + 1):
                if abs(x) + abs(z) <= r * 1.42:
                    for y in range(y0, y0 + h):
                        edge = abs(x) == r or abs(z) == r or abs(x) + abs(z) >= int(r * 1.42)
                        b.set(x, y, z, 'chiseled_tuff_bricks' if edge and (x + z) % 4 == 0 else 'tuff_bricks')
        for x in range(-r, r + 1):                         # 앞 계단(남쪽)
            if abs(x) <= 4:
                b.set(x, y0, r + 1, stairs('tuff_brick', 'north'))
    for x in range(-3, 4):                                  # 명판
        b.set(x, 6, 9, 'polished_tuff' if abs(x) < 3 else 'chiseled_tuff_bricks')
    b.set(0, 7, 9, 'gold_block')
    for (x, z) in ((-10, -10), (10, -10), (-10, 10), (10, 10)):
        for y in range(0, 4):
            b.set(x, y, z, 'chiseled_tuff_bricks' if y == 3 else 'tuff_bricks')
        b.set(x, 4, z, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
    Y = 6                                                   # 석상 발 높이
    # ---- 다리(벌린 자세) + 장화 ----
    capsule(b, (-2.5, Y + 1, 0.5), (-1.6, Y + 9, 0), 1.6, ARMOR)
    capsule(b, (2.5, Y + 1, -0.5), (1.6, Y + 9, 0), 1.6, ARMOR)
    for sx, sz in ((-2.5, 1.0), (2.5, 0.0)):
        ellipsoid(b, (sx, Y + 1, sz), 1.9, 1.2, 2.6, BODY)
    # ---- 허리·흉갑·어깨 ----
    ellipsoid(b, (0, Y + 11, 0), 3.4, 2.4, 2.4, ARMOR)
    ellipsoid(b, (0, Y + 15, 0.2), 4.0, 3.6, 2.6, BODY)
    for x in range(-3, 4):                                  # 허리띠
        for z in range(-3, 4):
            if (x / 3.5) ** 2 + (z / 2.5) ** 2 <= 1.05 and ((x / 3.5) ** 2 + (z / 2.5) ** 2 >= 0.5):
                b.set(x, Y + 11, z, 'gold_block' if (x == 0 and z > 0) else 'polished_blackstone')
    ellipsoid(b, (-4.3, Y + 18, 0), 1.9, 1.5, 1.9, ARMOR)  # 어깨 갑옷
    ellipsoid(b, (4.3, Y + 18, 0), 1.9, 1.5, 1.9, ARMOR)
    # ---- 망토: 어깨에서 등 뒤로 흘러 발치까지(바람에 살짝 날림) ----
    for y in range(Y, Y + 19):
        t = (Y + 19 - y) / 19
        half = 3.5 + 2.5 * t
        back = -2.6 - 2.2 * t * t
        for x in range(int(-half) - 1, int(half) + 2):
            if abs(x) > half:
                continue
            sway = 0.8 * math.sin(x * 0.7 + y * 0.25) * t
            z = int(round(back - 0.6 * (x / half) ** 2 + sway))
            b.set(x, y, z, CLOTH)
            b.set(x, y, z + 1, CLOTH) if t > 0.5 and (x, y, z + 1) not in b.b else None
    # ---- 머리·투구(볏) ----
    capsule(b, (0, Y + 19, 0), (0, Y + 20.5, 0), 1.2, BODY)
    ellipsoid(b, (0, Y + 22.5, 0.3), 2.3, 2.6, 2.4, ARMOR)
    for y in range(Y + 23, Y + 27):                         # 투구 볏
        for z in range(-2, 2):
            if (y - (Y + 23)) + abs(z + 0.5) * 0.8 < 3.5:
                b.set(0, y, z, BODY)
    for x in (-1, 1):                                       # 눈 틈
        b.set(x, Y + 22, 2, 'polished_blackstone')
    # ---- 오른팔: 정면 쪽 하늘로 비스듬히(약 45°) 뻗음 + 손 + 칼(11/20 사용자 "하늘을 향해 사선으로") ----
    import math as _m
    capsule(b, (4.6, Y + 18, 0), (4.4, Y + 22, 2.6), 1.3, ARMOR)        # 위팔(앞·위로)
    capsule(b, (4.4, Y + 22, 2.6), (4.0, Y + 25.5, 5.4), 1.1, BODY)     # 아래팔
    ellipsoid(b, (4.0, Y + 26.5, 6.2), 1.3, 1.3, 1.3, BODY)             # 주먹
    dy, dz = _m.sin(_m.radians(50)), _m.cos(_m.radians(50))              # 칼 방향(위 50°, 앞)
    hx, hy, hz = 4.0, Y + 26.5, 6.2
    for t in range(-4, -1):                                              # 칼자루(주먹 뒤로)
        b.set(4, int(round(hy + dy * t)), int(round(hz + dz * t)), 'polished_blackstone')
    b.set(4, int(round(hy - dy * 4.6)), int(round(hz - dz * 4.6)), 'gold_block')   # 자루 끝
    gy, gz = hy + dy * 1.8, hz + dz * 1.8                                 # 가드(칼과 직각, 좌우로)
    for dx in range(-2, 3):
        b.set(4 + dx, int(round(gy)), int(round(gz)), 'gold_block' if dx == 0 else 'polished_blackstone')
    for i in range(3, 20):                                               # 칼날(앞쪽 하늘로, 끝이 뾰족)
        y = int(round(hy + dy * i)); z = int(round(hz + dz * i))
        b.set(4, y, z, BLADE)
        if i < 17:
            b.set(4, y + 1, z, BLADE) if (4, y + 1, z) not in b.b else None
            b.set(3, y, z, 'polished_diorite'); b.set(5, y, z, 'polished_diorite')
    # ---- 왼팔: 둥근 방패를 앞으로 ----
    capsule(b, (-4.6, Y + 18, 0), (-5.2, Y + 13, 1.0), 1.3, ARMOR)
    capsule(b, (-5.2, Y + 13, 1.0), (-4.6, Y + 10, 2.6), 1.1, BODY)
    for x in range(-9, -1):                                 # 둥근 방패(옆을 보는 원판)
        for y in range(Y + 7, Y + 16):
            d = math.hypot(x + 5.5, y - (Y + 11.5))
            if d <= 4.2:
                b.set(x, y, 4, 'gold_block' if d < 1.0 else ('polished_blackstone' if d > 3.4 else ARMOR))
    weather(b)
    b.connect()
    return b


def _rotated(k, name):
    def f():
        src = statue_south()
        b = Build(name, 880 + k)
        paste(b, src, 0, 0, 0, k, replace=True)
        b.connect()
        return b
    return f


DESIGNS = [
    ('hero_statue_s', '용사의 동상(정면 남쪽)', _rotated(0, '용사의 동상 남')),
    ('hero_statue_w', '용사의 동상(정면 서쪽)', _rotated(1, '용사의 동상 서')),
    ('hero_statue_n', '용사의 동상(정면 북쪽)', _rotated(2, '용사의 동상 북')),
    ('hero_statue_e', '용사의 동상(정면 동쪽)', _rotated(3, '용사의 동상 동')),
]
