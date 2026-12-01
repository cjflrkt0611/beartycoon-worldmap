"""유적 5차(11/19): 평야 성터(ruins6.hyrule_ruin)·설원 모그윈(ruins7.snow_mohgwyn)에 참고자료 규칙을 덧씌운다.

참고(review/claude/07-4_참고자료/참고자료_학습노트.md): 폐허는 무너진 양만큼 바닥 잔해가 있어야 하고(game.guide 폐허 안내),
가운데 큰 나무 하나가 "오래 버려진" 느낌을 만든다(라우프 폐허·하이랄 성 참고). 모그윈은 절벽을 파고 든 무덤(페트라식 바위 무덤 앞면).

공통: 무너진 만큼 잔해
- 돌 벽·탑 열마다 둘레(반지름 6) 가장 높은 돌 높이와 비교해 모자란 높이 = 무너진 양. 5칸 넘게 모자라면 그만큼 발치에 잔해 더미
  (돌·금 간 돌·이끼 돌·반블록·계단, 더미는 가운데가 높게 최대 3단).
평야 성터
- 안뜰 빈 터 가운데 큰 고목 하나: 3×3 줄기(높이 약 28), 땅 위로 뻗은 뿌리, 굵은 가지 다섯, 큰 잎 덩어리, 늘어진 덩굴, 둘레 이끼.
설원 모그윈
- 서쪽·비탈 절벽을 파낸 바위 무덤 앞면 여러 개: 계단 + 기둥 넷 + 들보 + 삼각 박공, 안쪽 무덤방(석관·초·거미줄), 위에 눈.
"""
import math
import numpy as np
from kit2 import st, stairs, slab, log, lantern, name_of, FULL, M
import ruins3, ruins6, ruins7, ruins9
from ruins3 import nz
import schemlib as _sl
_sl.COL.update({'rooted_dirt': (144, 104, 76), 'moss_block': (89, 109, 45), 'moss_carpet': (89, 109, 45), 'oak_wood': (109, 85, 50)})

STONES = {'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'cobblestone', 'mossy_cobblestone', 'andesite',
          'polished_andesite', 'tuff_bricks', 'smooth_stone', 'chiseled_stone_bricks', 'stone', 'deepslate_tiles'}
DEB = ['cobblestone', 'mossy_cobblestone', 'cracked_stone_bricks', 'stone_bricks', 'mossy_stone_bricks', 'andesite']
DEB_SMALL = [slab('stone_brick'), slab('cobblestone'), slab('mossy_cobblestone'), stairs('stone_brick', 'north'),
             stairs('stone_brick', 'east'), stairs('cobblestone', 'south'), 'cobblestone_wall']
LEAF = 'oak_leaves[distance=1,persistent=true,waterlogged=false]'
DLEAF = 'dark_oak_leaves[distance=1,persistent=true,waterlogged=false]'


def collapse_debris(b, snow=False, thresh=5, rad=6):
    """무너진 높이만큼 발치에 잔해 더미."""
    top = {}
    for (x, y, z), s in b.b.items():
        if y >= 0 and name_of(s) in STONES and y > top.get((x, z), -1):
            top[(x, z)] = y
    if not top:
        return 0
    xs = [k[0] for k in top]; zs = [k[1] for k in top]
    x0, z0 = min(xs) - rad, min(zs) - rad
    W, L = max(xs) - x0 + rad + 1, max(zs) - z0 + rad + 1
    A = np.full((W, L), -1, dtype=np.int32)
    for (x, z), y in top.items():
        A[x - x0, z - z0] = y
    Mx = A.copy()
    for d in range(1, rad + 1):                       # 가로·세로 최댓값(사각 창)
        Mx[d:, :] = np.maximum(Mx[d:, :], A[:-d, :]); Mx[:-d, :] = np.maximum(Mx[:-d, :], A[d:, :])
    M2 = Mx.copy()
    for d in range(1, rad + 1):
        M2[:, d:] = np.maximum(M2[:, d:], Mx[:, :-d]); M2[:, :-d] = np.maximum(M2[:, :-d], Mx[:, d:])
    rng = b.rng
    placed = 0
    heap = {}
    for (x, z), y in top.items():
        deficit = int(M2[x - x0, z - z0]) - y
        if deficit < thresh or rng.random() > 0.35:
            continue
        n = int(deficit * 0.5)
        R = 2 + deficit / 6
        for _ in range(n):
            a = rng.uniform(0, 6.283); r = R * math.sqrt(rng.random())
            px, pz = int(round(x + math.cos(a) * r)), int(round(z + math.sin(a) * r))
            if (px, -1, pz) not in b.b or name_of(b.b[(px, -1, pz)]) in ('water',):
                continue
            h = heap.get((px, pz), 0)
            lim = 3 if r < R * 0.5 else 2 if r < R * 0.8 else 1
            if h >= lim or (px, h, pz) in b.b:
                continue
            last = h + 1 >= lim or rng.random() < 0.3
            b.set(px, h, pz, rng.choice(DEB_SMALL) if last else rng.choice(DEB))
            heap[(px, pz)] = h + 1
            placed += 1
            if snow and last and (px, h + 1, pz) not in b.b and name_of(b.b[(px, h, pz)]) in FULL:
                b.set(px, h + 1, pz, st('snow', layers=1))
    return placed


def blob_leaves(b, cx, cy, cz, r, leaf=LEAF):
    for x in range(int(cx - r - 1), int(cx + r + 2)):
        for y in range(int(cy - r * 0.7 - 1), int(cy + r * 0.7 + 2)):
            for z in range(int(cz - r - 1), int(cz + r + 2)):
                d = math.sqrt((x - cx) ** 2 + ((y - cy) / 0.7) ** 2 + (z - cz) ** 2)
                if d <= r + nz(b, x * 1.0 + y, z * 1.0, 3, 5) * 1.2 and (x, y, z) not in b.b:
                    b.set(x, y, z, leaf)


def great_tree(b, cx, cz, H=28):
    """큰 고목: 3×3 줄기, 땅 위 뿌리, 굵은 가지, 잎 덩어리, 늘어진 덩굴, 둘레 이끼."""
    rng = b.rng
    W = 'oak_wood[axis=y]'
    for y in range(0, H):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if y > H - 6 and abs(dx) + abs(dz) == 2:
                    continue
                b.set(cx + dx, y, cz + dz, W if (dx or dz) else log('oak_log'))
    for (dx, dz) in ((2, 0), (-2, 0), (0, 2), (0, -2)):           # 밑동 부풂
        for y in range(0, 4):
            b.set(cx + dx, y, cz + dz, W)
    for k in range(7):                                            # 뿌리
        a = k * 6.283 / 7 + rng.uniform(-0.3, 0.3)
        L = rng.randint(6, 11)
        for i in range(2, L):
            x = int(round(cx + math.cos(a) * i)); z = int(round(cz + math.sin(a) * i))
            y = max(0, 2 - i // 3)
            b.set(x, y, z, 'oak_wood[axis=x]' if abs(math.cos(a)) > 0.7 else 'oak_wood[axis=z]')
            if y:
                for yy in range(0, y):
                    b.set(x, yy, z, 'rooted_dirt')
    tips = []
    for k in range(5):                                            # 가지
        a = k * 6.283 / 5 + rng.uniform(-0.4, 0.4)
        y0 = rng.randint(int(H * 0.5), int(H * 0.8))
        L = rng.randint(8, 13)
        for i in range(1, L):
            x = int(round(cx + math.cos(a) * i)); z = int(round(cz + math.sin(a) * i))
            y = y0 + int(i * 0.55)
            b.set(x, y, z, 'oak_wood[axis=y]')
            if i < L // 2:
                b.set(x, y - 1, z, 'oak_wood[axis=y]')
        tips.append((cx + math.cos(a) * L, y0 + int(L * 0.55), cz + math.sin(a) * L))
    for (x, y, z) in tips:
        blob_leaves(b, x, y + 1, z, rng.uniform(5, 7))
    blob_leaves(b, cx, H + 1, cz, 8)
    for (x, y, z) in tips[:3]:
        blob_leaves(b, (x + cx) / 2, y + 3, (z + cz) / 2, 5, DLEAF)
    # 늘어진 잎 줄기: 잎 아랫면에서
    leaves = [(x, y, z) for (x, y, z), s in b.b.items() if name_of(s) in ('oak_leaves', 'dark_oak_leaves')
              and abs(x - cx) < 22 and abs(z - cz) < 22 and (x, y - 1, z) not in b.b]
    rng.shuffle(leaves)
    for (x, y, z) in leaves[:120]:
        for k in range(1, rng.randint(2, 5)):
            if (x, y - k, z) in b.b or y - k < 1:
                break
            b.set(x, y - k, z, DLEAF if k % 2 else LEAF)          # 잎 줄기가 늘어짐
    # 둘레 이끼·풀
    for x in range(cx - 14, cx + 15):
        for z in range(cz - 14, cz + 15):
            d = math.hypot(x - cx, z - cz)
            if d < 14 and (x, 0, z) not in b.b and (x, -1, z) in b.b and rng.random() < 0.6 * (1 - d / 14):
                b.set(x, -1, z, 'moss_block')
                if rng.random() < 0.3:
                    b.set(x, 0, z, rng.choice(['moss_carpet', 'short_grass', 'fern']))


def open_spot(b, cx, cz, R, need=11, step=4):
    """(cx,cz) 둘레 R 안에서 반지름 need 안에 y 0–20 블록이 없는 가장 가까운 자리."""
    occ = {(x, z) for (x, y, z) in b.b if 0 <= y <= 20}
    best = None
    for r in range(0, R, step):
        for a in range(0, 360, 15):
            x = int(cx + r * math.cos(math.radians(a))); z = int(cz + r * math.sin(math.radians(a)))
            if (x, -1, z) in b.b and name_of(b.b[(x, -1, z)]) == 'water':
                continue
            if all((x + dx, z + dz) not in occ for dx in range(-need, need + 1) for dz in range(-need, need + 1)
                   if dx * dx + dz * dz <= need * need):
                return (x, z)
    return best


# ---------------- 바위 무덤 앞면(페트라식) ----------------
DIRS = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
LEFT = {'north': (-1, 0), 'south': (1, 0), 'east': (0, -1), 'west': (0, 1)}
OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}


def rock_tomb(b, fx, gy, fz, out):
    """(fx,gy,fz) = 앞면 가운데 땅 칸(바깥 쪽), out = 열린 쪽 방향. 절벽 속으로 파고 들어감."""
    ox, oz = DIRS[out]; lx, lz = LEFT[out]
    inn = OPP[out]

    def P(u, v, y):          # u = 옆(왼쪽 +), v = 깊이(절벽 속 +), y = 높이
        return (fx + lx * u - ox * v, gy + y, fz + lz * u - oz * v)
    # 앞마당 계단(3단, 바깥으로)
    for u in range(-6, 7):
        for k, v in enumerate((-3, -2, -1)):
            for y in range(0, k + 1):
                b.set(*P(u, v, y), 'stone_bricks')
            b.set(*P(u, v, k + 1), stairs('stone_brick', inn)) if k < 2 else None
    # 앞면 판: 깊이 0–1을 다듬은 돌 벽으로
    for u in range(-7, 8):
        for y in range(3, 22):
            for v in (0, 1):
                b.set(*P(u, v, y), 'smooth_stone' if v == 0 else 'stone')
    # 무덤방(깊이 2–10, 폭 9, 높이 9) + 문(폭 3, 높이 6)
    for u in range(-4, 5):
        for v in range(2, 11):
            for y in range(3, 13):
                edge = abs(u) == 4 or v == 10 or y in (3, 12)
                b.set(*P(u, v, y), 'polished_andesite' if edge and y == 3 else ('stone_bricks' if edge else None)) if edge else b.b.pop(P(u, v, y), None)
    for u in range(-1, 2):
        for v in (0, 1):
            for y in range(3, 9):
                b.b.pop(P(u, v, y), None)
    # 기둥 넷(앞으로 반 칸 나온 붙임 기둥) + 머리 + 들보 + 박공
    for u in (-6, -3, 3, 6):
        for y in range(3, 15):
            b.set(*P(u, -1, y), 'chiseled_stone_bricks' if y in (3, 14) else 'polished_andesite')
        b.set(*P(u, -2, 3), stairs('stone_brick', inn))
    for u in range(-7, 8):
        b.set(*P(u, -1, 15), 'stone_bricks'); b.set(*P(u, -1, 16), stairs('stone_brick', inn, 'top'))
    for i in range(0, 7):                                # 삼각 박공
        for u in range(-7 + i, 8 - i):
            y = 17 + i
            edge = abs(u) == 7 - i
            b.set(*P(u, -1 if edge else 0, y), stairs('stone_brick', 'west' if False else inn) if edge else 'smooth_stone')
        if i == 6:
            b.set(*P(0, -1, 17 + i), 'chiseled_stone_bricks')
    b.set(*P(0, 0, 10), 'chiseled_stone_bricks')        # 문 위 둥근 판(원반 자리)
    b.set(*P(-1, 0, 9), stairs('stone_brick', 'east' if lx else 'south', 'top')); b.set(*P(1, 0, 9), 'stone_bricks')
    # 무덤방 속: 석관·초·거미줄
    for v in range(5, 9):
        b.set(*P(0, v, 4), 'polished_andesite')
        b.set(*P(0, v, 5), slab('stone_brick'))
    for (u, v) in ((-3, 3), (3, 3), (-3, 9), (3, 9)):
        b.set(*P(u, v, 4), st('candle', candles=3, lit=False, waterlogged=False))
    for (u, v, y) in ((-3, 9, 11), (3, 4, 11), (2, 9, 10)):
        b.set(*P(u, v, y), 'cobweb')
    # 박공·들보 위 눈
    for u in range(-7, 8):
        q = P(u, -1, 17 + (7 - abs(u)))
        if q not in b.b:
            b.set(*q, st('snow', layers=1))


def find_cliffs(b, need=11, look=5, gap=30, maxn=7):
    """땅 높이가 바깥 쪽으로 need 이상 급히 떨어지는 절벽 발치."""
    top = {}
    for (x, y, z), s in b.b.items():
        if y >= -1 and name_of(s) in ('stone', 'andesite', 'tuff', 'cobblestone', 'diorite', 'snow_block') and y > top.get((x, z), -99):
            top[(x, z)] = y
    cand = []
    for (x, z), t in top.items():
        for d, (dx, dz) in DIRS.items():
            lo = top.get((x + dx * look, z + dz * look))
            lo2 = top.get((x + dx * (look + 4), z + dz * (look + 4)))
            if lo is None or lo2 is None or t - lo < need or abs(lo - lo2) > 2:
                continue
            fx, fz = x + dx * look, z + dz * look
            # 앞면 폭 15가 모두 절벽이어야
            lx, lz = LEFT[d]
            if all(top.get((x + lx * u, z + lz * u), -99) - lo >= need - 2 for u in (-7, 0, 7)):
                cand.append((fx, lo + 1, fz, d))
    # 건물 둘레는 빼고 맨 바위 절벽만: 앞면 둘레(옆 ±12, 깊이 -6…14, 땅 위 0…30)에 건물 블록이 없어야
    BUILT = ('brick', 'polished', 'smooth_stone', 'chiseled', 'deepslate', '_slab', '_stairs', '_wall', 'lantern', 'candle', 'glass')
    built = {(x, z) for (x, y, z), s in b.b.items() if any(t in name_of(s) for t in BUILT)}
    def clean(c):
        fx, gy, fz, d = c
        ox, oz = DIRS[d]; lx, lz = LEFT[d]
        return not any((fx + lx * u - ox * v, fz + lz * u - oz * v) in built for u in range(-12, 13, 2) for v in range(-6, 15, 2))
    cand = [c for c in cand if clean(c)]
    b.rng.shuffle(cand)
    out = []
    for c in cand:
        if all(math.hypot(c[0] - o[0], c[2] - o[2]) > gap for o in out):
            out.append(c)
        if len(out) >= maxn:
            break
    return out


def find_edges(b, cx=20, cz=-24, need=18, gap=34, maxn=7):
    """섬 둘레(호수 쪽으로 높게 떨어지는 바깥 가장자리)를 10°마다 훑어 무덤 자리를 고른다."""
    top = {}
    for (x, y, z), s_ in b.b.items():
        if y >= 0 and name_of(s_) in ('stone', 'andesite', 'tuff', 'cobblestone', 'diorite', 'snow_block') and y > top.get((x, z), -99):
            top[(x, z)] = y
    BUILT = ('brick', 'polished', 'smooth_stone', 'chiseled', 'deepslate', '_slab', '_stairs', '_wall', 'lantern', 'candle', 'glass')
    built = {(x, z) for (x, y, z), s_ in b.b.items() if y >= top.get((x, z), 0) + 3 and any(t in name_of(s_) for t in BUILT)}   # 잔해 말고 솟은 건물만
    out = []
    for ang in range(0, 360, 5):
        a = math.radians(ang)
        d = max(DIRS, key=lambda k: DIRS[k][0] * math.cos(a) + DIRS[k][1] * math.sin(a))
        ox, oz = DIRS[d]; lx, lz = LEFT[d]
        edge = None
        for r in range(30, 230):
            x, z = int(round(cx + math.cos(a) * r)), int(round(cz + math.sin(a) * r))
            if (x, z) in top:
                edge = (x, z)
        if not edge:
            continue
        ex, ez = edge
        while (ex + ox, ez + oz) in top:                 # 축 방향으로 가장 바깥 칸까지
            ex, ez = ex + ox, ez + oz
        ok = all(top.get((ex + lx * u - ox * v, ez + lz * u - oz * v), -99) >= need
                 for u in (-5, 0, 5) for v in (2, 6, 10))
        ok = ok and not any((ex + lx * u - ox * v, ez + lz * u - oz * v) in built for u in range(-10, 11) for v in range(-4, 14))
        if ok and all(math.hypot(ex - o[0], ez - o[2]) > gap for o in out):
            out.append((ex + ox, 0, ez + oz, d))
        if len(out) >= maxn:
            break
    return out


# ---------------- 감싸기 ----------------
_orig_done = ruins3.done


def _hyrule_done(b):
    n = collapse_debris(b)
    print('  잔해', n)
    spot = open_spot(b, 0, 0, 190, need=12, step=3)
    if spot:
        great_tree(b, *spot)
        print('  고목', spot)
    return _orig_done(b)


def _mog_done(b):
    sites = find_edges(b)
    sites += [c for c in find_cliffs(b) if all(math.hypot(c[0] - o[0], c[2] - o[2]) > 30 for o in sites)]
    for (fx, gy, fz, d) in sites:
        rock_tomb(b, fx, gy - 3, fz, d)
    print('  바위 무덤', len(sites), [(s[0], s[2], s[3]) for s in sites])
    n = collapse_debris(b, snow=True)
    print('  잔해', n)
    return _orig_done(b)


# ---------------- 고딕 교회 6차(11/19 사용자 "교회 지붕 쪽 틈") ----------------
def gothic_church2(b, cx, cz, y0, rot=False, hole=True):
    """ruins7.gothic_church 와 같은 자리·크기. 바뀐 점: 지붕을 빈틈없이(경사 1.5를 기둥처럼 이어 쌓고 윗면은 계단),
    박공 삼각벽(북쪽 장미창), 창은 유리·돌 창살로 채움, 첨탑 온전. 무너짐은 동쪽 비탈 한 곳 큰 구멍 하나(서까래·잔해)."""
    from ruins7 import STONE, COLM
    from kit2 import column
    rng = b.rng
    W, L, H = 22, 52, 22
    x0, x1, z0, z1 = cx - W // 2, cx + W // 2, cz - L // 2, cz + L // 2
    PANE = ['light_blue_stained_glass_pane', 'light_blue_stained_glass_pane', 'glass_pane', 'gray_stained_glass_pane']
    for y in range(y0, y0 + H):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if not (x in (x0, x1) or z in (z0, z1)):
                    continue
                wz = (z - z0) % 8
                win = wz in (3, 4) and y0 + 5 <= y <= y0 + 15 and x in (x0, x1)
                if win:
                    if y >= y0 + 15:                       # 창머리: 다듬은 돌(반 칸 틈 없게)
                        b.set(x, y, z, 'chiseled_stone_bricks')
                    else:
                        b.set(x, y, z, 'iron_bars' if y in (y0 + 9, y0 + 10) else rng.choice(PANE))
                elif z == z1 and abs(x - cx) <= 2 and y < y0 + 8:
                    b.set(x, y, z, None)
                else:
                    b.set(x, y, z, M(b, STONE)())
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            b.set(x, y0 - 1, z, 'polished_andesite' if (x + z) % 3 else 'stone_bricks')
    for z in range(z0, z1 + 1, 8):                         # 버팀벽 + 계단 갓돌
        for side in (-1, 1):
            for k in range(1, 5):
                for y in range(y0, y0 + H - 2 - k * 3):
                    b.set(cx + side * (W // 2 + k), y, z, M(b, STONE)())
                b.set(cx + side * (W // 2 + k), y0 + H - 2 - k * 3, z, stairs('stone_brick', 'west' if side > 0 else 'east'))
    # 지붕: 처마 한 칸 + 경사 1.5. 칸마다 바로 바깥 칸 높이부터 이어 쌓아 대각선 틈 없음, 윗면은 안쪽을 보는 계단
    K = W // 2 + 1
    ys_ = [y0 + H - 1 + int(round(k * 1.5)) for k in range(K + 1)]
    hc, hz_, hr = 6, cz - 12, 5.5                          # 구멍(동쪽 비탈 한 곳)
    for k in range(K + 1):
        yt = ys_[k]
        yb = ys_[k - 1] if k else yt - 1
        for side in (-1, 1):
            x = (x0 - 1 + k) if side < 0 else (x1 + 1 - k)
            if side > 0 and x <= cx:
                continue
            for z in range(z0 - 1, z1 + 2):
                inhole = hole and side > 0 and math.hypot((k - hc) * 1.2, z - hz_) < hr + nz(b, k * 1.0, z * 1.0, 3, 41)
                if inhole:
                    if z % 3 == 0 and k < K - 1:            # 드러난 서까래
                        b.set(x, yt - 1, z, log('stripped_dark_oak_log', 'x'))
                    continue
                for y in range(yb, yt):
                    b.set(x, y, z, 'deepslate_tiles')
                if x == cx:
                    b.set(x, yt, z, 'deepslate_tiles')
                else:
                    b.set(x, yt, z, stairs('deepslate_tile', 'east' if side < 0 else 'west'))
    yr = ys_[K]
    for z in range(z0 - 1, z1 + 2):                        # 용마루 볏
        b.set(cx, yr + 1, z, 'deepslate_tile_wall' if z % 6 else 'chiseled_stone_bricks')
    for z in range(int(hz_ - hr - 2), int(hz_ + hr + 3)):  # 구멍 가장자리 깨진 기와
        for k in range(max(1, hc - 6), min(K, hc + 7)):
            x = x1 + 1 - k
            yt = ys_[k]
            if (x, yt, z) in b.b and any((x, yt, z + d) not in b.b for d in (-1, 1)) and rng.random() < 0.6:
                b.set(x, yt, z, slab('deepslate_tile'))
    for _ in range(70):                                    # 구멍 아래 본당 바닥 잔해
        a_ = rng.uniform(0, 6.28); r = rng.uniform(0, hr)
        x = int(x1 - hc + math.cos(a_) * r * 0.6); z = int(hz_ + math.sin(a_) * r)
        if x0 < x < x1 and z0 < z < z1:
            yy = y0
            while (x, yy, z) in b.b and yy < y0 + 3:
                yy += 1
            b.set(x, yy, z, rng.choice(['deepslate_tiles', 'cobbled_deepslate', slab('deepslate_tile'), 'stone_bricks', 'cracked_stone_bricks']))
    # 박공 삼각벽(남·북) + 북쪽 장미창
    for zz in (z0, z1):
        for x in range(x0, x1 + 1):
            k = min(min(x - x0, x1 - x) + 1, K)
            for y in range(y0 + H, ys_[k]):
                b.set(x, y, zz, M(b, STONE)())
    rcy = y0 + H + 5
    for x in range(cx - 4, cx + 5):
        for y in range(rcy - 4, rcy + 5):
            d = math.hypot(x - cx, y - rcy)
            if d <= 4.2:
                b.set(x, y, z0, 'stone_bricks' if d > 3.3 or x == cx or y == rcy else rng.choice(PANE[:3]))
    # 속: 기둥 두 줄·궁륭·긴 의자·제단
    for z in range(z0 + 4, z1 - 3, 6):
        for x in (cx - 5, cx + 5):
            column(b, x, z, y0, H - 1, COLM, base='chiseled_stone_bricks', cap='chiseled_stone_bricks')
    for z in range(z0 + 1, z1):
        for k in range(4):
            b.set(x0 + 1 + k, y0 + H - 2 - k, z, stairs('stone_brick', 'east', 'top'))
            b.set(x1 - 1 - k, y0 + H - 2 - k, z, stairs('stone_brick', 'west', 'top'))
    for z in range(cz - 6, z1 - 4, 2):
        for x in list(range(x0 + 2, cx - 6)) + list(range(cx + 7, x1 - 1)):
            if rng.random() < 0.85 and (x, y0, z) not in b.b:
                b.set(x, y0, z, stairs('spruce', 'south'))
    for x in range(cx - 4, cx + 5):
        for z in range(z0 + 2, z0 + 6):
            b.set(x, y0, z, 'polished_andesite')
    b.set(cx, y0 + 1, z0 + 3, 'chiseled_stone_bricks'); b.set(cx, y0 + 2, z0 + 3, st('candle', candles=4, lit=False, waterlogged=False))
    for (x, z) in ((cx - 3, z0 + 4), (cx + 3, z0 + 4)):
        b.set(x, y0 + 1, z, 'stone_brick_wall'); b.set(x, y0 + 2, z, st('candle', candles=3, lit=False, waterlogged=False))
    # 앞 종탑(11×11, 높이 46) + 온전한 첨탑(네 면 계단), 종 칸 창은 쇠창살
    tx0, tz0 = cx - 5, z1 + 1
    for y in range(y0, y0 + 46):
        for x in range(tx0, tx0 + 11):
            for z in range(tz0, tz0 + 11):
                if x in (tx0, tx0 + 10) or z in (tz0, tz0 + 10):
                    if (y - y0) % 12 in (8, 9, 10) and (x == tx0 + 5 or z == tz0 + 5):
                        b.set(x, y, z, 'iron_bars')
                        continue
                    if z == tz0 + 10 and abs(x - (tx0 + 5)) <= 1 and y < y0 + 6:
                        continue
                    b.set(x, y, z, M(b, STONE)())
    for x in range(tx0, tx0 + 11):                         # 종탑 지붕 바닥(첨탑 밑)
        for z in range(tz0, tz0 + 11):
            b.set(x, y0 + 46, z, 'stone_bricks')
    for k in range(6):
        for x in range(tx0 + k, tx0 + 11 - k):
            for z in range(tz0 + k, tz0 + 11 - k):
                if x in (tx0 + k, tx0 + 10 - k) or z in (tz0 + k, tz0 + 10 - k):
                    yb = y0 + 47 + 2 * k
                    b.set(x, yb, z, 'deepslate_tiles')
                    if x in (tx0 + k, tx0 + 10 - k) and z in (tz0 + k, tz0 + 10 - k):
                        b.set(x, yb + 1, z, 'deepslate_tiles')
                    else:
                        f = 'east' if x == tx0 + k else 'west' if x == tx0 + 10 - k else 'south' if z == tz0 + k else 'north'
                        b.set(x, yb + 1, z, stairs('deepslate_tile', f))
    for y in range(y0 + 59, y0 + 63):
        b.set(tx0 + 5, y, tz0 + 5, 'deepslate_tiles' if y < y0 + 61 else 'stone_brick_wall')
    b.set(tx0 + 5, y0 + 40, tz0 + 5, 'bell[attachment=ceiling,facing=north,powered=false]')
    for x in range(tx0 + 1, tx0 + 10):
        b.set(x, y0 + 41, tz0 + 5, 'stone_bricks')


def _wrap(fn, d):
    def g(*a, **k):
        ruins3.done = d
        old_church = ruins7.gothic_church
        ruins7.gothic_church = gothic_church2
        try:
            return fn(*a, **k)
        finally:
            ruins3.done = _orig_done
            ruins7.gothic_church = old_church
    return g


def _wrap_snow(fn, d):
    """12/01 사용자 "설원 신전·교회 퀄리티, 신전 기둥이 너무 많음": 열주 신전 → 거대 기둥 8개 성소, 고딕 교회 → 쌍탑·장미창 교회(snow2)."""
    import snow2

    def g(*a, **k):
        ruins3.done = d
        old_t, old_c = ruins7.colonnade_temple, ruins7.gothic_church
        ruins7.colonnade_temple = snow2.pillar_sanctum
        ruins7.gothic_church = snow2.cathedral
        try:
            return fn(*a, **k)
        finally:
            ruins3.done = _orig_done
            ruins7.colonnade_temple, ruins7.gothic_church = old_t, old_c
    return g


DESIGNS = [
    ('ruin5_hyrule', '평야 성터 9차(아랫마을·안뜰 불규칙·길 위 건물 없음 + 무너진 만큼 잔해·큰 고목)', _wrap(ruins9.hyrule_ruin9, _hyrule_done)),
    ('ruin5_snow_mohgwyn', '설원 모그윈 7차(거대 기둥 8개 성소·쌍탑 장미창 교회 + 절벽 바위 무덤·잔해)', _wrap_snow(ruins7.snow_mohgwyn, _mog_done)),
]
