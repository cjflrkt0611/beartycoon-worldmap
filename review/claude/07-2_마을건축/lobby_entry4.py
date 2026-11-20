"""로비 진입로 망루 4차(11/21 사용자 "로비마을 망루의 디자인을 더욱 탑 형태처럼", "대칭 구조물은 창·문 대칭",
"윗층 가는 길은 사다리와 계단을 섞어서").

네모 상자에 회랑을 얹은 3차 대신, 누가 봐도 '탑'인 둥근 돌탑:
- 밑단이 벌어진(배터) 둥근 탑: 반지름 9 → 7(높이 10까지 좁아짐), 몸통 높이 48, 12칸마다 띠돌
- 남쪽 가운데 아치 문 하나 + 양옆 횃불 기둥, 층마다 4방향(동서남북) 화살 창, 위 두 층은 대각 4방향 창 추가 → 4방향 대칭
- 꼭대기: 3단 까치발로 2칸 내민 총안 흉벽(machicolation) + 톱니 성가퀴, 그 안에 한 칸 좁은 망대 방(창 8방향)
- 지붕: 오목한 마녀 모자 고깔(반지름 8) + 꼭대기 깃대
- 안: 바닥 0·8층은 벽 따라 도는 나선 계단, 16층부터는 사다리(좁은 위층) — 계단과 사다리를 섞음
"""
import math
from kit2 import Build, st, stairs, slab, log, M, disk, ring, banner, paste
from lobby import PAVE
import lobby8 as L8
import lobby_entry3 as E3
from leakcheck import repair_half_gaps

WALL = {'stone_bricks': 4, 'cobblestone': 1, 'mossy_stone_bricks': 1, 'cracked_stone_bricks': 1, 'andesite': 1}
BAND = 'polished_andesite'


def _radius(y):
    return 9 if y < 2 else 8 if y < 6 else 7


def _tangent(dx, dz, ccw=True):
    """원 위 점(dx,dz)에서 반시계(위에서 볼 때) 방향 접선을 4방위로."""
    tx, tz = (-dz, dx) if ccw else (dz, -dx)
    if abs(tx) >= abs(tz):
        return 'east' if tx > 0 else 'west'
    return 'south' if tz > 0 else 'north'


def _square_path(h):
    """가운데 둘레 네모 길(반폭 h), 동쪽 가운데에서 북쪽으로 돌기 시작(위에서 볼 때 반시계)."""
    path = [(h, z) for z in range(0, -h - 1, -1)]
    path += [(x, -h) for x in range(h - 1, -h - 1, -1)]
    path += [(-h, z) for z in range(-h + 1, h + 1)]
    path += [(x, h) for x in range(-h + 1, h + 1)]
    path += [(h, z) for z in range(h - 1, 0, -1)]
    return path


def spiral(b, y0, rise, i0, ri):
    """벽 안쪽을 도는 돌 계단(네모 둘레 길, 폭 2): 한 칸 갈 때마다 한 칸 오름. 위층 바닥에 머리 구멍.
    반환: 다음 계단이 이어질 길 번호."""
    h = ri - 2
    path = _square_path(h)
    n = len(path)
    for i in range(rise):
        x, z = path[(i0 + i) % n]
        nx, nz = path[(i0 + i + 1) % n]
        f = 'east' if nx > x else 'west' if nx < x else 'south' if nz > z else 'north'
        ox, oz = (1 if x == h else -1 if x == -h else 0), (1 if z == h else -1 if z == -h else 0)
        lanes = [(x, z)] + ([(x + ox, z + oz)] if (ox or oz) and math.hypot(x + ox, z + oz) <= ri + 0.3 else [])
        y = y0 + i
        for (cx, cz) in lanes:
            b.set(cx, y, cz, stairs('stone_brick', f))
            for yy in range(y0, y):
                v = b.b.get((cx, yy, cz))
                if v is None or 'planks' in v:
                    b.set(cx, yy, cz, 'stone_bricks')
            for yy in range(y + 1, y + 4):
                v = b.b.get((cx, yy, cz))
                if v is not None and 'stone_brick_stairs' not in v:
                    b.b.pop((cx, yy, cz))
    return i0 + rise


def watchtower4(seed=662):
    b = Build('로비 진입로 망루 4차', seed)
    R, TOP = 7, 48
    ri = R - 2                                                 # 안쪽 반지름(벽 두께 2)
    for (x, z) in disk(0, 0, R + 6):
        b.set(x, -2, z, 'cobblestone'); b.set(x, -1, z, M(b, PAVE)())
    # 몸통
    for y in range(0, TOP):
        r = _radius(y)
        for (x, z) in disk(0, 0, r):
            d = math.hypot(x, z)
            if d > ri + 0.5:
                b.set(x, y, z, BAND if (y % 12 == 11 or y == 1) else M(b, WALL)())
            else:
                b.b.pop((x, y, z), None)
        if r > R:                                              # 벌어진 밑단 위 비탈(계단)
            for (x, z) in ring(0, 0, r):
                if (x, y + 1, z) not in b.b and _radius(y + 1) < r:
                    dx, dz = x, z
                    f = ('west' if dx > 0 else 'east') if abs(dx) >= abs(dz) else ('north' if dz > 0 else 'south')
                    b.set(x, y + 1, z, stairs('stone_brick', f))
    # 층 바닥(8칸마다)
    FLOORS = [8, 16, 24, 32, 40]
    for y in FLOORS:
        for (x, z) in disk(0, 0, ri):
            b.set(x, y - 1, z, 'spruce_planks')
    # 화살 창: 층마다 동서남북(문 위 남쪽 포함), 위 두 층은 대각도
    for y in [0] + FLOORS:
        wy = y + 2
        dirs = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        if y >= 32:
            dirs += [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        for (dx, dz) in dirs:
            if y == 0 and (dx, dz) == (0, 1):
                continue                                       # 남쪽 1층은 문
            n = math.hypot(dx, dz)
            for t in range(ri, R + 1):
                x, z = int(round(dx / n * (t + 0.5))), int(round(dz / n * (t + 0.5)))
                for yy in (wy, wy + 1, wy + 2):
                    if math.hypot(x, z) > ri + 0.5:
                        b.set(x, yy, z, 'iron_bars' if t == R else None)
    # 문(남쪽 가운데) + 아치 테
    for z in range(ri - 1, R + 3):
        for y in (0, 1):
            b.b.pop((0, y, z), None)
    zf = R
    for zz in range(ri + 1, R + 1):
        b.set(0, 0, zz, None); b.set(0, 1, zz, None)
    b.set(0, 0, zf, st('spruce_door', facing='north', half='lower', hinge='left', open=False, powered=False))
    b.set(0, 1, zf, st('spruce_door', facing='north', half='upper', hinge='left', open=False, powered=False))
    for zz in range(ri + 1, zf):
        b.set(0, -1, zz, 'stone_bricks')
    b.set(0, 2, zf, 'chiseled_stone_bricks')
    for s in (-1, 1):
        b.set(s, 2, zf + 1, stairs('stone_brick', 'east' if s > 0 else 'west', 'top'))
        b.set(s, 0, zf + 1, 'stone_bricks'); b.set(s, 1, zf + 1, 'stone_bricks')
    b.set(0, 3, zf + 1, stairs('stone_brick', 'south'))
    for s in (-1, 1):                                          # 문 양옆 횃불 기둥(대칭)
        x, z = s * 3, R + 3
        for y in range(0, 4):
            b.set(x, y, z, 'stone_brick_wall')
        b.set(x, 4, z, 'lantern[hanging=false,waterlogged=false]')
    # 안: 0→8, 8→16 나선 계단, 그 위는 사다리(북쪽 벽)
    i = spiral(b, 0, 8, 0, ri)                                 # 문(남쪽)으로 들어와 동쪽 벽에서 북쪽으로 오름
    spiral(b, 8, 8, i, ri)
    for y in range(16, TOP + 1):                                # 망대 바닥 높이까지(꼭대기에서 옆으로 내려섬)
        b.set(0, y, -ri, 'stone_bricks')
        b.set(0, y, -ri + 1, st('ladder', facing='south', waterlogged=False))
    # 꼭대기: 3단 까치발로 내민 흉벽 + 성가퀴
    for k in range(1, 3):
        y = TOP - 3 + k
        for (x, z) in ring(0, 0, R + k):
            dx, dz = x, z
            f = ('east' if dx < 0 else 'west') if abs(dx) >= abs(dz) else ('south' if dz < 0 else 'north')
            b.set(x, y, z, stairs('stone_brick', f, 'top'))
    for (x, z) in disk(0, 0, R + 2):
        b.set(x, TOP, z, 'stone_bricks' if math.hypot(x, z) > ri + 0.5 else 'spruce_planks')
    for (x, z) in ring(0, 0, R + 2):
        ang = math.atan2(z, x)
        merlon = (round(ang / (2 * math.pi) * 24)) % 2 == 0
        b.set(x, TOP + 1, z, M(b, WALL)())
        if merlon:
            b.set(x, TOP + 2, z, M(b, WALL)())
            b.set(x, TOP + 3, z, slab('stone_brick'))
    b.set(0, TOP, -ri + 1, st('ladder', facing='south', waterlogged=False))   # 망대 바닥 구멍까지 사다리
    # 망대 방(한 칸 좁게, 8방향 창)
    RT = R - 1
    for y in range(TOP + 1, TOP + 8):
        for (x, z) in ring(0, 0, RT):
            ang = math.atan2(z, x) / (2 * math.pi) * 8
            win = abs(ang - round(ang)) < 0.12 and y in (TOP + 3, TOP + 4)
            post = abs(ang - round(ang) - 0.5) < 0.08 or abs(ang - round(ang) + 0.5) < 0.08
            b.set(x, y, z, 'glass_pane' if win else (log('spruce_log', 'y') if post else 'white_terracotta'))
    # 망대 방 문(남쪽, 흉벽 길로)
    b.set(0, TOP + 1, RT, st('spruce_door', facing='north', half='lower', hinge='left', open=False, powered=False))
    b.set(0, TOP + 2, RT, st('spruce_door', facing='north', half='upper', hinge='left', open=False, powered=False))
    L8.corbel_ring(b, 0, 0, RT + 1, TOP + 7, 'spruce')
    L8.witch_hat(b, 0, 0, TOP + 8, RT + 2, 'dark_oak')        # 꼭대기 피뢰침 포함
    b.set(0, TOP + 1, 0, 'lantern[hanging=false,waterlogged=false]')
    guard_and_palisade(b, seed)
    repair_half_gaps(b)
    b.connect()
    b.shift(0, -(R + 6))
    return b


def guard_and_palisade(b, seed):
    """3차 망루의 경비 초소·목책·문루·횃불 기둥을 같은 자리(탑 가운데 기준)에 다시(11/21 사용자 "이전 망루의 경비초소와 목책 포함")."""
    g, _ = L8.shaped8('망루 경비 초소', seed + 1, [(0, 0, 13, 11, 2)], style=5, ground='stone', chim=1)
    paste(b, g, 16, 0, -5, 0, replace=False)
    Z = 4                                                     # 목책 줄(탑 서쪽)
    for x in range(-28, -10):
        if x in (-20, -19, -18):
            continue
        for y in range(0, 5):
            b.set(x, y, Z, log('spruce_log', 'y') if y < 4 else 'spruce_fence')
        b.set(x, -1, Z, 'dirt'); b.set(x, -2, Z, 'dirt')
    for x in (-21, -17):                                       # 문루 기둥 + 들보
        for y in range(0, 8):
            b.set(x, y, Z, log('dark_oak_log', 'y'))
    for x in range(-22, -15):
        b.set(x, 8, Z, log('dark_oak_log', 'x'))
    Sg = {}
    for x in range(-23, -14):
        for z in range(Z - 2, Z + 3):
            d = min(z - (Z - 2), (Z + 2) - z)
            Sg[(x, z)] = 2 * 9 + 1 + L8._cum(L8.EAVE_STEPS, d)
    L8.place_roof(b, Sg, 'dark_oak')
    for (x, z) in ((-14, 16), (14, 17), (-24, 7), (-14, 7)):  # 횃불 기둥
        b.set(x, -1, z, 'cobblestone')
        for y in range(0, 5):
            b.set(x, y, z, 'cobblestone_wall')
        b.set(x, 5, z, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')


def windmill3(seed=660):
    return E3.windmill3(seed)


DESIGNS = [
    ('lob7_entry_windmill3', '로비 진입로 풍차 3차(마녀 모자 지붕·버팀 발코니·X자 날개)', windmill3),
    ('lob7_entry_tower4', '로비 진입로 망루 4차(둥근 돌탑·내민 흉벽·고깔 지붕 + 경비 초소·목책 문루, 나선 계단+사다리)', watchtower4),
]
