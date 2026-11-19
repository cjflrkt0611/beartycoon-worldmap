"""바람마을 3차: 2차 건물 20종(큰 수도원 제외)에 부탄 종(Dzong)·티베트 사원 외장을 덧씌운다.

참고(review/claude/07-4_참고자료/참고자료_학습노트.md 2절, 부탄 건축·종 자료):
- 아랫벽은 두꺼운 흰 회벽, 발치가 안으로 기울어 보임(밖으로 벌어진 밑동) → 흰 아랫벽 + 발치 흰 돌 계단.
- 아래층 창은 좁고 검은 사다리꼴 테, 위층으로 갈수록 크고 화려한 나무 창(랍셀) → 아래 창 검은 테, 위 창 나무 창틀·차양.
- 지붕 밑 적갈색 띠(케마르)는 성스러운 건물에만 → 탑·불탑·서고·종루·산문·명상 정자·마니차 회랑만, 금 원 장식.
- 처마 밑 색 칠한 들보 끝이 줄지어 나옴 → 처마 밑 받침(거꾸로 계단) 줄, 처마 끝 한 줄 색 바꿈.
"""
import wind2 as W
from leakcheck import repair_half_gaps
from kit2 import stairs, slab, name_of, st
import schemlib as _sl
_sl.COL.update({'polished_diorite_stairs': (200, 200, 200), 'dark_oak_trapdoor': (70, 50, 30), 'dark_oak_slab': (70, 50, 30),
                'dark_oak_stairs': (70, 50, 30), 'mangrove_stairs': (118, 54, 48), 'calcite': (226, 226, 220)})

SACRED = {'wind_w7_pagoda', 'wind_w8_stupa', 'wind_w10_library', 'wind_w11_bell', 'wind_w12_gate',
          'wind_w13_meditation', 'wind_w16_wheel_gallery'}
TIMBER = {'birch_planks'}
WHITEW = {'calcite', 'polished_diorite'}
PANES = {'glass_pane'}
DIRS = [(1, 0, 'east'), (-1, 0, 'west'), (0, 1, 'south'), (0, -1, 'north')]
OPP = {'east': 'west', 'west': 'east', 'south': 'north', 'north': 'south'}


def exterior(b):
    ks = list(b.b)
    x0 = min(k[0] for k in ks) - 2; x1 = max(k[0] for k in ks) + 2
    z0 = min(k[2] for k in ks) - 2; z1 = max(k[2] for k in ks) + 2
    y0 = min(k[1] for k in ks) - 1; y1 = max(k[1] for k in ks) + 2
    seen = set(); st_ = [(x0, y1, z0)]
    while st_:
        c = st_.pop()
        if c in seen:
            continue
        x, y, z = c
        if not (x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1):
            continue
        s = b.b.get(c)
        if s is not None and not any(t in name_of(s) for t in ('fence', 'lantern', 'chain', 'carpet', 'banner', 'pane_x')):
            continue
        seen.add(c)
        st_.extend([(x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)])
    return seen


def dzong_pass(b, sacred):
    ext = exterior(b)
    # 바깥에 닿은 벽 칸(자작 판자·흰 벽·창) → 칸마다 바깥 방향
    face = {}
    for (x, y, z), s in b.b.items():
        n = name_of(s)
        if n not in TIMBER and n not in WHITEW and n not in PANES:
            continue
        ds = [d for d in DIRS if (x + d[0], y, z + d[1]) in ext]
        if ds:
            face[(x, y, z)] = ds
    # 벽 덩어리(같은 x,z 열의 이어진 벽 칸) 높이 구간
    cols = {}
    for (x, y, z) in face:
        cols.setdefault((x, z), []).append(y)
    runs = {}                                       # (x,z,y) → (그 덩어리 맨 아래, 맨 위)
    for (x, z), ys in cols.items():
        ys.sort()
        i = 0
        while i < len(ys):
            j = i
            while j + 1 < len(ys) and ys[j + 1] == ys[j] + 1:
                j += 1
            for y in ys[i:j + 1]:
                runs[(x, y, z)] = (ys[i], ys[j])
            i = j + 1
    # 덩어리의 아래 기준: 벽 칸 바로 아래가 기둥·깔도리여도 같은 층으로 보도록, 열 높이로 판단
    white_rows = {}
    for c, (lo, hi) in runs.items():
        h = hi - lo + 1
        white_rows[c] = hi if h <= 5 else lo + int(h * 0.55) - 1   # 단층은 벽 전체, 여러 층은 아래 55%가 흰 벽
    # 1) 흰 아랫벽 + 아래 창 검은 테 / 위 창 나무 창틀
    lows, ups = [], []
    for (x, y, z), ds in face.items():
        n = name_of(b.b[(x, y, z)])
        lo, hi = runs[(x, y, z)]
        if hi - lo < 2:
            continue
        low = y <= white_rows[(x, y, z)]
        single = hi - lo + 1 <= 5
        if n in TIMBER and low:
            b.set(x, y, z, 'calcite' if (x * 3 + z * 5 + y) % 9 else 'polished_diorite')
        elif n in PANES:
            (ups if single or not low else lows).append((x, y, z, ds[0]))   # 단층 창은 나무 창틀(랍셀)
    for (x, y, z, (dx, dz, f)) in lows:             # 좁은 창: 양옆 검은 테
        sx, sz = (1, 0) if f in ('north', 'south') else (0, 1)
        for s_ in (-1, 1):
            q = (x + sx * s_, y, z + sz * s_)
            if name_of(b.b.get(q, 'air')) in WHITEW or name_of(b.b.get(q, 'air')) in TIMBER:
                b.set(*q, 'polished_blackstone')
    seen_w = set()
    for (x, y, z, (dx, dz, f)) in ups:              # 위층 큰 나무 창(랍셀): 창 위 차양, 아래 창턱, 창틀 양옆 어두운 나무
        key = (x, z, f)
        if key in seen_w:
            continue
        seen_w.add(key)
        ys_ = [yy for (xx, yy, zz, _) in ups if (xx, zz) == (x, z)]
        lo_, hi_ = min(ys_), max(ys_)
        o = (x + dx, z + dz)
        if (o[0], hi_ + 1, o[1]) in ext and (x, hi_ + 1, z) in b.b:
            b.set(o[0], hi_ + 1, o[1], stairs('dark_oak', OPP[f], 'top'))
        if (o[0], lo_ - 1, o[1]) in ext and (x, lo_ - 1, z) in b.b:
            b.set(o[0], lo_ - 1, o[1], slab('dark_oak', 'top'))
        sx, sz = (1, 0) if f in ('north', 'south') else (0, 1)
        for s_ in (-1, 1):
            for yy in range(lo_, hi_ + 1):
                q = (x + sx * s_, yy, z + sz * s_)
                if name_of(b.b.get(q, 'air')) in TIMBER or name_of(b.b.get(q, 'air')) in WHITEW:
                    b.set(*q, 'dark_oak_planks')
    # 2) 발치 흰 돌 계단(안으로 기운 밑동처럼): 흰 아랫벽 맨 아래 칸 바깥, 밑이 막힌 곳
    for (x, y, z), ds in face.items():
        if (x, y, z) not in runs or y != runs[(x, y, z)][0] or y != min(cols[(x, z)]):   # 맨 아래층 발치만
            continue
        if name_of(b.b[(x, y, z)]) not in WHITEW:
            continue
        for dx, dz, f in ds:
            c = (x + dx, y, z + dz)
            if c in ext and (c[0], y - 1, c[1]) in b.b and (c[0], y - 1, c[1]) not in ext:
                b.set(*c, stairs('polished_diorite', OPP[f]))
    # 3) 성스러운 건물: 벽 맨 위 2줄 적갈색 띠 + 금 원
    if sacred:
        for (x, y, z), ds in face.items():
            lo, hi = runs.get((x, y, z), (0, -9))
            if hi - lo < 3 or y < hi - 1:
                continue
            if name_of(b.b[(x, y, z)]) in TIMBER or name_of(b.b[(x, y, z)]) in WHITEW:
                b.set(x, y, z, 'gold_block' if y == hi - 1 and (x + z) % 4 == 0 else W.MAROON)
    # 4) 처마 밑 받침 줄: 벽 맨 위 칸 바깥 빈칸 위가 지붕이면 거꾸로 계단(색 칠한 들보 끝)
    for (x, y, z), ds in face.items():
        lo, hi = runs.get((x, y, z), (0, -9))
        if y != hi:
            continue
        for dx, dz, f in ds:
            c = (x + dx, y, z + dz)
            if c in ext and (c[0], y + 1, c[1]) in b.b and (c[0], y + 1, c[1]) not in ext and (x + z) % 2 == 0:
                b.set(*c, stairs('mangrove' if sacred else 'dark_oak', OPP[f], 'top'))
    # 5) 처마 끝 한 줄: 가문비 반블록 지붕의 가장 바깥 칸 → 어두운 나무(성스러운 건물은 적갈색)
    edge_mat = 'mangrove' if sacred else 'dark_oak'
    for (x, y, z), s in list(b.b.items()):
        n = name_of(s)
        if n != 'spruce_slab':
            continue
        if (x, y - 1, z) not in ext:
            continue
        if any((x + dx, y, z + dz) not in b.b for dx, dz, _ in DIRS):
            b.set(x, y, z, s.replace('spruce_slab', f'{edge_mat}_slab'))
    return b


def _wrap(fn, key):
    sacred = key in SACRED

    def _done(b):
        dzong_pass(b, sacred)
        repair_half_gaps(b)                             # 11/19 반블록 틈 자동 보수
        return W._orig_done(b)

    def g(*a, **k):
        W.done = _done
        try:
            return fn(*a, **k)
        finally:
            W.done = W._orig_done
    return g


if not hasattr(W, '_orig_done'):
    W._orig_done = W.done

DESIGNS = [(n.replace('wind_', 'wind3_', 1), t + ' (3차 부탄 종)', _wrap(f, n)) for (n, t, f) in W.DESIGNS if n != 'wind_monastery']
