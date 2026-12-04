"""바람 하늘 신전 교체 샘플 3종(12/04 사용자 "하늘 신전이 너무 이질적, 다른 디자인 샘플 3가지").

이질감의 원인으로 본 것: 마을(회색 돌쌓기·흰 띠·초가·풀 계단밭)에 없는 재료와 덩치 — 검은 큰 원통 탑, 녹청 구리 띠, 큰 파란 해자,
흰 동심원 바닥, 청금석·색 테라코타 무늬. 세 샘플 모두 마을 돌집과 같은 재료만 쓰고(돌·흰 띠·초가·짙은 참나무, 금은 해 표식 한 점),
바닥 넓이(0.8배 계단밭 4단·축 돌계단·꼭대기 들머리 돌문)는 지금 신전과 같게 두고 가운데만 바꾼다. 해자는 없앤다.
모티브(마추픽추·하늘기둥·창기둥·일륜/월륜 제단)는 분위기만 빌린 독자 디자인.

  A 산 위 성채     : 낮고 넓게. 가운데 둥근 돌탑(초가 고깔) + 긴 초가 회당 4채 + 창 기둥 길 + 해 언덕·달 마당.
  B 계단 하늘 탑   : 높이를 살림. 네모 계단탑 5단(단마다 초가 처마, 바깥 돌계단으로 꼭대기까지) + 회색 창 기둥 8.
  C 열주 성소      : 3단 네모 단(우시누) 위 큰 초가 기둥 전당 + 남쪽 창 기둥 두 줄 길 + 해·달 작은 단과 초가 정자.
"""
import math
import numpy as np
from kit2 import Build, stairs, slab, st, door, ladder
import wind_sky as W
from wind_sky import SY, NT, TS, FACE, _face_of
from maya import STONE, stone_house, sun_stone, _emblem

GRAY = {'stone_bricks': 4, 'mossy_stone_bricks': 2, 'cracked_stone_bricks': 1, 'andesite': 2, 'polished_andesite': 1}


# ---------------- 공통 ----------------
def base(b):
    lvl, moat, ox, oz, dF = W._footprint()
    W.terraces(b, lvl, np.zeros_like(moat), ox, oz)                       # 해자 없음
    for (ax, az) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        t = 0
        while lvl[oz + az * t, ox + ax * t] >= NT - 1:
            t += 1
        W.gate(b, ax, az, t)
    return lvl, ox, oz, dF


def course(b, y, y0, y1):
    return 'polished_andesite' if y == y0 else ('calcite' if y == y1 else b.pick(GRAY))


def spear(b, cx, cz, y0, H, broken=False):
    """회색 창 기둥: 받침 2단 → 아래로 갈수록 굵은 창 모양 몸 → 창끝(돌담 + 끝 막대)."""
    B = b.b
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            B[(cx + dx, y0, cz + dz)] = 'polished_andesite'
            if max(abs(dx), abs(dz)) <= 1:
                B[(cx + dx, y0 + 1, cz + dz)] = 'chiseled_stone_bricks'
    top = y0 + 2 + (H // 2 if broken else H)
    for y in range(y0 + 2, top):
        f = (y - y0) / H
        cells = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)] if f < 0.55 else [(0, 0)]
        for dx, dz in cells:
            B[(cx + dx, y, cz + dz)] = 'calcite' if (y - y0) % 6 == 0 else b.pick(GRAY)
    if broken:
        B[(cx + 1, y0, cz + 3)] = 'cracked_stone_bricks'; B[(cx + 2, y0, cz + 3)] = 'stone_bricks'
    else:
        B[(cx, top, cz)] = 'stone_brick_wall'; B[(cx, top + 1, cz)] = 'end_rod[facing=up]'


def round_tiers(b, cx, cz, y0, tiers, sq=False):
    """둥근(또는 모서리 둥근 네모) 단을 겹쳐 쌓고 네 축에 돌계단(폭 5). tiers = [(R, h), ...] 아래부터. 꼭대기 y 들을 돌려줌."""
    B = b.b
    prev = y0 - 1
    tops = []
    for (R, h) in tiers:
        topy = prev + h
        for X in range(-R - 1, R + 2):
            for Z in range(-R - 1, R + 2):
                d = max(abs(X), abs(Z)) - 0.35 * min(abs(X), abs(Z)) / max(1, R) * 3 if sq else math.hypot(X, Z)
                if d <= R + 0.5:
                    for y in range(prev + 1, topy + 1):
                        edge = d > R - 0.6
                        B[(cx + X, y, cz + Z)] = course(b, y, prev + 1, topy) if edge else 'stone'
                    B[(cx + X, topy, cz + Z)] = ('calcite' if d > R - 0.6 else ('smooth_stone' if (X + Z) % 2 else 'polished_andesite'))
        for (ax, az) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for j in range(h):
                d = R + 1 + j
                y = topy - j
                for w in range(-2, 3):
                    X, Z = ax * d + (az != 0) * w, az * d + (ax != 0) * w
                    B[(cx + X, y, cz + Z)] = stairs('stone_brick', FACE[(-ax, -az)])
                    for yy in range(prev + 1, y):
                        B[(cx + X, yy, cz + Z)] = 'stone_bricks'
                    for yy in range(y + 1, y + 4):
                        B.pop((cx + X, yy, cz + Z), None)
        tops.append(topy)
        prev = topy
    return tops


def pavilion(b, cx, cz, y0, hw=4, h=4, finial='end_rod[facing=up]'):
    """초가 정자: 네 모서리 돌기둥 + 가파른 초가 네모뿔 지붕 + 꼭대기 장식."""
    B = b.b
    for sx in (-hw, hw):
        for sz in (-hw, hw):
            for y in range(y0, y0 + h):
                B[(cx + sx, y, cz + sz)] = 'polished_andesite' if y == y0 else ('calcite' if y == y0 + h - 1 else 'stone_bricks')
    k = 0
    while hw + 1 - k >= 0:
        r = hw + 1 - k
        for X in range(-r, r + 1):
            for Z in range(-r, r + 1):
                if k == 0 or max(abs(X), abs(Z)) >= r - 1:
                    B[(cx + X, y0 + h + k, cz + Z)] = 'hay_block'
        k += 1
    for X in range(-hw + 1, hw):                                          # 천장(초가 속 막음)
        for Z in range(-hw + 1, hw):
            B[(cx + X, y0 + h, cz + Z)] = 'dark_oak_planks'
    B[(cx, y0 + h + k, cz)] = 'stone_brick_wall'; B[(cx, y0 + h + k + 1, cz)] = finial
    B[(cx, y0 + h - 1, cz)] = st('lantern', hanging=True, waterlogged=False)
    return y0 + h + k


def sun_top(b, cx, cz, y):
    """해 표식(바닥 햇살은 돌 두 가지, 가운데만 금) + 해 묶는 돌."""
    B = b.b
    for X in range(-5, 6):
        for Z in range(-5, 6):
            r = math.hypot(X, Z)
            if r <= 5.4:
                ray = int((math.atan2(Z, X) + math.pi) / (2 * math.pi) * 16) % 2 == 0
                B[(cx + X, y, cz + Z)] = 'gold_block' if r <= 1.2 else ('smooth_stone' if ray else 'polished_andesite')
    sun_stone(b, cx, y + 1, cz)


def moon_top(b, cx, cz, y):
    """달 표식: 흰 초승달 바닥 + 흰 달 돌(위 등)."""
    B = b.b
    for X in range(-5, 6):
        for Z in range(-5, 6):
            r = math.hypot(X, Z)
            if r <= 5.4:
                cres = r > 2.5 and math.hypot(X - 2, Z - 1.5) > 3.6
                B[(cx + X, y, cz + Z)] = 'calcite' if cres else 'polished_andesite'
    for yy in (1, 2, 3):
        B[(cx, y + yy, cz)] = 'calcite'
    B[(cx, y + 4, cz)] = st('lantern', hanging=False, waterlogged=False)


def houses(b, lvl, ox, oz, dF, keep_out, n=16):
    """꼭대기 단 돌집(keep_out = [(x0,z0,x1,z1), ...] 피할 상자)."""
    rng = b.rng
    placed = list(keep_out)
    cand = [(X, Z) for X in range(-170, 190, 9) for Z in range(-120, 110, 9)]
    rng.shuffle(cand)
    cnt = 0
    for (X, Z) in cand:
        W_, L = rng.choice(((9, 7), (11, 7), (13, 9)))
        box = (X - 3, Z - 3, X + W_ + 3, Z + L + 5)
        if abs(X + W_ / 2) < 16 or abs(Z + L / 2) < 16:
            continue
        ok = all(dF[zz + oz, xx + ox] > (NT - 1) * TS + 3 for xx in range(box[0], box[2] + 1, 2) for zz in range(box[1], box[3] + 1, 2))
        if not ok or any(not (box[2] < p[0] or box[0] > p[2] or box[3] < p[1] or box[1] > p[3]) for p in placed):
            continue
        placed.append(box)
        stone_house(b, X, SY, Z, W=W_, L=L, h=4 + (W_ > 10))
        cnt += 1
        if cnt >= n:
            break
    return cnt


def _finish(b, name, n):
    b.b = {k: v for k, v in b.b.items() if v is not None}
    b.meta = {'houses': n}
    b.name = name
    return b


# ---------------- A 산 위 성채 ----------------
def torreon(b, cx, cz, y0, R=8, H=13):
    """둥근 돌탑(마추픽추 해 신전 꼴): 바위 받침 위 둥근 벽, 사다리꼴 창, 초가 고깔, 안 사다리로 다락 전망."""
    B = b.b
    rng = b.rng
    for X in range(-R - 4, R + 5):                                         # 바위 받침(울퉁불퉁)
        for Z in range(-R - 4, R + 5):
            r = math.hypot(X, Z)
            hb = 3 if r <= R + 1 else (2 if r <= R + 2.6 else (1 if r <= R + 3.8 else 0))
            for y in range(y0, y0 + hb):
                B[(cx + X, y, cz + Z)] = 'andesite' if (X * 7 + Z * 3 + y) % 5 else 'stone'
    yb = y0 + 3
    for X in range(-R, R + 1):
        for Z in range(-R, R + 1):
            r = math.hypot(X, Z)
            if r > R + 0.4:
                continue
            B[(cx + X, yb - 1, cz + Z)] = 'polished_andesite' if r > R - 1 else 'smooth_stone'
            if r > R - 0.8:
                for y in range(yb, yb + H):
                    B[(cx + X, y, cz + Z)] = course(b, y, yb, yb + H - 1)
            if r <= R - 0.8:
                B[(cx + X, yb + 7, cz + Z)] = 'dark_oak_planks'               # 다락 바닥
    for deg in (0, 180, 270):                                             # 사다리꼴 창(동·서·북: 둥근 벽에서 양옆이 막히는 자리)
        a = math.radians(deg)
        x, z = round(R * math.cos(a)), round(R * math.sin(a))
        for yy in (2, 3, 9, 10):
            B[(cx + x, yb + yy, cz + z)] = 'glass_pane'
        B[(cx + x, yb + 11, cz + z)] = 'chiseled_stone_bricks'
        B[(cx + x, yb + 4, cz + z)] = 'chiseled_stone_bricks'
    for zz in range(R - 1, R + 4):                                        # 남 문 + 받침 돌계단
        for X in (-1, 0, 1):
            for y in range(yb, yb + 3):
                if zz <= R:
                    B.pop((cx + X, y, cz + zz), None)
    B[(cx, yb + 3, cz + R)] = 'chiseled_stone_bricks'
    for X in (-1, 0, 1):
        for j, zz in enumerate((R + 1, R + 2, R + 3)):
            B[(cx + X, y0 + 2 - j, cz + zz)] = stairs('stone_brick', 'north')
            for y in range(y0, y0 + 2 - j):
                B[(cx + X, y, cz + zz)] = 'stone_bricks'
            for y in range(y0 + 3 - j, y0 + 6):
                B.pop((cx + X, y, cz + zz), None)
    for y in range(yb, yb + 8):                                           # 안 사다리(북벽) → 다락
        B[(cx, y, cz - R + 1)] = ladder('south')
    k = 0                                                                 # 초가 고깔
    while True:
        rr = R + 1.5 - k * 0.75
        if rr < 0.6:
            break
        for X in range(-R - 2, R + 3):
            for Z in range(-R - 2, R + 3):
                r = math.hypot(X, Z)
                if r <= rr and (k == 0 or r > rr - 1.6):
                    B[(cx + X, yb + H + k, cz + Z)] = 'hay_block'
        k += 1
    B[(cx, yb + H + k, cz)] = 'stone_brick_wall'; B[(cx, yb + H + k + 1, cz)] = 'end_rod[facing=up]'
    B[(cx, yb + H - 1, cz)] = st('lantern', hanging=True, waterlogged=False)
    B[(cx + 3, yb, cz - 2)] = 'chiseled_stone_bricks'; B[(cx + 3, yb + 1, cz - 2)] = 'gold_block'   # 안 해 돌


def sample_a(seed=1451):
    b = Build('바람 하늘 신전 샘플 A 산 위 성채', seed)
    lvl, ox, oz, dF = base(b)
    torreon(b, 0, 0, SY + 1, R=9, H=13)
    for X in range(-24, 25):                                              # 가운데 마당(돌 포장, 둥근)
        for Z in range(-24, 25):
            r = math.hypot(X, Z)
            if 13.5 < r <= 24 and (X, SY + 1, Z) not in b.b:
                b.b[(X, SY, Z)] = 'polished_andesite' if int(r) % 4 else 'smooth_stone'
    halls = [(-44, -40), (14, -40), (-44, 31), (14, 31)]                  # 긴 초가 회당 4채(마당을 두름)
    for (x0, z0) in halls:
        stone_house(b, x0, SY, z0, W=31, L=9, h=5)
    for s in (1, -1):
        for i, X in enumerate((36, 52, 68, 84)):
            for Z in (-8, 8):
                spear(b, s * X, Z, SY + 1, 12 + (i % 2) * 3, broken=(i == 2 and Z < 0))
    tops = round_tiers(b, 112, 0, SY + 1, [(17, 3), (11, 3), (6, 3)], sq=True)   # 해 언덕(인티와타나 언덕)
    sun_top(b, 112, 0, tops[-1])
    tm = round_tiers(b, -112, 0, SY + 1, [(16, 2), (10, 2)])               # 달 마당 + 초가 정자
    moon_top(b, -112, 0, tm[-1])
    for (dx, dz) in ((-11, -11), (11, -11), (-11, 11), (11, 11)):
        pavilion(b, -112 + dx, dz, tm[0] + 1, hw=2, h=4)
    n = houses(b, lvl, ox, oz, dF, [(-48, -44, 48, 44), (88, -22, 136, 22), (-136, -22, -88, 22), (-90, -14, 90, 14)])
    return _finish(b, '바람 하늘 신전 샘플 A — 산 위 성채(둥근 돌탑·긴 회당·해 언덕·달 마당)', n)


# ---------------- B 계단 하늘 탑 ----------------
def step_tower(b, y0, halves=(24, 20, 16, 12, 8), TH=7):
    """네모 계단탑: 단마다 돌벽(흰 띠) + 초가 처마, 남쪽 단 바닥을 따라 오르는 돌계단(폭 2)으로 꼭대기까지."""
    B = b.b
    tops = []
    for k, hw in enumerate(halves):
        ya, yb = y0 + k * TH, y0 + (k + 1) * TH - 1
        for X in range(-hw, hw + 1):
            for Z in range(-hw, hw + 1):
                edge = max(abs(X), abs(Z)) == hw
                for y in range(ya, yb + 1):
                    B[(X, y, Z)] = course(b, y, ya, yb) if edge else 'stone'
                B[(X, yb, Z)] = 'calcite' if edge else ('smooth_stone' if (X + Z) % 2 else 'polished_andesite')
        if k < len(halves) - 1:                                           # 초가 처마(벽 한 칸 밖, 위에서 두 번째 줄)
            for X in range(-hw - 1, hw + 2):
                for Z in range(-hw - 1, hw + 2):
                    if max(abs(X), abs(Z)) == hw + 1:
                        B[(X, yb - 1, Z)] = 'hay_block'
            for side in ((1, 0), (-1, 0), (0, -1)):                       # 벽감(사다리꼴, 남쪽 빼고)
                for w in range(-hw + 3, hw - 2, 5):
                    X, Z = side[0] * hw + (side[0] == 0) * w, side[1] * hw + (side[1] == 0) * w
                    B[(X, ya + 2, Z)] = 'chiseled_stone_bricks'; B[(X, ya + 3, Z)] = 'chiseled_stone_bricks'
        tops.append(yb)
    # 바깥 돌계단: 단 k 위(바닥 tops[k]) 남쪽 터에서 단 k+1 위로. 방향을 번갈아(동 → 서 → 동 …)
    for k in range(len(halves) - 1):
        hw_up = halves[k + 1]
        zf = hw_up + 2                                                    # 벽에서 두 칸 밖(처마 피함)
        dirx = 1 if k % 2 == 0 else -1
        f = 'east' if dirx > 0 else 'west'
        for j in range(TH):
            x = dirx * (1 + j) - (dirx < 0) * 0
            y = tops[k] + 1 + j
            for z in (zf, zf + 1):
                B[(x, y, z)] = stairs('stone_brick', f)
                for yy in range(tops[k] + 1, y):
                    B[(x, yy, z)] = 'stone_bricks'
                for yy in range(y + 1, y + 4):
                    if B.get((x, yy, z), '') == 'hay_block' or (x, yy, z) not in B:
                        B.pop((x, yy, z), None)
        xe = dirx * (TH + 1)                                              # 계단 끝 → 윗단 남쪽 벽 넘어가는 칸(벽·처마 비움)
        for x in (dirx * TH, xe):
            for z in range(hw_up - 1, zf + 2):
                for yy in range(tops[k + 1] + 1, tops[k + 1] + 4):
                    B.pop((x, yy, z), None)
            for z in range(hw_up + 1, zf + 2):
                B[(x, tops[k + 1], z)] = 'polished_andesite'
                for yy in range(tops[k] + 1, tops[k + 1]):
                    B[(x, yy, z)] = 'stone_bricks'
    return tops


def sample_b(seed=1452):
    b = Build('바람 하늘 신전 샘플 B 계단 하늘 탑', seed)
    lvl, ox, oz, dF = base(b)
    halves = (24, 20, 16, 12, 8)
    for X in range(-34, 35):                                              # 탑 둘레 돌 마당
        for Z in range(-34, 35):
            if max(abs(X), abs(Z)) > 24:
                b.b[(X, SY, Z)] = 'polished_andesite' if (X * 3 + Z) % 5 else 'smooth_stone'
    # 첫 단으로 오르는 남쪽 계단(땅 → 단 0 위)
    tops = step_tower(b, SY + 1, halves, TH=7)
    for j in range(7):
        y = SY + 1 + j
        for x in (-1, 0, 1):
            b.b[(x, y, 24 + 7 - j)] = stairs('stone_brick', 'north')
            for yy in range(SY + 1, y):
                b.b[(x, yy, 24 + 7 - j)] = 'stone_bricks'
    for x in (-2, 2):
        for j in range(7):
            b.b[(x, SY + 1 + j, 24 + 7 - j)] = 'polished_andesite'
    yt = tops[-1]
    for X in range(-7, 8):                                                # 꼭대기: 반은 해 바닥, 반은 달 바닥
        for Z in range(-7, 8):
            r = math.hypot(X, Z)
            if r <= 6.5:
                if X >= 0:
                    ray = int((math.atan2(Z, X) + math.pi) / (2 * math.pi) * 16) % 2 == 0
                    b.b[(X, yt, Z)] = 'gold_block' if r <= 1.2 else ('smooth_stone' if ray else 'polished_andesite')
                else:
                    b.b[(X, yt, Z)] = 'calcite' if r > 3 and math.hypot(X + 2, Z - 1.5) > 3.6 else 'polished_andesite'
    for (x, z) in ((-7, -7), (7, -7), (-7, 7), (7, 7)):                   # 꼭대기 창끝 첨탑 넷
        for y in range(yt + 1, yt + 6):
            b.b[(x, y, z)] = 'chiseled_stone_bricks' if y < yt + 4 else 'stone_brick_wall'
        b.b[(x, yt + 6, z)] = 'end_rod[facing=up]'
    for y in range(yt + 1, yt + 4):                                       # 가운데 하늘 기둥(돌 → 흰 → 끝)
        b.b[(0, y, -3)] = 'calcite'
    b.b[(0, yt + 4, -3)] = 'stone_brick_wall'; b.b[(0, yt + 5, -3)] = 'end_rod[facing=up]'
    for i in range(8):                                                    # 회색 창 기둥 8(탑 둘레 r 31)
        a = math.radians(22.5 + 45 * i)
        spear(b, round(31 * math.cos(a)), round(31 * math.sin(a)), SY + 1, 14 + (i % 3) * 3, broken=(i in (2, 5)))
    tops_s = round_tiers(b, 112, 0, SY + 1, [(16, 2), (10, 2)])
    sun_top(b, 112, 0, tops_s[-1])
    tops_m = round_tiers(b, -112, 0, SY + 1, [(16, 2), (10, 2)])
    moon_top(b, -112, 0, tops_m[-1])
    n = houses(b, lvl, ox, oz, dF, [(-40, -40, 40, 40), (90, -20, 134, 20), (-134, -20, -90, 20)])
    return _finish(b, '바람 하늘 신전 샘플 B — 계단 하늘 탑(네모 5단·초가 처마·바깥 돌계단)', n)


# ---------------- C 열주 성소 ----------------
def hall(b, y0, hx=17, hz=12, H=7):
    """큰 초가 기둥 전당: 돌기둥(4칸 간격) + 낮은 돌 난간, 가파른 초가 맞배지붕(동서 용마루), 박공 해·달 무늬, 안 해·달 제단."""
    B = b.b
    for X in range(-hx, hx + 1):
        for Z in range(-hz, hz + 1):
            B[(X, y0 - 1, Z)] = 'smooth_stone' if (X + Z) % 2 else 'polished_andesite'
            edge = abs(X) == hx or abs(Z) == hz
            if edge:
                if X % 4 == 0 or abs(X) == hx and Z % 4 == 0 or (abs(X) == hx and abs(Z) == hz):
                    for y in range(y0, y0 + H):
                        B[(X, y, Z)] = 'polished_andesite' if y == y0 else ('calcite' if y == y0 + H - 1 else 'stone_bricks')
                elif not (abs(X) <= 2 and Z == hz):
                    B[(X, y0, Z)] = 'stone_brick_wall'
    for X in range(-hx, hx + 1):                                          # 들보
        for Z in (-hz, hz):
            B[(X, y0 + H, Z)] = 'stripped_dark_oak_log[axis=x]'
    for Z in range(-hz, hz + 1):
        for X in (-hx, hx):
            B[(X, y0 + H, Z)] = 'stripped_dark_oak_log[axis=z]'
    for X in range(-hx + 1, hx):
        for Z in range(-hz + 1, hz):
            B[(X, y0 + H, Z)] = 'dark_oak_planks'
    for k in range(hz + 2):                                               # 맞배 초가(남북으로 내려옴)
        y = y0 + H + 1 + k
        for X in range(-hx - 1, hx + 2):
            for Z in (-hz - 1 + k, hz + 1 - k):
                B[(X, y, Z)] = 'hay_block'
                B[(X, y - 1, Z)] = B.get((X, y - 1, Z)) or 'hay_block'
        if hz + 1 - k <= -hz - 1 + k:
            break
        for Z in range(-hz + k, hz + 1 - k):                               # 박공벽
            for X in (-hx, hx):
                B[(X, y, Z)] = b.pick(GRAY)
    _emblem(b, hx, y0 + H + 4, 0, 'sun'); _emblem(b, -hx, y0 + H + 4, 0, 'moon')
    ytop = max(y for (x, y, z) in B if abs(x) <= hx + 1 and abs(z) <= 1)
    for X in (-hx - 1, hx + 1):
        B[(X, ytop + 1, 0)] = 'stone_brick_wall'; B[(X, ytop + 2, 0)] = 'end_rod[facing=up]'
    for X in (-6, 6):                                                     # 안 해·달 제단
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                B[(X + dx, y0, -6 + dz)] = 'polished_andesite'
    B[(6, y0 + 1, -6)] = 'chiseled_stone_bricks'; B[(6, y0 + 2, -6)] = 'gold_block'
    B[(-6, y0 + 1, -6)] = 'calcite'; B[(-6, y0 + 2, -6)] = 'calcite'; B[(-6, y0 + 3, -6)] = st('lantern', hanging=False, waterlogged=False)
    for X in (-10, 0, 10):
        B[(X, y0 + H - 1, 0)] = st('lantern', hanging=True, waterlogged=False)


def sample_c(seed=1453):
    b = Build('바람 하늘 신전 샘플 C 열주 성소', seed)
    lvl, ox, oz, dF = base(b)
    tops = round_tiers(b, 0, 0, SY + 1, [(32, 4), (26, 4), (20, 4)], sq=True)   # 우시누 3단
    hall(b, tops[-1] + 1, hx=15, hz=11, H=7)
    for Z in range(36, 92, 8):                                            # 남쪽 창 기둥 두 줄 길
        for X in (-9, 9):
            spear(b, X, Z, SY + 1, 11 + ((Z // 8) % 2) * 3, broken=(Z == 68 and X < 0))
    for Z in range(34, 96):
        for X in range(-5, 6):
            if (X, SY + 1, Z) not in b.b:
                b.b[(X, SY, Z)] = 'polished_andesite' if (X + Z) % 3 else 'smooth_stone'
    ts = round_tiers(b, 112, 0, SY + 1, [(15, 3), (9, 3)], sq=True)
    pavilion(b, 112, 0, ts[-1] + 1, hw=4, h=5, finial='gold_block')
    b.b[(112, ts[-1] + 1, 0)] = 'chiseled_stone_bricks'; b.b[(112, ts[-1] + 2, 0)] = 'gold_block'
    tm = round_tiers(b, -112, 0, SY + 1, [(15, 3), (9, 3)])
    pavilion(b, -112, 0, tm[-1] + 1, hw=4, h=5, finial='calcite')
    b.b[(-112, tm[-1] + 1, 0)] = 'calcite'; b.b[(-112, tm[-1] + 2, 0)] = 'calcite'
    n = houses(b, lvl, ox, oz, dF, [(-36, -36, 36, 36), (-14, 30, 14, 100), (94, -19, 130, 19), (-130, -19, -94, 19)], n=20)
    return _finish(b, '바람 하늘 신전 샘플 C — 열주 성소(3단 네모 단·초가 기둥 전당·창 기둥 길)', n)


SAMPLES = [
    ('maya_sky_temple_a', '샘플 A 산 위 성채', sample_a),
    ('maya_sky_temple_b', '샘플 B 계단 하늘 탑', sample_b),
    ('maya_sky_temple_c', '샘플 C 열주 성소', sample_c),
]
