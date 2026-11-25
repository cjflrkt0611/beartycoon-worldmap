"""로비 진입로 풍차·망루 3차(11/19 사용자 "순차적으로 로비마을 진입로 풍차와 망루도 손보자").
로비 8차 건물(곡선 지붕·내민 층·마녀 모자 탑)과 같은 판타지 중세 문법으로 다시 짠다. 크기는 2배판(lobby_entry2)과 비슷.

풍차(참고: 네덜란드 탑 풍차·판타지 마을 풍차)
- 밑동이 벌어진 돌 밑단(높이 16, 발치 돌 계단) + 좁은 화살 창
- 위: 목조 회벽 탑(반지름 10→8로 좁아짐), 16방향 기둥·층 들보 노출, 덧문 창
- 둘레 발코니(높이 16): 대각선 버팀목으로 받침, 난간
- 지붕: 내민 받침 위 오목한 마녀 모자(처마가 휘어 나감), 꼭대기 피뢰침
- 날개(11/20 수정): 십자형 4날개(길이 27), 네 날개 모두 천 + 이어진 울타리 테두리 + 4칸마다 가로대, 굵은 축·바퀴통, 날개 면은 발코니 앞
- 옆 곡식 창고: 로비 8차 몸체(내민 층·곡선 지붕), 건초 더미·통
망루(참고: 중세 성탑의 목조 전투 회랑(hoarding)·모서리 작은 탑)
- 밑동이 벌어진 돌 네모 탑(17×17, 높이 40), 모서리 귀돌, 화살 창
- 꼭대기 사방 3칸 내민 목조 전투 회랑(받침 3단으로 받친 가분수), 곡선 모임지붕(종 모양 처마)
- 네 귀 작은 고깔 탑, 화로·깃발
- 옆 경비 초소(로비 8차 몸체), 목책 + 문루, 횃불 기둥
"""
import math
from kit2 import Build, st, stairs, slab, log, lantern, M, disk, ring, paste, banner, door
from lobby import STONE, PAVE
from lobby5 import DIR4
import lobby8 as L8
from leakcheck import repair_half_gaps


def _ring_post(x, z, cx, cz, n=16):
    a = math.atan2(z - cz, x - cx) / (2 * math.pi) * n
    return abs(a - round(a)) < 0.14


def _line(x0, y0, x1, y1):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    return [(int(round(x0 + (x1 - x0) * i / n)), int(round(y0 + (y1 - y0) * i / n))) for i in range(n + 1)]


def windmill3(seed=660):
    b = Build('로비 진입로 풍차 3차', seed)
    cx = cz = 0
    for (x, z) in disk(cx, cz, 20):
        b.set(x, -2, z, 'cobblestone'); b.set(x, -1, z, 'spruce_planks' if math.hypot(x, z) <= 12 else M(b, PAVE)())
    # 돌 밑단(0–15) + 발치 계단
    for y in range(0, 16):
        for (x, z) in ring(cx, cz, 12):
            b.set(x, y, z, M(b, {'cobblestone': 2, 'stone_bricks': 3, 'mossy_cobblestone': 1})())
    for (x, z) in ring(cx, cz, 13):
        dx, dz = x - cx, z - cz
        f = ('west' if dx > 0 else 'east') if abs(dx) >= abs(dz) else ('north' if dz > 0 else 'south')
        b.set(x, 0, z, stairs('stone_brick', f))
    # 목조 회벽 탑(16–43): 반지름 10 → 8
    def R(y):
        return 12 if y < 16 else int(round(10 - (y - 16) * 2 / 27))
    for y in range(16, 44):
        r = R(y)
        for (x, z) in ring(cx, cz, r):
            if _ring_post(x, z, cx, cz) or y in (16, 23, 30, 37, 43):
                b.set(x, y, z, log('spruce_log', 'y'))
            else:
                b.set(x, y, z, 'white_terracotta')
        if R(y + 1) < r if y < 43 else False:                  # 좁아지는 칸: 위 칸 바깥 테두리를 계단으로 덮음
            for (x, z) in ring(cx, cz, r):
                if math.hypot(x - cx, z - cz) > R(y + 1) + 0.5:
                    dx, dz = x - cx, z - cz
                    f = ('west' if dx > 0 else 'east') if abs(dx) >= abs(dz) else ('north' if dz > 0 else 'south')
                    b.set(x, y + 1, z, stairs('spruce', f))
    for yy in (7, 15, 22, 29, 36):
        for (x, z) in disk(cx, cz, R(yy) - 1):
            b.set(x, yy, z, 'spruce_planks')
    # 사다리: 탑이 좁아져도 한 줄로 곧게(11/25 사용자 "위층까지 막힘 없이") — 가장 좁은 층 안쪽 줄에 세우고 뒤에 판자 기둥
    lz = cz - R(42) + 2
    for y in range(0, 43):
        b.set(cx, y, lz, st('ladder', facing='south', waterlogged=False))
        if (cx, y, lz - 1) not in b.b or y >= 0:
            b.set(cx, y, lz - 1, 'spruce_planks')
        for yy in (y + 1, y + 2):
            pass
    # 창: 밑단은 화살 창, 위는 덧문 창(2칸)
    for y in (4, 10):
        for (x, z) in ((cx + 12, cz), (cx - 12, cz), (cx, cz - 12)):
            b.set(x, y, z, 'iron_bars'); b.set(x, y + 1, z, 'iron_bars')
    for y in (18, 25, 32, 39):
        r = R(y)
        for (x, z, f) in ((cx + r, cz + 2, 'east'), (cx - r, cz + 2, 'west'), (cx + 2, cz - r, 'north'), (cx - 3, cz + r, 'south')):
            if (x, y, z) in b.b:
                ox, oz = DIR4[f]
                for dy in (0, 1):
                    b.set(x, y + dy, z, 'glass_pane')
                b.set(x + ox, y + 2, z + oz, stairs('spruce', {'east': 'west', 'west': 'east', 'north': 'south', 'south': 'north'}[f], 'top'))
    # 큰 문(폭 3, 둥근 머리)
    for x in range(cx - 1, cx + 2):
        for y in range(0, 4):
            b.set(x, y, cz + 12, None)
    for x, h in ((cx - 1, 'left'), (cx + 1, 'right')):
        b.set(x, 0, cz + 12, st('spruce_door', facing='south', half='lower', hinge=h, open=False, powered=False))
        b.set(x, 1, cz + 12, st('spruce_door', facing='south', half='upper', hinge=h, open=False, powered=False))
    b.set(cx, 0, cz + 12, 'stone_bricks'); b.set(cx, 1, cz + 12, 'stone_bricks')
    for x in range(cx - 1, cx + 2):
        b.set(x, 2, cz + 12, 'stone_bricks'); b.set(x, 3, cz + 12, 'stone_bricks')
    for x in (cx - 2, cx + 2):
        b.set(x, 3, cz + 13, stairs('stone_brick', 'east' if x < cx else 'west', 'top'))
    b.set(cx - 1, 4, cz + 13, slab('stone_brick')); b.set(cx, 4, cz + 13, 'chiseled_stone_bricks'); b.set(cx + 1, 4, cz + 13, slab('stone_brick'))
    b.set(cx, 3, cz + 13, lantern(True)) if False else None
    # 둘레 발코니(16): 판 + 난간 + 대각선 버팀목
    for rr in (13, 14, 15):
        for (x, z) in ring(cx, cz, rr):
            b.set(x, 16, z, 'spruce_planks' if rr < 15 else slab('spruce', 'top'))
    for (x, z) in ring(cx, cz, 15):
        b.set(x, 17, z, 'spruce_fence')
    for k in range(12):
        a = k * math.pi / 6
        for i, (r_, y_) in enumerate(((12.6, 13), (13.4, 14), (14.2, 15))):
            x, z = int(round(cx + math.cos(a) * r_)), int(round(cz + math.sin(a) * r_))
            b.set(x, y_, z, log('stripped_spruce_log', 'y'))
    # 지붕: 내민 받침 + 오목한 마녀 모자
    L8.corbel_ring(b, cx, cz, 9, 43, 'spruce')
    L8.witch_hat(b, cx, cz, 44, 11, 'dark_oak')
    # 날개(11/20 사용자 "풍차 날 부분 확인해서 수정"): 십자형(+) 4날개, 모두 같은 회전 쪽 뒤편에 천,
    # 바깥 테두리 이어진 울타리 + 4칸마다 가로대, 날개 면은 발코니(반지름 15)보다 앞(z = 17)
    hy, hz = 38, cz + 13
    PZ = hz + 4
    for z in range(cz + 7, PZ):                               # 굵은 축(탑 속 → 날개 면)
        b.set(cx, hy, z, log('dark_oak_log', 'z'))
    for dx in (-1, 0, 1):                                     # 바퀴통
        for dy in (-1, 0, 1):
            b.set(cx + dx, hy + dy, PZ, 'dark_oak_planks' if dx or dy else log('dark_oak_log', 'z'))
    b.set(cx, hy, PZ + 1, 'dark_oak_trapdoor[facing=south,half=bottom,open=true,powered=false,waterlogged=false]')
    L = 27
    for (dx, dy) in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        ox, oy = -dy, dx                                      # 회전 쪽 뒤편(시계 반대 방향 기준 같은 쪽)
        for kk in range(2, L + 1):
            x, y = cx + dx * kk, hy + dy * kk
            b.set(x, y, PZ, log('stripped_spruce_log', 'y' if dy else 'x'))
            if kk < 6:
                continue
            for s_ in range(1, 6):
                q = (x + ox * s_, y + oy * s_)
                if q[1] < 3:
                    continue
                if kk % 4 == 2 or kk == L:                       # 가로대(살)
                    b.set(q[0], q[1], PZ, log('stripped_spruce_log', 'x' if dy else 'y'))
                elif s_ == 5:                                  # 바깥 테두리
                    b.set(q[0], q[1], PZ, 'spruce_fence')
                else:
                    b.set(q[0], q[1], PZ, 'white_wool')
            for s_ in (-1,):                                   # 앞쪽 가는 날(판 한 줄)
                q = (x + ox * s_, y + oy * s_)
                if kk % 4 == 2 and q[1] >= 3:
                    b.set(q[0], q[1], PZ, 'spruce_fence')
    # 옆 곡식 창고(로비 8차 몸체)
    g, _ = L8.shaped8('풍차 곡식 창고', seed + 1, [(0, 0, 17, 11, 2)], style=0, ground='stone', chim=0)
    paste(b, g, 22, 0, -6, 0, replace=False)
    for i, (x, z) in enumerate([(22 + a, 10 + c) for a in range(0, 10, 2) for c in (0, 2)]):
        for dx in (0, 1):
            for dz in (0, 1):
                b.set(x + dx, -1, z + dz, M(b, PAVE)())
                b.set(x + dx, 0, z + dz, 'hay_block[axis=y]')
                if i % 3 == 0:
                    b.set(x + dx, 1, z + dz, 'hay_block[axis=y]')
    for z in (16, 18):
        b.set(15, 0, z, 'barrel[facing=up,open=false]')
    repair_half_gaps(b)
    b.connect()
    b.shift(0, -21)
    return b


def watchtower3(seed=661):
    b = Build('로비 진입로 망루 3차', seed)
    S = 16
    for x in range(-6, S + 7):
        for z in range(-6, S + 7):
            b.set(x, -2, z, 'cobblestone'); b.set(x, -1, z, M(b, PAVE)())
    WALL = {'stone_bricks': 3, 'cobblestone': 2, 'mossy_stone_bricks': 1, 'cracked_stone_bricks': 1}
    TOP = 40
    for y in range(0, TOP):
        for x in range(0, S + 1):
            for z in range(0, S + 1):
                if x in (0, S) or z in (0, S):
                    corner = x in (0, S) and z in (0, S)
                    quoin = (x in (0, S) and z in (0, S)) or ((x in (1, S - 1) and z in (0, S) or z in (1, S - 1) and x in (0, S)) and y % 2 == 0)
                    b.set(x, y, z, 'polished_andesite' if quoin or corner else M(b, WALL)())
    for x in range(-1, S + 2):                                 # 밑동: 한 칸 벌어진 기단 + 계단
        for z in range(-1, S + 2):
            if x in (-1, S + 1) or z in (-1, S + 1):
                for y in range(0, 3):
                    b.set(x, y, z, M(b, WALL)())
                f = 'east' if x == -1 else 'west' if x == S + 1 else 'south' if z == -1 else 'north'
                if not (x in (-1, S + 1) and z in (-1, S + 1)):
                    b.set(x, 3, z, stairs('stone_brick', f))
                else:
                    b.set(x, 3, z, slab('stone_brick'))
    for y in (8, 16, 24, 32):
        for x in range(1, S):
            for z in range(1, S):
                b.set(x, y, z, 'spruce_planks')
        for (x, z) in ((8, 0), (8, S), (0, 8), (S, 8)):
            for dy in (2, 3, 4):
                b.set(x, y + dy, z, 'iron_bars')                 # 화살 창
    for y in range(0, TOP):
        b.set(1, y, 1, st('ladder', facing='east', waterlogged=False))
    for x in range(7, 10):                                     # 문
        for y in range(0, 4):
            b.set(x, y, S, None); b.set(x, y, S + 1, None)
    for x, h in ((7, 'left'), (9, 'right')):
        b.set(x, 0, S, st('spruce_door', facing='south', half='lower', hinge=h, open=False, powered=False))
        b.set(x, 1, S, st('spruce_door', facing='south', half='upper', hinge=h, open=False, powered=False))
    b.set(8, 0, S, 'polished_andesite'); b.set(8, 1, S, 'polished_andesite')
    for x in range(6, 11):
        b.set(x, 4, S + 1, 'chiseled_stone_bricks' if x == 8 else stairs('stone_brick', 'north', 'top'))
    # 받침 3단(돌 → 나무)으로 받친 사방 3칸 내민 전투 회랑
    for k in range(1, 4):
        y = TOP - 4 + k
        for x in range(-k, S + k + 1):
            for z in range(-k, S + k + 1):
                if x in (-k, S + k) or z in (-k, S + k):
                    if (x + z) % 2 == 0 or k == 3:
                        f = 'east' if x == -k else 'west' if x == S + k else 'south' if z == -k else 'north'
                        b.set(x, y, z, stairs('stone_brick' if k < 3 else 'spruce', f, 'top'))
    H0 = TOP
    for x in range(-3, S + 4):
        for z in range(-3, S + 4):
            b.set(x, H0, z, 'spruce_planks')
    for y in range(H0 + 1, H0 + 7):
        for x in range(-3, S + 4):
            for z in range(-3, S + 4):
                if x in (-3, S + 3) or z in (-3, S + 3):
                    post = (x + 3) % 4 == 0 if z in (-3, S + 3) else (z + 3) % 4 == 0
                    if post or y in (H0 + 1, H0 + 6):
                        b.set(x, y, z, log('spruce_log', 'y' if post else ('x' if z in (-3, S + 3) else 'z')))
                    elif y in (H0 + 3, H0 + 4) and ((x + z) % 4 == 2):
                        b.set(x, y, z, 'glass_pane')
                    else:
                        b.set(x, y, z, 'white_terracotta')
    # 곡선 모임지붕(종 모양 처마)
    Sr = {}
    E = 2
    for x in range(-3 - E, S + 4 + E):
        for z in range(-3 - E, S + 4 + E):
            d = min(x - (-3 - E), (S + 3 + E) - x, z - (-3 - E), (S + 3 + E) - z)
            Sr[(x, z)] = 2 * (H0 + 7) - 1 + L8._cum(L8.EAVE_STEPS, d)
    L8.place_roof(b, Sr, 'dark_oak')
    peak = max(Sr.values()) // 2
    for y in range(peak, peak + 4):
        b.set(S // 2, y, S // 2, 'spruce_fence' if y < peak + 3 else 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    # 네 귀 작은 고깔 탑
    for (tx, tz) in ((-4, -4), (S + 4, -4), (-4, S + 4), (S + 4, S + 4)):
        L8.corbel_ring(b, tx, tz, 1, H0 - 2, 'spruce')
        b.set(tx, H0 - 3, tz, stairs('spruce', 'north', 'top'))
        for y in range(H0 - 1, H0 + 10):
            for (x, z) in ring(tx, tz, 2):
                b.set(x, y, z, log('spruce_log', 'y') if (x + z) % 3 == 0 else ('glass_pane' if y in (H0 + 3, H0 + 4) and (x * 5 + z) % 3 == 1 else 'white_terracotta'))
            for (x, z) in disk(tx, tz, 1):
                b.set(x, y, z, 'spruce_planks' if y == H0 - 1 else None)
        L8.witch_hat(b, tx, tz, H0 + 10, 3, 'dark_oak')
    for (cx, cz) in ((4, 4), (12, 4), (4, 12), (12, 12)):    # 회랑 안 화로
        b.set(cx, H0 + 1, cz, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')
    for x in (4, 12):
        banner(b, x, H0 - 6, S + 1, 'south', 'blue')
    # 경비 초소(로비 8차 몸체)
    g, _ = L8.shaped8('망루 경비 초소', seed + 1, [(0, 0, 13, 11, 2)], style=5, ground='stone', chim=1)
    paste(b, g, S + 8, 0, 3, 0, replace=False)
    # 목책 + 문루 + 횃불 기둥
    for x in range(-20, -2):
        if x in (-12, -11, -10):
            continue
        for y in range(0, 5):
            b.set(x, y, 12, log('spruce_log', 'y') if y < 4 else 'spruce_fence')
        b.set(x, -1, 12, 'dirt'); b.set(x, -2, 12, 'dirt')
    for x in (-13, -9):
        for y in range(0, 8):
            b.set(x, y, 12, log('dark_oak_log', 'y'))
    for x in range(-14, -7):
        b.set(x, 8, 12, log('dark_oak_log', 'x'))
    Sg = {}
    for x in range(-15, -6):
        for z in range(10, 15):
            d = min(z - 10, 14 - z)
            Sg[(x, z)] = 2 * 9 + 1 + L8._cum(L8.EAVE_STEPS, d)
    L8.place_roof(b, Sg, 'dark_oak')
    for (x, z) in ((-6, S + 8), (S + 6, S + 9), (-16, 15), (-6, 15)):
        b.set(x, -1, z, 'cobblestone')
        for y in range(0, 5):
            b.set(x, y, z, 'cobblestone_wall')
        b.set(x, 5, z, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')
    repair_half_gaps(b)
    b.connect()
    b.shift(-8, -(S + 10))
    return b


DESIGNS = [
    ('lob7_entry_windmill3', '로비 진입로 풍차 3차(마녀 모자 지붕·버팀 발코니·X자 날개)', windmill3),
    ('lob7_entry_tower3', '로비 진입로 망루 3차(내민 전투 회랑·곡선 지붕·귀 고깔 탑)', watchtower3),
]
