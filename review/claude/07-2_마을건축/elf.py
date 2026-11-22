"""엘프마을 건축물 10종(09-1, 11/22 사용자): 숲속 아이들이 사는 아늑하고 작은 마을.

분위기 참고: 시간의 오카리나 코키리 숲처럼 '속을 파낸 큰 그루터기·통나무 집, 나무 위 오두막과 덩굴·사다리, 둥근 문,
이끼·버섯, 은은한 불빛'. 원작 건물·배치·인물·문양은 옮기지 않은 독자 디자인.
특수 건축물(무역·상점·대장간·연금술·요리) 없음 — 10종 모두 사는 집·마을 풍경 건물.

크기: 바닥 지름 7–15, 높이 8–20(나무 위 집은 줄기 포함 25 이하). 엘프 고목(1125,2745)보다 훨씬 작게.
재질: 그루터기 = 짙은 참나무·참나무 나무 블록(껍질 면), 뿌리 = 맹그로브 뿌리 + 누운 나무 블록, 이끼 블록·이끼 카펫.
지붕 = 잎·이끼·버섯 블록. 문 = 바깥 문틀(벗긴 나무 기둥 + 거꾸로 계단 어깨)로 둥글게. 창은 rules(windowplan)가
원형 몸체 규칙(동서남북 곧은 구간 가운데)으로 낸다. 빛 = 발광 열매 덩굴·초롱.
원점 = 앞(남쪽) 가운데 땅 위(y=0 발 칸, y=-1 땅 윗면).
"""
import math
from kit2 import Build, st, stairs, slab, log, door, M, name_of  # noqa: F401
from kit import disk, ring
import schemlib as _sl

_sl.COL.update({'dark_oak_wood': (60, 46, 30), 'oak_wood': (109, 85, 50), 'stripped_dark_oak_wood': (96, 72, 44),
                'mangrove_roots': (74, 59, 38), 'moss_block': (90, 120, 50), 'moss_carpet': (96, 128, 54),
                'oak_leaves': (60, 110, 40), 'azalea_leaves': (90, 130, 50), 'flowering_azalea_leaves': (120, 140, 90),
                'red_mushroom_block': (200, 50, 46), 'mushroom_stem': (204, 196, 180), 'shroomlight': (240, 150, 70),
                'cave_vines_plant': (90, 120, 40), 'cave_vines': (230, 170, 60), 'dark_oak_log': (60, 46, 30),
                'rooted_dirt': (130, 96, 70), 'mossy_cobblestone': (104, 122, 96), 'lily_pad': (40, 120, 40),
                'pink_petals': (240, 170, 200), 'spruce_fence': (100, 74, 42), 'brown_mushroom': (150, 110, 80),
                'red_mushroom': (200, 40, 40), 'glass_pane': (180, 220, 240), 'spruce_planks': (114, 84, 48)})

BARK = 'dark_oak_wood[axis=y]'
BARK_O = 'oak_wood[axis=y]'
STRIP = 'stripped_dark_oak_wood[axis=y]'
PLANK = 'spruce_planks'
FLOOR = 'dark_oak_planks'
ROOT = 'mangrove_roots[waterlogged=false]'
MOSS = 'moss_block'
MOSSC = 'moss_carpet'


def LEAF(k='oak'):
    return f'{k}_leaves[distance=7,persistent=true,waterlogged=false]'


def BERRY(top=False):
    return 'cave_vines[age=25,berries=true]' if top else 'cave_vines_plant[berries=true]'


# ------------------------------------------------------------------ 공통 도구
def bark_mix(b):
    return M(b, {BARK: 8, BARK_O: 2})


def stump(b, cx, cz, r, h, floor=FLOOR, rim=True, bark=None):
    """속을 파낸 그루터기 벽(둥근 껍질 벽) + 안 바닥 + 위 들쭉날쭉한 테. 반환: 벽 칸 목록."""
    m = bark or bark_mix(b)
    rg = ring(cx, cz, r)
    for y in range(-1, h):
        for (x, z) in rg:
            b.set(x, y, z, m())
    for (x, z) in disk(cx, cz, r - 1):
        b.set(x, -1, z, floor)
        b.set(x, -2, z, 'dirt')
    if rim:                                                             # 잘린 테: 바깥 껍질 1–2칸 들쭉날쭉
        for (x, z) in rg:
            k = b.rng.random()
            if k < 0.45:
                b.set(x, h, z, m())
                if k < 0.12:
                    b.set(x, h + 1, z, m())
    return rg


def moss_cap(b, cx, cz, r, y, leaf=True):
    """그루터기 위 지붕: 판자 천장 + 이끼 둔덕 + 잎 테(잎은 바깥 한 칸 처마)."""
    for (x, z) in disk(cx, cz, r - 1):
        b.set(x, y, z, PLANK)                                          # 천장(속 막음)
    for (x, z) in disk(cx, cz, r - 1):
        b.set(x, y + 1, z, MOSS)
    for (x, z) in disk(cx, cz, max(1, r - 3)):
        b.set(x, y + 2, z, MOSS)
    for (x, z) in disk(cx, cz, r - 1):
        top = y + 2 if (x - cx) ** 2 + (z - cz) ** 2 <= (r - 3 + 0.5) ** 2 else y + 1
        if b.rng.random() < 0.55 and (x, top + 1, z) not in b.b:
            b.set(x, top + 1, z, MOSSC)
    if leaf:
        for (x, z) in ring(cx, cz, r + 1):
            if b.rng.random() < 0.8:
                b.set(x, y + 1, z, LEAF('azalea' if b.rng.random() < 0.6 else 'flowering_azalea'))
        for (x, z) in ring(cx, cz, r):
            b.set(x, y + 2, z, LEAF('azalea'))
    # 버섯 몇
    for _ in range(3):
        a = b.rng.random() * 2 * math.pi
        x, z = round(cx + (r - 2) * math.cos(a)), round(cz + (r - 2) * math.sin(a))
        for yy in range(y + 4, y, -1):
            if (x, yy - 1, z) in b.b and (x, yy, z) not in b.b:
                b.set(x, yy, z, b.rng.choice(['red_mushroom', 'brown_mushroom']))
                break


def roots(b, cx, cz, r, n=7, skip=(math.pi / 2,), reach=3):
    """그루터기 밑동에서 뻗은 뿌리: 누운 나무 블록 1–2칸 + 맹그로브 뿌리. skip 방향(라디안, 문 쪽)은 비움."""
    for i in range(n):
        a = 2 * math.pi * (i + b.rng.random() * 0.5) / n
        if any(abs((a - s + math.pi) % (2 * math.pi) - math.pi) < 0.55 for s in skip):
            continue
        dx, dz = math.cos(a), math.sin(a)
        for k in range(1, reach + 1):
            x, z = round(cx + (r + k) * dx), round(cz + (r + k) * dz)
            if (x, 0, z) in b.b:
                continue
            if k <= 1:
                ax = 'x' if abs(dx) > abs(dz) else 'z'
                b.set(x, 0, z, f'dark_oak_wood[axis={ax}]')
            elif k == 2:
                b.set(x, 0, z, ROOT)
            else:
                b.set(x, -1, z, 'rooted_dirt')
                if b.rng.random() < 0.5:
                    b.set(x, 0, z, MOSSC)


def round_door(b, x, z, face='south', wood='spruce', y=0):
    """벽 칸 (x, y, z)에 문 + 바깥에 둥근 문틀(벗긴 나무 기둥 2 + 위 거꾸로 계단 어깨 + 가운데 반블록)."""
    fx, fz = {'south': (0, 1), 'north': (0, -1), 'east': (1, 0), 'west': (-1, 0)}[face]
    sx, sz = abs(fz), abs(fx)
    door(b, x, y, z, face, wood)
    ox, oz = x + fx, z + fz
    for k in (1, -1):
        for dy in (0, 1):
            b.set(ox + sx * k, y + dy, oz + sz * k, STRIP)
    left = {'south': 'west', 'north': 'east', 'east': 'south', 'west': 'north'}[face]
    right = {'west': 'east', 'east': 'west', 'south': 'north', 'north': 'south'}[left]
    b.set(ox - sx, y + 2, oz - sz, stairs('dark_oak', left if sx else ('north' if face == 'east' else 'south'), 'top'))
    b.set(ox + sx, y + 2, oz + sz, stairs('dark_oak', right if sx else ('south' if face == 'east' else 'north'), 'top'))
    b.set(ox, y + 2, oz, slab('dark_oak', 'top'))
    for dy in (0, 1):                                                   # 문 앞뒤 비움
        b.set(ox, y + dy, oz, None)
        b.set(x - fx, y + dy, z - fz, None)


def clear_disk(b, cx, cz, r, y0, y1):
    for (x, z) in disk(cx, cz, r):
        for y in range(y0, y1 + 1):
            b.set(x, y, z, None)


def hang_berries(b, pts, ymax):
    """잎·이끼 아래로 늘어진 발광 열매 덩굴(2–3칸)."""
    for (x, z) in pts:
        y = ymax
        while y > 0 and (x, y, z) not in b.b:
            y -= 1
        if y <= 2 or (x, y - 1, z) in b.b:
            continue
        n = b.rng.choice([2, 2, 3])
        for k in range(1, n + 1):
            if (x, y - k, z) in b.b or y - k < 2:
                break
            b.set(x, y - k, z, BERRY(top=(k == n)))


def interior(b, cx, cz, r, y=0, bed_face='east'):
    """안 살림: 침대, 상자, 작업대, 화분, 매단 초롱(천장 있으면). 문 앞(남쪽)은 비움."""
    spots = [(cx - r + 2, cz - 1), (cx - r + 2, cz)]
    (x1, z1), (x2, z2) = spots
    if (x1, y, z1) not in b.b and (x2, y, z2) not in b.b:
        b.set(x1, y, z1, st('red_bed', facing='north', occupied=False, part='head'))
        b.set(x2, y, z2, st('red_bed', facing='north', occupied=False, part='foot'))
    for (x, z, s) in ((cx + r - 2, cz - 1, st('chest', facing='west', type='single', waterlogged=False)),
                      (cx + r - 2, cz, 'crafting_table'), (cx, cz - r + 2, 'potted_red_mushroom'),
                      (cx + 1, cz - r + 2, st('barrel', facing='up', open=False))):
        if (x, y, z) not in b.b and (x, y - 1, z) in b.b:
            b.set(x, y, z, s)


def lantern_at(b, x, y, z):
    if (x, y + 1, z) in b.b and (x, y, z) not in b.b:
        b.set(x, y, z, st('lantern', hanging=True, waterlogged=False))


def finish(b):
    """앞 가장자리를 z=0 으로, 가운데 x=0."""
    xs = [p[0] for p in b.b]
    zmax = max(p[2] for p in b.b)
    ox = (min(xs) + max(xs)) // 2
    b.connect()
    b.shift(-ox, -zmax)
    return b


# ------------------------------------------------------------------ 10종
def e1_stump(seed=901):
    """① 작은 그루터기 집: 지름 9, 한 칸 방, 이끼 둔덕 지붕."""
    b = Build('엘프 작은 그루터기 집', seed)
    stump(b, 0, 0, 4, 5)
    moss_cap(b, 0, 0, 4, 5)
    round_door(b, 0, 4, 'south')
    roots(b, 0, 0, 4)
    interior(b, 0, 0, 4)
    lantern_at(b, 0, 4, 0)
    hang_berries(b, [(5, 0), (-5, 0), (0, -5), (4, -3)], 7)
    return finish(b)


def e2_stump_big(seed=902):
    """② 큰 그루터기 2층 집(지름 13): 2층 마루, 안쪽 곧은 계단(북쪽 벽을 따라), 잎 지붕."""
    b = Build('엘프 큰 그루터기 2층 집', seed)
    R = 6
    stump(b, 0, 0, R, 11)
    for (x, z) in disk(0, 0, R - 1):                                    # 2층 마루(윗면 y=6)
        b.set(x, 5, z, PLANK)
    for k in range(6):                                                  # 계단: 서→동 오름(북쪽 안벽), 위 구멍
        x = -3 + k
        b.set(x, k, -4, stairs('spruce', 'east'))
        for yy in range(k + 1, k + 4):
            if yy >= 5 or (x, yy, -4) in b.b:
                b.set(x, yy, -4, None)
        if k >= 1:
            b.set(x, 5, -3, None) if k >= 4 else None
    for x in range(-3, 3):
        b.set(x, 5, -4, None)
    for x in range(-3, 2):                                              # 2층 구멍 둘레 난간
        b.set(x, 6, -3, st('spruce_fence'))
    moss_cap(b, 0, 0, R, 11)
    round_door(b, 0, R, 'south')
    roots(b, 0, 0, R, n=9)
    interior(b, 0, 1, 4)
    for (x, z, s) in ((-3, 2, st('red_bed', facing='north', occupied=False, part='head')),
                      (-3, 3, st('red_bed', facing='north', occupied=False, part='foot')),
                      (3, 2, 'bookshelf'), (3, 1, 'bookshelf'), (0, 3, 'potted_fern')):
        b.set(x, 6, z, s)
    lantern_at(b, 0, 4, 1)
    lantern_at(b, 0, 10, 0)
    hang_berries(b, [(7, 0), (-7, 1), (2, -7), (-4, 6), (5, 5)], 13)
    return finish(b)


def e3_twin_stump(seed=903):
    """③ 두 그루터기를 이은 집: 큰 그루터기(지름 9) + 작은 그루터기(지름 7)를 이끼 지붕 통로로 이음."""
    b = Build('엘프 두 그루터기 집', seed)
    stump(b, -6, 0, 4, 6)
    stump(b, 5, -1, 3, 5)
    for x in range(-2, 3):                                              # 통로(벽 판자, 지붕 이끼·잎)
        for z in (-2, 2):
            for y in range(0, 4):
                b.set(x, y, z, PLANK if x not in (-2, 2) else STRIP)
        for z in range(-1, 2):
            b.set(x, -1, z, FLOOR)
            for y in range(0, 4):
                b.set(x, y, z, None)
        for z in range(-2, 3):
            b.set(x, 4, z, PLANK)
            b.set(x, 5, z, MOSS if abs(z) < 2 else LEAF('azalea'))
        b.set(x, 6, 0, MOSSC)
    for (x, z) in ((-2, -1), (-2, 0), (-2, 1), (2, -1), (2, 0), (2, 1)):  # 그루터기 벽에 통로 구멍
        for y in range(0, 3):
            b.set(x, y, z, None)
    for y in range(0, 3):
        for z in (-1, 0, 1):
            b.set(-3, y, z, None)
            b.set(3, y, z, None)
    moss_cap(b, -6, 0, 4, 6)
    moss_cap(b, 5, -1, 3, 5)
    round_door(b, -6, 4, 'south')
    roots(b, -6, 0, 4, skip=(math.pi / 2, 0.0))
    roots(b, 5, -1, 3, n=5, skip=(math.pi,))
    interior(b, -6, 0, 4)
    for (x, z, s) in ((6, -3, st('red_bed', facing='north', occupied=False, part='head')),
                      (6, -2, st('red_bed', facing='north', occupied=False, part='foot')), (4, -3, 'potted_red_tulip')):
        b.set(x, 0, z, s)
    lantern_at(b, -6, 5, 0); lantern_at(b, 5, 4, -1); lantern_at(b, 0, 3, 0)
    hang_berries(b, [(-11, 0), (9, -1), (0, 3), (0, -3), (-6, -5)], 9)
    return finish(b)


def _tree(b, x0, z0, top, w=2):
    """나무 위 집 줄기(2×2 껍질) + 밑동 뿌리."""
    for y in range(-1, top):
        for dx in range(w):
            for dz in range(w):
                b.set(x0 + dx, y, z0 + dz, BARK)
    roots(b, x0 + 0.5, z0 + 0.5, 1, n=6, skip=(math.pi / 2,), reach=3)


def _deck(b, cx, cz, r, y, rail_skip=()):
    """마루(윗면 y+1 = 발 칸 y+1) + 둘레 난간 + 밑 버팀(줄기 쪽으로 기운 울타리)."""
    for (x, z) in disk(cx, cz, r):
        b.set(x, y, z, PLANK)
    for (x, z) in ring(cx, cz, r):
        if (x, z) not in rail_skip:
            b.set(x, y + 1, z, st('spruce_fence'))


def _hut(b, cx, cz, r, y, h, door_face='south'):
    """마루 위 둥근 오두막: 판자 벽 + 네 귀 벗긴 나무 기둥, 판자 천장, 잎 덮개."""
    rg = ring(cx, cz, r)
    for yy in range(y, y + h):
        for (x, z) in rg:
            post = (x == cx and abs(z - cz) == r) or (z == cz and abs(x - cx) == r)
            b.set(x, yy, z, STRIP if post else PLANK)
    for (x, z) in disk(cx, cz, r - 1):
        for yy in range(y, y + h):
            b.set(x, yy, z, None)
    for (x, z) in disk(cx, cz, r):
        b.set(x, y + h, z, PLANK)
    for k, rr in enumerate((r + 1, r + 1, r, r - 1, max(1, r - 2))):    # 잎 덮개(둥근 뚜껑)
        for (x, z) in disk(cx, cz, rr):
            if (x, y + h + 1 + k, z) not in b.b:
                b.set(x, y + h + 1 + k, z, LEAF('oak' if (x + z + k) % 3 else 'azalea'))
    dx, dz = {'south': (0, r), 'north': (0, -r), 'east': (r, 0), 'west': (-r, 0)}[door_face]
    round_door(b, cx + dx, cz + dz, door_face, y=y)


def _ladder(b, x, z, face_dir, y0, y1):
    """줄기(뒤 칸)에 붙은 곧은 사다리. face_dir = 사다리가 바라보는 쪽."""
    for y in range(y0, y1 + 1):
        b.set(x, y, z, st('ladder', facing=face_dir, waterlogged=False))


def e4_treehouse(seed=904):
    """④ 나무 위 오두막: 2×2 줄기(높이 10) + 마루(지름 13, 난간) + 둥근 오두막(지름 7) + 곧은 사다리·덩굴."""
    b = Build('엘프 나무 위 오두막', seed)
    D = 9                                                               # 마루 판 높이(발 칸 10)
    _tree(b, 0, 0, D)
    _deck(b, 0, 0, 6, D)
    for (x, z, dx, dz) in ((-1, 0, -1, 0), (2, 1, 1, 0), (0, -1, 0, -1), (1, 2, 0, 1)):   # 버팀(줄기 → 마루 가장자리)
        for k in range(1, 4):
            b.set(x + dx * k, D - k, z + dz * k, st('spruce_fence'))
    _hut(b, 0, -3, 3, D + 1, 4, 'south')
    for y in range(D + 1, D + 5):                                       # 줄기는 오두막 밖(남쪽)
        pass
    _ladder(b, 0, 2, 'south', 0, D)
    b.set(0, D, 2, st('ladder', facing='south', waterlogged=False))
    for (x, z, f) in ((2, 0, 'west'), (-1, 1, 'east'), (1, -1, 'south')):                # 줄기 덩굴(사다리 옆 아님)
        for y in range(3, D - 1):
            if (x, y, z) not in b.b and b.rng.random() < 0.6:
                b.set(x, y, z, st('vine', east=f == 'east', north=f == 'north', south=f == 'south', up=False, west=f == 'west'))
    interior(b, 0, -3, 3, y=D + 1)
    lantern_at(b, 0, D + 4, -3)
    b.set(4, D + 2, 2, st('lantern', hanging=False, waterlogged=False)) if (4, D + 1, 2) in b.b else None
    hang_berries(b, [(4, -3), (-4, -3), (0, 1), (3, -6)], D + 9)
    return finish(b)


def e5_twin_treehouse(seed=905):
    """⑤ 밧줄 다리로 이은 쌍둥이 나무집: 줄기 둘(높이 8) 위 작은 오두막, 판자·울타리 밧줄 다리."""
    b = Build('엘프 쌍둥이 나무집', seed)
    D = 7
    for cx in (-9, 9):
        _tree(b, cx, 0, D)
        _deck(b, cx, -1, 5, D, rail_skip=[(cx + (5 if cx < 0 else -5), 0)])
        _hut(b, cx, -4, 2, D + 1, 4, 'south')
        _ladder(b, cx, 2, 'south', 0, D)
        b.set(cx - 1, D + 1, -4, 'potted_red_mushroom')
        lantern_at(b, cx, D + 4, -4)
        hang_berries(b, [(cx + 3, -3), (cx - 3, 2), (cx + 4, 2)], D + 10)
    for x in range(-4, 5):                                              # 다리(판 반블록 윗면 = 마루와 같은 높이)
        b.set(x, D, 0, slab('spruce', 'top'))
        for z in (-1, 1):
            b.set(x, D + 1, z, st('spruce_fence'))
            b.set(x, D, z, slab('spruce', 'top'))
    for x in (-4, 0, 4):                                                # 밧줄 기둥(울타리 2칸)
        for z in (-1, 1):
            b.set(x, D + 2, z, st('spruce_fence'))
    return finish(b)


def e6_log_burrow(seed=906):
    """⑥ 쓰러진 통나무 굴 집: 동서로 누운 속 빈 통나무(지름 9, 길이 15), 동쪽 끝 둥근 문, 위 이끼·버섯."""
    b = Build('엘프 쓰러진 통나무 집', seed)
    R, cy, L = 4, 3, 7
    for x in range(-L, L + 1):
        for y in range(cy - R - 1, cy + R + 2):
            for z in range(-R - 1, R + 2):
                d = math.hypot(y - cy, z)
                if d <= R + 0.5:
                    if d > R - 0.6 or x in (-L, L):
                        b.set(x, y, z, 'dark_oak_log[axis=x]' if x not in (-L, L) else 'dark_oak_log[axis=x]')
                    else:
                        b.set(x, y, z, None)
    for x in range(-L + 1, L):                                          # 안 바닥(윗면 y=1)
        for z in range(-2, 3):
            b.set(x, 0, z, FLOOR)
            for y in range(-1, 0):
                b.set(x, y, z, 'dark_oak_log[axis=x]')
    # 문: 동쪽 끝(마구리) 가운데, 발 칸 y=1
    round_door(b, L, 0, 'east', y=1)
    b.set(L + 1, 0, 0, stairs('spruce', 'west'))                       # 문 앞 디딤 계단
    for z in (-1, 1):
        b.set(L + 1, 0, z, 'rooted_dirt')
    # 위 이끼·버섯·잎 덤불
    for x in range(-L, L + 1):
        for z in range(-2, 3):
            ytop = max(y for y in range(cy, cy + R + 2) if (x, y, z) in b.b)
            if b.rng.random() < 0.7:
                b.set(x, ytop + 1, z, MOSSC if b.rng.random() < 0.8 else b.rng.choice(['red_mushroom', 'brown_mushroom']))
    for (x, z) in ((-3, 0), (3, 1), (-6, -1)):
        b.set(x, cy + R + 1, z, LEAF('azalea'))
    roots(b, -L - 1, 0, 0, n=5, skip=(0.0,), reach=3)
    for (x, z, s) in ((-5, -2, st('red_bed', facing='east', occupied=False, part='foot')),
                      (-4, -2, st('red_bed', facing='east', occupied=False, part='head')),
                      (-5, 2, st('barrel', facing='up', open=False)), (2, 2, 'crafting_table'), (-6, 0, 'potted_fern')):
        b.set(x, 1, z, s)
    lantern_at(b, -1, cy + R - 1, 0)
    lantern_at(b, -1, cy + R - 1, 0)
    if (-1, cy + R - 1, 0) not in b.b:
        b.set(-1, cy + R - 1, 0, st('lantern', hanging=True, waterlogged=False))
    return finish(b)


def e7_mushroom(seed=907):
    """⑦ 큰 버섯 지붕 오두막: 버섯 줄기 벽(지름 7) + 붉은 버섯 갓 지붕(지름 13), 갓 밑 버섯불."""
    b = Build('엘프 버섯 지붕 오두막', seed)
    STEM = st('mushroom_stem', down=True, east=True, north=True, south=True, up=True, west=True)
    CAP = st('red_mushroom_block', down=True, east=True, north=True, south=True, up=True, west=True)
    stump(b, 0, 0, 3, 5, rim=False, bark=M(b, STEM))
    for (x, z) in disk(0, 0, 3):
        b.set(x, 5, z, PLANK)
    for (y, r, solid) in ((5, 6, False), (6, 6, True), (7, 5, True), (8, 4, True), (9, 2, True)):
        for (x, z) in disk(0, 0, r):
            if solid or (x, z) in set(ring(0, 0, r)) or (x, z) in set(ring(0, 0, r - 1)) or (x, y, z) not in b.b:
                if not (y == 5 and (x, z) in set(disk(0, 0, 3))):
                    b.set(x, y, z, CAP)
    for (x, z) in ((5, 0), (-5, 0), (0, -5), (4, 4), (-4, 4), (4, -4), (-4, -4)):
        b.set(x, 4, z, 'shroomlight')
    round_door(b, 0, 3, 'south')
    interior(b, 0, 0, 3)
    for (x, z) in ((6, 2), (-6, -2), (2, -6)):
        b.set(x, 0, z, b.rng.choice(['red_mushroom', 'brown_mushroom']))
    for (x, z) in ring(0, 0, 4):
        if b.rng.random() < 0.5 and (x, 0, z) not in b.b and abs(x) > 1:
            b.set(x, 0, z, MOSSC)
    return finish(b)


def e8_moss_mound(seed=908):
    """⑧ 이끼 언덕 집: 이끼 덮인 둥근 언덕(지름 15, 높이 7) 앞면에 판자 벽과 둥근 문."""
    b = Build('엘프 이끼 언덕 집', seed)
    RX, RY = 7, 6
    for x in range(-RX - 1, RX + 2):
        for z in range(-RX - 1, RX + 2):
            for y in range(-1, RY + 2):
                d = math.sqrt((x / (RX + 0.5)) ** 2 + (z / (RX + 0.5)) ** 2 + (y / (RY + 0.5)) ** 2)
                if d <= 1.0:
                    if d > 0.78:
                        b.set(x, y, z, MOSS if d > 0.9 else 'rooted_dirt')
                    else:
                        b.set(x, y, z, None)
    for (x, z) in disk(0, 0, 5):
        b.set(x, -1, z, FLOOR)
    for (x, z) in disk(0, 0, 4):                                        # 천장 막음(판자 + 들보)
        y = 4
        if (x, y + 1, z) in b.b or True:
            pass
    ZF = 5                                                              # 앞면(남쪽) 평평한 판자 벽
    for x in range(-RX - 1, RX + 2):
        for y in range(-1, RY + 2):
            for z in range(ZF + 1, RX + 2):
                if (x, y, z) in b.b:
                    del b.b[(x, y, z)]
    xs = [x for x in range(-RX, RX + 1) for y in [0] if any((x, y, z) in b.b for z in range(ZF - 2, ZF + 1))]
    for x in range(-RX, RX + 1):
        for y in range(-1, RY + 1):
            inside = math.sqrt((x / (RX + 0.5)) ** 2 + (ZF / (RX + 0.5)) ** 2 + (y / (RY + 0.5)) ** 2) <= 1.0
            if inside:
                post = x in (-4, 4) or y == -1
                b.set(x, y, ZF, STRIP if post else PLANK)
    for (x, y) in ((-5, 3), (5, 3), (0, 4)):
        pass
    for x in range(-4, 5):                                              # 처마(앞면 위 잎·이끼 차양)
        top = max((y for y in range(0, RY + 2) if (x, y, ZF) in b.b), default=None)
        if top is not None:
            b.set(x, top + 1, ZF + 1, slab('spruce', 'bottom'))
    round_door(b, 0, ZF, 'south')
    for x in range(-RX, RX + 1):                                        # 위 꽃잎·카펫
        for z in range(-RX, ZF + 1):
            top = max((y for y in range(-1, RY + 2) if (x, y, z) in b.b), default=None)
            if top is not None and top >= 1 and b.rng.random() < 0.35:
                b.set(x, top + 1, z, b.rng.choice([MOSSC, MOSSC, st('pink_petals', facing='north', flower_amount=3)]))
    interior(b, 0, 0, 4)
    lantern_at(b, 0, 5, 0)
    if (0, 5, 0) not in b.b:
        b.set(0, 5, 0, st('lantern', hanging=True, waterlogged=False))
    for x in (-6, 6):
        b.set(x, 0, ZF + 1, st('lantern', hanging=False, waterlogged=False))
    return finish(b)


def e9_creek_stump(seed=909):
    """⑨ 개울가 그루터기 집: 그루터기(지름 9) 앞을 지나는 개울(폭 2) + 디딤돌 둘, 연잎."""
    b = Build('엘프 개울가 그루터기 집', seed)
    stump(b, 0, -2, 4, 5)
    moss_cap(b, 0, -2, 4, 5)
    round_door(b, 0, 2, 'south')
    roots(b, 0, -2, 4, skip=(math.pi / 2, math.pi / 2 + 0.4, math.pi / 2 - 0.4))
    interior(b, 0, -2, 4)
    lantern_at(b, 0, 4, -2)
    Z = (5, 6)                                                          # 개울 줄
    for x in range(-7, 8):
        for z in range(4, 8):
            b.set(x, -2, z, 'dirt')
            b.set(x, -1, z, 'grass_block[snowy=false]')
        for z in Z:
            b.set(x, -3, z, 'mud')
            b.set(x, -2, z, st('water', level=0))
            b.set(x, -1, z, st('water', level=0))
        for z in (4, 7):
            b.set(x, -1, z, 'grass_block[snowy=false]')
    for x in (-8, 8):                                                   # 양 끝 둑(물이 안 새게)
        for z in Z:
            b.set(x, -1, z, 'grass_block[snowy=false]')
            b.set(x, -2, z, 'dirt')
    for z in Z:                                                         # 디딤돌(문 앞 곧게)
        b.set(0, -1, z, 'mossy_cobblestone')
        b.set(0, -2, z, 'mossy_cobblestone')
    for (x, z) in ((-4, 5), (3, 6), (6, 5), (-6, 6)):
        b.set(x, 0, z, 'lily_pad')
    for x in (-5, -3, 4, 6):
        b.set(x, 0, 4, MOSSC)
    hang_berries(b, [(5, -2), (-5, -2), (0, -7)], 8)
    return finish(b)


def e10_lookout(seed=910):
    """⑩ 나무 위 망루 집: 2×2 줄기(높이 13) + 마루·난간 + 둥근 오두막 + 뾰족한 잎 지붕(꼭대기 높이 25 이하)."""
    b = Build('엘프 나무 위 망루 집', seed)
    D = 12
    _tree(b, 0, 0, D)
    _deck(b, 0, -2, 6, D)
    for (x, z, dx, dz) in ((-1, 0, -1, 0), (2, 1, 1, 0), (0, -1, 0, -1), (1, 2, 0, 1)):
        for k in range(1, 4):
            b.set(x + dx * k, D - k, z + dz * k, st('spruce_fence'))
    cx, cz = 0, -4
    rg = ring(cx, cz, 3)
    for yy in range(D + 1, D + 5):
        for (x, z) in rg:
            post = (x == cx and abs(z - cz) == 3) or (z == cz and abs(x - cx) == 3)
            b.set(x, yy, z, STRIP if post else PLANK)
    for (x, z) in disk(cx, cz, 2):
        for yy in range(D + 1, D + 5):
            b.set(x, yy, z, None)
    for (x, z) in disk(cx, cz, 3):
        b.set(x, D + 5, z, PLANK)
    for k, rr in enumerate((4, 4, 3, 2, 2, 1, 0)):                     # 뾰족한 잎 지붕
        for (x, z) in disk(cx, cz, rr) if rr else [(cx, cz)]:
            if (x, D + 6 + k, z) not in b.b:
                b.set(x, D + 6 + k, z, LEAF('spruce' if k % 2 else 'oak'))
    round_door(b, cx, cz + 3, 'south', y=D + 1)
    _ladder(b, 0, 2, 'south', 0, D)
    interior(b, cx, cz, 3, y=D + 1)
    lantern_at(b, cx, D + 4, cz)
    for (x, z, f) in ((2, 0, 'west'), (-1, 1, 'east'), (1, -1, 'south')):
        for y in range(3, D - 2):
            if (x, y, z) not in b.b and b.rng.random() < 0.55:
                b.set(x, y, z, st('vine', east=f == 'east', north=f == 'north', south=f == 'south', up=False, west=f == 'west'))
    hang_berries(b, [(4, -4), (-4, -4), (3, 1)], D + 9)
    return finish(b)


DESIGNS = [
    ('elf_e1_stump', '엘프 1. 그루터기 집', e1_stump),
    ('elf_e2_stump_big', '엘프 2. 큰 그루터기 2층 집', e2_stump_big),
    ('elf_e3_twin_stump', '엘프 3. 두 그루터기 집', e3_twin_stump),
    ('elf_e4_treehouse', '엘프 4. 나무 위 오두막', e4_treehouse),
    ('elf_e5_twin_treehouse', '엘프 5. 쌍둥이 나무집(밧줄 다리)', e5_twin_treehouse),
    ('elf_e6_log_burrow', '엘프 6. 쓰러진 통나무 집', e6_log_burrow),
    ('elf_e7_mushroom', '엘프 7. 버섯 지붕 오두막', e7_mushroom),
    ('elf_e8_moss_mound', '엘프 8. 이끼 언덕 집', e8_moss_mound),
    ('elf_e9_creek_stump', '엘프 9. 개울가 그루터기 집', e9_creek_stump),
    ('elf_e10_lookout', '엘프 10. 나무 위 망루 집', e10_lookout),
]
