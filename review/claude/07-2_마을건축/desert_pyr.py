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
    for z in range(int(c) + 13, zf + 1):          # 굴(폭 7, 높이 9) — 껍질 뚫고 벽 세움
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
    # 무덤방(가운데, 25×25×14)
    r = 12
    for x in range(cx - r, cx + r + 1):
        for z in range(int(c) - r, int(c) + r + 1):
            for y in range(-1, 15):
                edge = x in (cx - r, cx + r) or z in (int(c) - r, int(c) + r)
                if y == -1 or y == 14:
                    b.set(x, y, z, 'cut_sandstone' if (x + z) % 2 else 'chiseled_sandstone' if y == -1 else 'sandstone')
                elif edge:
                    b.set(x, y, z, M(b, BAND)() if y in (4, 10) else M(b, CASE)())
                else:
                    b.set(x, y, z, None)
    cz = int(c)
    for x in range(cx - 3, cx + 4):      # 굴과 이음
        for y in range(0, 9):
            b.set(x, y, cz + r, None)
    for px in (cx - 7, cx + 7):
        for pz in (cz - 7, cz + 7):
            for y in range(0, 14):
                for dx in (0, 1):
                    for dz in (0, 1):
                        b.set(px + dx, y, pz + dz, 'chiseled_sandstone' if y in (0, 13) else 'cut_sandstone')
    fill(b, cx - 1, 0, cz - 3, cx + 1, 1, cz + 1, 'smooth_sandstone')     # 석관
    for z in range(cz - 3, cz + 2):
        b.set(cx, 2, z, slab('cut_sandstone'))
    b.set(cx, 2, cz - 3, 'gold_block')
    for (x, z) in ((cx - 9, cz - 9), (cx + 9, cz - 9), (cx - 9, cz + 9), (cx + 9, cz + 9), (cx - 4, cz - 10), (cx + 4, cz - 10)):
        b.set(x, 0, z, 'decorated_pot[cracked=true,facing=south,waterlogged=false]')
        b.set(x + 1, 0, z, 'suspicious_sand[dusted=0]')
    for (x, z) in ((cx - 10, cz + 3), (cx + 10, cz - 2), (cx - 3, cz + 9)):
        b.set(x, 0, z, 'gold_block'); b.set(x, 1, z, 'raw_gold_block') if x % 2 else None
    for (x, y, z) in ((cx - 11, 12, cz - 11), (cx + 11, 12, cz + 11), (cx - 11, 13, cz + 6), (cx + 6, 13, cz - 11)):
        b.set(x, y, z, 'cobweb')
    for (x, z) in ((cx - 5, cz), (cx + 5, cz)):
        b.set(x, 13, z, 'iron_chain[axis=y,waterlogged=false]'); b.set(x, 12, z, lantern(True))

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
    for p in b.floating():   # 깎다 남은 외톨이 조각 정리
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
