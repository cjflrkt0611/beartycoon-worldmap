"""설원 모그윈 신전·교회 고급판(12/01 사용자 "설원 신전·교회 퀄리티 올리기, 신전은 기둥이 너무 많음 — 창기둥·선단시티 신전 참고").

pillar_sanctum(b, cx, cz, y0) -> yb : 열주 영묘 신전(ruins7.colonnade_temple, 기둥 40여 개)을 대신하는 '거대 기둥 성소'.
  둥근 3단 기단(지름 약 64) 위에 거대한 기둥 8개만(5×5 몸통·모서리 깎음·받침·머리), 높이 들쭉날쭉(3개는 부러져 토막이
  바닥에 누움), 앞 두 기둥은 들보로 이어 문, 가운데 2단 원형 제단 + 얼음 결정, 바닥에 동심 고리·방사 줄무늬. 눈 덮임.
  참고한 분위기: 산꼭대기의 부서진 기둥 성소, 눈 덮인 고대 신전(특정 게임 배치·문양을 옮기지 않은 독자 디자인).
cathedral(b, cx, cz, y0, rot=False) : 고딕 교회(ruins7.gothic_church) 고급판. 같은 자리(길이 52·폭 22 몸채) 그대로에
  앞면 쌍탑, 장미창, 겹 뾰족 아치 정문, 날아가는 버팀벽(아치)+작은 첨탑, 돌 창살 뾰족 창, 북쪽 반원 제단부(애프스),
  가운데 첨탑, 반쯤 무너진 가파른 지붕·눈.
"""
import math
from kit2 import st, stairs, slab, M  # noqa: F401

STONE = {'stone_bricks': 5, 'mossy_stone_bricks': 1, 'cracked_stone_bricks': 2, 'polished_andesite': 2}
SNOW = 'snow[layers=1]'


def _snow_top(b, x0, x1, z0, z1, chance=0.55):
    tops = {}
    for (x, y, z) in b.b:
        if x0 <= x <= x1 and z0 <= z <= z1 and y > tops.get((x, z), -99):
            tops[(x, z)] = y
    for (x, z), y in tops.items():
        s = b.b[(x, y, z)]
        if b.rng.random() < chance and not any(t in s for t in ('stairs', 'slab', 'wall', 'pane', 'ice', 'candle', 'snow', 'fence', 'rod', 'chain')):
            b.set(x, y + 1, z, SNOW)


def giant_pillar(b, x, z, y0, h, broken=False):
    """5×5 몸통(모서리 깎음) + 7×7 받침 2단 + 7×7 머리. broken 이면 머리 없이 위가 들쭉날쭉."""
    rng = b.rng
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            b.set(x + dx, y0, z + dz, 'polished_andesite')
            if max(abs(dx), abs(dz)) <= 2 or abs(dx) + abs(dz) <= 4:
                b.set(x + dx, y0 + 1, z + dz, 'chiseled_stone_bricks' if (dx + dz) % 2 else 'stone_bricks')
    top = y0 + 2 + h
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if abs(dx) == 2 and abs(dz) == 2:
                continue                                                   # 모서리 깎음
            hh = top
            if broken:
                hh = top - int(6 * (0.5 + 0.5 * math.sin(dx * 1.7 + dz * 2.3 + x)))
            for y in range(y0 + 2, hh):
                fl = (dx in (-1, 1) or dz in (-1, 1)) and abs(dx) <= 2 and abs(dz) <= 2 and max(abs(dx), abs(dz)) == 2
                b.set(x + dx, y, z + dz, 'smooth_stone' if fl else ('polished_diorite' if (y // 6) % 2 else 'calcite'))
    if not broken:
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                b.set(x + dx, top, z + dz, 'chiseled_stone_bricks')
                if max(abs(dx), abs(dz)) <= 2:
                    b.set(x + dx, top + 1, z + dz, 'polished_andesite')
    return top + 1


def fallen_drum(b, x, z, y, L, axis):
    for k in range(L):
        for a in (-1, 0, 1):
            for yy in (0, 1, 2):
                if abs(a) + abs(yy - 1) <= 1 or (a == 0):
                    p = (x + k, y + yy, z + a) if axis == 'x' else (x + a, y + yy, z + k)
                    b.set(*p, 'calcite' if (k // 3) % 2 else 'polished_diorite')


def pillar_sanctum(b, cx, cz, y0, R=32):
    rng = b.rng
    for i, r in enumerate((R, R - 2, R - 4)):                               # 둥근 3단 기단
        for x in range(cx - r - 1, cx + r + 2):
            for z in range(cz - r - 1, cz + r + 2):
                d = math.hypot(x - cx, z - cz)
                if d <= r + 0.5:
                    b.set(x, y0 + i, z, 'polished_andesite' if d > r - 1.0 else M(b, STONE)())
                    if i == 0:
                        for yy in range(0, y0):
                            if (x, yy, z) not in b.b:
                                b.set(x, yy, z, 'stone')
    yb = y0 + 3
    for x in range(cx - R, cx + R + 1):                                     # 바닥 무늬: 동심 고리 + 방사 줄
        for z in range(cz - R, cz + R + 1):
            d = math.hypot(x - cx, z - cz)
            if d > R - 4 + 0.5:
                continue
            a = (math.degrees(math.atan2(z - cz, x - cx)) + 360) % 45
            if abs(d - 18) < 0.7 or abs(d - 10) < 0.7:
                m = 'packed_ice'
            elif (a < 1.2 or a > 43.8) and 10 < d < 26:
                m = 'polished_diorite'
            else:
                m = 'smooth_stone' if int(d) % 2 else 'polished_andesite'
            b.set(x, yb - 1, z, m)
    for k in range(4):                                                      # 앞(남) 넓은 계단
        for x in range(cx - 6, cx + 7):
            z = cz + R - 3 + k + 1
            b.set(x, y0 + 2 - k, z, stairs('stone_brick', 'north'))
            for yy in range(y0 + 3 - k, y0 + 6):
                b.b.pop((x, yy, z), None)
    # 거대 기둥 8개(지름 22 둘레, 앞 두 개 = 문)
    hs = [44, 38, 30, 44, 20, 40, 26, 44]
    broken = [False, False, True, False, True, False, True, False]
    tops = {}
    for k in range(8):
        a = math.radians(90 + 22.5 + 45 * k)                                 # 앞(남, +z) 양옆에 기둥이 오게
        px, pz = cx + round(22 * math.cos(a)), cz + round(22 * math.sin(a))
        tops[k] = (px, pz, giant_pillar(b, px, pz, yb, hs[k], broken[k]))
        if broken[k]:
            fx = px + rng.choice([-9, 4]); fz = pz + rng.choice([-6, 3])
            fallen_drum(b, fx, fz, yb, rng.randint(7, 12), rng.choice(['x', 'z']))
    # 앞 문: 남쪽 두 기둥(k=0, 7) 들보
    (ax, az, at), (bx, bz, bt) = tops[0], tops[7]
    t = max(at, bt)
    for x in range(min(ax, bx) - 3, max(ax, bx) + 4):
        for dz in (-1, 0, 1):
            b.set(x, t, az + dz, 'chiseled_stone_bricks' if x % 4 == 0 else 'polished_andesite')
            b.set(x, t + 1, az + dz, slab('polished_andesite') if dz else 'polished_andesite')
    for x in range(min(ax, bx) + 4, max(ax, bx) - 3):                       # 들보 밑 장식 띠
        b.set(x, t - 1, az + 1, stairs('polished_andesite', 'north', 'top'))
    # 가운데 원형 제단 + 얼음 결정
    for i, r in enumerate((7, 5)):
        for x in range(cx - r, cx + r + 1):
            for z in range(cz - r, cz + r + 1):
                if math.hypot(x - cx, z - cz) <= r + 0.5:
                    b.set(x, yb + i, z, 'calcite' if i else 'polished_diorite')
    for x in range(cx - 1, cx + 2):
        for z in range(cz - 1, cz + 2):
            b.set(x, yb + 2, z, 'chiseled_quartz_block')
    b.set(cx, yb + 3, cz, 'blue_ice'); b.set(cx, yb + 4, cz, 'blue_ice'); b.set(cx, yb + 5, cz, 'packed_ice')
    for k in range(6):                                                      # 제단 둘레 얼음 가시
        a = math.radians(30 + 60 * k)
        x, z = cx + round(6 * math.cos(a)), cz + round(6 * math.sin(a))
        for y in range(yb + 1, yb + 1 + 2 + k % 3):
            b.set(x, y, z, 'packed_ice')
        b.set(x, yb + 3 + k % 3, z, 'ice')
    for (x, z) in ((cx - 9, cz + 9), (cx + 9, cz + 9), (cx - 9, cz - 9), (cx + 9, cz - 9)):
        b.set(x, yb, z, 'chiseled_stone_bricks'); b.set(x, yb + 1, z, st('soul_lantern', hanging=False, waterlogged=False))
    _snow_top(b, cx - R - 12, cx + R + 12, cz - R - 12, cz + R + 12)
    return yb


def cathedral(b, cx, cz, y0, rot=False):
    rng = b.rng
    W, L, H = 22, 52, 24
    x0, x1, z0, z1 = cx - W // 2, cx + W // 2, cz - L // 2, cz + L // 2
    S = lambda: M(b, STONE)()
    # 몸채 벽 + 돌 창살 뾰족 창
    for y in range(y0, y0 + H):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if not (x in (x0, x1) or z in (z0, z1)):
                    continue
                bay = (z - z0) % 8
                if x in (x0, x1) and bay in (3, 4, 5) and y0 + 5 <= y <= y0 + 16:
                    top_pt = y >= y0 + 15 and bay != 4
                    if top_pt:
                        b.set(x, y, z, S())
                    elif bay == 4 and (y - y0) % 4 == 0:
                        b.set(x, y, z, 'stone_brick_wall')                  # 가로 창살
                    else:
                        b.set(x, y, z, 'light_blue_stained_glass_pane')        # 창은 빈틈없이(외톨이·반쪽 판 없게)
                elif z == z1 and abs(x - cx) <= 2 and y < y0 + 9:
                    b.set(x, y, z, None)                                    # 정문
                else:
                    b.set(x, y, z, S())
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            b.set(x, y0 - 1, z, 'polished_andesite' if (x + z) % 2 else 'chiseled_stone_bricks' if (x * z) % 7 == 0 else 'stone_bricks')
    # 겹 뾰족 아치 정문(바깥으로 3겹)
    for k in range(3):
        zz = z1 + 1 + k
        for x in range(cx - 4 - k, cx + 5 + k):
            for y in range(y0, y0 + 11 + k):
                inside = abs(x - cx) <= 2 + k and y < y0 + 9 + (1 if abs(x - cx) <= k else 0)
                if not inside and (abs(x - cx) >= 3 + k or y >= y0 + 9 + k):
                    b.set(x, y, zz, 'chiseled_stone_bricks' if k == 0 else S())
    # 앞면 쌍탑(9×9, 높이 50) + 뾰족 지붕
    for tx in (x0 - 4, x1 - 4):
        for y in range(y0, y0 + 50):
            for x in range(tx, tx + 9):
                for z in range(z1 - 8, z1 + 1):
                    if x in (tx, tx + 8) or z in (z1 - 8, z1):
                        if (y - y0) % 12 in (7, 8, 9, 10) and (x == tx + 4 or z == z1 - 4):
                            continue
                        b.set(x, y, z, S())
        for k in range(5):
            for x in range(tx + k, tx + 9 - k):
                for z in range(z1 - 8 + k, z1 + 1 - k):
                    if x in (tx + k, tx + 8 - k) or z in (z1 - 8 + k, z1 - k):
                        if not (tx > cx and k > 2 and rng.random() < 0.6):
                            b.set(x, y0 + 50 + 3 * k, z, 'deepslate_tiles'); b.set(x, y0 + 51 + 3 * k, z, 'deepslate_tiles')
                            b.set(x, y0 + 52 + 3 * k, z, 'deepslate_tiles')
    # 장미창(앞 박공, 지름 9)
    rc = (cx, y0 + 15)
    for x in range(cx - 5, cx + 6):
        for y in range(y0 + 10, y0 + 21):
            d = math.hypot(x - rc[0], y - rc[1])
            if d <= 4.6:
                spoke = abs(x - cx) == 0 or y == rc[1] or abs(abs(x - cx) - abs(y - rc[1])) == 0
                b.set(x, y, z1, 'chiseled_stone_bricks' if d < 1 or (spoke and d < 4) else
                      ('red_stained_glass_pane' if d > 3.5 else 'blue_stained_glass_pane' if (x + y) % 2 else 'yellow_stained_glass_pane'))
            elif d <= 5.6:
                b.set(x, y, z1, 'chiseled_stone_bricks')
    # 날아가는 버팀벽 + 작은 첨탑
    for z in range(z0, z1 - 7, 8):
        for side in (-1, 1):
            px = cx + side * (W // 2 + 5)
            for y in range(y0, y0 + H - 6):
                for dx in (0, side):
                    b.set(px + dx, y, z, S())
            for k in range(1, 5):                                           # 아치(벽 위로 비스듬히)
                b.set(px - side * k, y0 + H - 7 + k, z, stairs('stone_brick', 'west' if side > 0 else 'east', 'top'))
                b.set(px - side * k, y0 + H - 6 + k, z, S())
            for y in range(y0 + H - 6, y0 + H - 1):
                b.set(px, y, z, 'stone_brick_wall')
            b.set(px, y0 + H - 1, z, st('end_rod', facing='up'))
    # 북쪽 반원 제단부(애프스, 반지름 10) + 높은 창
    for y in range(y0, y0 + H - 2):
        for a in range(0, 181, 6):
            x = cx + round(10 * math.cos(math.radians(a)))
            z = z0 - round(10 * math.sin(math.radians(a)))
            win = a % 36 == 18 and y0 + 5 <= y <= y0 + 15
            b.set(x, y, z, 'light_blue_stained_glass' if win else S())          # 둥근 벽 창은 유리 블록
    for x in range(cx - 10, cx + 11):
        for z in range(z0 - 10, z0):
            if math.hypot(x - cx, (z - z0)) <= 9.5:
                b.set(x, y0 - 1, z, 'polished_andesite')
    # 가파른 지붕(반쯤 무너짐) + 용마루 장식 + 가운데 첨탑
    zr = z1 - 8                                                         # 지붕은 쌍탑 뒷면에서 끝나고, 탑 사이는 박공벽
    for k in range(W // 2 + 2):
        y = y0 + H + int(k * 1.6)
        for x in range(x0 - 1 + k, x1 + 2 - k):
            for yy in range(y0 + H, y + 1):
                b.set(x, yy, zr, S())
        for z in range(z0 - 1, zr):
            if z < cz - 4 and math.sin(k * 0.9 + z * 0.37) > -0.1:
                continue
            for x in (x0 - 1 + k, x1 + 1 - k):
                if x0 - 1 + k <= x1 + 1 - k:
                    b.set(x, y, z, 'deepslate_tiles'); b.set(x, y - 1, z, 'deepslate_tiles')
    ry = y0 + H + int((W // 2 + 1) * 1.6) + 1
    for z in range(cz - 4, z1, 3):
        b.set(cx, ry, z, 'deepslate_tile_wall')
    for y in range(ry, ry + 18):                                            # 가운데 첨탑(가늘게)
        r = max(0, 2 - (y - ry) // 6)
        for x in range(cx - r, cx + r + 1):
            for z in range(cz + 2 - r, cz + 3 + r):
                b.set(x, y, z, 'deepslate_tiles')
    # 속: 기둥 두 줄·의자·제단
    for z in range(z0 + 4, z1 - 3, 8):
        for x in (cx - 5, cx + 5):
            for y in range(y0, y0 + H - 1):
                b.set(x, y, z, 'polished_andesite' if y % 5 else 'chiseled_stone_bricks')
    for z in range(cz - 6, z1 - 4, 2):
        for x in list(range(x0 + 2, cx - 6)) + list(range(cx + 7, x1 - 1)):
            if rng.random() < 0.8:
                b.set(x, y0, z, stairs('spruce', 'south'))
    for x in range(cx - 3, cx + 4):
        b.set(x, y0, z0 - 4, 'polished_andesite'); b.set(x, y0 + 1, z0 - 4, 'chiseled_stone_bricks' if abs(x - cx) <= 1 else None)
    b.set(cx, y0 + 2, z0 - 4, st('candle', candles=4, lit=False, waterlogged=False))
    _snow_top(b, x0 - 12, x1 + 12, z0 - 14, z1 + 6, 0.45)
