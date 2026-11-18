"""사막 피라미드 새 디자인 2기 + 오아시스 호수.

피라미드: 지금 월드맵(사막마을 E5) 피라미드와 같은 크기·비율 — 큰 것 밑변 336·높이 144, 작은 것 밑변 202·높이 86.
- 고대 문명: 층층 단(층 높이 5–7로 들쭉날쭉), 층마다 깎은 사암 겉돌, 몇 층마다 새김 띠(조각 사암 + 붉은 칠 흔적),
  남쪽 가운데 큰 문(기둥·상인방) → 긴 굴 → 가운데 무덤방(기둥·석관·단지·의심스러운 모래), 문 양옆 두 갈래 큰 계단,
  꼭대기 무너진 사당과 금빛 갓돌 조각, 앞 열주 길·오벨리스크(하나는 부러짐).
- 낡은 느낌: 단 끝이 군데군데 떨어져 나감, 한 모서리가 크게 무너짐(아래 돌무더기), 서쪽 아래층에 모래가 쌓여 비탈이 됨,
  겉돌 색이 섞이고 마른 덤불.
속은 비움(겉 껍질 약 9칸 + 굴·무덤방 벽만). WorldEdit로 놓을 때 -a로 붙이면 속은 원래 땅이 남는다.

오아시스 호수: 마을 가운데 큰 호수(약 130×100), 깊이 1–6, 모래 물가 + 초록 풀 고리, 사탕수수·수련, 작은 섬,
야자수 약 34그루(코코넛), 북쪽 옛 돌 계단 물터(가트)와 부서진 기둥, 남쪽 나무 부두.
"""
import math
from kit2 import Build, st, stairs, slab, log, lantern, name_of, FULL, fill, column, disk, ring, M
import schemlib as _sl

_sl.COL.update({'smooth_sandstone': (222, 206, 160), 'cut_sandstone': (216, 200, 150), 'chiseled_sandstone': (196, 176, 124),
                'sandstone': (216, 202, 152), 'sand': (230, 214, 160), 'orange_terracotta': (162, 84, 38),
                'gold_block': (240, 200, 50), 'raw_gold_block': (210, 160, 60), 'jungle_log': (86, 68, 26),
                'jungle_leaves': (50, 120, 30), 'cocoa': (140, 80, 40), 'sugar_cane': (140, 190, 90), 'lily_pad': (40, 120, 40),
                'grass_block': (100, 140, 60), 'short_grass': (90, 140, 60), 'fern': (70, 120, 50), 'clay': (160, 166, 180),
                'dead_bush': (140, 110, 60), 'suspicious_sand': (220, 200, 150), 'cobweb': (220, 220, 220),
                'smooth_sandstone_stairs': (222, 206, 160), 'cut_sandstone_slab': (216, 200, 150), 'spruce_planks': (114, 84, 48),
                'sandstone_wall': (216, 202, 152), 'decorated_pot': (170, 100, 70)})

SS = 'smooth_sandstone'
CASE = {'cut_sandstone': 6, 'sandstone': 3, 'smooth_sandstone': 2}     # 겉돌(색 섞임)
TREAD = {'smooth_sandstone': 5, 'sandstone': 3, 'cut_sandstone': 1}
CORE = 'sandstone'
BAND = {'chiseled_sandstone': 5, 'cut_sandstone': 2, 'orange_terracotta': 1}
WATER = st('water', level=0)


def center_front(b):
    b.connect()
    (x0, y0, z0), (x1, y1, z1) = b.bounds()
    b.shift(-(x0 + x1) // 2, -z1)
    return b


# ---------------------------------------------------------------- 피라미드
def _room(b, x0, x1, y0, y1, z0, z1, floor=('cut_sandstone', 'chiseled_sandstone'), bands=()):
    """속이 빈 상자 방: 바닥 y0, 천장 y1, 벽 겉돌(+ 새김 띠 높이들). 안은 비운다."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            for y in range(y0, y1 + 1):
                if y == y0:
                    b.set(x, y, z, floor[(x + z) % 2] if not edge else 'sandstone')
                elif y == y1:
                    b.set(x, y, z, 'sandstone' if (x + z) % 5 else 'cut_sandstone')
                elif edge:
                    b.set(x, y, z, M(b, BAND)() if (y - y0) in bands else M(b, CASE)())
                else:
                    b.set(x, y, z, None)


def _open(b, x0, x1, y0, y1, z0, z1):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                b.set(x, y, z, None)


def _pillar(b, x, z, y0, h, w=2):
    for y in range(y0, y0 + h):
        for dx in range(w):
            for dz in range(w):
                m = 'chiseled_sandstone' if y in (y0, y0 + h - 1) else 'orange_terracotta' if y == y0 + h // 2 else 'cut_sandstone'
                b.set(x + dx, y, z + dz, m)


def _gallery(b, xc, half, z_start, dz, run, y_start, rise, height, step_face):
    """오르는 큰 회랑: z_start에서 dz(±1) 방향으로 run 칸, y_start에서 rise만큼 오름. 단면 안쪽 폭 2*half+1, 높이 height,
    벽 위쪽은 안으로 들여 쌓은(내쌓기) 천장. 바닥은 오를 때 계단. 반환: 끝 z, 끝 바닥 위 칸 y."""
    prev = None
    for k in range(run + 1):
        z = z_start + dz * k
        yb = y_start + round(k * rise / run)
        for x in range(xc - half - 1, xc + half + 2):
            for y in range(yb - 2, yb + height + 1):
                edge = x in (xc - half - 1, xc + half + 1)
                if y <= yb - 1:
                    if y == yb - 1:
                        s = stairs('smooth_sandstone', step_face) if (prev is not None and yb > prev and not edge) else ('cut_sandstone' if not edge else 'sandstone')
                    else:
                        s = 'sandstone'
                    b.set(x, y, z, s)
                elif y == yb + height:
                    b.set(x, y, z, 'sandstone')
                elif edge:
                    b.set(x, y, z, M(b, BAND)() if y == yb + 3 else M(b, CASE)())
                elif y >= yb + height - 2 and abs(x - xc) == half and half >= 2:   # 내쌓기
                    b.set(x, y, z, stairs('cut_sandstone', 'east' if x < xc else 'west', 'top'))
                else:
                    b.set(x, y, z, None)
        if k % 10 == 5:
            b.set(xc, yb + height - 1, z, lantern(True))
        prev = yb
    return z_start + dz * run, y_start + rise


def _maze_block(b, x0, x1, z0, z1, y0, h, seed, entry, exit_):
    """미로 구역(길 3칸·벽 1칸·높이 h): 통째로 돌을 채운 뒤 길을 판다. entry/exit = (칸 i, 칸 j, 방향)."""
    import random as _r
    rng = _r.Random(seed)
    C, R = (x1 - x0) // 4, (z1 - z0) // 4
    x1, z1 = x0 + C * 4, z0 + R * 4
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            b.set(x, y0 - 1, z, 'cut_sandstone')
            for y in range(y0, y0 + h):
                b.set(x, y, z, M(b, CASE)())
            b.set(x, y0 + h, z, 'sandstone')
    seen, stack = {(0, 0)}, [(0, 0)]
    def cell(i, j):
        _open(b, x0 + 1 + 4 * i, x0 + 3 + 4 * i, y0, y0 + h - 1, z0 + 1 + 4 * j, z0 + 3 + 4 * j)
    cell(0, 0)
    while stack:
        i, j = stack[-1]
        nb = [(i + a, j + c) for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= i + a < C and 0 <= j + c < R and (i + a, j + c) not in seen]
        if not nb:
            stack.pop(); continue
        n = rng.choice(nb); seen.add(n); stack.append(n); cell(*n)
        if n[0] != i:
            wx = x0 + 4 * max(i, n[0])
            _open(b, wx, wx, y0, y0 + h - 1, z0 + 1 + 4 * j, z0 + 3 + 4 * j)
        else:
            wz = z0 + 4 * max(j, n[1])
            _open(b, x0 + 1 + 4 * i, x0 + 3 + 4 * i, y0, y0 + h - 1, wz, wz)
    for (i, j, side) in (entry, exit_):
        if side == 'east':
            _open(b, x1, x1, y0, y0 + h - 1, z0 + 1 + 4 * j, z0 + 3 + 4 * j)
        else:
            _open(b, x0, x0, y0, y0 + h - 1, z0 + 1 + 4 * j, z0 + 3 + 4 * j)
    for k in range(0, C * R, 7):   # 거미줄·의심스러운 모래
        i, j = k % C, (k // C) % R
        b.set(x0 + 2 + 4 * i, y0 + h - 1, z0 + 2 + 4 * j, 'cobweb')
        if k % 3 == 0:
            b.set(x0 + 1 + 4 * i, y0, z0 + 3 + 4 * j, 'suspicious_sand[dusted=0]')
    return C, R, x1, z1


def interior(b, cx, cz, W, H, f, rng):
    """피라미드 속: 큰 열주 홀 → 서쪽 미로 → 보물방 / 동쪽 창고 복도 → 창고 넷 / 북쪽 큰 회랑(오름) → 왕의 방 →
    둘째 회랑(남쪽으로 오름) → 위 성소 → 사다리 굴 → 꼭대기 사당."""
    Rh = round(20 * f); Hh = round(18 * f)
    g1 = 3 if f > 0.8 else 2                         # 큰 회랑 안 반폭
    # 큰 열주 홀
    _room(b, cx - Rh, cx + Rh, -1, Hh, cz - Rh, cz + Rh, bands=(4, Hh - 4))
    step = max(6, round(8 * f))
    for px in range(cx - Rh + step // 2 + 1, cx + Rh - 2, step):
        for pz in range(cz - Rh + step // 2 + 1, cz + Rh - 2, step):
            if abs(px - cx) <= 3 or abs(pz - cz) <= 2:
                continue
            _pillar(b, px, pz, 0, Hh, 3 if f > 0.8 else 2)
    b.set(cx, 0, cz, 'chiseled_sandstone'); b.set(cx, 1, cz, 'gold_block')
    for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        b.set(cx + dx, 0, cz + dz, st('yellow_candle', candles=3, lit=True, waterlogged=False))
    for x in range(cx - Rh + 3, cx + Rh - 2, 6):       # 벽 앞 수호상(2단 몸 + 머리)
        for zz, fz in ((cz - Rh + 1, 1), (cz + Rh - 1, -1)):
            if abs(x - cx) <= 4:
                continue
            for y in range(0, 5):
                b.set(x, y, zz, 'cut_sandstone' if y < 4 else 'chiseled_sandstone')
            b.set(x, 5, zz, 'blue_terracotta'); b.set(x, 6, zz, 'yellow_terracotta')
    for x in (cx - Rh // 2, cx + Rh // 2):
        b.set(x, Hh - 1, cz, 'iron_chain[axis=y,waterlogged=false]'); b.set(x, Hh - 2, cz, lantern(True))
    # 서쪽 미로 → 보물방
    Lw = round(56 * f); Lz = round(26 * f)
    Cm, Rm = Lw // 4, (2 * Lz) // 4
    jm = Rm // 2
    mx1 = cx - Rh
    mx0 = mx1 - 4 * Cm
    _open(b, cx - 3, cx + 3, 0, 8, cz + Rh, cz + Rh)        # 남쪽 굴 → 홀
    _maze_block(b, mx0, mx1, cz - Lz, cz - Lz + 4 * Rm, 0, 5, rng.randint(0, 9999), (Cm - 1, jm, 'east'), (0, jm, 'west'))
    tr = round(9 * f) + 2
    tx1 = mx0
    _room(b, tx1 - 2 * tr, tx1, -1, round(10 * f) + 4, cz - tr, cz + tr, bands=(3,))
    _open(b, mx0, mx0, 0, 4, cz - Lz + 1 + 4 * jm, cz - Lz + 3 + 4 * jm)
    for x in range(tx1 - 2 * tr + 2, tx1 - 1, 2):
        b.set(x, 0, cz - tr + 1, 'gold_block' if x % 4 else 'raw_gold_block')
        b.set(x, 0, cz + tr - 1, st('chest', facing='north', type='single', waterlogged=False) if x % 4 else 'gold_block')
    b.set(tx1 - tr, 0, cz, 'gold_block'); b.set(tx1 - tr, 1, cz, 'gold_block'); b.set(tx1 - tr, 2, cz, 'raw_gold_block')
    # 동쪽 창고 복도 + 창고 넷
    Le = round(48 * f)
    _room(b, cx + Rh, cx + Rh + Le, -1, 6, cz - 3, cz + 3, bands=(3,))
    _open(b, cx + Rh, cx + Rh, 0, 4, cz - 2, cz + 2)
    sr = max(4, round(5 * f))
    for k, xs in enumerate(range(cx + Rh + sr + 3, cx + Rh + Le - sr, 2 * sr + 3)):
        for side in (-1, 1):
            zc0 = cz + side * (3 + sr + 1)
            _room(b, xs - sr, xs + sr, -1, 6, zc0 - sr, zc0 + sr, bands=(3,))
            _open(b, xs - 1, xs + 1, 0, 3, min(cz + side * 3, cz + side * (4)), max(cz + side * 3, cz + side * 4))
            for x in range(xs - sr + 1, xs + sr, 2):
                b.set(x, 0, zc0 + side * (sr - 1), 'decorated_pot[cracked=false,facing=south,waterlogged=false]' if (x + k) % 3 else 'suspicious_sand[dusted=0]')
                b.set(x, 0, zc0 - side * (sr - 1), 'barrel[facing=up,open=false]' if (x + k) % 2 else 'decorated_pot[cracked=true,facing=north,waterlogged=false]')
    # 북쪽 큰 회랑 → 왕의 방
    run1, rise1 = round(50 * f), round(40 * f)
    _open(b, cx - g1, cx + g1, 0, 8, cz - Rh, cz - Rh)
    zk, yk = _gallery(b, cx, g1, cz - Rh - 1, -1, run1, 0, rise1, 10 if f > 0.8 else 8, 'north')
    g2c = cx + g1 + 4
    Kw = max(round(10 * f), g2c - cx + 3)
    Kd = round(20 * f)
    Kh = round(14 * f)
    kz1 = zk - 1
    _room(b, cx - Kw, cx + Kw, yk - 1, yk + Kh, kz1 - Kd, kz1, bands=(3, Kh - 3))
    _open(b, cx - g1, cx + g1, yk, yk + 7, kz1, kz1)
    fill(b, cx - 2, yk, kz1 - Kd // 2 - 3, cx + 2, yk + 2, kz1 - Kd // 2 + 3, 'smooth_sandstone')   # 큰 석관
    for z in range(kz1 - Kd // 2 - 3, kz1 - Kd // 2 + 4):
        b.set(cx, yk + 3, z, 'gold_block' if z % 3 == 0 else slab('cut_sandstone'))
    for (px, pz) in ((cx - Kw + 2, kz1 - Kd + 2), (cx + Kw - 3, kz1 - Kd + 2), (cx - Kw + 2, kz1 - 3), (cx + Kw - 3, kz1 - 3)):
        _pillar(b, px, pz, yk, Kh, 2)
    for x in range(cx - Kw + 2, cx + Kw - 1, 3):
        b.set(x, yk, kz1 - Kd + 1, 'gold_block' if x % 2 else 'decorated_pot[cracked=false,facing=south,waterlogged=false]')
    # 둘째 회랑(남쪽으로 오름) → 위 성소
    Sr = max(round(8 * f), g2c - cx + 2)
    yu = round(95 * f)
    zs0 = kz1 + 1
    run2 = (cz - Sr) - zs0
    _open(b, g2c - 1, g2c + 1, yk, yk + 4, kz1, kz1)
    zu, yu2 = _gallery(b, g2c, 1, zs0, 1, run2, yk, yu - yk, 5, 'south')
    Sh = round(12 * f)
    _room(b, cx - Sr, cx + Sr, yu2 - 1, yu2 + Sh, cz - Sr, cz + Sr, bands=(3,))
    _open(b, g2c - 1, g2c + 1, yu2, yu2 + 3, cz - Sr, cz - Sr)
    b.set(cx, yu2, cz, 'chiseled_sandstone'); b.set(cx, yu2 + 1, cz, 'gold_block'); b.set(cx, yu2 + 2, cz, 'gold_block')
    for (x, z) in ((cx - 2, cz), (cx + 2, cz), (cx, cz - 2)):
        b.set(x, yu2, z, st('orange_candle', candles=4, lit=True, waterlogged=False))
    # 사다리 굴(성소 천장 → 꼭대기)
    sx_, sz_ = cx - 2, cz + 2
    for y in range(yu2, H):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if (dx, dz) != (0, 0):
                    if y > yu2 + Sh:
                        b.set(sx_ + dx, y, sz_ + dz, 'sandstone')
        b.set(sx_, y, sz_, st('ladder', facing='south', waterlogged=False))
        if y > yu2 + Sh or y >= yu2:
            b.set(sx_, y, sz_ - 1, 'sandstone')
    for y in range(H, H + 2):
        b.set(sx_, y, sz_, None)
    return dict(hall=Rh)


def majesty(b, cx, zf, f, rng):
    """바깥 위엄: 앞 큰 탑문(파일론 둘 + 가운데 문, 깃대·붉은 깃발), 길 양옆 누운 수호 사자상(스핑크스) 둘."""
    # 탑문
    pz0 = zf + 54
    D = max(6, round(10 * f)); TH = round(38 * f); TW = round(12 * f)
    gate_h = 5
    for side in (-1, 1):
        xc = cx + side * (gate_h + TW + 1)
        for y in range(0, TH):
            inset = y // 6
            hw = TW - inset
            hd = D // 2 - inset // 2
            for x in range(xc - hw, xc + hw + 1):
                for z in range(pz0 - hd, pz0 + hd + 1):
                    edge = abs(x - xc) == hw or abs(z - pz0) == hd
                    if edge or y in (0, TH - 1):
                        b.set(x, y, z, M(b, BAND)() if y % 9 == 4 else ('chiseled_sandstone' if abs(x - xc) == hw and abs(z - pz0) == hd else M(b, CASE)()))
        top_hw = TW - (TH - 1) // 6
        top_hd = D // 2 - ((TH - 1) // 6) // 2
        for x in range(xc - top_hw - 1, xc + top_hw + 2):        # 처마(갈매기 돌림띠)
            for z in range(pz0 - top_hd - 1, pz0 + top_hd + 2):
                if abs(x - xc) == top_hw + 1 or abs(z - pz0) == top_hd + 1:
                    b.set(x, TH, z, 'cut_sandstone')
        for x in range(xc - top_hw, xc + top_hw + 1):
            for z in range(pz0 - top_hd, pz0 + top_hd + 1):
                b.set(x, TH, z, 'smooth_sandstone')
        for k in (-1, 1):                                          # 깃대 + 깃발
            fx = xc + k * (TW // 2)
            for y in range(0, TH + 6):
                b.set(fx, y, pz0 + D // 2 + 1, 'dark_oak_fence') if (fx, y, pz0 + D // 2 + 1) not in b.b else None
            for y in (TH - 6, TH - 14):
                hd_ = D // 2 - (y // 6) // 2
                b.set(fx, y, pz0 + hd_ + 1, st('red_wall_banner', facing='south'))
        if rng.random() < 2:   # 한쪽 위 모서리가 깨짐
            for x in range(xc + side * (top_hw - 3), xc + side * (top_hw + 2), side):
                for y in range(TH - 5, TH + 1):
                    if rng.random() < 0.6:
                        b.set(x, y, pz0 - top_hd, None)
    for x in range(cx - gate_h, cx + gate_h + 1):               # 가운데 문(상인방)
        for z in range(pz0 - 2, pz0 + 3):
            for y in range(round(20 * f), round(20 * f) + 4):
                b.set(x, y, z, 'cut_sandstone' if y < round(20 * f) + 3 else M(b, BAND)())
    for x in (cx - gate_h, cx + gate_h):
        for z in range(pz0 - 2, pz0 + 3):
            for y in range(0, round(20 * f)):
                b.set(x, y, z, 'chiseled_sandstone' if y % 5 == 0 else 'cut_sandstone')
    # 누운 수호 사자상 둘
    L = round(26 * f); Wd = max(5, round(9 * f)); Hb = max(4, round(7 * f))
    for side in (-1, 1):
        sx = cx + side * round(24 * f)
        z0 = zf + 10
        for z in range(z0, z0 + L):
            for x in range(sx - Wd // 2, sx + Wd // 2 + 1):
                hh = Hb - (1 if abs(x - sx) == Wd // 2 else 0) - (1 if z > z0 + L - 4 else 0)
                for y in range(0, hh):
                    if rng.random() < 0.97:
                        b.set(x, y, z, 'sandstone' if y < hh - 1 else 'smooth_sandstone')
        for k in (-1, 1):                                          # 앞발
            for z in range(z0 + L, z0 + L + round(8 * f)):
                for x in (sx + k * (Wd // 2 - 1), sx + k * (Wd // 2 - 2)):
                    b.set(x, 0, z, 'cut_sandstone'); b.set(x, 1, z, 'smooth_sandstone')
        hz = z0 + L - 3
        hw2 = max(3, round(4 * f))
        for y in range(Hb, Hb + round(9 * f)):                     # 머리 + 머리쓰개 줄무늬
            for x in range(sx - hw2, sx + hw2 + 1):
                for z in range(hz - 3, hz + 3):
                    face = z == hz + 2 and abs(x - sx) <= hw2 - 2
                    stripe = 'yellow_terracotta' if (y + x) % 2 else 'blue_terracotta'
                    b.set(x, y, z, 'cut_sandstone' if face else stripe if abs(x - sx) >= hw2 - 1 or z < hz else 'cut_sandstone')
        b.set(sx, Hb + round(9 * f) // 2, hz + 2, None)          # 떨어져 나간 코


def pyramid(name, seed, W, H, risers, top_hw=6, collapse=None, drift_west=5, band_every=6):
    """W: 밑변, H: 높이, risers: 층 높이 목록(합 = H). 원점 = 밑변 남서 모서리(0,0), 바닥 y=0."""
    assert sum(risers) == H, (sum(risers), H)
    b = Build(name, seed)
    rng = b.rng
    n = len(risers)
    c = (W - 1) / 2
    Hw = W / 2
    tread = (Hw - top_hw) / (n - 1)
    cum = [sum(risers[:i + 1]) for i in range(n)]          # i층 윗면 위 칸 높이

    def tier_of(d):
        i = int((Hw - d) // tread) if d < Hw else -1
        return min(i, n - 1)

    t = {}            # (x,z) -> 맨 위 블록 y
    tier = {}
    for x in range(W):
        for z in range(W):
            d = max(abs(x - c), abs(z - c)) + 0.5
            i = tier_of(d)
            if i < 0:
                continue
            t[(x, z)] = cum[i] - 1
            tier[(x, z)] = i
    special = {}      # (x,y,z) -> 블록(계단 등 덮어쓰기)

    # 두 갈래 큰 계단(남쪽 면, 가운데 문 양옆): 일정한 기울기 경사로, 계단·층계참
    run = Hw - top_hw
    for sx in (-1, 1):
        for w in range(5):
            x = int(round(c + sx * (9 + w)))
            for u in range(0, int(run) + 1):
                z = W - 1 - u
                f = u * (H - 1) / run
                y = int(f)
                nxt = int((u + 1) * (H - 1) / run)
                if (x, z) not in t:
                    continue
                t[(x, z)] = y
                special[(x, y, z)] = stairs('smooth_sandstone', 'north') if nxt > y else SS
        for u in range(0, int(run) + 1):     # 난간(계단 바깥)
            x = int(round(c + sx * 14))
            z = W - 1 - u
            y = int(u * (H - 1) / run)
            if (x, z) in t:
                t[(x, z)] = max(t[(x, z)], y + 1) if tier[(x, z)] < n - 1 else t[(x, z)]
                special[(x, y + 1, z)] = 'cut_sandstone'

    # 무너진 모서리
    if collapse:   # (방향x, 방향z, 모서리 따라 가운데서 비율, 반지름, 깊이): 모서리 능선 중턱이 크게 무너짐
        dxc, dzc, frac, R, depth = collapse
        cxp, czp = c + dxc * frac * Hw, c + dzc * frac * Hw
        for (x, z) in list(t):
            dd = math.hypot(x - cxp, z - czp)
            if dd < R:
                cut = int(depth * (1 - dd / R) ** 1.3) + rng.randint(-1, 1)
                t[(x, z)] = max(0, t[(x, z)] - max(0, cut))
    # 단 끝 떨어져 나감
    for (x, z), i in tier.items():
        d = max(abs(x - c), abs(z - c)) + 0.5
        edge = (Hw - i * tread) - d
        if edge < 1.2 and rng.random() < 0.22 and t[(x, z)] > 1:
            t[(x, z)] -= rng.randint(1, 2)
        elif rng.random() < 0.004 and t[(x, z)] > 3:
            t[(x, z)] -= 1

    # 껍질 채우기
    def tt(x, z):
        return t.get((x, z), -1)
    for (x, z), top in t.items():
        lo = min(tt(x + 1, z), tt(x - 1, z), tt(x, z + 1), tt(x, z - 1))
        bot = max(0, min(top, lo) - 2)
        bot = min(bot, max(0, top - 9))
        for y in range(bot, top + 1):
            if (x, y, z) in special:
                b.set(x, y, z, special[(x, y, z)])
            elif y == top:
                b.set(x, y, z, M(b, TREAD)())
            elif y > lo:      # 드러난 겉면
                ti = tier.get((x, z), 0)
                if ti % band_every == band_every // 2 and y >= top - 1:
                    b.set(x, y, z, M(b, BAND)())
                else:
                    b.set(x, y, z, M(b, CASE)())
            else:
                b.set(x, y, z, CORE)
    for p, s in special.items():
        b.set(*p, s)

    # 서쪽 아래층 모래 쌓임(비탈)
    for (x, z), i in tier.items():
        if i >= drift_west or not (x - c <= -abs(z - c)):
            continue
        d = max(abs(x - c), abs(z - c)) + 0.5
        e = d - (Hw - (i + 1) * tread)          # 안쪽 다음 단까지 거리
        if i + 1 >= n:
            continue
        hsand = int(risers[i + 1] - e * 0.9 + rng.uniform(-1, 1) - i * 0.6)
        for k in range(max(0, hsand)):
            b.set(x, t[(x, z)] + 1 + k, z, 'sand')
        if hsand <= 0 and rng.random() < 0.01:
            b.set(x, t[(x, z)] + 1, z, 'dead_bush')
    # 단 위 마른 덤불·모래 조금
    for (x, z), top in t.items():
        if rng.random() < 0.003 and (x, top + 1, z) not in b.b:
            b.set(x, top + 1, z, 'sand')
            b.set(x, top + 2, z, 'dead_bush')

    # 남쪽 가운데 큰 문 + 굴 + 무덤방
    cx = int(round(c))
    zf = W - 1
    ph = 11   # 문 높이
    for z in range(int(c) + round(20 * W / 336) + 1, zf + 1):          # 굴(폭 7, 높이 9) — 껍질 뚫고 벽 세움
        for x in range(cx - 3, cx + 4):
            for y in range(0, 9):
                b.set(x, y, z, None)
            b.set(x, -1, z, 'cut_sandstone' if (x + z) % 3 else 'chiseled_sandstone')
        for x in (cx - 4, cx + 4):
            for y in range(0, 10):
                b.set(x, y, z, M(b, CASE)() if (z % 8) else 'chiseled_sandstone')
        for x in range(cx - 4, cx + 5):
            b.set(x, 9, z, 'cut_sandstone')
        if z % 16 == 0:
            b.set(cx, 8, z, lantern(True))
    # 문틀: 기둥 + 상인방 + 새김 띠
    for x in (cx - 5, cx - 4, cx + 4, cx + 5):
        for y in range(0, ph + 1):
            b.set(x, y, zf + 1, 'chiseled_sandstone' if y % 4 == 0 else 'cut_sandstone')
    for x in range(cx - 6, cx + 7):
        b.set(x, ph + 1, zf + 1, 'cut_sandstone'); b.set(x, ph + 2, zf + 1, M(b, BAND)())
        b.set(x, ph + 3, zf + 1, slab('cut_sandstone'))
    for x in range(cx - 3, cx + 4):
        for y in range(9, ph + 1):
            b.set(x, y, zf + 1, 'cut_sandstone')
        for y in range(0, 9):
            b.set(x, y, zf + 1, None)
    for x in range(cx - 6, cx + 7):    # 문 앞 계단 바닥
        for z in range(zf + 2, zf + 5):
            b.set(x, -1, z, SS)
    # 꼭대기: 무너진 사당 + 금빛 갓돌 조각
    cc = int(c)
    for x in range(cc - 6, cc + 7):      # 꼭대기 바닥 고르게(사당 자리)
        for z in range(cc - 6, cc + 7):
            if (x, z) in t:
                for y in range(t[(x, z)], H):
                    b.set(x, y, z, M(b, TREAD)() if y == H - 1 else CORE)
                t[(x, z)] = H - 1
    ttop = H - 1
    for (x, z, h) in ((cc - 4, cc - 4, 6), (cc + 4, cc - 4, 3), (cc - 4, cc + 4, 5), (cc + 4, cc + 4, 1)):
        for y in range(ttop + 1, ttop + 1 + h):
            b.set(x, y, z, 'chiseled_sandstone' if y == ttop + h else 'cut_sandstone')
    for x in range(cc - 4, cc + 1):
        b.set(x, ttop + 7, cc - 4, 'cut_sandstone') if x <= cc - 2 else None
    for (x, z) in disk(cc, cc, 1):
        b.set(x, ttop + 1, z, 'gold_block' if (x + z) % 2 else 'raw_gold_block')
    b.set(cc, ttop + 2, cc, 'gold_block')
    b.set(cc + 2, ttop + 1, cc + 2, st('campfire', facing='north', lit=False, signal_fire=False, waterlogged=False))
    for (x, z) in ((cc + 6, cc + 1), (cc + 7, cc + 2), (cc - 6, cc + 5)):   # 떨어진 갓돌 조각
        if (x, z) in t:
            b.set(x, t[(x, z)] + 1, z, 'raw_gold_block')

    interior(b, cx, int(c), W, H, W / 336, rng)
    majesty(b, cx, zf, W / 336, rng)
    # 앞 열주 길 + 오벨리스크
    for sx in (-1, 1):
        for k in range(6):
            x, z = cx + sx * 9, zf + 8 + k * 6
            h = [12, 9, 12, 4, 12, 7][(k + (sx > 0)) % 6]
            for y in range(0, h):
                for dx in (0, sx):
                    for dz in (0, 1):
                        b.set(x + dx, y, z + dz, 'chiseled_sandstone' if y in (0, h - 1) else 'cut_sandstone')
            if h < 10:   # 넘어진 기둥 토막
                for j in range(3):
                    b.set(x + sx * (3 + j), 0, z + 1, 'cut_sandstone')
        ox, oz = cx + sx * 16, zf + 44
        oh = 26 if sx < 0 else 13
        for y in range(0, oh):
            wdt = 1 if y < oh * 0.75 or sx > 0 else 0
            for dx in range(-wdt, wdt + 1):
                for dz in range(-wdt, wdt + 1):
                    b.set(ox + dx, y, oz + dz, 'chiseled_sandstone' if y % 7 == 3 else 'cut_sandstone')
        b.set(ox, oh, oz, 'gold_block') if sx < 0 else None
        if sx > 0:   # 부러진 윗부분이 옆에 누움
            for j in range(10):
                b.set(ox + 2 + j, 0, oz + 1, 'cut_sandstone'); b.set(ox + 2 + j, 0, oz + 2, 'cut_sandstone' if j < 8 else 'chiseled_sandstone')
    for x in range(cx - 7, cx + 8):    # 길 바닥 포장
        for z in range(zf + 5, zf + 48):
            if b.rng.random() < 0.7 and (x, 0, z) not in b.b:
                b.set(x, -1, z, SS if (x + z) % 3 else 'cut_sandstone')
    # 무너진 모서리 아래 돌무더기
    if collapse:
        dxc, dzc, frac, R, depth = collapse
        cxp, czp = c + dxc * (Hw + 4), c + dzc * (Hw + 4)
        for _ in range(int(R * 5)):
            a = rng.uniform(0, 6.28)
            rr = rng.uniform(0, R * 0.45)
            x, z = int(cxp + math.cos(a) * rr), int(czp + math.sin(a) * rr)
            if (x, z) in t:
                continue
            m = rng.choice(['cut_sandstone', 'sandstone', slab('sandstone'), 'smooth_sandstone', 'chiseled_sandstone'])
            b.set(x, 0, z, m)
            if rng.random() < 0.3 and name_of(m) in FULL:
                b.set(x, 1, z, rng.choice(['sandstone', slab('cut_sandstone')]))
    fl_ = b.floating()
    print('  외톨이 조각 정리', len(fl_), fl_[:5])
    for p in fl_:   # 깎다 남은 외톨이 조각 정리
        b.b.pop(p, None)
    return center_front(b)


def big_pyramid(seed=1):
    risers = [5, 7, 6, 6] * 6                     # 24층, 합 144
    W = 336
    return pyramid('큰 피라미드', seed, W, 144, risers, top_hw=6, collapse=(1, -1, 0.5, 55, 34), drift_west=6)


def small_pyramid(seed=2):
    risers = [6, 7, 6, 5, 6, 7, 6, 6, 5, 6, 7, 6, 6, 7]   # 14층, 합 86
    W = 202
    return pyramid('작은 피라미드', seed, W, 86, risers, top_hw=6, collapse=(-1, -1, 0.45, 32, 20), drift_west=4)


# ---------------------------------------------------------------- 오아시스
def palm(b, x, z, y0, h, lean, nuts=True):
    """야자수: 휘어 오르는 줄기 + 여덟 갈래 처진 잎 + 코코넛(코코아)."""
    cx, cz = x, z
    lx, lz = lean
    for i in range(h):
        if i >= h // 3 and i % 2 == 0:
            if b.rng.random() < 0.7:
                cx += lx; cz += lz
        b.set(cx, y0 + i, cz, 'jungle_log[axis=y]')
    ty = y0 + h
    leaf = st('jungle_leaves', distance=1, persistent=True, waterlogged=False)
    b.set(cx, ty, cz, leaf)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        L = 3 if dx and dz else b.rng.randint(4, 5)
        for k in range(1, L + 1):
            yy = ty - (1 if k >= 3 else 0) - (1 if k >= 5 else 0)
            b.set(cx + dx * k, yy, cz + dz * k, leaf)
            if k == 2 and not (dx and dz):
                b.set(cx + dx * k, yy + 1 if False else yy, cz + dz * k, leaf)
    if nuts:
        for (dx, dz, f) in ((1, 0, 'west'), (0, 1, 'north'), (-1, 0, 'east')):
            if b.rng.random() < 0.7 and (cx + dx, ty - 1, cz + dz) not in b.b:
                b.set(cx + dx, ty - 1, cz + dz, st('cocoa', age=2, facing=f))


def oasis(seed=3):
    """오아시스 호수(마을 가운데): 약 130×100 둘레(물 약 104×76), 작은 섬, 야자 약 34, 사탕수수·수련, 북쪽 옛 돌 물터, 남쪽 나무 부두."""
    b = Build('오아시스 호수', seed)
    rng = b.rng
    A, B = 52, 38            # 물 반지름(동서·남북)
    M_ = 14                  # 물가 여백
    cx, cz = A + M_, B + M_
    p1, p2 = rng.uniform(0, 6.28), rng.uniform(0, 6.28)

    def rel(x, z):   # 1 = 물 가장자리
        dx, dz = (x - cx) / A, (z - cz) / B
        a = math.atan2(dz, dx)
        k = 1 + 0.10 * math.sin(3 * a + p1) + 0.06 * math.sin(5 * a + p2)
        return math.hypot(dx, dz) / k
    water = {}
    for x in range(0, 2 * (A + M_) + 1):
        for z in range(0, 2 * (B + M_) + 1):
            r = rel(x, z)
            if r > 1.32:
                continue
            b.set(x, -2, z, 'sandstone')
            if r <= 1.0:
                dep = max(1, int(round(6 * (1 - r) ** 0.6)))
                for y in range(-1, -1 - dep, -1):
                    b.set(x, y, z, WATER)
                b.set(x, -1 - dep, z, rng.choice(['sand', 'sand', 'clay', 'gravel']))
                for y in range(-2 - dep, -2):
                    b.set(x, y, z, 'sandstone')
                water[(x, z)] = dep
            elif r <= 1.12:
                b.set(x, -1, z, 'sand')
            else:
                b.set(x, -1, z, 'grass_block[snowy=false]' if rng.random() < (1.32 - r) * 5 else 'sand')
                if name_of(b.b[(x, -1, z)]) == 'grass_block' and rng.random() < 0.25:
                    b.set(x, 0, z, rng.choice(['short_grass', 'fern', 'short_grass', 'dead_bush']))
    # 작은 섬(동쪽 가운데)
    ix, iz = cx + 22, cz - 6
    for (x, z) in disk(ix, iz, 6):
        for y in range(-6, 0):
            b.set(x, y, z, 'sandstone')
        b.set(x, -1, z, 'grass_block[snowy=false]' if math.hypot(x - ix, z - iz) < 4 else 'sand')
        water.pop((x, z), None)
    palm(b, ix, iz, 0, 10, (1, 0)); palm(b, ix - 3, iz + 2, 0, 8, (-1, 1))
    # 사탕수수(물가)
    for x in range(0, 2 * (A + M_) + 1):
        for z in range(0, 2 * (B + M_) + 1):
            if (x, z) in water or name_of(b.b.get((x, -1, z), 'air')) not in ('sand', 'grass_block'):
                continue
            if any((x + dx, z + dz) in water for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))) and rng.random() < 0.18:
                for y in range(0, rng.randint(1, 3)):
                    b.set(x, y, z, 'sugar_cane[age=0]')
    for (x, z), dep in water.items():
        if rng.random() < 0.025 and (x, 0, z) not in b.b:
            b.set(x, 0, z, 'lily_pad')
    # 북쪽 옛 돌 물터(가트): 계단이 물속으로 내려감 + 부서진 기둥
    gz0 = min(z for (x, z) in water if x == cx)
    for x in range(cx - 10, cx + 11):
        for k in range(6):
            z = gz0 - 3 + k
            y = -1 - k // 2 if k >= 3 else -1
            for yy in range(y, -1 + 1):
                b.set(x, yy, z, None) if yy > y else None
            b.set(x, y, z, stairs('smooth_sandstone', 'north') if k >= 2 else 'cut_sandstone')
            for yy in range(y - 2, y):
                b.set(x, yy, z, 'sandstone')
            if k >= 3:
                for yy in range(y + 1, 0):
                    b.set(x, yy, z, WATER)
    for (x, h) in ((cx - 10, 7), (cx - 5, 3), (cx + 5, 6), (cx + 10, 2)):
        for y in range(0, h):
            b.set(x, y, gz0 - 4, 'chiseled_sandstone' if y in (0, h - 1) else 'cut_sandstone')
    for x in range(cx - 10, cx - 4):
        b.set(x, 7, gz0 - 4, 'cut_sandstone') if x < cx - 7 else None
    # 남쪽 나무 부두
    pz = max(z for (x, z) in water if x == cx - 8)
    for z in range(pz - 12, pz + 3):
        for x in range(cx - 10, cx - 6):
            b.set(x, 0, z, 'spruce_planks' if z <= pz else slab('spruce', 'top'))
        if (z - pz) % 4 == 0:
            for x in (cx - 10, cx - 7):
                for y in range(-4, 0):
                    if (x, y, z) in water or name_of(b.b.get((x, y, z), 'water')) == 'water':
                        b.set(x, y, z, 'jungle_log[axis=y]')
                b.set(x, 1, z, 'jungle_fence'); b.set(x, 2, z, lantern(False)) if (z - pz) % 8 == 0 else None
    # 야자수(물가 고리)
    n = 0
    tries = 0
    planted = []
    while n < 32 and tries < 2000:
        tries += 1
        x = rng.randint(2, 2 * (A + M_) - 2); z = rng.randint(2, 2 * (B + M_) - 2)
        r = rel(x, z)
        if not (1.03 < r < 1.28) or any(math.hypot(x - a, z - c_) < 6 for a, c_ in planted):
            continue
        if (x, 0, z) in b.b or abs(x - cx) < 12 and z < cz:
            continue
        dx, dz = cx - x, cz - z
        ln = math.hypot(dx, dz)
        lean = (int(round(dx / ln)), int(round(dz / ln)))
        palm(b, x, z, 0, rng.randint(7, 12), lean)
        planted.append((x, z)); n += 1
    return center_front(b)


DESIGNS = [
    ('des_pyramid_big', '사막 큰 피라미드(밑변 336·높이 144)', big_pyramid),
    ('des_pyramid_small', '사막 작은 피라미드(밑변 202·높이 86)', small_pyramid),
    ('des_oasis_lake', '사막 오아시스 호수(마을 가운데)', oasis),
]
