"""바다마을(스팀펑크 항구) 3차(11/19 사용자 "바다마을 건축물 퀄리티 올리기"): 2차 건물 20종에 빅토리아 산업 건축 외장을 덧씌운다.

참고: 빅토리아 시대 벽돌 창고·공장(돌 기단·귀돌·창 차양돌·코니스 내쌓기·주철 빗물관), 디스아너드 던월·바이오쇼크 컬럼비아의
스팀펑크 항구(구리 장식 용마루·피뢰침·관). 학습노트 공통 규칙: 깊이는 구조적 이유가 있는 것만, 긴 벽돌 면은 끊는다.
1) 기단: 벽 맨 아래 두 줄을 짙은 돌(광택 흑암 벽돌), 바깥 발치에 돌 계단.
2) 귀돌: 바깥 모서리에 긴 돌·짧은 돌을 번갈아(광택 심층암).
3) 창: 창 위 차양돌(거꾸로 계단), 창 아래 창턱(위 반블록).
4) 코니스: 벽 맨 위 줄 바깥에 벽돌 내쌓기(거꾸로 계단), 처마 밑을 두툼하게.
5) 빗물관: 처마 모서리 가까이 구리 관(피뢰침 줄) + 위 홈통.
6) 용마루 장식: 지붕 꼭대기 줄에 구리 창살, 양 끝 피뢰침.
7) 반블록 틈 자동 보수(leakcheck.repair_half_gaps).
"""
import steampunk2 as S2
from kit2 import stairs, slab, name_of, st
from leakcheck import repair_half_gaps
import schemlib as _sl
_sl.COL.update({'polished_blackstone_bricks': (48, 42, 54), 'polished_blackstone_brick_stairs': (48, 42, 54),
                'polished_deepslate_slab': (72, 72, 74), 'polished_deepslate_stairs': (72, 72, 74),
                'brick_stairs': (150, 80, 66), 'waxed_copper_bars': (200, 110, 70), 'waxed_lightning_rod': (200, 120, 80),
                'waxed_cut_copper_slab': (200, 110, 70), 'waxed_cut_copper_stairs': (200, 110, 70)})

WALLM = {'bricks', 'deepslate_bricks', 'polished_deepslate', 'white_terracotta'}
ROOFM = ('deepslate_tile', 'waxed_cut_copper', 'waxed_exposed_cut_copper', 'dark_oak')
DIRS = [(1, 0, 'east'), (-1, 0, 'west'), (0, 1, 'south'), (0, -1, 'north')]
OPP = {'east': 'west', 'west': 'east', 'south': 'north', 'north': 'south'}


def exterior(b):
    ks = list(b.b)
    x0 = min(k[0] for k in ks) - 2; x1 = max(k[0] for k in ks) + 2
    z0 = min(k[2] for k in ks) - 2; z1 = max(k[2] for k in ks) + 2
    y0 = min(k[1] for k in ks) - 1; y1 = max(k[1] for k in ks) + 2
    seen = set(); q = [(x0, y1, z0)]
    while q:
        c = q.pop()
        if c in seen:
            continue
        x, y, z = c
        if not (x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1):
            continue
        s = b.b.get(c)
        if s is not None and not any(t in s for t in ('water', 'fence', 'lantern', 'chain', 'carpet', 'banner', 'rod', 'bars')):
            continue
        seen.add(c)
        q.extend([(x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)])
    # 진짜 바깥만: 2칸 안에 하늘이 트인 칸(처마 밑은 포함, 열린 문·진열창으로 이어진 실내는 제외)
    top = {}
    for (x, y, z) in b.b:
        if y > top.get((x, z), -99):
            top[(x, z)] = y
    return {(x, y, z) for (x, y, z) in seen
            if any(y > top.get((x + i, z + k), -99) for i in range(-2, 3) for k in range(-2, 3))}


def victorian_pass(b):
    rng = b.rng
    ext = exterior(b)
    face = {}
    for (x, y, z), s in b.b.items():
        if y < 0 or name_of(s) not in WALLM:
            continue
        ds = [d for d in DIRS if (x + d[0], y, z + d[1]) in ext]
        if ds:
            face[(x, y, z)] = ds
    cols = {}
    for (x, y, z) in face:
        cols.setdefault((x, z), []).append(y)
    lo = {k: min(v) for k, v in cols.items()}
    hi = {k: max(v) for k, v in cols.items()}
    big = {k for k in cols if hi[k] - lo[k] >= 5}               # 낮은 담·굴뚝 조각 말고 건물 벽만
    # 1) 기단
    for (x, y, z), ds in face.items():
        if (x, z) not in big or y > lo[(x, z)] + 1 or name_of(b.b[(x, y, z)]) == 'white_terracotta':
            continue
        b.set(x, y, z, 'polished_blackstone_bricks' if (x + z + y) % 7 else 'cracked_polished_blackstone_bricks')
        if y == lo[(x, z)]:
            for dx, dz, f in ds:
                c = (x + dx, y, z + dz)
                if c in ext and (c[0], y - 1, c[2]) in b.b and (c[0], y - 1, c[2]) not in ext:
                    b.set(*c, stairs('polished_blackstone_brick', OPP[f]))
    # 2) 귀돌(긴 돌·짧은 돌 번갈아)
    for (x, y, z), ds in face.items():
        if (x, z) not in big or len(ds) < 2 or ds[0][0] == ds[1][0] or y <= lo[(x, z)] + 1 or y >= hi[(x, z)]:
            continue
        b.set(x, y, z, 'polished_deepslate')
        k = (y - lo[(x, z)]) % 2
        dx, dz, _ = ds[k]
        q = (x - dx * 0 + (-dz if dx == 0 else 0) * 0, y, z)    # (자리 표시)
        for (ax, az, _) in ds:
            n = (x - ax, y, z - az)                              # 모서리에서 벽을 따라 안쪽 한 칸
            if n in face and k == ((ax != 0) and 1 or 0):
                b.set(*n, 'polished_deepslate')
    # 3) 창: 차양돌·창턱
    wins = {}
    for (x, y, z), s in b.b.items():
        if name_of(s) != 'glass_pane':
            continue
        for dx, dz, f in DIRS:
            if (x + dx, y, z + dz) in ext:
                wins.setdefault((x, z, f), []).append(y)
    for (x, z, f), ys in wins.items():
        dx, dz = {'east': (1, 0), 'west': (-1, 0), 'south': (0, 1), 'north': (0, -1)}[f]
        a, c = min(ys), max(ys)
        top = (x + dx, c + 1, z + dz)
        if top in ext and (x, c + 1, z) in b.b and name_of(b.b[(x, c + 1, z)]) in WALLM:
            b.set(*top, stairs('polished_deepslate', OPP[f], 'top'))
        bot = (x + dx, a - 1, z + dz)
        if bot in ext and (x, a - 1, z) in b.b and a - 1 >= 1:
            b.set(*bot, slab('polished_deepslate', 'top'))
    # 4) 코니스: 벽 맨 위 바깥, 위가 지붕(처마)인 곳
    for (x, y, z), ds in face.items():
        if (x, z) not in big or y != hi[(x, z)]:
            continue
        for dx, dz, f in ds:
            c = (x + dx, y, z + dz)
            above = (c[0], y + 1, c[2])
            if c in ext and above in b.b and any(t in name_of(b.b[above]) for t in ROOFM):
                b.set(*c, stairs('brick', OPP[f], 'top'))
    # 5) 빗물관: 처마 모서리 가까운 바깥 칸, 처마 밑에서 땅까지
    done_cols = set()
    for (x, y, z), ds in sorted(face.items()):
        if (x, z) not in big or y != hi[(x, z)] or len(ds) != 1:
            continue
        dx, dz, f = ds[0]
        c = (x + dx, z + dz)
        if any(abs(c[0] - p[0]) + abs(c[1] - p[1]) < 9 for p in done_cols):
            continue
        neighbors_corner = any((x + sx, y, z + sz) in face and len(face[(x + sx, y, z + sz)]) >= 2
                               for sx, sz in ((2, 0), (-2, 0), (0, 2), (0, -2)))
        if not neighbors_corner:
            continue
        ys = list(range(lo[(x, z)], y + 1))
        if any((c[0], yy, c[1]) not in ext for yy in ys) or (c[0], lo[(x, z)] - 1, c[1]) not in b.b:
            continue
        for yy in ys[:-1]:
            b.set(c[0], yy, c[1], st('waxed_lightning_rod', facing='up', powered=False, waterlogged=False))
        b.set(c[0], y, c[1], slab('waxed_cut_copper', 'top'))
        done_cols.add(c)
    # 6) 용마루 장식: 지붕 칸 중 위가 트였고, 한 축 양옆이 모두 더 낮은 칸
    tops = {}
    for (x, y, z), s in b.b.items():
        if any(t in name_of(s) for t in ROOFM) and y > tops.get((x, z), (-99,))[0]:
            tops[(x, z)] = (y, s)
    ridge = []
    for (x, z), (y, s) in tops.items():
        if (x, y + 1, z) not in ext:
            continue
        ex = [tops.get((x + 1, z), (-99,))[0], tops.get((x - 1, z), (-99,))[0]]
        ez = [tops.get((x, z + 1), (-99,))[0], tops.get((x, z - 1), (-99,))[0]]
        if (max(ex) < y and min(ex) > -99 and max(ez) == y) or (max(ez) < y and min(ez) > -99 and max(ex) == y):
            ridge.append((x, y, z))
    for (x, y, z) in ridge:
        b.set(x, y + 1, z, 'waxed_copper_bars')
    ends = [p for p in ridge if sum((p[0] + dx, p[1], p[2] + dz) in set(ridge) for dx, dz, _ in DIRS) == 1]
    for (x, y, z) in ends:
        b.set(x, y + 1, z, 'waxed_cut_copper'); b.set(x, y + 2, z, st('waxed_lightning_rod', facing='up', powered=False, waterlogged=False))
    return b


_orig_done = S2.done


def _done(b, ox, oz):
    victorian_pass(b)
    repair_half_gaps(b)
    return _orig_done(b, ox, oz)


def _wrap(fn):
    def g(*a, **k):
        S2.done = _done
        try:
            return fn(*a, **k)
        finally:
            S2.done = _orig_done
    return g


DESIGNS = [(n.replace('sp_', 'sp3_', 1), t + ' (3차 외장)', _wrap(f)) for (n, t, f) in S2.DESIGNS if n != 'sp_p11_base']


# 11/21 증기 대장간 4차(개방형 철골·구리 원통 지붕) — 다른 대장간과 다른 방식으로
import steam_smithy4 as _SS4
DESIGNS = [(('sp3_p12_smithy', '스팀 11. 증기 대장간 — 대장간 (4차 개방형 철골·구리 원통 지붕)', _SS4.p12_smithy4)
            if d[0] == 'sp3_p12_smithy' else d) for d in DESIGNS]
