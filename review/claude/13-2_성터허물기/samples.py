"""평야 성터 고르기용 작은 샘플 6종(12/02 사용자 "어렵네, 샘플을 여러 개 만들어 줄래?"). 같은 크기(약 120×120)·같은 성 뼈대에서
허물어진 '방식'만 다르게. 고른 방식으로 실제 크기(지금 성터 자리 약 490×370) 성터를 만든다.

S1 터만(유적지)      : 성벽·탑 = 흙 둔덕 고리, 건물 = 바닥 기초선, 본성 한 모서리만 높게(올드 세럼·코프)
S2 밑동만            : 돌 성벽·탑이 땅 위 0–4칸 밑동, 드문 토막 6–10, 발치 잔해(10차 방식)
S3 언덕 위 벽 조각    : 낮은 언덕 위, 성벽은 군데군데 3–9칸 남은 조각, 문루 반쪽 서 있음(디나스 브란)
S4 허물어진 본성      : 둘레는 낮은 성벽, 가운데 큰 본성이 반으로 갈라져 한쪽만 높게, 무너진 덩어리가 기울어 누움(코프·케닐워스)
S5 숲에 묻힌 성       : 성벽 4–10칸이 이끼·덩굴에 덮이고 안뜰에 나무가 자람(길 위는 비움)
S6 물에 잠긴 성       : 얕은 호수에 잠긴 성 — 물 위로 성벽 윗부분·탑 밑동이 솟고, 둑길 하나로 들어감
공통: 길(문 → 안뜰 → 본성) 폭 ±2 위에는 나무·잔해 없음.
실행: python -I samples.py → out/샘플_S1.png … out/샘플_모음.png
"""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '07-2_마을건축'))
sys.path.insert(0, os.path.join(HERE, '..', '07-1_경유구조물'))
from kit2 import Build, stairs, slab, st  # noqa: E402
from schemlib import render  # noqa: E402
import schemlib as _sl  # noqa: E402
_sl.COL.update({'grass_block': (110, 150, 70), 'dirt': (120, 86, 58), 'coarse_dirt': (110, 80, 56), 'gravel': (128, 122, 118),
                'moss_carpet': (96, 128, 54), 'oak_leaves': (60, 110, 40), 'mossy_cobblestone': (104, 122, 96), 'vine': (72, 140, 40),
                'water': (60, 110, 200), 'lily_pad': (40, 120, 40), 'mud': (110, 90, 72), 'clay': (150, 155, 170), 'podzol': (100, 70, 40), 'moss_block': (90, 120, 50), 'oak_log': (100, 80, 50), 'azalea_leaves': (90, 130, 50),
                'stone_bricks': (124, 122, 120), 'cracked_stone_bricks': (118, 116, 112), 'mossy_stone_bricks': (104, 122, 96),
                'cobblestone': (122, 122, 122), 'andesite': (136, 136, 136), 'chiseled_stone_bricks': (120, 120, 116)})
STONE = {'stone_bricks': 4, 'mossy_stone_bricks': 2, 'cracked_stone_bricks': 2, 'cobblestone': 1, 'andesite': 1}
GRASS = 'grass_block[snowy=false]'

# 공통 뼈대: 네모에 가까운 성벽(56×56, 모서리 둥근 탑 4) + 남문 문루 + 북동 본성(18×18) + 안뜰 건물 3
WALL = 28
TOWERS = [(-WALL, -WALL), (WALL, -WALL), (-WALL, WALL), (WALL, WALL)]
KEEP = (12, -12, 9)          # 가운데 x, z, 반폭
HALLS = [(-14, -8, 8, 5), (-12, 12, 6, 4), (10, 14, 5, 4)]   # 가운데 x, z, 반폭 x, 반폭 z


def noise(x, z, k=0):
    return 0.5 + 0.25 * math.sin(x * 0.37 + z * 0.21 + k) + 0.25 * math.sin(x * 0.13 - z * 0.41 + 2 * k)


def road_cells():
    out = set()
    for z in range(-12, 60):                      # 남문 → 안뜰 → 본성 앞
        for dx in range(-2, 3):
            out.add((dx, z))
    for x in range(0, 13):
        for dz in range(-2, 3):
            out.add((x, -2 + dz))
    return out


def wall_cells():
    """성벽 선(두께 3) + 모서리 탑(반지름 5) + 남문 자리 칸들 → {(x,z): 종류}."""
    c = {}
    for t in range(-WALL, WALL + 1):
        for k in (-1, 0, 1):
            for (x, z) in ((t, -WALL + k), (t, WALL + k), (-WALL + k, t), (WALL + k, t)):
                c[(x, z)] = 'wall'
    for (tx, tz) in TOWERS:
        for x in range(tx - 5, tx + 6):
            for z in range(tz - 5, tz + 6):
                if math.hypot(x - tx, z - tz) <= 5.3:
                    c[(x, z)] = 'tower'
    for x in range(-6, 7):                        # 남문 문루
        for z in range(WALL - 3, WALL + 5):
            if abs(x) >= 3:
                c[(x, z)] = 'gate'
            else:
                c.pop((x, z), None)
    return c


def put_col(B, x, z, h, rng, y0=0, mat=None):
    for y in range(y0, y0 + h):
        B[(x, y, z)] = mat or rng.choice([k for k, w in STONE.items() for _ in range(w)])


def ground(B, r=64):
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            B.setdefault((x, -1, z), GRASS)


def lay_road(B, road, mat=('gravel', 'coarse_dirt', 'coarse_dirt', 'stone_bricks')):
    rng = random.Random(3)
    for (x, z) in road:
        B[(x, -1, z)] = rng.choice(mat)
        for y in range(0, 12):
            B.pop((x, y, z), None)


def foundation_rect(B, cx, cz, hx, hz, rng, h=(1, 2)):
    for x in range(cx - hx, cx + hx + 1):
        for z in range(cz - hz, cz + hz + 1):
            if x in (cx - hx, cx + hx) or z in (cz - hz, cz + hz):
                if rng.random() < 0.85:
                    put_col(B, x, z, rng.choice(h), rng)


def rubble(B, rng, n, x0, x1, z0, z1, road):
    for _ in range(n):
        x, z = rng.randint(x0, x1), rng.randint(z0, z1)
        if (x, z) in road:
            continue
        y = 0
        while (x, y, z) in B:
            y += 1
        if y < 4:
            B[(x, y, z)] = rng.choice(['cobblestone', 'mossy_cobblestone', 'cracked_stone_bricks', 'stone_brick_slab[type=bottom,waterlogged=false]'])


def tree(B, x, z, rng, y0=0):
    h = rng.randint(6, 9)
    for y in range(y0, y0 + h):
        B[(x, y, z)] = 'oak_log[axis=y]'
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            for dy in range(-2, 2):
                if dx * dx + dz * dz + 2 * dy * dy <= 10 and (x + dx, y0 + h + dy, z + dz) not in B:
                    B[(x + dx, y0 + h + dy, z + dz)] = 'oak_leaves[distance=7,persistent=true,waterlogged=false]'


# ------------------------------------------------------------------ 샘플
def s1_site():
    b = Build('S1 터만', 1); B = b.b; rng = b.rng; road = road_cells(); ground(B)
    for (x, z), kind in wall_cells().items():                       # 흙 둔덕 고리
        d = min(abs(abs(x) - WALL), abs(abs(z) - WALL))
        h = 5 if kind == 'tower' else max(1, 4 - d)
        for y in range(0, h):
            B[(x, y, z)] = 'dirt'
        B[(x, h - 1, z)] = GRASS
        if rng.random() < 0.05:
            B[(x, h - 1, z)] = 'mossy_cobblestone'
    kx, kz, r = KEEP
    for x in range(kx - r - 4, kx + r + 5):                           # 본성 둔덕
        for z in range(kz - r - 4, kz + r + 5):
            h = max(0, 4 - max(0, max(abs(x - kx), abs(z - kz)) - r))
            for y in range(0, h):
                B[(x, y, z)] = 'dirt'
            if h:
                B[(x, h - 1, z)] = GRASS
    foundation_rect(B, kx, kz, r, r, rng)
    for x in range(kx - r, kx - r + 5):                               # 한 모서리만 높게
        for z in range(kz + r - 4, kz + r + 1):
            if x == kx - r or z == kz + r:
                put_col(B, x, z, int(10 + 6 * noise(x, z)), rng, y0=4)
    for (cx, cz, hx, hz) in HALLS:
        foundation_rect(B, cx, cz, hx, hz, rng)
    lay_road(B, road)
    return b


def s2_stubs():
    b = Build('S2 밑동만', 2); B = b.b; rng = b.rng; road = road_cells(); ground(B)
    for (x, z), kind in wall_cells().items():
        h = int(4.5 * noise(x, z) ** 2) + (1 if kind == 'tower' else 0)
        if noise(x, z, 3) > 0.9:
            h = 6 + int(4 * noise(x, z, 5))
        put_col(B, x, z, h, rng)
    kx, kz, r = KEEP
    for x in range(kx - r, kx + r + 1):
        for z in range(kz - r, kz + r + 1):
            if x in (kx - r, kx + r) or z in (kz - r, kz + r):
                put_col(B, x, z, int(5 * noise(x, z, 1) ** 2) + 1, rng)
    for (cx, cz, hx, hz) in HALLS:
        foundation_rect(B, cx, cz, hx, hz, rng, (1, 2, 3))
    rubble(B, rng, 500, -WALL - 6, WALL + 6, -WALL - 6, WALL + 6, road)
    lay_road(B, road)
    return b


def s3_hill():
    b = Build('S3 언덕 위 벽 조각', 3); B = b.b; rng = b.rng; road = road_cells(); ground(B)
    for x in range(-60, 61):                                         # 낮은 언덕
        for z in range(-60, 61):
            h = max(0, int(8 - 8 * (math.hypot(x, z) / 58) ** 2 + 1.5 * (noise(x * 0.4, z * 0.4, 7) - 0.5)))
            for y in range(0, h):
                B[(x, y, z)] = 'dirt'
            if h:
                B[(x, h - 1, z)] = 'andesite' if noise(x * 0.3, z * 0.3, 9) > 0.9 else GRASS   # 드문 바위 무리(고리 무늬 없게)
    def gy(x, z):
        y = 0
        while (x, y, z) in B:
            y += 1
        return y
    for (x, z), kind in wall_cells().items():
        seg = noise(x, z, 2) > 0.55 or kind in ('gate', 'tower') and noise(x, z, 4) > 0.4
        h = int(3 + 6 * noise(x * 0.5, z * 0.5, 1)) if seg else rng.choice((0, 1))
        if kind == 'gate' and x < 0:
            h = 12                                                    # 문루 왼쪽 반 서 있음
        put_col(B, x, z, h, rng, y0=gy(x, z))
    kx, kz, r = KEEP
    for x in range(kx - r, kx + r + 1):
        for z in range(kz - r, kz + r + 1):
            if x in (kx - r, kx + r) or z in (kz - r, kz + r):
                put_col(B, x, z, int(2 + 5 * noise(x, z, 6)), rng, y0=gy(x, z))
    rubble(B, rng, 250, -WALL - 6, WALL + 6, -WALL - 6, WALL + 6, road)
    for (x, z) in road:
        y = gy(x, z)
        for yy in range(y, y + 10):
            if B.get((x, yy, z)) not in (None, 'dirt', GRASS):
                B.pop((x, yy, z), None)
        B[(x, gy(x, z) - 1, z)] = 'coarse_dirt'
    return b


def s4_keep():
    b = Build('S4 허물어진 본성', 4); B = b.b; rng = b.rng; road = road_cells(); ground(B)
    for (x, z), kind in wall_cells().items():
        put_col(B, x, z, 1 + int(3 * noise(x, z)), rng)
    kx, kz, r = KEEP
    for x in range(kx - r, kx + r + 1):                              # 큰 본성: 서쪽 반만 높게(갈라진 선 들쭉날쭉)
        for z in range(kz - r, kz + r + 1):
            if not (x in (kx - r, kx + r) or z in (kz - r, kz + r)):
                continue
            split = kx - 1 + int(3 * math.sin(z * 0.7))
            h = int(26 + 4 * noise(x, z)) if x <= split else int(2 + 3 * noise(x, z, 2))
            for y in range(0, h):
                win = (y % 7 == 4) and (x == kx - r or z in (kz - r, kz + r)) and (x + z) % 4 == 0
                if not win:
                    B[(x, y, z)] = rng.choice(['stone_bricks', 'stone_bricks', 'cracked_stone_bricks', 'mossy_stone_bricks'])
    for k in range(9):                                               # 무너진 덩어리: 기울어 누운 벽 판
        for t in range(10):
            x, z = kx + r + 3 + t, kz - 4 + k
            y = max(0, 6 - t // 2)
            for yy in range(0, y):
                B[(x, yy, z)] = rng.choice(['stone_bricks', 'cracked_stone_bricks', 'cobblestone'])
    for (cx, cz, hx, hz) in HALLS:
        foundation_rect(B, cx, cz, hx, hz, rng)
    rubble(B, rng, 300, kx - r - 6, kx + r + 16, kz - r - 6, kz + r + 6, road)
    lay_road(B, road)
    return b


def s5_forest():
    b = Build('S5 숲에 묻힌 성', 5); B = b.b; rng = b.rng; road = road_cells(); ground(B)
    for (x, z), kind in wall_cells().items():
        h = int(4 + 6 * noise(x, z)) + (3 if kind == 'tower' else 0)
        for y in range(0, h):
            B[(x, y, z)] = rng.choice(['mossy_stone_bricks', 'mossy_stone_bricks', 'mossy_cobblestone', 'stone_bricks'])
        if rng.random() < 0.6:
            B[(x, h, z)] = 'moss_carpet'
    kx, kz, r = KEEP
    for x in range(kx - r, kx + r + 1):
        for z in range(kz - r, kz + r + 1):
            if x in (kx - r, kx + r) or z in (kz - r, kz + r):
                for y in range(0, int(8 + 8 * noise(x, z, 1))):
                    B[(x, y, z)] = rng.choice(['mossy_stone_bricks', 'mossy_cobblestone', 'cracked_stone_bricks'])
    for (x, y, z), v in list(B.items()):                            # 성벽 바깥 면 덩굴
        if 'mossy' in v and y > 1 and rng.random() < 0.25:
            for dx, dz, f in ((1, 0, 'west'), (-1, 0, 'east'), (0, 1, 'north'), (0, -1, 'south')):
                q = (x + dx, y, z + dz)
                if q not in B and rng.random() < 0.5:
                    B[q] = st('vine', east=f == 'east', north=f == 'north', south=f == 'south', up=False, west=f == 'west')
                    break
    for (cx, cz, hx, hz) in HALLS:
        foundation_rect(B, cx, cz, hx, hz, rng, (2, 3, 4))
    trees = 0
    for _ in range(300):                                             # 안뜰·성벽 둘레 나무(길에서 4칸↑)
        if trees >= 14:
            break
        x, z = rng.randint(-WALL - 10, WALL + 10), rng.randint(-WALL - 10, WALL + 10)
        if any((x + dx, z + dz) in road for dx in range(-4, 5) for dz in range(-4, 5)) or (x, 0, z) in B:
            continue
        tree(B, x, z, rng); trees += 1
    lay_road(B, road, ('coarse_dirt', 'podzol', 'coarse_dirt', 'mossy_cobblestone'))
    return b


def s6_water():
    b = Build('S6 물에 잠긴 성', 6); B = b.b; rng = b.rng; road = set()
    for x in range(-60, 61):                                         # 얕은 호수(물 높이 y=3, 바닥 y=0)
        for z in range(-60, 61):
            if math.hypot(x, z) <= 56:
                B[(x, -1, z)] = rng.choice(['mud', 'gravel', 'clay'])
                for y in range(0, 4):
                    B[(x, y, z)] = 'water[level=0]'
            else:
                B[(x, -1, z)] = GRASS
                for y in range(0, 4):
                    B[(x, y, z)] = 'dirt'
                B[(x, 3, z)] = GRASS
    for z in range(WALL + 2, 61):                                    # 둑길
        for dx in range(-2, 3):
            for y in range(0, 4):
                B[(dx, y, z)] = 'stone_bricks'
            road.add((dx, z))
    for (x, z), kind in wall_cells().items():
        h = 4 + int(5 * noise(x, z)) + (3 if kind == 'tower' else 0)
        if noise(x, z, 3) < 0.35:
            h = 3 + rng.choice((0, 1))                               # 물 위로 겨우 드러난 곳
        put_col(B, x, z, h, rng)
    kx, kz, r = KEEP
    for x in range(kx - r, kx + r + 1):
        for z in range(kz - r, kz + r + 1):
            if x in (kx - r, kx + r) or z in (kz - r, kz + r):
                put_col(B, x, z, int(8 + 8 * noise(x, z, 1)), rng)
            elif (x + z) % 3 == 0:
                B[(x, 3, z)] = 'stone_brick_slab[type=bottom,waterlogged=true]'
    for (cx, cz, hx, hz) in HALLS:
        for x in range(cx - hx, cx + hx + 1):
            for z in range(cz - hz, cz + hz + 1):
                if (x in (cx - hx, cx + hx) or z in (cz - hz, cz + hz)) and rng.random() < 0.8:
                    put_col(B, x, z, rng.choice((4, 5)), rng)
    for (x, z) in list(road):
        B[(x, 3, z)] = 'stone_bricks'
    for _ in range(40):
        x, z = rng.randint(-50, 50), rng.randint(-50, 50)
        if B.get((x, 3, z), '').startswith('water'):
            B[(x, 4, z)] = 'lily_pad'
    return b


DESIGNS = [('S1', 'S1 터만 — 흙 둔덕 고리·기초선·본성 한 모서리', s1_site),
           ('S2', 'S2 밑동만 — 돌 성벽·탑 밑동 0–4칸·잔해', s2_stubs),
           ('S3', 'S3 언덕 위 벽 조각 — 군데군데 3–9칸 벽·문루 반쪽', s3_hill),
           ('S4', 'S4 허물어진 본성 — 낮은 성벽 + 반으로 갈라진 큰 본성', s4_keep),
           ('S5', 'S5 숲에 묻힌 성 — 이끼·덩굴 성벽, 안뜰 나무(길 위 비움)', s5_forest),
           ('S6', 'S6 물에 잠긴 성 — 얕은 호수 위로 솟은 성벽·탑, 둑길', s6_water)]

if __name__ == '__main__':
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np
    out = os.path.join(HERE, 'out'); os.makedirs(out, exist_ok=True)
    tiles = []
    for key, title, fn in DESIGNS:
        b = fn()
        b.b = {(x, y + 2, z): v for (x, y, z), v in b.b.items() if v}     # 그림에서 땅 면까지 보이게 2칸 올림
        b.connect()
        p = os.path.join(out, f'샘플_{key}.png')
        render(b.b, p, title, a=6)
        im = Image.open(p).convert('RGB')
        g = np.asarray(im)[30:]
        bg = (np.abs(g.astype(int) - 250).sum(2) < 8).all(0)           # 위에서 아래까지 전부 바탕색인 세로줄 = 그림 사이 틈
        x1 = next(i for i in range(60, len(bg)) if bg[i])
        t = im.crop((0, 30, x1, im.height))
        a2 = np.asarray(t.convert('L')); rows = np.where((a2 < 235).sum(1) > 3)[0]; cols = np.where((a2 < 235).sum(0) > 3)[0]
        t = t.crop((cols.min(), rows.min(), cols.max() + 1, rows.max() + 1))
        tiles.append((title, t))
        print(key, len(b.b))
    W = max(t.width for _, t in tiles); H = max(t.height for _, t in tiles)
    tiles = [(ti, t.resize((W, int(t.height * W / t.width)))) for ti, t in tiles]
    H = max(t.height for _, t in tiles)
    sheet = Image.new('RGB', (W * 3, (H + 36) * 2), 'white')
    d = ImageDraw.Draw(sheet); f = ImageFont.truetype('malgun.ttf', 22)
    for i, (title, t) in enumerate(tiles):
        x, y = (i % 3) * W, (i // 3) * (H + 36)
        d.text((x + 8, y + 6), title, fill=(0, 0, 0), font=f)
        sheet.paste(t, (x, y + 36))
    sheet.thumbnail((3000, 2000)); sheet.save(os.path.join(out, '샘플_모음.png')); print(sheet.size)
