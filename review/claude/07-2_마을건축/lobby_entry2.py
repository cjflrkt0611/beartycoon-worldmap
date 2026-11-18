"""로비 진입로 풍차·망루 2배(11/18 사용자 "지금의 두 배로"): 가로·세로·높이 모두 2배로 다시 짠다(블록 하나를 키운 것이 아니라
층·창·난간을 2배 크기에 맞게 다시 배치). 모양은 확정된 6차(bt_lob6_entry_windmill·_tower)와 같다."""
import math
from kit2 import (Build, st, stairs, slab, log, lantern, name_of, foundation, fill, clear, walls, door, disk, ring, M,
                  banner)
from lobby import STONE, PAVE, roof


def entry_windmill2(seed=650):
    """진입로 풍차 2배: 돌 밑단 둥근 탑(반지름 12 → 10 → 8, 높이 44, 6층) + 회벽·통나무 위층, 둘레 나무 발코니 둘,
    원뿔 지붕(높이 24), 앞면 큰 날개 4(지름 약 62, 천 4칸 폭), 옆 곡식 창고(20×20)·건초 더미, 앞 마당."""
    b = Build('로비 진입로 풍차 2배', seed)
    cx = cz = 0
    for (x, z) in disk(cx, cz, 18):
        b.set(x, -2, z, 'cobblestone'); b.set(x, -1, z, 'spruce_planks' if math.hypot(x, z) <= 12 else M(b, PAVE)())
    def R(y):
        return 12 if y < 16 else 10 if y < 30 else 8
    for y in range(0, 44):
        r = R(y)
        if y < 16:
            m = lambda: M(b, {'cobblestone': 2, 'stone_bricks': 2, 'mossy_cobblestone': 1})()
        else:
            m = (lambda: 'white_terracotta') if y % 10 not in (0, 1) else (lambda: log('spruce_log'))
        for (x, z) in ring(cx, cz, r):
            b.set(x, y, z, m())
    for yy in (7, 15, 22, 29, 36):          # 층 바닥
        for (x, z) in disk(cx, cz, R(yy) - 1):
            b.set(x, yy, z, 'spruce_planks')
    for y in range(0, 43):                   # 사다리(북쪽 안벽 기둥)
        b.set(cx, y, cz - R(y) + 2, st('ladder', facing='south', waterlogged=False))
        b.set(cx, y, cz - R(y) + 1, 'spruce_planks')
    for y in (3, 10, 18, 25, 32, 39):        # 창(동·서·남동·남서)
        r = R(y)
        for (x, z) in ((cx + r, cz), (cx - r, cz), (cx + r, cz - 3), (cx - r, cz - 3)):
            if (x, y, z) in b.b:
                for dy in range(3):
                    b.set(x, y + dy, z, 'glass_pane')
    for x in range(cx - 2, cx + 3):          # 큰 문(폭 3·높이 4)
        for y in range(0, 5):
            b.set(x, y, cz + 12, None)
    for x in (cx - 2, cx + 2):
        for y in range(0, 5):
            b.set(x, y, cz + 12, 'stone_bricks')
    for x in range(cx - 2, cx + 3):
        b.set(x, 5, cz + 12, 'stone_bricks')
    for x, h in ((cx - 1, 'left'), (cx + 1, 'right')):
        b.set(x, 0, cz + 12, st('spruce_door', facing='south', half='lower', hinge=h, open=False, powered=False))
        b.set(x, 1, cz + 12, st('spruce_door', facing='south', half='upper', hinge=h, open=False, powered=False))
    b.set(cx, 0, cz + 12, 'stone_bricks'); b.set(cx, 1, cz + 12, 'stone_bricks')
    for y in (2, 3, 4):
        for x in (cx - 1, cx, cx + 1):
            b.set(x, y, cz + 12, 'stone_bricks' if y > 2 or x == cx else 'stone_bricks')
    # 발코니 둘(16층 높이 밑단 위, 30층 높이)
    for (yb, r0) in ((16, 12), (30, 10)):
        for rr in (r0 + 1, r0 + 2, r0 + 3):
            for (x, z) in ring(cx, cz, rr):
                b.set(x, yb, z, slab('spruce', 'top'))
        for (x, z) in ring(cx, cz, r0 + 3):
            b.set(x, yb + 1, z, 'spruce_fence')
        for (x, z) in ring(cx, cz, r0 + 1):
            if (x - cx) % 4 == 0 and (z - cz) % 4 == 0:
                b.set(x, yb - 1, z, stairs('spruce', 'north', 'top'))
    # 원뿔 지붕
    yy = 44
    for i in range(25):
        r = max(0, round(9 - i * 9 / 24))
        for (x, z) in (ring(cx, cz, r) if r else [(cx, cz)]):
            b.set(x, yy, z, 'dark_oak_planks')
        yy += 1
    for k in range(3):
        b.set(cx, yy + k, cz, 'spruce_fence')
    b.set(cx, yy + 3, cz, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    # 날개(앞면)
    hy, hz = 36, cz + 10
    for dz in range(-2, 4):
        b.set(cx, hy, hz + dz, log('spruce_log', 'z'))
    b.set(cx, hy, hz + 4, 'spruce_planks')
    for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for kk in range(1, 31):
            x, y = cx + dx * kk, hy + dy * kk
            if y < 2:
                break
            b.set(x, y, hz + 3, log('stripped_spruce_log', 'x' if dx else 'y'))
            if kk > 6:
                ox, oy = (0, 1) if dx else (1, 0)
                if dx < 0 or dy < 0:
                    ox, oy = -ox, -oy
                for s in (1, 2, 3, 4):
                    b.set(x + ox * s, y + oy * s, hz + 3, 'white_wool' if kk % 5 else 'spruce_planks')
                if kk % 5 == 0:
                    b.set(x + ox * 5, y + oy * 5, hz + 3, 'spruce_fence')
    # 옆 곡식 창고
    X0, Z0 = 18, -10
    foundation(b, X0, Z0, X0 + 19, Z0 + 19, 2, STONE, 'spruce_planks')
    walls(b, X0, Z0, X0 + 19, Z0 + 19, 0, 8, 'spruce_planks', corner=log('spruce_log'))
    for x in range(X0 + 4, X0 + 16, 4):
        for y in range(0, 9):
            b.set(x, y, Z0 + 19, log('spruce_log'))
    clear(b, X0 + 8, 0, Z0 + 19, X0 + 11, 4, Z0 + 19)
    for x in range(X0 + 8, X0 + 12):
        b.set(x, 5, Z0 + 19, log('spruce_log', 'x'))
    roof(b, X0, Z0, X0 + 19, Z0 + 19, 9, 'spruce', 'z', ends=2, eaves=2, gable_mat='spruce_planks')
    for i, (x, z) in enumerate([(X0 + 2 + a, Z0 + 22 + c) for a in range(0, 8, 2) for c in (0, 2)]):
        b.set(x, -1, z, M(b, PAVE)()); b.set(x, -2, z, 'stone')
        for dx in (0, 1):
            for dz in (0, 1):
                b.set(x + dx, -1, z + dz, M(b, PAVE)()); b.set(x + dx, -2, z + dz, 'stone')
                b.set(x + dx, 0, z + dz, 'hay_block[axis=y]')
                if i % 3 == 0:
                    b.set(x + dx, 1, z + dz, 'hay_block[axis=y]')
    for z in range(Z0 + 1, Z0 + 18, 3):
        for x in (X0 + 1, X0 + 18):
            b.set(x, 0, z, 'barrel[facing=up,open=false]'); b.set(x, 1, z, 'hay_block[axis=y]')
    b.connect()
    b.shift(0, -20)
    return b


def entry_tower2(seed=651):
    """진입로 망루 2배: 돌 네모 탑(17×17, 높이 44, 층 6) + 사방 4칸 내민 나무 망대(지붕·난간·화로 넷), 안 사다리 둘,
    아래 경비 초소(2층), 목책 울타리와 큰 문, 횃불 기둥."""
    b = Build('로비 진입로 망루 2배', seed)
    S = 16
    foundation(b, 0, 0, S, S, 3, STONE, 'cobblestone')
    walls(b, 0, 0, S, S, 0, 43, {'stone_bricks': 3, 'cobblestone': 2, 'mossy_stone_bricks': 1}, corner='polished_andesite')
    for y in range(0, 44, 11):
        for x in range(0, S + 1):
            for z in (0, S):
                if (x, y, z) in b.b and y > 0:
                    b.set(x, y, z, 'polished_andesite')
    for y in (7, 14, 21, 28, 35):
        fill(b, 1, y, 1, S - 1, y, S - 1, 'spruce_planks')
        for (x, z) in ((8, 0), (8, S), (0, 8), (S, 8), (4, 0), (12, 0), (4, S), (12, S)):
            for dy in (2, 3, 4):
                b.set(x, y + dy, z, 'iron_bars')
    for y in range(0, 44):
        b.set(1, y, 1, st('ladder', facing='east', waterlogged=False))
        b.set(S - 1, y, S - 1, st('ladder', facing='west', waterlogged=False)) if y > 7 else None
    for y in range(0, 8):
        b.set(S - 1, y, S - 1, None)
    clear(b, 7, 0, S, 9, 3, S)
    for x, h in ((7, 'left'), (9, 'right')):
        b.set(x, 0, S, st('spruce_door', facing='south', half='lower', hinge=h, open=False, powered=False))
        b.set(x, 1, S, st('spruce_door', facing='south', half='upper', hinge=h, open=False, powered=False))
    b.set(8, 0, S, 'polished_andesite'); b.set(8, 1, S, 'polished_andesite')
    # 망대(내밈 4)
    for x in range(-4, S + 5):
        for z in range(-4, S + 5):
            b.set(x, 44, z, 'spruce_planks' if 0 <= x <= S and 0 <= z <= S else slab('spruce', 'top'))
    b.set(1, 44, 1, st('ladder', facing='east', waterlogged=False))
    b.set(S - 1, 44, S - 1, st('ladder', facing='west', waterlogged=False))
    for x in range(-4, S + 5):
        for z in range(-4, S + 5):
            if x in (-4, S + 4) or z in (-4, S + 4):
                b.set(x, 45, z, 'spruce_fence')
                if (x + z) % 6 == 0:
                    b.set(x, 46, z, 'spruce_fence')
    for (x, z) in ((-4, -4), (S + 4, -4), (-4, S + 4), (S + 4, S + 4), (8, -4), (8, S + 4), (-4, 8), (S + 4, 8)):
        for y in range(45, 53):
            b.set(x, y, z, log('spruce_log'))
    for k in range(1, 5):   # 까치발
        for x in range(-k, S + k + 1, 4):
            b.set(x, 44 - (5 - k), -k, stairs('spruce', 'north', 'top')) if False else None
    for side in range(0, S + 1, 4):
        for k in range(1, 4):
            b.set(side, 44 - k, -k, log('spruce_log', 'z')); b.set(side, 44 - k, S + k, log('spruce_log', 'z'))
            b.set(-k, 44 - k, side, log('spruce_log', 'x')); b.set(S + k, 44 - k, side, log('spruce_log', 'x'))
    roof(b, -4, -4, S + 4, S + 4, 53, 'dark_oak', 'z', ends=2, eaves=2, gable_mat='spruce_planks')
    for (cx, cz) in ((4, 4), (12, 4), (4, 12), (12, 12)):
        b.set(cx, 45, cz, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')
        for (x, z) in ((cx - 1, cz), (cx + 1, cz), (cx, cz - 1), (cx, cz + 1)):
            b.set(x, 45, z, 'cobblestone_slab[type=bottom,waterlogged=false]')
    for x in (4, 12):
        banner(b, x, 40, S + 1, 'south', 'blue')
    # 경비 초소(2층)
    X0 = S + 1
    foundation(b, X0, 4, X0 + 15, S, 2, STONE, 'spruce_planks')
    walls(b, X0, 4, X0 + 15, S, 0, 9, 'spruce_planks', corner=log('spruce_log'))
    fill(b, X0 + 1, 5, 5, X0 + 14, 5, S - 1, 'spruce_planks')
    for x in range(X0 + 3, X0 + 15, 4):
        for y in (2, 3, 7, 8):
            b.set(x, y, S, 'glass_pane')
    clear(b, X0 + 7, 0, S, X0 + 8, 2, S)
    for y in range(0, 6):
        b.set(X0 + 14, y, 6, st('ladder', facing='west', waterlogged=False))
    roof(b, X0, 4, X0 + 15, S, 10, 'spruce', 'x', ends=0, eaves=2, gable_mat='spruce_planks')
    # 목책 + 횃불 기둥
    for x in range(-16, 0):
        if x in (-9, -8):
            continue
        for y in range(0, 5):
            b.set(x, y, 10, 'spruce_log[axis=y]' if y < 4 else 'spruce_fence')
        b.set(x, -1, 10, 'dirt'); b.set(x, -2, 10, 'dirt')
    for x in (-10, -7):
        for y in range(5, 8):
            b.set(x, y, 10, 'spruce_log[axis=y]')
    for x in range(-10, -6):
        b.set(x, 8, 10, log('spruce_log', 'x'))
    for (x, z) in ((-6, S + 6), (S + 6, S + 6), (-14, 13), (-2, 13)):
        b.set(x, -1, z, 'cobblestone'); b.set(x, -2, z, 'dirt')
        for y in range(0, 5):
            b.set(x, y, z, 'cobblestone_wall')
        b.set(x, 5, z, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')
    b.connect()
    b.shift(-8, -(S + 1))
    return b


DESIGNS = [
    ('lob6_entry_windmill2', '로비 진입로 풍차 2배', entry_windmill2),
    ('lob6_entry_tower2', '로비 진입로 망루 2배', entry_tower2),
]
