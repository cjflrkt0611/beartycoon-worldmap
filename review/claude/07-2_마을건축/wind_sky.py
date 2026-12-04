"""바람마을 하늘 신전(12/04 사용자): 바람신 대신전(maya_great_temple, 603×401×125)을 대신하는 새 신전, 크기 0.8배.

모티브(사용자 지정): 마추픽추 + 하늘을 찌르는 고탑(하늘기둥) + 부러진 창 모양 기둥 고리(창기둥) + 해·달 두 제단(일륜·월륜의 제단).
특정 게임의 배치·문양을 옮기지 않고 분위기만 빌린 독자 디자인이다.

배치(설계도 (0,0,0) = 세계 (5062, 241, 1780), 정북, maya_great_temple 과 같은 자리):
  * 성역: 옛 대신전 기단 윤곽을 그 가운데를 기준으로 0.8배로 줄임(454×297, 해자 포함 약 474×317). 마추픽추 계단밭 석축 4단(단 높이 8,
    아래 세 단 윗면은 풀밭 계단밭, 꼭대기 단은 돌 포장). 바깥 해자(폭 10). 동서남북 축마다 단을 오르는 돌계단(폭 7)과 꼭대기 들머리의 사다리꼴 돌문.
  * 꼭대기 가운데 하늘 탑: 반지름 12 둥근 탑, 안에 벽을 따라 도는 나선 계단(두 바퀴 남짓) → 꼭대기 전망 단(Y+85), 둘레 갈빗대 버팀벽 8개,
    풍화한 구리 띠, 부서진 구멍, 꼭대기 창끝 첨탑 4개. 성역 바닥에서 탑 끝까지 높이 약 100(옛 125의 0.8배).
  * 탑 둘레 둥근 단(반지름 30)에 창 모양 기둥 12개(4개는 부러져 토막이 누움) + 반사 연못 고리(둑길 4곳).
  * 동쪽 해 제단 / 서쪽 달 제단: 2단 둥근 제단(반지름 18·12), 바닥 무늬(햇살 / 초승달), 가운데 해 묶는 돌·달 돌, 둘레 빛 기둥 8개.
  * 꼭대기 단 빈 자리에 마추픽추 돌집(maya.stone_house) 여러 채.
"""
import math, os
import numpy as np
from scipy import ndimage as ndi
from kit2 import Build, stairs, slab, st
import maya
from maya import STONE, PAVE, stone_house

NT, TS, TH, SCALE = 4, 11, 6, 0.8      # 14-1: 세계 높이 상한(Y319 = 고원 241+78) 때문에 단 높이 8→6
SY = NT * TH                      # 꼭대기 단 걷는 높이(32)
TOWER_R, TOPF = 14, 68             # 꼭대기 첨탑 끝 = TOPF+9 = 77(세계 Y318)            # 탑 반지름, 꼭대기 전망 단 바닥(블록) 높이
TOWER_STONE = {'stone_bricks': 4, 'mossy_stone_bricks': 3, 'cracked_stone_bricks': 2, 'andesite': 1, 'polished_andesite': 1}
FACE = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}


def _footprint():
    H, P, dist, r0, X0, Z0 = maya._plateau()
    ox, oz = maya.ORIGIN[0] - X0, maya.ORIGIN[2] - Z0
    F0 = dist > r0
    Zg, Xg = np.mgrid[0:H.shape[0], 0:H.shape[1]]
    sx = np.round((Xg - ox) / SCALE + ox).astype(int); sz = np.round((Zg - oz) / SCALE + oz).astype(int)
    ok = (sx >= 0) & (sx < H.shape[1]) & (sz >= 0) & (sz < H.shape[0])
    F = np.zeros_like(F0); F[ok] = F0[sz[ok], sx[ok]]
    F = ndi.binary_opening(F, iterations=2)
    dF = ndi.distance_transform_edt(F)
    lvl = np.full(H.shape, -1, np.int16)
    for k in range(NT):
        lvl[dF > k * TS] = k
    moat = (ndi.distance_transform_edt(~F) <= 10) & ~F & P
    return lvl, moat, ox, oz, dF


def _face_of(dx, dz):
    if abs(dx) >= abs(dz):
        return 'east' if dx > 0 else 'west'
    return 'south' if dz > 0 else 'north'


def terraces(b, lvl, moat, ox, oz):
    B = b.b
    pick = b.pick
    zs, xs = np.nonzero((lvl >= 0) | moat)
    for z, x in zip(zs, xs):
        X, Z = int(x - ox), int(z - oz)
        axis = abs(X) <= 5 or abs(Z) <= 5
        if moat[z, x]:
            if axis:
                for y in range(-4, 0):
                    B[(X, y, Z)] = pick(STONE)
                B[(X, -1, Z)] = 'smooth_stone'
            else:
                for y in range(-3, 0):
                    B[(X, y, Z)] = 'water[level=0]'
                B[(X, -4, Z)] = 'mud'
            continue
        k = int(lvl[z, x])
        top = (k + 1) * TH - 1
        nb = [lvl[z + dz, x + dx] for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        if any(v < k for v in nb):                                          # 석축 벽(바깥 줄)
            for y in range(-4, top + 1):
                B[(X, y, Z)] = 'mossy_stone_bricks' if (X * 7 + y * 3 + Z * 5) % 23 == 0 else pick(STONE)
            if not axis:
                B[(X, top + 1, Z)] = slab('polished_andesite')               # 석축 위 갓돌
            continue
        if any(lvl[z + 2 * dz, x + 2 * dx] < k for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            for y in range(-4, top + 1):
                B[(X, y, Z)] = pick(STONE)
        for y in range(-4, -1):                                             # 기초
            B[(X, y, Z)] = 'stone'
        if axis:
            B[(X, top - 1, Z)] = pick(STONE); B[(X, top, Z)] = 'smooth_stone'
        elif k < NT - 1:                                                    # 계단밭(풀밭)
            B[(X, top - 1, Z)] = 'dirt'
            B[(X, top, Z)] = 'moss_block' if (X * 13 + Z * 7) % 29 == 0 else 'grass_block[snowy=false]'
            if (X * 31 + Z * 17) % 11 == 0:
                B[(X, top + 1, Z)] = 'short_grass'
        else:                                                               # 꼭대기: 마추픽추 중앙 광장처럼 풀밭, 축 길은 돌
            B[(X, top - 1, Z)] = 'dirt'
            B[(X, top, Z)] = 'moss_block' if (X * 13 + Z * 7) % 31 == 0 else 'grass_block[snowy=false]'
            if (X * 31 + Z * 17) % 13 == 0:
                B[(X, top + 1, Z)] = 'short_grass'
    # 축마다 단을 오르는 돌계단: 경계 k(아래 단 k-1 또는 땅 → 단 k)
    for (ax, az) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        f = FACE[(-ax, -az)]
        for k in range(NT):
            t = 0
            while lvl[oz + az * t, ox + ax * t] >= k:
                t += 1
            for s in range(TH):
                d = t + TH - 1 - s
                y = k * TH + s
                for w in range(-3, 4):
                    X, Z = ax * d + (az != 0) * w, az * d + (ax != 0) * w
                    B[(X, y, Z)] = stairs('stone_brick', f)
                    for yy in range(y - 4, y):
                        if yy >= k * TH - 1 and ((X, yy, Z) not in B or 'water' in B[(X, yy, Z)] or 'grass' in B[(X, yy, Z)]):
                            B[(X, yy, Z)] = 'stone_bricks'
                    for yy in range(y + 1, y + 5):
                        B.pop((X, yy, Z), None)
                for w in (-4, 4):
                    X, Z = ax * d + (az != 0) * w, az * d + (ax != 0) * w
                    B[(X, y, Z)] = 'polished_andesite'; B[(X, y + 1, Z)] = slab('polished_andesite')
                    for yy in range(k * TH - 1, y):
                        B[(X, yy, Z)] = 'polished_andesite'
            for w in range(-3, 4):                                          # 계단 끝 윗단 칸(벽 갓돌 자리) 비움
                X, Z = ax * (t - 1) + (az != 0) * w, az * (t - 1) + (ax != 0) * w
                for yy in range((k + 1) * TH, (k + 1) * TH + 4):
                    B.pop((X, yy, Z), None)


def gate(b, ax, az, t3):
    """꼭대기 들머리 사다리꼴 돌문(마추픽추): 축 위 꼭대기 단 안쪽 5칸, 두께 2, 높이 8."""
    B = b.b
    for dd in (t3 - 6, t3 - 5):
        for w in range(-7, 8):
            X, Z = ax * dd + (az != 0) * w, az * dd + (ax != 0) * w
            for y in range(SY, SY + 9):
                hy = y - SY
                open_ = (hy <= 3 and abs(w) <= 2) or (4 <= hy <= 5 and abs(w) <= 1)
                if open_:
                    B.pop((X, y, Z), None)
                    continue
                if abs(w) == 7 and hy >= 6:
                    continue
                B[(X, y, Z)] = 'chiseled_stone_bricks' if hy == 6 and abs(w) <= 3 else ('polished_andesite' if (w + y) % 3 else 'andesite')
            B[(X, SY + 9, Z)] = slab('polished_andesite') if abs(w) <= 6 else None
        for w in (-5, 5):                                                   # 벽감(사다리꼴 감실)
            X, Z = ax * dd + (az != 0) * w, az * dd + (ax != 0) * w
    for w in (-4, 4):
        X, Z = ax * (t3 - 7) + (az != 0) * w, az * (t3 - 7) + (ax != 0) * w
        B[(X, SY, Z)] = 'chiseled_stone_bricks'; B[(X, SY + 1, Z)] = st('lantern', hanging=False, waterlogged=False)


def dais(b):
    """탑 둘레 둥근 단(반지름 30, 한 칸 높이, 가장자리 계단) + 반사 연못 고리(31–40) + 창 모양 기둥 12개."""
    B = b.b
    R, PIN, POUT = 40, 41, 52
    for X in range(-POUT - 1, POUT + 2):
        for Z in range(-POUT - 1, POUT + 2):
            r = math.hypot(X, Z)
            axis = abs(X) <= 4 or abs(Z) <= 4
            if r <= R - 0.5:
                ring = int(r) % 6
                ang = math.atan2(Z, X)
                ray = int((ang + math.pi) / (2 * math.pi) * 24) % 2 == 0 and r > 14
                B[(X, SY, Z)] = 'calcite' if ring == 0 else ('smooth_stone' if ray else 'polished_andesite')
                B[(X, SY - 1, Z)] = 'stone_bricks'
            elif r <= R + 0.5:
                B[(X, SY, Z)] = stairs('stone_brick', _face_of(-X, -Z))
                B[(X, SY - 1, Z)] = 'stone_bricks'
            elif PIN <= r <= POUT and not axis:
                B[(X, SY - 1, Z)] = 'water[level=0]'
                B[(X, SY - 2, Z)] = 'polished_andesite'; B[(X, SY - 3, Z)] = 'polished_andesite'
                B.pop((X, SY, Z), None)
            elif POUT < r <= POUT + 1 and not axis:
                B[(X, SY, Z)] = slab('smooth_stone')
    rng = b.rng
    broken = {1, 4, 7, 10}
    for i in range(12):
        a = math.radians(15 + 30 * i)
        cx, cz = round(31 * math.cos(a)), round(31 * math.sin(a))
        full = 30 + (i * 5) % 9
        top = SY + 1 + (rng.randint(8, 15) if i in broken else full)
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                if abs(dx) + abs(dz) <= 5:
                    B[(cx + dx, SY + 1, cz + dz)] = 'polished_andesite'
                if max(abs(dx), abs(dz)) <= 2:
                    B[(cx + dx, SY + 2, cz + dz)] = 'chiseled_stone_bricks'
        for y in range(SY + 3, top):
            h = y - SY
            frac = (y - SY) / max(1, full)
            if i in broken or frac < 0.45:
                cells = [(dx, dz) for dx in range(-2, 3) for dz in range(-2, 3) if abs(dx) + abs(dz) <= 3]
            elif frac < 0.7:
                cells = [(dx, dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)]
            elif frac < 0.88:
                cells = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]
            else:
                cells = [(0, 0)]
            for dx, dz in cells:
                if i in broken and y == top - 1 and (dx + dz + i) % 2:
                    continue                                                # 부러진 면 들쭉날쭉
                B[(cx + dx, y, cz + dz)] = 'chiseled_stone_bricks' if h % 7 == 0 else ('calcite' if (h // 3) % 2 else 'polished_diorite')
        if i in broken:                                                     # 부러진 토막이 바깥으로 누움
            ox_, oz_ = round(math.cos(a)), round(math.sin(a))
            L = 9
            for kk in range(2, 2 + L):
                px, pz = cx + ox_ * (kk + 1), cz + oz_ * (kk + 1)
                if math.hypot(px, pz) > R - 2:
                    break
                for a2 in (-2, -1, 0, 1, 2):
                    qx, qz = px - oz_ * a2, pz + ox_ * a2
                    B[(qx, SY + 1, qz)] = 'calcite' if (kk // 3) % 2 else 'polished_diorite'
                    if abs(a2) <= 1:
                        B[(qx, SY + 2, qz)] = 'calcite' if (kk // 3) % 2 else 'polished_diorite'
                B[(px, SY + 3, pz)] = 'polished_diorite'
        else:
            B[(cx, top, cz)] = 'end_rod[facing=up]'


def tower(b):
    B = b.b
    pick = b.pick
    rng = b.rng
    R = TOWER_R
    for X in range(-R - 3, R + 4):
        for Z in range(-R - 3, R + 4):
            r = math.hypot(X, Z)
            if r <= R + 0.5:
                B[(X, SY, Z)] = 'polished_andesite' if r > R - 1.5 else ('calcite' if int(r) % 4 == 0 else 'stone_bricks')
                for y in range(SY + 1, TOPF):
                    if r > R - 1.6:
                        band = y - SY in (13, 14, 26, 27, 38, 39)
                        B[(X, y, Z)] = 'waxed_oxidized_cut_copper' if band and r > R - 0.6 else pick(TOWER_STONE)
                    else:
                        B.pop((X, y, Z), None)
    # 갈빗대 버팀벽 8개(높이 들쭉날쭉: 하늘을 찌르는 계단꼴 실루엣)
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        top = SY + (42, 30, 36, 24)[i % 4]
        for rr in (R + .6, R + 1.6, R + 2.6):
            x, z = round(rr * math.cos(a)), round(rr * math.sin(a))
            yt = top - int((rr - R - .6) * 7)
            for y in range(SY + 1, yt):
                B[(x, y, z)] = pick(TOWER_STONE)
            B[(x, yt, z)] = stairs('stone_brick', _face_of(-x, -z))
    # 문(남·북): 사다리꼴, 상인방
    for sgn in (1, -1):
        for zz in range(R - 2, R + 1):
            Z = sgn * zz
            for X in range(-2, 3):
                for y in range(SY + 1, SY + 6):
                    hy = y - SY
                    if (hy <= 3 and abs(X) <= 1) or (hy == 4 and X == 0):
                        B.pop((X, y, Z), None)
            for X in range(-2, 3):
                if zz >= R - 1:
                    B[(X, SY + 6, Z)] = 'chiseled_stone_bricks'
    # 좁은 창(8방, 세 높이)
    for i in range(8):
        a = math.radians(45 * i)
        for y0 in (SY + 10, SY + 22, SY + 34):
            for rr in (R - 1, R):
                x, z = round(rr * math.cos(a)), round(rr * math.sin(a))
                if i in (2, 6) and y0 == 44:
                    pass
                for y in range(y0, y0 + 3):
                    B.pop((x, y, z), None)
    # 부서진 구멍(바깥벽, Y+60 위)
    for _ in range(7):
        a = rng.uniform(0, 2 * math.pi); y0 = rng.randint(SY + 20, TOPF - 6)
        for dy in range(rng.randint(2, 4)):
            for da in (-0.06, 0, 0.06):
                x, z = round(R * math.cos(a + da)), round(R * math.sin(a + da))
                B.pop((x, y0 + dy, z), None)
    # 나선 계단(벽 안쪽 8.5–10.4, 남쪽 문에서 시작해 두 바퀴 남짓, 한 바퀴 26칸 오름)
    PITCH = 26
    cells = []
    for X in range(-R, R + 1):
        for Z in range(-R, R + 1):
            r = math.hypot(X, Z)
            if R - 3.6 <= r <= R - 1.6:
                th = (math.atan2(Z, X) - math.pi / 2) % (2 * math.pi)     # 남(+Z)에서 0
                cells.append((th, X, Z))
    cells.sort()
    path = {}
    for n in range(4):
        prev = None
        for th, X, Z in cells:
            y = SY + int((th + 2 * math.pi * n) / (2 * math.pi) * PITCH)
            if y > TOPF:
                continue
            if n == 0 and th < 0.35:
                continue                                                    # 문 바로 앞은 평바닥에서 시작
            path[(X, Z, n)] = y
    for (X, Z, n), y in path.items():
        th = (math.atan2(Z, X) - math.pi / 2) % (2 * math.pi)
        thp = th - 0.12
        yp = SY + int((thp + 2 * math.pi * n) / (2 * math.pi) * PITCH)
        tx, tz = -math.sin(math.atan2(Z, X)), math.cos(math.atan2(Z, X))
        if y == TOPF:
            continue
        B[(X, y, Z)] = stairs('polished_andesite', _face_of(tx, tz)) if yp < y else 'polished_andesite'
        B[(X, y - 1, Z)] = B.get((X, y - 1, Z)) or 'stone_bricks'
        for yy in range(y + 1, y + 4):
            if B.get((X, yy, Z), '').startswith('stone_brick') and (X, Z, n + 1) not in path:
                pass
    # 꼭대기 전망 단(바닥 TOPF): 나선이 닿는 곳은 구멍
    for X in range(-R, R + 1):
        for Z in range(-R, R + 1):
            r = math.hypot(X, Z)
            if r > R + 0.5:
                continue
            hole = any(TOPF - 4 <= path.get((X, Z, n), -99) < TOPF for n in range(4))
            if r <= R - 1.6 and hole:
                B.pop((X, TOPF, Z), None)
                continue
            B[(X, TOPF, Z)] = 'polished_andesite' if r > R - 1.6 else ('calcite' if int(r) % 3 == 0 else 'smooth_stone')
            if r > R - 0.6:                                                 # 성가퀴(부서짐)
                if (int(math.degrees(math.atan2(Z, X))) // 12) % 2 == 0 and rng.random() < 0.8:
                    B[(X, TOPF + 1, Z)] = pick(TOWER_STONE)
                    B[(X, TOPF + 2, Z)] = slab('stone_brick')
    # 가운데 바람 제단 + 창끝 첨탑 4개(대각)
    for X in range(-2, 3):
        for Z in range(-2, 3):
            if not any(TOPF - 4 <= path.get((X, Z, n), -99) < TOPF for n in range(4)):
                B[(X, TOPF + 1, Z)] = 'polished_andesite' if max(abs(X), abs(Z)) == 2 else 'chiseled_stone_bricks'
    B[(0, TOPF + 2, 0)] = 'sea_lantern'; B[(0, TOPF + 3, 0)] = 'end_rod[facing=up]'
    for i in range(4):
        a = math.radians(45 + 90 * i)
        x, z = round((R - 1) * math.cos(a)), round((R - 1) * math.sin(a))
        for y in range(TOPF + 1, TOPF + 9):
            B[(x, y, z)] = 'stone_brick_wall' if y > TOPF + 4 else 'chiseled_stone_bricks'
        B[(x, TOPF + 9, z)] = 'end_rod[facing=up]'


def altar(b, cx, kind):
    """해(kind='sun') / 달(kind='moon') 2단 둥근 제단. 가운데 축(z=0) 위, cx 는 가운데 x."""
    B = b.b
    levels = [(26, 2), (19, 2), (11, 2)]
    prev = SY - 1
    tops = []
    for (R, h) in levels:
        topy = prev + h
        for X in range(-R - 1, R + 2):
            for Z in range(-R - 1, R + 2):
                if math.hypot(X, Z) <= R + 0.5:
                    for y in range(prev + 1, topy + 1):
                        B[(cx + X, y, Z)] = 'polished_andesite' if math.hypot(X, Z) > R - 0.6 else 'stone_bricks'
        for (ax, az) in ((1, 0), (-1, 0), (0, 1), (0, -1)):                 # 축 계단(폭 5)
            for j in range(h):
                d = R + 1 + j
                y = topy - j
                for w in range(-2, 3):
                    X, Z = ax * d + (az != 0) * w, az * d + (ax != 0) * w
                    B[(cx + X, y, Z)] = stairs('stone_brick', FACE[(-ax, -az)])
                    for yy in range(prev + 1, y):
                        B[(cx + X, yy, Z)] = 'stone_bricks'
                    for yy in range(y + 1, y + 4):
                        B.pop((cx + X, yy, Z), None)
        tops.append((R, topy))
        prev = topy
    (RA, ya), (RM, ym), (RB, yb) = tops
    for X in range(-RA, RA + 1):                                            # 아래 단 윗면
        for Z in range(-RA, RA + 1):
            r = math.hypot(X, Z)
            if RM + 0.5 < r <= RA - 0.6:
                ring = abs(r - 23) < 0.6
                B[(cx + X, ya, Z)] = ('yellow_terracotta' if kind == 'sun' else 'light_blue_terracotta') if ring else 'smooth_stone'
    for X in range(-RM, RM + 1):                                            # 가운데 단 윗면
        for Z in range(-RM, RM + 1):
            r = math.hypot(X, Z)
            if RB + 0.5 < r <= RM - 0.6:
                B[(cx + X, ym, Z)] = ('orange_terracotta' if kind == 'sun' else 'blue_terracotta') if abs(r - 15) < 0.6 else 'calcite'
    for X in range(-RB, RB + 1):                                            # 위 단 무늬
        for Z in range(-RB, RB + 1):
            r = math.hypot(X, Z)
            if r > RB - 0.6:
                continue
            if kind == 'sun':
                ang = math.atan2(Z, X)
                ray = int((ang + math.pi) / (2 * math.pi) * 24) % 2 == 0
                m = 'gold_block' if r <= 2.5 else ('orange_terracotta' if r <= 4.5 else ('yellow_terracotta' if ray else 'calcite'))
            else:
                cres = r <= 10 and math.hypot(X - 4, Z - 3) > 7.0 and r > 4.5
                m = 'sea_lantern' if r <= 1.5 else ('lapis_block' if cres else ('blue_terracotta' if r <= 4.5 else 'calcite'))
            B[(cx + X, yb, Z)] = m
    if kind == 'sun':                                                       # 해 묶는 돌(마추픽추 인티와타나 꼴의 깎은 돌)
        for X in range(-1, 2):
            for Z in range(-1, 2):
                B[(cx + X, yb + 1, Z)] = 'polished_andesite'
        B[(cx, yb + 2, 0)] = 'chiseled_stone_bricks'; B[(cx, yb + 2, -1)] = 'polished_andesite'
        B[(cx, yb + 3, 0)] = 'polished_andesite'; B[(cx + 1, yb + 2, 0)] = stairs('polished_andesite', 'west')
    else:                                                                   # 달 돌 + 자수정
        B[(cx, yb + 1, 0)] = 'calcite'; B[(cx, yb + 2, 0)] = 'calcite'; B[(cx, yb + 3, 0)] = 'sea_lantern'
        for i in range(8):
            a = math.radians(22.5 + 45 * i)
            x, z = round(8 * math.cos(a)), round(8 * math.sin(a))
            if B.get((cx + x, yb, z)) and abs(z) > 2 and abs(x) > 2:
                B[(cx + x, yb + 1, z)] = 'amethyst_cluster[facing=up,waterlogged=false]'
    for i in range(8):                                                      # 빛 기둥 8개(아래 단 둘레, 축 피함)
        a = math.radians(22.5 + 45 * i)
        x, z = round(22.5 * math.cos(a)), round(22.5 * math.sin(a))
        for y in range(ya + 1, ya + 9):
            B[(cx + x, y, z)] = ('calcite' if kind == 'sun' else 'polished_diorite') if y < ya + 8 else 'chiseled_stone_bricks'
        B[(cx + x, ya + 9, z)] = 'shroomlight' if kind == 'sun' else 'sea_lantern'


def houses(b, lvl, ox, oz, dF):
    """꼭대기 단 빈 자리의 마추픽추 돌집."""
    placed = []
    rng = b.rng
    cand = []
    for X in range(-170, 190, 9):
        for Z in range(-120, 110, 9):
            cand.append((X, Z))
    rng.shuffle(cand)
    for (X, Z) in cand:
        W, L = rng.choice(((9, 7), (11, 7), (13, 9)))
        x0, z0 = X, Z
        box = (x0 - 3, z0 - 3, x0 + W + 3, z0 + L + 5)
        if math.hypot(X + W / 2, Z + L / 2) < 70:
            continue
        if min(math.hypot(X + W / 2 - c, Z + L / 2) for c in (112, -112)) < 40:
            continue
        if abs(X + W / 2) < 16 or abs(Z + L / 2) < 16:
            continue
        ok = True
        for xx in range(box[0], box[2] + 1):
            for zz in range(box[1], box[3] + 1):
                if dF[zz + oz, xx + ox] <= (NT - 1) * TS + 3:
                    ok = False; break
            if not ok:
                break
        if not ok or any(not (box[2] < p[0] or box[0] > p[2] or box[3] < p[1] or box[1] > p[3]) for p in placed):
            continue
        placed.append(box)
        stone_house(b, x0, SY, z0, W=W, L=L, h=4 + (W > 10))
        if len(placed) >= 16:
            break
    return len(placed)


def wind_sky_temple(seed=1404):
    b = Build('바람 하늘 신전', seed)
    lvl, moat, ox, oz, dF = _footprint()
    terraces(b, lvl, moat, ox, oz)
    for (ax, az) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        t = 0
        while lvl[oz + az * t, ox + ax * t] >= NT - 1:
            t += 1
        gate(b, ax, az, t)
    dais(b)
    tower(b)
    altar(b, 112, 'sun')
    altar(b, -112, 'moon')
    n = houses(b, lvl, ox, oz, dF)
    b.b = {k: v for k, v in b.b.items() if v is not None}
    b.meta = {'houses': n}
    b.name = '바람 하늘 신전(마추픽추·하늘 탑·창 기둥·해달 제단)'
    return b


# ------------------------------------------------------------------ 설원 신전·교회 따로(지형 없이)
def _front_to_origin(b):
    """앞(남, +z 끝)이 z=-1, x 가운데 0, 바닥 y=0 이 되게 옮김."""
    xs = [k[0] for k in b.b]; zs = [k[2] for k in b.b]; ys = [k[1] for k in b.b]
    dx = -(min(xs) + max(xs)) // 2; dz = -1 - max(zs); dy = -min(ys)
    b.b = {(x + dx, y + dy, z + dz): v for (x, y, z), v in b.b.items() if v is not None}
    return b


def snow_sanctum(seed=1405):
    import snow2
    b = Build('설원 거대 기둥 성소', seed)
    snow2.pillar_sanctum(b, 0, 0, 0)
    return _front_to_origin(b)


def snow_cathedral(seed=1406):
    import snow2
    b = Build('설원 쌍탑 교회', seed)
    snow2.cathedral(b, 0, 0, 0)
    return _front_to_origin(b)


def wind_pillar_temple():
    """14-1(12/04 사용자 'B대성역이 제일 맘에 들어'): 하늘 신전 자리(b230)를 기둥 신전 B 창기둥 대성역으로 교체."""
    import wind_sky_pillar as WP
    return WP.pillar_b()


DESIGNS = [
    ('maya_sky_temple', '바람 기둥 신전 — 창기둥 대성역(3단 돌 대지·거대한 돌기둥 숲·하늘기둥 탑 밑동, 세계 5062 241 1780 에 정북으로)', wind_pillar_temple),   # 옛 해·달 제단판: wind_sky_temple
]
SNOW_DESIGNS = [
    ('snow_sanctum', '설원 거대 기둥 성소(모그윈 7차에서 지형 빼고 건물만)', snow_sanctum),
    ('snow_cathedral', '설원 쌍탑 장미창 교회(모그윈 7차에서 지형 빼고 건물만)', snow_cathedral),
]
