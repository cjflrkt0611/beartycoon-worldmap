"""멜레멜레섬·아칼라섬 고상가옥 오두막(11/20 사용자 "오두막 컨셉 나무집, 멜레멜레 6채·아칼라 4채, 2–3블럭 높은 고상가옥,
아칼라는 낚시터 컨셉").

공통: 통나무 기둥 위 마루(2–3칸 띄움), 마루 둘레 난간, 앞 오름 계단, 통나무집 벽(가로 통나무 + 모서리 세로 기둥 +
모서리에서 엇갈려 튀어나온 통나무 끝), 45° 박공지붕(lobby8.place_roof, 박공 판자), 덧문 창, 안 침대·탁자·상자.
멜레멜레(6): 참나무 통나무 + 짙은 참나무 지붕, 꽃 화분.
아칼라(4, 낚시터): 맹그로브 통나무 + 대나무 지붕, 물 위로 뻗은 잔교, 작은 나룻배, 생선 말리는 걸이(말린 다시마),
그물(거미줄), 통발 통, 미끼 통(물 가마솥), 낚시 의자.
원점 = 앞(남쪽) 가운데 땅 위. 땅 y=−1(풀·모래), 물가 집은 앞쪽이 물(y=−1·−2).
"""
import math
from kit2 import Build, st, stairs, slab, log, name_of, door, M
import lobby8 as L8
import schemlib as _sl
_sl.COL.update({'stripped_mangrove_log': (119, 54, 47), 'mangrove_log': (84, 66, 36), 'mangrove_planks': (118, 54, 48),
                'mangrove_roots': (74, 59, 38), 'bamboo_planks': (194, 173, 80), 'bamboo_stairs': (194, 173, 80),
                'bamboo_slab': (194, 173, 80), 'dried_kelp_block': (50, 58, 40), 'cobweb': (220, 220, 220),
                'oak_log': (109, 85, 50), 'stripped_oak_log': (177, 144, 86), 'mud': (60, 57, 61), 'mangrove_fence': (118, 54, 48),
                'mangrove_trapdoor': (118, 54, 48), 'mangrove_stairs': (118, 54, 48), 'mangrove_slab': (118, 54, 48), 'sand': (219, 207, 163)})

MEL = dict(log='oak_log', post='stripped_oak_log', plank='oak_planks', wood='oak', roof='dark_oak', stilt='oak_log')
AKA = dict(log='mangrove_log', post='stripped_mangrove_log', plank='mangrove_planks', wood='mangrove', roof='bamboo', stilt='mangrove_log')


def ground(b, x0, z0, x1, z1, mat='grass_block[snowy=false]'):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if (x, -1, z) not in b.b:
                b.set(x, -1, z, mat); b.set(x, -2, z, 'dirt')


def water(b, x0, z0, x1, z1):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b.set(x, -1, z, st('water', level=0)); b.set(x, -2, z, st('water', level=0)); b.set(x, -3, z, 'sand')


def deck(b, x0, z0, x1, z1, y, P, rail=True, gaps=()):
    """마루(윗면 y) + 기둥(땅까지) + 버팀 + 난간."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b.set(x, y - 1, z, P['plank'] if (x + z) % 7 else st(P['post'], axis='x'))
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            if edge and ((x - x0) % 3 == 0 or x == x1) and ((z - z0) % 3 == 0 or z == z1 or z == z0) or (x in (x0, x1) and z in (z0, z1)):
                yy = y - 2
                while yy >= -3 and ((x, yy, z) not in b.b or 'water' in b.b[(x, yy, z)]):
                    b.set(x, yy, z, st(P['stilt'], axis='y'))
                    yy -= 1
                if P is AKA:
                    b.set(x, -1, z, 'mangrove_roots') if 'water' in b.b.get((x, -1, z), '') else None
    if rail:
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if (x in (x0, x1) or z in (z0, z1)) and (x, z) not in gaps and (x, y, z) not in b.b:
                    b.set(x, y, z, f"{P['wood']}_fence")


def steps(b, x, z_edge, y, P, w=3, face='south'):
    """마루 앞 가장자리(z_edge)에서 땅까지 내려가는 계단(폭 w)."""
    dz = 1 if face == 'south' else -1
    gaps = []
    for k in range(y):
        yy = y - 1 - k
        for dx in range(-(w // 2), w // 2 + 1):
            b.set(x + dx, yy, z_edge + dz * (k + 1), stairs(P['wood'], 'north' if face == 'south' else 'south'))
            for yb in range(-1, yy):
                if (x + dx, yb, z_edge + dz * (k + 1)) not in b.b:
                    b.set(x + dx, yb, z_edge + dz * (k + 1), P['plank'] if yb >= 0 else 'dirt')
    for dx in range(-(w // 2), w // 2 + 1):
        gaps.append((x + dx, z_edge))
    return gaps


def cabin(b, x0, z0, x1, z1, y0, h, P, door_at, roof_axis='x', pitch=2, chimney=False, flowers=False):
    """통나무집 몸체(바닥 윗면 y0, 벽 높이 h) + 박공지붕. door_at = (x, z, face)."""
    for y in range(y0, y0 + h):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if not (x in (x0, x1) or z in (z0, z1)):
                    continue
                if x in (x0, x1) and z in (z0, z1):
                    b.set(x, y, z, st(P['post'], axis='y'))
                else:
                    b.set(x, y, z, st(P['log'], axis='x' if z in (z0, z1) else 'z'))
        for (cx, cz) in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):  # 모서리 엇갈린 통나무 끝
            if (y - y0) % 2 == 0:
                b.set(cx + (-1 if cx == x0 else 1), y, cz, st(P['log'], axis='x'))
            else:
                b.set(cx, y, cz + (-1 if cz == z0 else 1), st(P['log'], axis='z'))
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            b.set(x, y0 - 1, z, P['plank'])
    # 창(덧문)
    for x in range(x0 + 2, x1 - 1, 3):
        for (z, face) in ((z0, 'north'), (z1, 'south')):
            if (x, z) == (door_at[0], door_at[1]):
                continue
            for y in (y0 + 1, y0 + 2):
                b.set(x, y, z, 'glass_pane')
            oz = -1 if face == 'north' else 1
            for sx in (-1, 1):
                if (x + sx, z) == (door_at[0], door_at[1]):          # 덧문이 문 앞을 가리지 않게(11/21)
                    continue
                if (x + sx, y0 + 1, z + oz) not in b.b:
                    b.set(x + sx, y0 + 1, z + oz, st(f"{P['wood']}_trapdoor", facing=face, half='bottom', open=True, powered=False, waterlogged=False))
                    b.set(x + sx, y0 + 2, z + oz, st(f"{P['wood']}_trapdoor", facing=face, half='bottom', open=True, powered=False, waterlogged=False))
            if flowers:
                b.set(x, y0, z + oz, st(f"{P['wood']}_trapdoor", facing=face, half='top', open=False, powered=False, waterlogged=False))
    for z in range(z0 + 2, z1 - 1, 3):
        for (x, face) in ((x0, 'west'), (x1, 'east')):
            for y in (y0 + 1, y0 + 2):
                b.set(x, y, z, 'glass_pane')
    dx_, dz_, f = door_at
    door(b, dx_, y0, dz_, f, P['wood'])
    # 지붕(45°, 처마 1)
    S = {}
    ex0, ez0, ex1, ez1 = x0 - 2, z0 - 1, x1 + 2, z1 + 1
    if roof_axis == 'z':
        ex0, ez0, ex1, ez1 = x0 - 1, z0 - 2, x1 + 1, z1 + 2
    for x in range(ex0, ex1 + 1):
        for z in range(ez0, ez1 + 1):
            d = min(z - ez0, ez1 - z) if roof_axis == 'x' else min(x - ex0, ex1 - x)
            S[(x, z)] = 2 * (y0 + h) - 1 + d * pitch
    top = L8.place_roof(b, S, P['roof'])
    for (x, z), yt in top.items():                        # 박공(판자)
        if (roof_axis == 'x' and x in (x0, x1) and z0 <= z <= z1) or (roof_axis == 'z' and z in (z0, z1) and x0 <= x <= x1):
            for y in range(y0 + h, yt):
                if (x, y, z) not in b.b or name_of(b.b[(x, y, z)]).endswith('_slab'):
                    b.set(x, y, z, P['plank'])
    if roof_axis == 'x':                                  # 박공 작은 둥근 창
        for x in (x0, x1):
            b.set(x, y0 + h + 1, (z0 + z1) // 2, 'glass_pane')
    if chimney:
        cx, cz = x1 - 1, z0 + 1
        tp = top.get((cx, cz), y0 + h) + 3
        for y in range(y0, tp):
            b.set(cx, y, cz, M(b, {'cobblestone': 2, 'mossy_cobblestone': 1, 'stone_bricks': 1})())
        b.set(cx, tp, cz, st('campfire', facing='north', lit=True, signal_fire=False, waterlogged=False))
    return top


def furnish(b, x0, z0, x1, z1, y0, P, extra=()):
    items = [st('red_bed', facing='north', occupied=False, part='foot'), None, 'chest[facing=south,type=single,waterlogged=false]',
             'barrel[facing=up,open=false]', 'crafting_table'] + list(extra)
    b.set(x0 + 1, y0, z0 + 2, st('red_bed', facing='north', occupied=False, part='foot'))
    b.set(x0 + 1, y0, z0 + 1, st('red_bed', facing='north', occupied=False, part='head'))
    b.set(x1 - 1, y0, z0 + 1, 'chest[facing=south,type=single,waterlogged=false]')
    b.set(x1 - 2, y0, z0 + 1, 'barrel[facing=up,open=false]')
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    b.set(cx, y0, cz, f"{P['wood']}_fence"); b.set(cx, y0 + 1, cz, slab(P['wood'], 'bottom').replace('bottom', 'bottom'))
    b.set(cx, y0 + 1, cz, f"{P['wood']}_pressure_plate[powered=false]")
    for i, s in enumerate(extra):
        b.set(x0 + 1 + i, y0, z1 - 1, s)


def finish(b):
    b.connect()
    (x0, y0, z0), (x1, y1, z1) = b.bounds()
    b.shift(-(x0 + x1) // 2, -z1)
    return b


# ---------------- 멜레멜레 6채 ----------------
def m1(seed=1101):
    """작은 오두막: 7×7 통나무집, 앞 마루 2칸, 계단, 3칸 띄움."""
    b = Build('멜레멜레 1. 작은 오두막', seed); P = MEL; R = 3
    ground(b, -6, -6, 14, 16)
    deck(b, -1, -1, 9, 10, R, P, gaps=steps(b, 4, 10, R, P))
    cabin(b, 0, 0, 8, 7, R, 4, P, (4, 7, 'south'), flowers=True)
    furnish(b, 0, 0, 8, 7, R, P)
    return finish(b)


def m2(seed=1102):
    """두른 마루 오두막: 9×7, 사방 마루 2칸, 흔들의자, 2칸 띄움."""
    b = Build('멜레멜레 2. 두른 마루 오두막', seed); P = MEL; R = 2
    ground(b, -7, -7, 17, 15)
    deck(b, -2, -2, 12, 10, R, P, gaps=steps(b, 5, 10, R, P))
    cabin(b, 0, 0, 10, 7, R, 4, P, (5, 7, 'south'), chimney=True, flowers=True)
    furnish(b, 0, 0, 10, 7, R, P, extra=('furnace[facing=south,lit=false]',))
    for x in (2, 8):
        b.set(x, R, 9, stairs('oak', 'north'))
    return finish(b)


def m3(seed=1103):
    """ㄱ자 오두막: 몸채 9×6 + 곁채 6×6, 지붕 두 방향, 3칸 띄움."""
    b = Build('멜레멜레 3. ㄱ자 오두막', seed); P = MEL; R = 3
    ground(b, -6, -6, 18, 18)
    deck(b, -1, -1, 11, 14, R, P, gaps=steps(b, 3, 14, R, P))
    cabin(b, 0, 0, 10, 6, R, 4, P, (3, 6, 'south'))
    cabin(b, 5, 6, 10, 12, R, 4, P, (7, 12, 'south'), roof_axis='z', flowers=True)
    for y in range(R, R + 3):                              # 두 채 사이 통로
        for x in range(6, 10):
            b.b.pop((x, y, 6), None)
    furnish(b, 0, 0, 10, 6, R, P)
    return finish(b)


def m4(seed=1104):
    """다락 오두막: 2층(다락) 9×8, 가파른 지붕(경사 3), 지붕창, 2칸 띄움."""
    b = Build('멜레멜레 4. 다락 오두막', seed); P = MEL; R = 2
    ground(b, -6, -6, 16, 16)
    deck(b, -1, -1, 10, 11, R, P, gaps=steps(b, 4, 11, R, P))
    top = cabin(b, 0, 0, 9, 8, R, 4, P, (4, 8, 'south'), pitch=3, chimney=True)
    for x in range(1, 9):                                  # 다락 바닥 + 사다리
        for z in range(1, 8):
            b.set(x, R + 4, z, P['plank'])
    for y in range(R, R + 5):
        b.set(8, y, 4, st('ladder', facing='west', waterlogged=False))
    b.b.pop((8, R + 4, 4), None)
    furnish(b, 0, 0, 9, 8, R, P)
    return finish(b)


def m5(seed=1105):
    """망대 오두막: 8×7 + 옆 3층 망대(5×5, 꼭대기 난간·지붕), 3칸 띄움."""
    b = Build('멜레멜레 5. 망대 오두막', seed); P = MEL; R = 3
    ground(b, -6, -6, 20, 16)
    deck(b, -1, -1, 15, 10, R, P, gaps=steps(b, 4, 10, R, P))
    cabin(b, 0, 0, 8, 7, R, 4, P, (4, 7, 'south'), flowers=True)
    tx0, tz0 = 10, 1
    for y in range(R, R + 9):
        for x in range(tx0, tx0 + 5):
            for z in range(tz0, tz0 + 5):
                if x in (tx0, tx0 + 4) or z in (tz0, tz0 + 4):
                    corner = x in (tx0, tx0 + 4) and z in (tz0, tz0 + 4)
                    b.set(x, y, z, st(P['post'], axis='y') if corner else ('glass_pane' if y in (R + 5, R + 6) and (x + z) % 2 == 0 else st(P['log'], axis='x' if z in (tz0, tz0 + 4) else 'z')))
    b.b.pop((tx0 + 2, R, tz0 + 4), None); b.b.pop((tx0 + 2, R + 1, tz0 + 4), None)
    for y in range(R, R + 9):
        b.set(tx0 + 1, y, tz0 + 2, st('ladder', facing='east', waterlogged=False))
    for x in range(tx0 - 1, tx0 + 6):                      # 망대 마루 + 난간 + 지붕
        for z in range(tz0 - 1, tz0 + 6):
            b.set(x, R + 9, z, P['plank'])
            if x in (tx0 - 1, tx0 + 5) or z in (tz0 - 1, tz0 + 5):
                b.set(x, R + 10, z, 'oak_fence')
    b.b.pop((tx0 + 1, R + 9, tz0 + 2), None)
    for (x, z) in ((tx0 - 1, tz0 - 1), (tx0 + 5, tz0 - 1), (tx0 - 1, tz0 + 5), (tx0 + 5, tz0 + 5)):
        for y in range(R + 10, R + 13):
            b.set(x, y, z, 'oak_fence')
    S = {(x, z): 2 * (R + 13) - 1 + 2 * min(x - (tx0 - 2), tx0 + 6 - x, z - (tz0 - 2), tz0 + 6 - z)
         for x in range(tx0 - 2, tx0 + 7) for z in range(tz0 - 2, tz0 + 7)}
    L8.place_roof(b, S, 'dark_oak')
    furnish(b, 0, 0, 8, 7, R, P)
    return finish(b)


def m6(seed=1106):
    """긴 오두막과 바깥 부엌: 13×7, 옆 지붕 덮인 바깥 화덕·탁자, 2칸 띄움."""
    b = Build('멜레멜레 6. 긴 오두막', seed); P = MEL; R = 2
    ground(b, -6, -6, 26, 15)
    deck(b, -1, -1, 20, 10, R, P, gaps=steps(b, 6, 10, R, P))
    cabin(b, 0, 0, 12, 7, R, 4, P, (6, 7, 'south'), chimney=True, flowers=True)
    for (x, z) in ((14, 1), (19, 1), (14, 6), (19, 6)):    # 바깥 부엌 기둥 + 지붕
        for y in range(R, R + 4):
            b.set(x, y, z, st(P['post'], axis='y'))
    S = {(x, z): 2 * (R + 4) - 1 + 2 * min(z - 0, 7 - z) for x in range(13, 21) for z in range(0, 8)}
    L8.place_roof(b, S, 'dark_oak')
    b.set(16, R, 2, 'smoker[facing=south,lit=false]'); b.set(17, R, 2, 'campfire[facing=south,lit=true,signal_fire=false,waterlogged=false]')
    for x in range(15, 19):
        b.set(x, R, 5, 'oak_fence'); b.set(x, R + 1, 5, 'oak_pressure_plate[powered=false]')
    furnish(b, 0, 0, 12, 7, R, P, extra=('furnace[facing=south,lit=false]', 'barrel[facing=up,open=false]'))
    return finish(b)


# ---------------- 아칼라 4채(낚시터) ----------------
def boat(b, x0, z, y=-1, L=7):
    """작은 나룻배(물 위): 뱃전 계단·바닥 반블록, 노."""
    for i in range(L):
        x = x0 + i
        end = i in (0, L - 1)
        b.set(x, y, z, slab('spruce', 'top'))
        if not end:
            b.set(x, y, z - 1, stairs('spruce', 'south', 'top')); b.set(x, y, z + 1, stairs('spruce', 'north', 'top'))
            b.set(x, y + 1, z - 1, 'spruce_trapdoor[facing=south,half=bottom,open=true,powered=false,waterlogged=false]')
            b.set(x, y + 1, z + 1, 'spruce_trapdoor[facing=north,half=bottom,open=true,powered=false,waterlogged=false]')
    b.set(x0 + L // 2, y + 1, z, 'spruce_slab[type=bottom,waterlogged=false]')


def drying_rack(b, x0, z0, y, n=4):
    """생선 말리는 걸이: 울타리 기둥 둘 + 가로대 + 매단 말린 다시마."""
    for x in (x0, x0 + n + 1):
        for yy in range(y, y + 3):
            b.set(x, yy, z0, 'mangrove_fence')
    for x in range(x0, x0 + n + 2):
        b.set(x, y + 3, z0, 'mangrove_fence')
    for x in range(x0 + 1, x0 + n + 1):
        b.set(x, y + 2, z0, 'dried_kelp_block' if x % 2 else 'cobweb')


def pier(b, x, z0, z1, y, P, w=3):
    """잔교: 물 위 마루(폭 w) + 기둥 + 끝 낚시 의자·등."""
    for z in range(z0, z1 + 1):
        for dx in range(-(w // 2), w // 2 + 1):
            b.set(x + dx, y - 1, z, P['plank'] if (z % 4) else st(P['post'], axis='x'))
        if z % 3 == 0:
            for dx in (-(w // 2), w // 2):
                for yy in range(-3, y - 1):
                    b.set(x + dx, yy, z, st(P['stilt'], axis='y'))
            b.set(x - (w // 2) - 1, y, z, 'mangrove_fence') if z % 6 == 0 else None
    b.set(x, y, z1, stairs('mangrove', 'north'))             # 낚시 의자
    b.set(x - 1, y, z1, 'barrel[facing=up,open=true]'); b.set(x + 1, y, z1, 'water_cauldron[level=3]')
    for yy in range(y, y + 3):
        b.set(x + 1, yy, z1 - 2, 'mangrove_fence')
    b.set(x + 1, y + 3, z1 - 2, 'lantern[hanging=false,waterlogged=false]')


def shore(b, x0, x1, zw, z_end, z_back):
    """뒤는 모래 땅, zw 부터 앞은 물."""
    ground(b, x0, z_back, x1, zw - 1, 'sand')
    water(b, x0, zw, x1, z_end)


def back_door(b, x, y, z, P):
    """뒤 사다리로 오른 마루 끝에서 바로 들어가는 뒷문(북쪽 벽). 문 앞뒤 두 칸 높이를 비움."""
    for yy in (y, y + 1):
        for zz in (z - 1, z + 1):
            v = b.b.get((x, yy, zz))
            if v is not None and 'ladder' not in v:
                b.b.pop((x, yy, zz))
    door(b, x, y, z, 'north', P['wood'])


def a1(seed=1201):
    """어부의 집: 8×7 오두막(3칸 띄움, 반은 물 위) + 앞 긴 잔교 + 나룻배 + 통발 통."""
    b = Build('아칼라 1. 어부의 집', seed); P = AKA; R = 3
    shore(b, -8, 18, 6, 34, -8)
    deck(b, -1, -1, 10, 10, R, P, gaps=[(5, 10), (4, 10), (6, 10)])
    cabin(b, 0, 0, 9, 7, R, 4, P, (5, 7, 'south'))
    pier(b, 5, 11, 30, R, P)
    boat(b, 8, 24)
    for (x, z) in ((-1, -3), (0, -3), (1, -4)):
        b.set(x, 0, z, 'barrel[facing=up,open=false]')
    b.set(2, 0, -3, 'cobweb')
    steps(b, -1 + 0, -1, R, P, w=3, face='north') if False else None
    for k in range(R):                                     # 뒤(땅) 쪽 사다리
        b.set(2, k, -2, st('ladder', facing='north', waterlogged=False))
    b.b.pop((2, R, -1), None)
    furnish(b, 0, 0, 9, 7, R, P)
    back_door(b, 2, R, 0, P)                               # 사다리로 올라온 뒤쪽 마루 → 뒷문(11/21 통행 검토)
    return finish(b)


def a2(seed=1202):
    """그물 창고: 벽 없는 지붕 작업장(그물·통·밧줄) + 옆 작은 오두막, 생선 걸이 둘."""
    b = Build('아칼라 2. 그물 창고', seed); P = AKA; R = 3
    shore(b, -8, 24, 9, 22, -8)
    deck(b, -1, -1, 18, 12, R, P, gaps=steps(b, 3, 12, R, P))
    cabin(b, 0, 0, 7, 6, R, 4, P, (3, 6, 'south'))
    for (x, z) in ((9, 0), (17, 0), (9, 8), (17, 8), (13, 0), (13, 8)):
        for y in range(R, R + 4):
            b.set(x, y, z, st(P['post'], axis='y'))
    S = {(x, z): 2 * (R + 4) - 1 + 2 * min(z + 1, 9 - z) for x in range(8, 19) for z in range(-1, 10)}
    L8.place_roof(b, S, 'bamboo')
    for x in (9, 17):                                     # 그물 거는 기둥 + 가로대
        for y in range(R, R + 4):
            b.set(x, y, 4, st(P['post'], axis='y'))
    for x in range(10, 17):
        b.set(x, R + 3, 4, 'mangrove_fence')
        for y in (R + 1, R + 2):                          # 걸어 둔 그물
            b.set(x, y, 4, 'cobweb')
    for (x, z) in ((10, 1), (11, 1), (16, 7), (15, 7), (10, 7)):
        b.set(x, R, z, 'barrel[facing=up,open=false]')
    drying_rack(b, 1, -5, 0); drying_rack(b, 9, -6, 0, 5)
    furnish(b, 0, 0, 7, 6, R, P)
    return finish(b)


def a3(seed=1203):
    """낚시 산장(미끼 가게): 11×8 큰 오두막, 앞 계산대 창(덧문 차양), 양쪽 잔교 둘, 간판."""
    b = Build('아칼라 3. 낚시 산장', seed); P = AKA; R = 3
    shore(b, -8, 22, 12, 32, -8)
    deck(b, -1, -1, 13, 11, R, P, gaps=steps(b, 6, -1, R, P, face='north') + [(1, 11), (11, 11)])
    cabin(b, 0, 0, 12, 8, R, 4, P, (6, 0, 'north'), chimney=True)
    for x in range(3, 10):                                # 앞 계산대 창
        b.set(x, R + 1, 8, None); b.set(x, R + 2, 8, None)
        b.set(x, R + 1, 9, slab('mangrove', 'top'))
        b.set(x, R + 3, 9, st('mangrove_trapdoor', facing='south', half='top', open=False, powered=False, waterlogged=False))
    for x in range(3, 10, 2):
        b.set(x, R, 7, 'barrel[facing=up,open=true]')
    b.set(6, R + 3, 10, st('mangrove_hanging_sign', rotation=0, attached=False, waterlogged=False)) if False else None
    pier(b, 1, 12, 26, R, P); pier(b, 11, 12, 22, R, P)
    boat(b, 4, 20, L=6)
    furnish(b, 0, 0, 12, 8, R, P, extra=('water_cauldron[level=3]',))
    return finish(b)


def a4(seed=1204):
    """훈제실과 작은 부두: 6×6 훈제실(화덕·훈연기·굴뚝 하나) + 생선 걸이 셋 + 짧은 부두와 나룻배."""
    b = Build('아칼라 4. 훈제실', seed); P = AKA; R = 2
    shore(b, -8, 20, 10, 28, -8)
    deck(b, -1, -1, 12, 9, R, P, gaps=[(4, 9), (5, 9), (6, 9)])
    cabin(b, 0, 0, 6, 6, R, 4, P, (3, 6, 'south'), chimney=True)
    b.set(1, R, 1, 'smoker[facing=south,lit=true]'); b.set(2, R, 1, 'smoker[facing=south,lit=true]')
    b.set(4, R, 1, 'barrel[facing=up,open=false]')
    for i, (x, z) in enumerate(((8, 1), (8, 4), (8, 7))):
        drying_rack(b, x, z, R, 2)
    pier(b, 5, 10, 22, R, P)
    boat(b, 8, 18, L=6)
    for k in range(R):                                    # 뒤 사다리(뒤에 받침 기둥)
        if k < R - 1:
            b.set(3, k, -1, st(P['stilt'], axis='y'))
        b.set(3, k, -2, st('ladder', facing='north', waterlogged=False))
    b.b.pop((3, R, -1), None)
    back_door(b, 3, R, 0, P)
    return finish(b)


DESIGNS = [
    ('mel_h1_small', '멜레멜레 1. 작은 오두막(3칸 고상)', m1),
    ('mel_h2_wrap', '멜레멜레 2. 두른 마루 오두막(2칸 고상)', m2),
    ('mel_h3_l', '멜레멜레 3. ㄱ자 오두막(3칸 고상)', m3),
    ('mel_h4_loft', '멜레멜레 4. 다락 오두막(2칸 고상)', m4),
    ('mel_h5_lookout', '멜레멜레 5. 망대 오두막(3칸 고상)', m5),
    ('mel_h6_long', '멜레멜레 6. 긴 오두막과 바깥 부엌(2칸 고상)', m6),
    ('aka_h1_fisher', '아칼라 1. 어부의 집(잔교·나룻배)', a1),
    ('aka_h2_netshed', '아칼라 2. 그물 창고(생선 걸이)', a2),
    ('aka_h3_lodge', '아칼라 3. 낚시 산장(미끼 가게·잔교 둘)', a3),
    ('aka_h4_smoke', '아칼라 4. 훈제실과 작은 부두', a4),
]
