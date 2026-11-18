"""로비마을 6차: 분수 사거리 시가지(빽빽한 1–3칸 골목·숨은 공터·2층 다리) + 마굿간(젤다 마굿간 모티브) +
계단식 밀밭 시안 + 진입로 풍차·망루. 조사 내용과 원칙은 `모티브_조사.md`.
"""
import math
import random as _random
from collections import deque
from kit2 import (Build, st, stairs, slab, log, lantern, chain, candle, name_of, FULL, foundation, fill, clear, walls,
                  band, door, opening, column, disk, ring, cylinder, dome, M, win, banner, hang_sign, chimney,
                  cook_spot, barrels, crates, paste, rot_xz)
import lobby
from lobby import STONE, PAVE, WATER, GRASS, fountain, l20_market, l11_belltower, _tree, _garden, roof
from lobby5 import shaped, interior, finish, SHAPES, recolor, CHEST, BARREL, SHELF, LECTERN, DIR4

ALLEY = {'cobblestone': 3, 'stone': 2, 'mossy_cobblestone': 2, 'gravel': 1, 'andesite': 1}


def filler(rng, seed, small=False):
    """틈 채움 모양 집. small 이면 10–16칸짜리(좁은 틈용)."""
    t = rng.choice(['L', 'J', 'T', 'Z', 'S2', 'R'])
    if small:
        a = rng.randint(9, 14); c = rng.randint(9, 14); th = rng.randint(6, 7)
    else:
        a = rng.randint(14, 22); c = rng.randint(13, 20); th = rng.randint(7, 9)
    n1, n2 = rng.randint(2, 3), rng.randint(2, 4)
    if t == 'L':
        rects = [(0, 0, a, th, n1), (0, 0, th, c, n2)]
    elif t == 'J':
        rects = [(0, 0, a, th, n1), (a - th, 0, a, c, n2)]
    elif t == 'T':
        rects = [(0, 0, a, th, n1), (a // 2 - th // 2, 0, a // 2 + th // 2, c, n2)]
    elif t == 'Z':
        rects = [(0, 0, a // 2 + 3, th, n1), (a // 2 - 3, th - 2, a, th * 2, n2)]
    elif t == 'S2':
        rects = [(0, 0, th + 2, c, n1), (th, 3, th * 2 + 3, c + 3, n2)]
    else:
        rects = [(0, 0, a, c // 2 + 2, n2)]
    b, I = shaped('로비 모양 집', seed, rects, style=rng.randint(0, 5), chim=1,
                  shopfronts=[(0, 'south')] if rng.random() < 0.4 else ())
    interior(b, I, rng.sample(['TABLE', CHEST, BARREL, 'COOK', SHELF, 'TABLE', 'crafting_table', 'loom[facing=south]', LECTERN], 4))
    return finish(b, I)


def town6(seed=600, HALF=128, gaps=(1, 1, 1, 2), copies=2, fill_max=None, bridge_max=26, greens=0,
          title='로비 시가지 6차'):
    """로비 시가지 6차(257×257): 분수 광장에서 동서남북 사거리 큰길(폭 7). 모든 건물 정문이 가장 가까운 큰길·광장 쪽.
    큰길 밖은 큰 모양 건물이 1–3칸 틈만 두고 얽혀 좁은 골목이 되고, 큰길에서 먼 곳에 숨은 공터 8곳(우물·나무·돌기둥),
    골목 위에는 건물 2층끼리 잇는 나무 다리(벽에 드나드는 구멍)."""
    rng = _random.Random(seed)
    D_ = Build(title, seed)
    RP = 30
    ave = set()
    for x in range(-HALF - 6, HALF + 7):
        for z in range(-HALF - 6, HALF + 7):
            d = math.hypot(x, z)
            if d < RP or ((abs(x) <= 3 or abs(z) <= 3) and d <= HALF + 6):
                ave.add((x, z))
    # 큰길까지 거리
    dist = {c: 0 for c in ave}
    dq = deque(ave)
    while dq:
        x, z = dq.popleft()
        if dist[(x, z)] >= 60:
            continue
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, z + dz)
            if q not in dist and abs(q[0]) <= HALF + 6 and abs(q[1]) <= HALF + 6:
                dist[q] = dist[(x, z)] + 1; dq.append(q)
    # 숨은 공터(사분면마다 2곳)
    yards = []
    occ = set()
    for sx, sz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        for i in range(2):
            for _ in range(200):
                x = sx * rng.randint(24, 105); z = sz * rng.randint(24, 105)
                r = rng.randint(5, 7)
                if dist.get((x, z), 0) >= 16 + r and math.hypot(x, z) < HALF - 12 and \
                        all(math.hypot(x - a, z - c) > r + rr + 14 for (a, c, rr) in yards):
                    yards.append((x, z, r))
                    break
    yard_cells = set()
    for (x, z, r) in yards:
        for c in disk(x, z, r):
            yard_cells.add(c)
    occ |= yard_cells
    # 건물 채우기
    named = list(SHAPES)
    fills = [filler(rng, 8000 + i) for i in range(18)] + [filler(rng, 8100 + i, small=True) for i in range(18)]
    built, rot = {}, {}

    def variant(key, f, sty):
        if (key, sty) not in built:
            built[(key, sty)] = recolor(f(seed=(__import__('zlib').crc32(key.encode()) + sty) % 10000), sty)
        return built[(key, sty)]

    def rotated(key, b, k, g):
        kk = (key, k, g)
        if kk not in rot:
            c0 = [(x, z) for (x, y, z) in b.b if y == -1]
            rc = [rot_xz(x, z, k) for (x, z) in c0]
            mx = sum(c[0] for c in rc) // len(rc); mz = sum(c[1] for c in rc) // len(rc)
            rc = [(x - mx, z - mz) for (x, z) in rc]
            dil = {(x + dx, z + dz) for (x, z) in rc for dx in range(-g, g + 1) for dz in range(-g, g + 1)}
            zmax = max(c[1] for c in c0)
            fr = [(lambda p: (p[0] - mx, p[1] - mz))(rot_xz(x, z, k)) for (x, z) in c0 if z == zmax]
            rot[kk] = (rc, dil, fr, mx, mz)
        return rot[kk]
    required = ['lob5_s1_corner_shop', 'lob5_s3_trade_u', 'lob5_s5_smithy_t', 'lob5_s9_alchemy_l', 'lob5_s12_kitchen_t']
    counts, placed = {}, []
    pts = [(x, z) for x in range(-HALF, HALF + 1, 2) for z in range(-HALF, HALF + 1, 2)
           if (x, z) not in ave and math.hypot(x, z) <= HALF]
    # 큰길·광장 가까운 자리부터(정문이 큰길을 보게), 같은 거리 안에서는 섞음
    rng.shuffle(pts)
    pts.sort(key=lambda p: dist.get(p, 99) // 6)
    def cands_named():
        miss = [s_ for s_ in named if s_[0] in required and not counts.get(s_[0])]
        c = [(s_[0], s_[2]) for s_ in miss]
        c += [(s_[0], s_[2]) for s_ in rng.sample(named, len(named)) if not counts.get(s_[0])]
        if copies >= 2:
            c += [(s_[0], s_[2]) for s_ in rng.sample(named, len(named)) if counts.get(s_[0], 0) == 1]
        return c

    def cands_fill():
        if fill_max is not None and counts.get('틈 채움 모양 집', 0) >= fill_max:
            return []
        return [('fill%d' % i, None) for i in rng.sample(range(len(fills)), len(fills))]
    # 1차: 모양 건물 20종(필수 5종 먼저, 각 2채까지) → 2차: 남은 틈을 모양 집으로
    for cand_fn in (cands_named, cands_fill):
      for (px, pz) in pts:
        if (px, pz) in occ:
            continue
        g = rng.choice(gaps)
        cand = cand_fn()
        if not cand:
            break
        for (key, f) in cand:
            sty = rng.randrange(3)
            b = variant(key, f, sty) if f else fills[int(key[4:])]
            rk = key + str(sty) if f else key
            best = None
            for k in range(4):
                rc, dil, fr, mx, mz = rotated(rk, b, k, g)
                bad = False
                for (x, z) in rc:
                    q = (x + px, z + pz)
                    if q in ave or q in occ or abs(q[0]) > HALF or abs(q[1]) > HALF or math.hypot(*q) > HALF + 3:
                        bad = True
                        break
                if bad or any((x + px, z + pz) in occ for (x, z) in dil):
                    continue
                fd = min(dist.get((x + px, z + pz), 99) for (x, z) in fr)
                if best is None or fd < best[0]:
                    best = (fd, k, rc, mx, mz)
            if best:
                fd, k, rc, mx, mz = best
                paste(D_, b, px - mx, 0, pz - mz, k, replace=True)
                occ.update((x + px, z + pz) for (x, z) in rc)
                name = key if f else '틈 채움 모양 집'
                counts[name] = counts.get(name, 0) + 1
                placed.append((name, px, pz, k))
                break
    bodies = occ - yard_cells
    # 골목 위 2층 다리
    bridges = []
    alley = [c for c in sorted(dist) if c not in ave and c not in bodies and c not in yard_cells
             and abs(c[0]) <= HALF and abs(c[1]) <= HALF]
    rng.shuffle(alley)
    for (x, z) in alley:
        if len(bridges) >= bridge_max:
            break
        for (dx, dz) in ((1, 0), (0, 1)):
            # 양쪽 벽까지 거리
            a = next((t for t in range(1, 4) if (x + dx * t, z + dz * t) in bodies), None)
            c = next((t for t in range(1, 4) if (x - dx * t, z - dz * t) in bodies), None)
            if not a or not c or a + c - 1 > 3:
                continue
            e1, e2 = (x + dx * a, z + dz * a), (x - dx * c, z - dz * c)
            if not all((e[0], y, e[1]) in D_.b for e in (e1, e2) for y in (5, 6, 7)):
                continue
            if any(math.hypot(x - bx, z - bz) < 12 for (bx, bz) in bridges):
                continue
            if any(name_of(D_.b.get((e[0] + ax, y, e[1] + az), 'air')) == 'ladder'
                   for e in (e1, e2) for y in (5, 6) for ax, az in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                continue
            span = [(x + dx * t, z + dz * t) for t in range(-c + 1, a)]
            if any((p[0], 4, p[1]) in D_.b for p in span):
                continue
            px_, pz_ = (0, 1) if dx else (1, 0)
            for p in span:
                D_.b[(p[0], 4, p[1])] = 'spruce_planks'
                for s in (-1, 1):
                    q = (p[0] + px_ * s, p[1] + pz_ * s)
                    if q not in bodies:
                        D_.b[(q[0], 4, q[1])] = slab('spruce', 'top')
                        D_.b[(q[0], 5, q[1])] = 'spruce_fence'
            for e in (e1, e2):
                D_.b.pop((e[0], 5, e[1]), None); D_.b.pop((e[0], 6, e[1]), None)
                D_.b[(e[0], 4, e[1])] = 'spruce_planks'
            # 다리 밑 매단 등
            mid = span[len(span) // 2]
            D_.b[(mid[0], 3, mid[1])] = lantern(True)
            bridges.append((x, z))
            break
    # 빈 터 나무·꽃밭(느슨한 시가지)
    for _ in range(greens):
        x, z = rng.randint(-HALF + 6, HALF - 6), rng.randint(-HALF + 6, HALF - 6)
        area = [(x + dx, z + dz) for dx in range(-4, 5) for dz in range(-4, 5)]
        if math.hypot(x, z) > HALF - 4 or any(c in occ or c in ave for c in area) or any((c[0], 0, c[1]) in D_.b for c in area):
            continue
        if rng.random() < 0.55:
            _tree(D_, x, z, rng)
        else:
            _garden(D_, x - 3, z - 2, x + 3, z + 2, rng)
        occ.update(area)
    # 숨은 공터 꾸미기
    for (x, z, r) in yards:
        for (a, c) in disk(x, z, r):
            D_.b[(a, -1, c)] = GRASS if math.hypot(a - x, c - z) > 2.5 else 'polished_andesite'
            D_.b[(a, -2, c)] = 'dirt'
        for (a, c) in ring(x, z, 1):
            D_.b[(a, 0, c)] = 'cobblestone_wall'
        D_.b[(x, -1, z)] = WATER; D_.b[(x, -2, z)] = WATER
        for y in range(1, 4):
            D_.b[(x + r - 2, y - 1, z)] = 'stone_bricks' if y < 3 else 'chiseled_stone_bricks'
        D_.b[(x + r - 2, 3, z)] = lantern(False)
        _tree(D_, x - r + 2, z - 1, rng)
        for (a, c) in ((x, z + r - 1), (x - 1, z + r - 1)):
            D_.b[(a, 0, c)] = stairs('spruce', 'south')
        for _ in range(5):
            a, c = rng.choice(list(disk(x, z, r - 1)))
            if (a, 0, c) not in D_.b:
                D_.b[(a, 0, c)] = rng.choice(['poppy', 'dandelion', 'short_grass', 'cornflower'])
    # 광장
    paste(D_, fountain(), 0, 0, 0, 0)
    for (px, pz, k) in ((0, -20, 0), (0, 20, 2), (20, 0, 1), (-20, 0, 3)):
        paste(D_, l20_market(), px, 0, pz, k, replace=False)
    paste(D_, l11_belltower(), 21, 0, -16, 0, replace=False)
    # 큰길 등(양쪽 가장자리, 14칸마다)
    for t in range(RP + 4, HALF, 14):
        for (x, z) in ((t, 3), (-t, -3), (3, -t), (-3, t)):
            if (x, 0, z) not in D_.b:
                for y in range(0, 3):
                    D_.b[(x, y, z)] = 'cobblestone_wall'
                D_.b[(x, 3, z)] = lantern(False)
    # 땅
    for x in range(-HALF - 6, HALF + 7):
        for z in range(-HALF - 6, HALF + 7):
            if (x, -1, z) in D_.b:
                continue
            d = math.hypot(x, z)
            if d < RP:
                m = 'polished_andesite' if int(d) % 5 == 0 else M(D_, PAVE)()
            elif (x, z) in ave:
                m = 'stone_bricks' if (abs(x) == 3 or abs(z) == 3) else M(D_, PAVE)()
            elif d <= HALF + 3 and abs(x) <= HALF + 1 and abs(z) <= HALF + 1:
                m = M(D_, ALLEY)()
            else:
                m = GRASS
            D_.b[(x, -1, z)] = m
            D_.b[(x, -2, z)] = 'dirt' if m == GRASS else 'stone'
    D_.connect()
    D_.counts = counts
    D_.stats = dict(건물=len(placed), 숨은공터=len(yards), 다리=len(bridges))
    return D_


# ================= 마굿간(젤다 마굿간 모티브) =================
def _horse_head(b, cx, y0, cz):
    """지붕 위 조각천 말 머리(새로 짠 모양): 목·머리·주둥이·귀·갈기, 흰·밤색 천 조각."""
    PATCH = {'brown_wool': 4, 'white_wool': 3, 'light_gray_wool': 1, 'orange_wool': 1}
    # 목(남쪽을 봄): 아래 넓고 위로 좁아짐
    for y in range(0, 7):
        w = 3 if y < 3 else 2
        for x in range(cx - w, cx + w + 1):
            for z in range(cz - 2, cz + 2):
                b.set(x, y0 + y, z, M(b, PATCH)())
    # 머리(앞으로 내밈)
    for y in range(7, 12):
        for x in range(cx - 2, cx + 3):
            for z in range(cz - 2, cz + 3 + (y - 7) // 2):
                b.set(x, y0 + y, z, M(b, PATCH)())
    # 주둥이
    for y in range(7, 10):
        for x in range(cx - 1, cx + 2):
            for z in range(cz + 3, cz + 6):
                b.set(x, y0 + y, z, 'white_wool' if y < 9 else 'brown_wool')
    b.set(cx - 1, y0 + 8, cz + 6, 'black_wool'); b.set(cx + 1, y0 + 8, cz + 6, 'black_wool')
    # 눈
    b.set(cx - 3, y0 + 10, cz + 1, 'black_wool'); b.set(cx + 3, y0 + 10, cz + 1, 'black_wool')
    b.set(cx - 2, y0 + 10, cz + 1, 'black_wool') if False else None
    # 귀
    for (x, h) in ((cx - 2, 3), (cx + 2, 3)):
        for k in range(h):
            b.set(x, y0 + 12 + k, cz - 1, 'brown_wool' if k < h - 1 else 'white_wool')
    # 갈기(뒤쪽 짙은 천)
    for y in range(2, 13):
        b.set(cx, y0 + y, cz - 3, 'black_wool' if y % 2 else 'gray_wool')


def stable_zelda(seed=620):
    """마굿간(젤다 마굿간 모티브, 모양은 새로 짬): 큰 천막(짙은 나무 뼈대 + 흰·밤색 천 지붕, 옆면 걷어 올린 천),
    지붕 위 큰 조각천 말 머리, 앞 마굿간지기 창구(간판·장부), 안 침대 줄(보통·푹신)과 탁자, 옆 말 칸 6(울타리 문·건초·물통),
    바깥 요리 냄비 자리, 말 매는 기둥, 짐수레, 둘레 방목장 울타리."""
    b = Build('마굿간(천막)', seed)
    W, D = 25, 19
    # 바닥
    for x in range(-2, W + 2):
        for z in range(-2, D + 2):
            b.set(x, -2, z, 'dirt'); b.set(x, -1, z, 'spruce_planks' if 0 <= x < W and 0 <= z < D else 'coarse_dirt')
    # 뼈대 기둥
    for x in range(0, W, 4):
        for z in (0, D - 1):
            for y in range(0, 7):
                b.set(x, y, z, log('dark_oak_log'))
    for z in range(0, D, 6):
        for x in (0, W - 1):
            for y in range(0, 7):
                b.set(x, y, z, log('dark_oak_log'))
    for (x, z) in ((W - 1, D - 1), (0, D - 1), (W - 1, 0)):
        for y in range(0, 7):
            b.set(x, y, z, log('dark_oak_log'))
    for x in range(0, W):
        b.set(x, 7, 0, log('dark_oak_log', 'x')); b.set(x, 7, D - 1, log('dark_oak_log', 'x'))
    for z in range(0, D):
        b.set(0, 7, z, log('dark_oak_log', 'z')); b.set(W - 1, 7, z, log('dark_oak_log', 'z'))
    # 천 지붕(박공, 용마루 동서) — 흰·밤색 줄무늬
    k = 0
    while k <= D // 2 + 1:
        lo, hi = -1 + k, D - k
        y = 8 + k
        for x in range(-1, W + 1):
            m = 'white_wool' if (x // 3) % 2 else 'brown_wool'
            if lo < hi:
                b.set(x, y, lo, m); b.set(x, y, hi, m)
            elif lo == hi:
                b.set(x, y, lo, 'dark_oak_log[axis=x]')
        k += 1
    # 박공 끝 천(동·서 삼각)
    for kk in range(0, D // 2 + 1):
        for z in range(kk, D - kk):
            for x in (0, W - 1):
                if (x, 8 + kk, z) not in b.b:
                    b.set(x, 8 + kk, z, 'white_wool' if (z + kk) % 4 else 'brown_wool')
    # 옆면: 북쪽은 천벽, 남쪽은 걷어 올린 천(위 1칸만)
    for x in range(1, W - 1):
        if (x, 1, 0) not in b.b:
            for y in range(0, 7):
                b.set(x, y, 0, 'brown_wool' if y > 2 else 'spruce_planks')
        b.set(x, 6, D - 1, 'white_wool' if x % 2 else 'brown_wool')
    # 말 머리
    _horse_head(b, W // 2, 8 + D // 2 + 1, D // 2)
    # 창구
    for x in range(8, 17):
        b.set(x, 0, D - 4, 'spruce_planks'); b.set(x, 1, D - 4, slab('spruce'))
    b.set(12, 1, D - 4, LECTERN); b.set(10, 1, D - 4, 'flower_pot'); b.set(14, 1, D - 4, lantern(False))
    hang_sign(b, 12, 6, D - 1, 'south', 'dark_oak')
    # 침대 줄(머리 북쪽)
    for x in range(2, 22, 3):
        color = 'red' if x % 2 else 'white'
        b.set(x, 0, 3, f'{color}_bed[facing=north,occupied=false,part=head]')
        b.set(x, 0, 4, f'{color}_bed[facing=north,occupied=false,part=foot]')
        b.set(x + 1, 0, 3, 'barrel[facing=up,open=false]')
    for (x, z) in ((4, 9), (12, 9), (20, 9)):
        b.set(x, 0, z, 'spruce_fence'); b.set(x, 1, z, slab('spruce'))
        b.set(x, 2, z, lantern(False)) if False else None
    for x in range(4, 22, 6):
        b.set(x, 6, 9, chain()); b.set(x, 5, 9, lantern(True)); b.set(x, 7, 9, 'dark_oak_log[axis=z]')
    for z in range(1, D - 1):
        b.set(12, 7, z, 'dark_oak_log[axis=z]')
    for x in range(1, W - 1):
        b.set(x, 7, 9, 'dark_oak_log[axis=x]')
    # 말 칸(동쪽에 붙은 지붕 칸)
    SX0 = W + 1
    for i in range(6):
        z0 = i * 3
        for z in range(z0, z0 + 3):
            for x in range(SX0, SX0 + 6):
                b.set(x, -1, z, 'hay_block[axis=y]' if (x + z) % 5 == 0 else 'coarse_dirt')
                b.set(x, -2, z, 'dirt')
        for x in range(SX0, SX0 + 6):
            b.set(x, 0, z0, 'spruce_fence')
        b.set(SX0 + 5, 0, z0 + 1, st('spruce_fence_gate', facing='east', in_wall=False, open=False, powered=False))
        b.set(SX0 + 5, 0, z0 + 2, 'spruce_fence')
        b.set(SX0, 0, z0 + 1, 'hay_block[axis=y]'); b.set(SX0, 0, z0 + 2, 'water_cauldron[level=3]')
    for x in range(SX0, SX0 + 6):
        b.set(x, 0, 18, 'spruce_fence')
    for z in range(0, 19, 3):
        for y in range(1, 5):
            b.set(SX0 + 5, y, z, log('spruce_log'))
    for z in range(-1, 20):
        for x in range(W, SX0 + 7):
            b.set(x, 5, z, stairs('spruce', 'west') if x == SX0 + 6 else slab('spruce', 'top'))
    # 바깥 요리 냄비(앞 서쪽) — 돌 둘레 + 모닥불 위 가마솥 + 통나무 걸상
    for (x, z) in ring(-6, D + 4, 2):
        b.set(x, 0, z, 'cobblestone_slab[type=bottom,waterlogged=false]')
    for (x, z) in disk(-6, D + 4, 2):
        b.set(x, -1, z, 'coarse_dirt'); b.set(x, -2, z, 'dirt')
    cook_spot(b, -6, 0, D + 4)
    for (x, z) in ((-10, D + 4), (-6, D + 8)):
        b.set(x, 0, z, 'stripped_spruce_log[axis=z]' if x == -10 else 'stripped_spruce_log[axis=x]')
        b.set(x, -1, z, 'coarse_dirt'); b.set(x, -2, z, 'dirt')
    # 말 매는 기둥과 짐수레
    for x in (2, 6, 18, 22):
        b.set(x, -1, D + 5, 'coarse_dirt'); b.set(x, -2, D + 5, 'dirt')
        b.set(x, 0, D + 5, 'spruce_fence'); b.set(x, 1, D + 5, 'spruce_fence')
    for x in range(2, 23):
        b.set(x, 2, D + 5, 'spruce_fence') if x in (2, 6, 18, 22) else None
    for x in range(26, 30):
        b.set(x, -1, D + 4, 'coarse_dirt'); b.set(x, -2, D + 4, 'dirt')
        b.set(x, 1, D + 4, 'spruce_planks'); b.set(x, 1, D + 5, 'spruce_planks')
    for (x, z) in ((26, D + 3), (29, D + 3), (26, D + 6), (29, D + 6)):
        b.set(x, -1, z, 'coarse_dirt'); b.set(x, -2, z, 'dirt')
        b.set(x, 0, z, 'stripped_dark_oak_log[axis=z]')
        b.set(x, 1, z, 'stripped_dark_oak_log[axis=z]') if False else None
    b.set(27, 2, D + 4, 'hay_block[axis=y]'); b.set(28, 2, D + 5, 'barrel[facing=up,open=false]')
    b.set(26, 1, D + 3, 'spruce_planks'); b.set(29, 1, D + 3, 'spruce_planks'); b.set(26, 1, D + 6, 'spruce_planks'); b.set(29, 1, D + 6, 'spruce_planks')
    # 방목장 울타리
    PX0, PZ0, PX1, PZ1 = -14, D + 10, W + 8, D + 30
    for x in range(PX0, PX1 + 1):
        for z in range(PZ0, PZ1 + 1):
            b.set(x, -1, z, GRASS); b.set(x, -2, z, 'dirt')
            if x in (PX0, PX1) or z in (PZ0, PZ1):
                b.set(x, 0, z, 'spruce_fence' if (x + z) % 6 else 'spruce_log[axis=y]')
    b.set((PX0 + PX1) // 2, 0, PZ0, st('spruce_fence_gate', facing='south', in_wall=False, open=False, powered=False))
    b.set(PX0 + 4, 0, PZ1 - 3, 'water_cauldron[level=3]'); b.set(PX0 + 5, 0, PZ1 - 3, 'hay_block[axis=y]')
    b.connect()
    b.shift(-(W // 2), -(D + 3))
    return b


# ================= 계단식 밀밭 시안 =================
def terraced_wheat(seed=630, W=64, L=56):
    """계단식 밀밭 시안(경사에 놓는 예): 언덕 높이를 2칸 단으로 나눠 등고선을 따라 굽은 계단 논밭.
    단 끝은 돌 축대, 단마다 위쪽 가장자리에 물길(밭 전체가 4칸 안에 물), 밀, 단 사이를 잇는 돌계단 길, 허수아비.
    실제 맵에서는 로비 지형 높이에 맞춰 다시 짓는다."""
    rng = _random.Random(seed)
    b = Build('계단식 밀밭 시안', seed)

    def hgt(x, z):
        # 북쪽이 높은 언덕(굽은 등고선)
        return 0.32 * (L - z) + 3.0 * math.sin(x / 9.0) + 1.5 * math.sin((x + z) / 6.0)
    STEP = 2
    lv = {}
    for x in range(W):
        for z in range(L):
            lv[(x, z)] = max(0, int(hgt(x, z) // STEP))
    path_x = set(range(W // 2 - 1, W // 2 + 2))
    for x in range(W):
        for z in range(L):
            L0 = lv[(x, z)]
            top = L0 * STEP - 1
            lower = any(lv.get((x + dx, z + dz), L0) < L0 for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            for y in range(-2, top):
                b.set(x, y, z, 'dirt' if not lower else M(b, {'cobblestone': 3, 'mossy_cobblestone': 2, 'stone': 1})())
            if x in path_x:
                b.set(x, top, z, M(b, {'cobblestone': 2, 'gravel': 1}))
                b.set(x, top, z, 'cobblestone')
                if lower:
                    b.set(x, top, z, 'cobblestone')
                continue
            if lower:
                b.set(x, top, z, M(b, {'cobblestone': 3, 'mossy_cobblestone': 2})())
                if rng.random() < 0.3:
                    b.set(x, top + 1, z, rng.choice(['short_grass', 'poppy', 'dandelion']))
                continue
            # 위쪽(북쪽) 가장자리 물길: 바로 북쪽이 더 높은 단이면 물
            higher_n = lv.get((x, z - 1), L0) > L0
            higher_n2 = lv.get((x, z - 5), L0) > L0
            if higher_n or (not higher_n2 and z % 9 == 0):
                b.set(x, top, z, WATER)
            else:
                b.set(x, top, z, 'farmland[moisture=7]')
                b.set(x, top + 1, z, 'wheat[age=7]')
    # 물이 4칸 밖인 밭은 잔디로(마른 밭 방지)
    waters = {(x, z) for (x, y, z), s in b.b.items() if s.startswith('water')}
    for (x, y, z), s in list(b.b.items()):
        if s.startswith('farmland') and not any((x + dx, z + dz) in waters for dx in range(-4, 5) for dz in range(-4, 5)):
            b.set(x, y, z, GRASS); b.b.pop((x, y + 1, z), None)
    # 길: 단 차이를 돌계단으로
    for z in range(1, L):
        for x in path_x:
            a, c = lv[(x, z - 1)], lv[(x, z)]
            if a > c:
                for y in range(c * STEP, a * STEP):
                    b.set(x, y, z, None)
                b.set(x, c * STEP, z, stairs('cobblestone', 'north'))
                b.set(x, c * STEP + 1, z - 1, stairs('cobblestone', 'north'))
    # 허수아비
    for _ in range(4):
        x, z = rng.randint(4, W - 5), rng.randint(4, L - 5)
        if x in path_x:
            continue
        top = lv[(x, z)] * STEP
        b.set(x, top - 1, z, 'dirt')
        b.b.pop((x, top, z), None)
        b.set(x, top, z, 'oak_fence'); b.set(x, top + 1, z, 'hay_block[axis=y]'); b.set(x, top + 2, z, 'carved_pumpkin[facing=south]')
        b.set(x - 1, top + 1, z, 'oak_fence'); b.set(x + 1, top + 1, z, 'oak_fence')
    b.connect()
    b.shift(-(W // 2), -L)
    return b


# ================= 진입로 풍차·망루 =================
def entry_windmill(seed=640):
    """진입로 풍차: 돌 밑단 팔각 탑(3층, 반지름 6) + 목조 위층, 둘레 나무 발코니, 원뿔 지붕, 앞면 큰 날개 4(지름 약 30,
    천을 단 살), 옆 곡식 창고와 자루 더미, 앞 작은 마당."""
    b = Build('로비 진입로 풍차', seed)
    cx = cz = 0
    for (x, z) in disk(cx, cz, 9):
        b.set(x, -2, z, 'cobblestone'); b.set(x, -1, z, 'spruce_planks' if math.hypot(x, z) <= 6 else M(b, PAVE)())
    for y in range(0, 22):
        r = 6 if y < 8 else 5 if y < 15 else 4
        m = M(b, {'cobblestone': 2, 'stone_bricks': 2, 'mossy_cobblestone': 1})() if y < 8 else \
            ('white_terracotta' if y % 5 else log('spruce_log'))
        for (x, z) in ring(cx, cz, r):
            b.set(x, y, z, m if isinstance(m, str) else m)
    for yy in (7, 14):
        for (x, z) in disk(cx, cz, 5 if yy == 7 else 4):
            b.set(x, yy, z, 'spruce_planks')
    for y in range(0, 21):
        b.set(cx, y, cz - 3, st('ladder', facing='south', waterlogged=False))
        b.set(cx, y, cz - 4, 'spruce_planks') if (cx, y, cz - 4) not in b.b else None
    for y in (3, 10, 17):
        for (x, z) in ((cx + (6 if y < 8 else 5 if y < 15 else 4), cz), (cx - (6 if y < 8 else 5 if y < 15 else 4), cz)):
            b.set(x, y, z, 'glass_pane'); b.set(x, y + 1, z, 'glass_pane')
    clear(b, cx - 1, 0, cz + 6, cx + 1, 2, cz + 6)
    door(b, cx, 0, cz + 6, 'south', 'spruce')
    b.set(cx - 1, 0, cz + 6, 'cobblestone'); b.set(cx + 1, 0, cz + 6, 'cobblestone')
    b.set(cx - 1, 1, cz + 6, 'cobblestone'); b.set(cx + 1, 1, cz + 6, 'cobblestone'); b.set(cx - 1, 2, cz + 6, 'cobblestone'); b.set(cx + 1, 2, cz + 6, 'cobblestone')
    # 발코니(8층 높이)
    for (x, z) in ring(cx, cz, 7):
        b.set(x, 8, z, slab('spruce', 'top'))
        b.set(x, 9, z, 'spruce_fence')
    for (x, z) in ring(cx, cz, 6):
        if (x, 8, z) not in b.b:
            b.set(x, 8, z, slab('spruce', 'top'))
    for (x, z) in ((cx + 6, cz + 3), (cx - 6, cz + 3), (cx + 3, cz - 6)):
        b.set(x, 7, z, stairs('spruce', 'north', 'top')) if False else None
    # 원뿔 지붕
    yy = 22
    for r in (6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 0):
        for (x, z) in (ring(cx, cz, r) if r else [(cx, cz)]):
            b.set(x, yy, z, 'dark_oak_planks')
        yy += 1
    b.set(cx, yy, cz, 'spruce_fence'); b.set(cx, yy + 1, cz, 'lightning_rod[facing=up,powered=false,waterlogged=false]')
    # 날개(앞면 z = r+2)
    hy, hz = 18, cz + 6
    b.set(cx, hy, hz - 1, 'stripped_spruce_log[axis=z]'); b.set(cx, hy, hz, 'spruce_log[axis=z]'); b.set(cx, hy, hz + 1, 'spruce_log[axis=z]')
    for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for kk in range(1, 16):
            x, y = cx + dx * kk, hy + dy * kk
            if y < 1:
                break
            b.set(x, y, hz + 1, 'spruce_fence')
            if kk > 3:
                ox, oy = (0, 1) if dx else (1, 0)
                for s in (1, 2):
                    b.set(x + ox * s, y + oy * s, hz + 1, 'white_wool' if kk % 3 else 'spruce_planks')
    # 옆 곡식 창고 + 자루
    X0, Z0 = 9, -5
    foundation(b, X0, Z0, X0 + 9, Z0 + 9, 2, STONE, 'spruce_planks')
    walls(b, X0, Z0, X0 + 9, Z0 + 9, 0, 4, 'spruce_planks', corner=log('spruce_log'))
    clear(b, X0 + 4, 0, Z0 + 9, X0 + 5, 2, Z0 + 9)
    roof(b, X0, Z0, X0 + 9, Z0 + 9, 5, 'spruce', 'z', ends=1, eaves=1, gable_mat='spruce_planks')
    for (x, z) in ((X0 + 2, Z0 + 11), (X0 + 3, Z0 + 11), (X0 + 2, Z0 + 12), (X0 + 7, Z0 + 11)):
        b.set(x, -1, z, M(b, PAVE)()); b.set(x, -2, z, 'stone')
        b.set(x, 0, z, 'hay_block[axis=y]')
    b.set(X0 + 2, 1, Z0 + 11, 'hay_block[axis=y]')
    b.connect()
    b.shift(0, -10)
    return b


def entry_tower(seed=641):
    """진입로 망루: 돌 밑단 네모 탑(9×9, 높이 22) + 사방으로 내민 나무 망대(지붕·난간·화로), 안 계단 사다리,
    아래 경비 초소(1층·문·깃발), 짧은 목책 울타리와 문, 횃불 기둥."""
    b = Build('로비 진입로 망루', seed)
    S = 8
    foundation(b, 0, 0, S, S, 3, STONE, 'cobblestone')
    walls(b, 0, 0, S, S, 0, 21, {'stone_bricks': 3, 'cobblestone': 2, 'mossy_stone_bricks': 1}, corner='polished_andesite')
    for y in (6, 12, 18):
        fill(b, 1, y, 1, S - 1, y, S - 1, 'spruce_planks')
        for (x, z) in ((4, 0), (4, S), (0, 4), (S, 4)):
            b.set(x, y + 2, z, 'iron_bars'); b.set(x, y + 3, z, 'iron_bars')
    for y in range(0, 22):
        b.set(1, y, 1, st('ladder', facing='east', waterlogged=False))
    clear(b, 4, 0, S, 4, 1, S); door(b, 4, 0, S, 'south', 'spruce')
    # 망대(내밈 2)
    for x in range(-2, S + 3):
        for z in range(-2, S + 3):
            b.set(x, 22, z, 'spruce_planks' if 0 <= x <= S and 0 <= z <= S else slab('spruce', 'top'))
    b.set(1, 22, 1, st('ladder', facing='east', waterlogged=False))
    for x in range(-2, S + 3):
        for z in range(-2, S + 3):
            if x in (-2, S + 2) or z in (-2, S + 2):
                b.set(x, 23, z, 'spruce_fence')
    for (x, z) in ((-2, -2), (S + 2, -2), (-2, S + 2), (S + 2, S + 2)):
        for y in range(23, 27):
            b.set(x, y, z, log('spruce_log'))
    for (x, z) in ((-1, -1), (S + 1, -1), (-1, S + 1), (S + 1, S + 1)):
        b.set(x, 21, z, stairs('spruce', 'north' if z < 0 else 'south', 'top'))
    roof(b, -2, -2, S + 2, S + 2, 27, 'dark_oak', 'z', ends=1, eaves=1, gable_mat='spruce_planks')
    b.set(4, 23, 4, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')
    for (x, z) in ((3, 4), (5, 4), (4, 3), (4, 5)):
        b.set(x, 23, z, 'cobblestone_slab[type=bottom,waterlogged=false]')
    banner(b, 2, 20, S + 1, 'south', 'blue'); banner(b, 6, 20, S + 1, 'south', 'blue')
    # 경비 초소
    X0 = S + 1
    foundation(b, X0, 2, X0 + 7, S, 2, STONE, 'spruce_planks')
    walls(b, X0, 2, X0 + 7, S, 0, 4, 'spruce_planks', corner=log('spruce_log'))
    clear(b, X0 + 4, 0, S, X0 + 4, 1, S); door(b, X0 + 4, 0, S, 'south', 'spruce')
    b.set(X0 + 7, 2, 5, 'glass_pane')
    roof(b, X0, 2, X0 + 7, S, 5, 'spruce', 'x', ends=0, eaves=1, gable_mat='spruce_planks')
    # 목책 + 횃불 기둥
    for x in range(-8, 0):
        for y in range(0, 3):
            b.set(x, y, 5, 'spruce_log[axis=y]' if y < 2 else 'spruce_fence')
        b.set(x, -1, 5, 'dirt'); b.set(x, -2, 5, 'dirt')
    for (x, z) in ((-3, S + 3), (S + 3, S + 3)):
        b.set(x, -1, z, 'cobblestone'); b.set(x, -2, z, 'dirt')
        for y in range(0, 3):
            b.set(x, y, z, 'cobblestone_wall')
        b.set(x, 3, z, 'campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]')
    b.connect()
    b.shift(-4, -(S + 1))
    return b



def town7(seed=700, HALF=128):
    """로비 시가지 7차(257×257): 5차처럼 큰 모양 건물 위주(약 30채)로 느슨하게, 길은 6차의 분수 사거리.
    큰길(동서남북, 폭 7) 가까운 자리부터 채워 정문이 큰길을 보고, 건물 사이는 3–5칸 틈이라 골목이 느슨하게 생긴다.
    남는 땅은 나무·꽃밭·숨은 공터(8)로, 골목 위 2층 다리는 좁은 곳에만 몇 개."""
    return town6(seed=seed, HALF=HALF, gaps=(3, 3, 4, 5), copies=1, fill_max=12, bridge_max=8, greens=160,
                 title='로비 시가지 7차')


DESIGNS = [
    ('lob6_town', '로비 시가지 6차(분수 사거리·좁은 골목·숨은 공터)', town6),
    ('lob7_town', '로비 시가지 7차(5차 건물 수 + 사거리·느슨한 골목)', town7),
    ('lob6_stable', '마굿간(젤다 마굿간 모티브)', stable_zelda),
    ('lob6_terraced_wheat', '계단식 밀밭 시안', terraced_wheat),
    ('lob6_entry_windmill', '로비 진입로 풍차', entry_windmill),
    ('lob6_entry_tower', '로비 진입로 망루', entry_tower),
]
