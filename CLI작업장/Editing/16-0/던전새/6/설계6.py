r"""16-0 던전새 6호 '뿌리 서고' 칸 설계(얽힌 지하 맵 3층). 정본 판독(판독_6.npz, 읽기만) → 던전새6_칸.json, 던전새6_장치.json, 던전새6_검사.json
python -I -X utf8 설계6.py
층(서는 높이): 입구 Y74(서쪽 뿌리 문) → 1층 Y63 · 2층 Y53 · 3층 Y43. 설계도 6호를 시계 방향 90° 돌려 남쪽 입구를 서쪽에 둠(땅이 평평한 곳이 서쪽뿐).
옛 6호 칸(../../던전6/던전6_칸.json): 새 설계가 덮지 않으면 '전'(던전 넣기 전 땅)으로 되돌림. '전'은 지금 정본 블록."""
import json, collections, hashlib, sys
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; E16 = HERE.parents[1]
d = np.load(HERE / '판독_6.npz'); VV, X0, Z0 = d['V'], int(d['X0']), int(d['Z0']); G = np.load(HERE / 'G6.npy')
KEYS = json.load(open(HERE / 'names_6.json', encoding='utf8'))
BJ = json.load(open(E16 / '던전7호/서버/보고/reports/blocks.json'))
DEF = {}
for n, b in BJ.items():
    for s in b['states']:
        if s.get('default'): DEF[n] = s.get('properties', {})
def st(name, **p):
    n = name if ':' in name else 'minecraft:' + name
    assert n in BJ, ('없는 블록', n)
    q = dict(DEF[n]); q.update({k: str(v).lower() if isinstance(v, bool) else str(v) for k, v in p.items()})
    for k, v in q.items(): assert v in BJ[n]['properties'][k], ('없는 속성', n, k, v)
    return n + ('[' + ','.join(f'{k}={v}' for k, v in sorted(q.items())) + ']' if q else '')
def now(x, y, z): return KEYS[VV[y + 64, z - Z0, x - X0]]
def gtop(x, z): return int(G[z - Z0, x - X0])
def hsh(*a): return int(hashlib.md5(repr(a).encode()).hexdigest()[:8], 16)
F1, F2, F3 = 63, 53, 43
AIR = st('cave_air')
A = {}            # 판 칸: 자리 → 구역 이름
D = {}            # 새 블록(후)
ZONE = {}         # 구역 → 층 재질
def carve(x1, x2, y1, y2, z1, z2, zone):
    for x in range(x1, x2 + 1):
        for y in range(y1, y2 + 1):
            for z in range(z1, z2 + 1): A[(x, y, z)] = zone
ROOMS = {}        # 이름 → (x1,x2,z1,z2,feet,h)
def room(name, x1, x2, z1, z2, f, h, zone):
    ROOMS[name] = (x1, x2, z1, z2, f, h); carve(x1, x2, f, f + h - 1, z1, z2, zone)
# ------------------------------------------------------------------ 1층 (Y63)
room('열람 마당', 524, 540, 2733, 2749, F1, 5, 'lib1')
room('북쪽 목록실', 526, 542, 2706, 2720, F1, 5, 'lib1')
room('남쪽 목록실', 530, 544, 2760, 2774, F1, 5, 'lib1')
room('위층 발코니', 567, 575, 2733, 2749, F1, 5, 'lib1')
carve(531, 533, F1, F1 + 3, 2721, 2732, 'cor1')                 # 마당 ↔ 북쪽 목록실
carve(535, 537, F1, F1 + 3, 2750, 2759, 'cor1')                 # 마당 ↔ 남쪽 목록실
carve(523, 524, F1, F1 + 3, 2712, 2713, 'cor1'); carve(525, 525, F1, F1 + 1, 2712, 2713, 'cor1')   # 책장 틈 뒤 미끄럼 머리
carve(523, 524, F2, F1 - 1, 2712, 2713, 'shaft')                # 미끄럼 굴(→ 잉크 공방 물)
carve(545, 576, F1, F1 + 3, 2766, 2768, 'cor1'); carve(573, 575, F1, F1 + 3, 2750, 2765, 'cor1')   # 남쪽 목록실 → 발코니
carve(541, 547, F1, F1 + 4, 2738, 2744, 'lib1')                 # 마당 동쪽 내림참(뿌리 기둥 내려다봄)
# ------------------------------------------------------------------ 입구: 뿌리 문(서쪽, 거울 z=2741) + 내림 계단
STAIR1 = []
for k in range(0, 12):                                          # x512 Y74 … x523 Y63
    x = 512 + k; f = 74 - k
    top = 79 if x <= 516 else f + 2                                # 문집 안은 지붕(Y80) 밑까지, 밖은 머리 3칸
    carve(x, x, f, top, 2740, 2742, 'gate' if x <= 516 else 'cor1')
    if k: STAIR1.append((x, f))
carve(509, 511, 74, 79, 2740, 2742, 'gate')
# ------------------------------------------------------------------ 2층 (Y53)
room('뿌리 기둥 둘레', 548, 566, 2726, 2756, F2, 15, 'atr')       # 2층 바닥에서 1층 천장까지 트임(Y53–67)
room('잉크 공방', 520, 533, 2704, 2718, F2, 5, 'ws2')
room('지도실', 520, 533, 2762, 2776, F2, 5, 'ws2')
carve(534, 549, F2, F2 + 3, 2711, 2712, 'cor2'); carve(549, 550, F2, F2 + 3, 2713, 2725, 'cor2')   # 잉크 공방 → 뿌리 기둥
carve(552, 553, F2, F2 + 3, 2757, 2766, 'cor2'); carve(534, 551, F2, F2 + 3, 2765, 2766, 'cor2')   # 뿌리 기둥 → 지도실(잠김)
carve(567, 569, F2, F2 + 3, 2725, 2728, 'cor2')                 # → 북동 서가 미로
carve(567, 569, F2, F2 + 3, 2754, 2756, 'cor2')                 # → 남동 서가 미로
# 서가 미로 둘: 칸 간격 3(길 2 + 벽 1), 8×7 칸
def maze(seed, W, H, start):
    import random
    R = random.Random(seed); seen = {start}; st_ = [start]; E = set()
    while st_:
        c = st_[-1]; nb = [(c[0] + dx, c[1] + dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= c[0] + dx < W and 0 <= c[1] + dz < H and (c[0] + dx, c[1] + dz) not in seen]
        if not nb: st_.pop(); continue
        n = R.choice(nb); E.add(frozenset((c, n))); seen.add(n); st_.append(n)
    return E
def mpath(E, a, b):
    par = {a: None}; q = [a]
    while q:
        c = q.pop(0)
        for e in E:
            if c in e:
                n = next(iter(e - {c})) if len(e) == 2 else c
                if n not in par: par[n] = c; q.append(n)
    p = [b]
    while p[-1] != a: p.append(par[p[-1]])
    return p[::-1]
MZ = {}
def build_maze(name, mx0, mz0, seed, ent, ext):
    W, H = 8, 7; E = maze(seed, W, H, ent)
    cells = lambda c: [(mx0 + 3 * c[0] + a, mz0 + 3 * c[1] + b) for a in (0, 1) for b in (0, 1)]
    for i in range(W):
        for j in range(H):
            for x, z in cells((i, j)): carve(x, x, F2, F2 + 4, z, z, 'maze')
    for e in E:
        a, b = sorted(e); xs = [p[0] for p in cells(a) + cells(b)]; zs = [p[1] for p in cells(a) + cells(b)]
        if a[0] != b[0]: carve(mx0 + 3 * a[0] + 2, mx0 + 3 * a[0] + 2, F2, F2 + 4, min(zs), min(zs) + 1, 'maze')
        else: carve(min(xs), min(xs) + 1, F2, F2 + 4, mz0 + 3 * a[1] + 2, mz0 + 3 * a[1] + 2, 'maze')
    MZ[name] = dict(E=E, x0=mx0, z0=mz0, ent=ent, ext=ext, path=mpath(E, ent, ext), cells=cells)
    return MZ[name]
M1 = build_maze('북동', 568, 2704, 61, (0, 6), (7, 0))          # x568–590, z2704–2723
M2 = build_maze('남동', 568, 2758, 26, (0, 0), (7, 0))          # x568–590, z2758–2777
carve(568, 569, F2, F2 + 3, 2724, 2724, 'cor2')                 # 북동 미로 들목
carve(568, 569, F2, F2 + 3, 2757, 2757, 'cor2')                 # 남동 미로 들목
# 북동 미로 끝 책장 문(591, z2704–2705) → 계단(x592–593) ↓ 3층 → 봉인 서고
carve(591, 591, F2, F2 + 1, 2704, 2705, 'door'); carve(592, 593, F2, F2 + 3, 2704, 2705, 'cor2')
STAIR2 = []
for k in range(1, 11):
    z = 2705 + k; f = F2 - k; carve(592, 593, f, f + 3, z, z, 'cor3'); STAIR2.append((z, f))
carve(589, 593, F3, F3 + 3, 2716, 2717, 'cor3')                  # 계단 밑 → 봉인 서고 동쪽 문
# 남동 미로 끝 책장 문(z2757, x589–590) → 계단 ↑ 1층 → 발코니 숨은 책장(x576)
carve(589, 590, F2, F2 + 1, 2757, 2757, 'door'); carve(589, 590, F2, F2 + 3, 2756, 2756, 'cor2')
STAIR3 = []
for k in range(1, 11):
    z = 2756 - k; f = F2 + k; carve(589, 590, f, f + 3, z, z, 'cor2'); STAIR3.append((z, f))
carve(577, 590, F1, F1 + 3, 2745, 2746, 'cor1'); carve(576, 576, F1, F1 + 1, 2745, 2746, 'door')
# ------------------------------------------------------------------ 3층 (Y43)
room('뿌리 밑 물웅덩이', 548, 566, 2728, 2754, F3, 5, 'cave')
room('뿌리 굴', 522, 534, 2706, 2718, F3, 5, 'cave')
room('봉인 서고', 571, 588, 2706, 2722, F3, 5, 'seal')
room('첫 책의 방', 571, 588, 2757, 2773, F3, 6, 'fin')
carve(535, 547, F3, F3 + 2, 2731, 2732, 'tun'); carve(537, 538, F3, F3 + 2, 2713, 2730, 'tun'); carve(535, 536, F3, F3 + 2, 2713, 2714, 'tun')   # 뿌리 밑 → 뿌리 굴(굽은 굴)
carve(530, 530, F3, F2 - 2, 2705, 2705, 'shaft'); carve(531, 531, 50, 50, 2705, 2705, 'shaft')   # 사다리 굴 + 레버 칸
carve(578, 580, F3, F3 + 3, 2723, 2756, 'cor3')                 # 봉인 서고 → 첫 책의 방(봉인 문 z2723)
carve(567, 567, F3, F3 + 2, 2749, 2750, 'tun'); carve(568, 569, F3, F3 + 2, 2749, 2764, 'tun'); carve(570, 570, F3, F3 + 2, 2763, 2764, 'tun')   # 수문 굴
carve(538, 570, F3, F3 + 2, 2771, 2772, 'tun'); carve(537, 538, F3, F3 + 2, 2749, 2770, 'tun')   # 첫 책의 방 → 승강 밑
carve(537, 537, F3, F1 - 1, 2747, 2747, 'lift'); carve(537, 537, F3, F3 + 1, 2748, 2748, 'lift')
# ------------------------------------------------------------------ 껍데기(판 칸의 6이웃) 재질
def gm(x, y, dz):
    h = hsh('g', x, y, dz) % 10
    return st('mossy_stone_bricks') if h < 4 else st('cracked_stone_bricks') if h < 5 else st('stone_bricks')
def solid_mat(x, y, z):
    h = hsh(x, y, z) % 100; zn = None
    for dx, dy, dz in ((0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)):
        zn = A.get((x + dx, y + dy, z + dz)) or zn
        if zn: break
    floor = (x, y + 1, z) in A; ceil = (x, y - 1, z) in A
    if zn in ('cave', 'tun', 'shaft', 'lift'):
        return st('moss_block') if floor and h < 55 else st('rooted_dirt') if h < 60 else st('mossy_cobblestone') if h < 80 else st('mud_bricks') if not floor else st('packed_mud')
    if zn in ('lib1', 'gate'):
        if floor: return st('dark_oak_planks') if h < 85 else st('stripped_dark_oak_wood', axis='y')
        if ceil: return st('dark_oak_planks') if (x + z) % 4 else st('stripped_dark_oak_log', axis='x')
        return st('bookshelf') if y <= F1 + 2 and y >= F1 and h < 92 else st('mossy_stone_bricks') if h < 45 else st('stone_bricks') if h < 85 else st('cracked_stone_bricks')
    if zn == 'maze':
        if floor: return st('spruce_planks') if h < 80 else st('moss_block')
        if ceil: return st('spruce_planks')
        return st('bookshelf')
    if zn in ('atr', 'seal', 'fin', 'ws2'):
        if floor: return st('dark_oak_planks') if zn != 'fin' else st('moss_block') if h < 50 else st('mossy_stone_bricks')
        if ceil: return st('dark_oak_planks') if zn != 'atr' else st('rooted_dirt')
        if zn == 'seal' and y <= F3 + 2: return st('bookshelf')
        return st('mossy_stone_bricks') if h < 50 else st('stone_bricks') if h < 85 else st('cracked_stone_bricks')
    return st('mossy_stone_bricks') if h < 40 else st('stone_bricks') if h < 75 else st('mossy_cobblestone') if h < 90 else st('cracked_stone_bricks')
for (x, y, z) in list(A):
    for dx, dy, dz in ((0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)):
        p = (x + dx, y + dy, z + dz)
        if p not in A and p not in D and p[0] > 508 and not (p[0] == 517 and p[1] == 73): D[p] = gm(p[0], p[1], abs(p[2] - 2741)) if p[0] <= 518 and p[1] >= 70 else solid_mat(*p)
for p in A: D[p] = AIR
# 서가 미로 벽 칸(판 칸 사이 기둥 포함)은 책장으로 채움 — 위에서 껍데기가 이미 이웃 칸만 채웠으므로 기둥 칸도 확인
for nm in ('북동', '남동'):
    m = MZ[nm]
    for x in range(m['x0'] - 1, m['x0'] + 24):
        for z in range(m['z0'] - 1, m['z0'] + 21):
            for y in range(F2, F2 + 5):
                if (x, y, z) not in A: D[(x, y, z)] = st('bookshelf') if (x - m['x0']) % 3 != 2 or (z - m['z0']) % 3 != 2 or y > F2 + 2 else st('spruce_log', axis='y')
# ------------------------------------------------------------------ 장치·꾸밈
DEV = {}; CH = []; SG = []; LEC = []; MARK = {}
def put(p, s): D[p] = s
def sign(p, facing, lines, wood='spruce'):
    put(p, st(f'{wood}_wall_sign', facing=facing)); SG.append(dict(x=p[0], y=p[1], z=p[2], 상태=D[p].replace('minecraft:', ''), 글=(lines + ['', '', '', ''])[:4]))
def chest(p, facing, key, items=None, loot=None, name=None):
    put(p, st('chest', facing=facing)); CH.append(dict(키=key, x=p[0], y=p[1], z=p[2], 상태=D[p].replace('minecraft:', ''), Items=items or [], 보물표=loot, 이름=name))
def light_ceiling(x1, x2, z1, z2, ytop, blk, step=4, off=(1, 1)):
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            if (x - x1 - off[0]) % step == 0 and (z - z1 - off[1]) % step == 0 and (x, ytop, z) in A and (x, ytop + 1, z) not in A:
                put((x, ytop + 1, z), st(blk))
# 입구 계단 블록
for x, f in STAIR1:
    for z in (2740, 2741, 2742):
        put((x, f - 1, z), st('mossy_stone_brick_stairs' if hsh(x, z) % 3 == 0 else 'stone_brick_stairs', facing='west'))
        for y in range(f - 4, f - 1):
            if (x, y, z) not in A: put((x, y, z), st('stone_bricks'))
for x in range(512, 517):
    for y in range(74 - (x - 512), 80):
        for z in (2739, 2743): put((x, y, z), st('mossy_stone_bricks') if hsh(x, y, abs(z - 2741)) % 3 == 0 else st('stone_bricks'))
# 문집(뿌리 문): x509–516, z2737–2745, 거울 z=2741. 재질은 |z-2741| 로만 고름(좌우 같음)
for x in range(509, 517):
    for y in range(74, 81):
        for z in range(2737, 2746):
            dz = abs(z - 2741); inside = (x, y, z) in A
            if inside: continue
            if y == 80 or dz >= 3 or (x == 509 and y >= 78) or (x == 516 and y >= 78):
                if y == 80: put((x, y, z), st('dark_oak_planks') if dz <= 3 else st('stone_brick_slab', type='bottom'))
                elif dz == 4 and x in (509, 516): put((x, y, z), st('stripped_dark_oak_log', axis='y'))
                else: put((x, y, z), gm(x, y, dz))
for x in range(509, 513):
    for z in range(2738, 2745): put((x, 73, z), st('mossy_stone_bricks') if hsh('f', x, abs(z - 2741)) % 2 else st('polished_andesite'))
for x in range(512, 517):
    for z in (2738, 2744):
        for y in range(73 - (x - 512), 80): put((x, y, z), gm(x, y, 3))
# 지붕 박공(Y81–82)과 뿌리 아치
for x in range(509, 517):
    for z in range(2738, 2745):
        dz = abs(z - 2741)
        if dz <= 2: put((x, 81, z), st('dark_oak_planks') if dz <= 1 else st('dark_oak_slab', type='bottom'))
        if dz == 0: put((x, 82, z), st('dark_oak_slab', type='bottom'))
put((509, 79, 2741), st('chiseled_stone_bricks'))
for dz in (-5, 5):                                               # 앞 기둥 같은 뿌리(정글나무 껍질) 둘
    for y in range(74, 80): put((508, y, 2741 + dz), st('jungle_wood', axis='y'))
    put((508, 80, 2741 + dz), st('jungle_wood', axis='z')); put((508, 80, 2741 + dz - (1 if dz > 0 else -1)), st('jungle_wood', axis='z'))
    put((508, 79, 2741 + dz - (1 if dz > 0 else -1)), st('hanging_roots'))
for dz in (-1, 0, 1): put((509, 78, 2741 + dz), st('mossy_stone_bricks') if dz else st('chiseled_stone_bricks'))
for dz in (-2, 2): put((510, 79, 2741 + dz), st('lantern', hanging=True))
for dz in (-1, 1): put((513, 79, 2741 + dz), st('lantern', hanging=True))
sign((508, 76, 2738), 'west', ['뿌리 서고', '엘프의 옛 책 창고', '맨 밑 첫 책의 방에', '증표가 있다'])
sign((508, 76, 2744), 'west', ['길잡이', '책 세 권을 모아', '봉인 서고 독서대에', '같은 색끼리 올려라'])
# 열람 마당
light_ceiling(524, 540, 2733, 2749, F1 + 4, 'lantern', 4, (0, 0))
for (x, y, z), v in list(D.items()):
    if v == st('lantern') and y == F1 + 5: D[(x, y, z)] = st('dark_oak_planks'); D[(x, y - 1, z)] = st('lantern', hanging=True)
MARK['표식'] = (532, F1 + 5, 2741); put(MARK['표식'], st('verdant_froglight'))
for x, z in ((528, 2737), (528, 2745), (532, 2737), (532, 2745)): put((x, F1, z), st('stripped_dark_oak_wood', axis='y'))
for x in range(526, 539, 3): put((x, F1, 2734), st('green_carpet'))
chest((525, F1, 2738), 'east', 'guide', items=[(13, 'GUIDE', 1)])
sign((524, F1 + 1, 2738), 'east', ['열람 마당', '북: 목록실·미끄럼', '남: 목록실·금색 접시', '동: 뿌리 계단 ↓'])
put((536, F1 - 1, 2747), st('dark_oak_planks'))
# 승강 꼭대기(마당 바닥 철 다락문) — 처음 닫힘
LIFT_TOP = (537, F1 - 1, 2747); put(LIFT_TOP, st('iron_trapdoor', half='top', facing='north'))
for y in range(F3, F1 - 1): put((537, y, 2747), AIR)
put((537, F3 - 1, 2747), st('packed_mud'))
put((537, F3, 2748), st('spruce_door', facing='north', half='lower')); put((537, F3 + 1, 2748), st('spruce_door', facing='north', half='upper'))
sign((534, F1 + 1, 2749), 'north', ['뿌리 승강(다락문)', '첫 책의 방 레버로', '열리면 물기둥이', '밑에서 올라온다'])
# 마당 동쪽 내림참·뿌리 계단(아트리움 서벽을 따라 남쪽으로 내려감)
for z in range(2738, 2745):
    for x in (548, 549): put((x, F1 - 1, z), st('dark_oak_planks')); put((x, F1 - 2, z), st('stone_bricks'))
    put((550, F1, z), st('spruce_fence', north=z > 2738, south=True))
for x in (548, 549, 550): put((x, F1, 2737), st('spruce_fence', east=x < 550, west=x > 548))
for k in range(1, 11):
    z = 2744 + k; f = F1 - k
    for x in (548, 549):
        put((x, f - 1, z), st('spruce_stairs', facing='north'))
        for y in range(F2 - 1, f - 1): put((x, y, z), st('stone_bricks'))
    if f > F2: put((550, f, z), st('spruce_fence', north=True, south=True))
sign((541, F1 + 1, 2737), 'south', ['뿌리 계단 ↓', '동쪽 난간 끝에서', '남쪽으로 내려가면', '뿌리 기둥 둘레'])
# 북쪽 목록실: 서벽 책장 틈(미끄럼)
light_ceiling(526, 542, 2706, 2720, F1 + 4, 'lantern', 4, (1, 1))
for (x, y, z), v in list(D.items()):
    if v == st('lantern') and y == F1 + 5 and 2706 <= z <= 2720: D[(x, y, z)] = st('dark_oak_planks'); D[(x, y - 1, z)] = st('lantern', hanging=True)
for x in range(529, 541, 4): put((x, F1, 2713), st('stripped_dark_oak_wood', axis='y'))
for y in range(F1, F1 + 2):
    for z in (2711, 2714): put((525, y, z), st('bookshelf'))
put((525, F1 + 2, 2712), st('bookshelf')); put((525, F1 + 2, 2713), st('bookshelf'))
sign((526, F1 + 2, 2711), 'east', ['책장 틈 뒤 미끄럼', '밑 잉크 공방으로', '떨어진다(물이라', '안 다침)'])
for z in (2712, 2713): put((523, F1 + 4, z), st('lantern', hanging=True)) if (523, F1 + 4, z) in A else None
for z in (2712, 2713):
    for x in (523, 524): put((x, F2 - 1, z), st('water'))
# 남쪽 목록실: 금색 접시(무게) 문
light_ceiling(530, 544, 2760, 2774, F1 + 4, 'lantern', 4, (1, 1))
for (x, y, z), v in list(D.items()):
    if v == st('lantern') and y == F1 + 5 and 2760 <= z <= 2774: D[(x, y, z)] = st('dark_oak_planks'); D[(x, y - 1, z)] = st('lantern', hanging=True)
PLATE = (537, F1 - 1, 2770); put(PLATE, st('light_weighted_pressure_plate')); put((537, F1 - 2, 2770), st('gold_block'))
for dx, dz in ((-1, 0), (1, 0), (0, -1), (0, 1)): put((537 + dx, F1 - 1, 2770 + dz), st('polished_andesite'))
put((537, F1, 2773), st('chiseled_stone_bricks')); put((537, F1 + 1, 2773), st('candle', candles=3, lit=True))
sign((537, F1, 2772), 'north', ['금색 접시 문', '받침 위 촛불 수만큼', '돌 추를 접시에', 'Q로 던져라'])
sign((539, F1 + 1, 2774), 'north', ['추가 많으면', '접시 칸에 들어가', '주워서 다시', '(추는 상자에)'])
chest((541, F1, 2774), 'north', 'w', items=[(s_, 'W', 1) for s_ in (10, 11, 12, 13, 14, 15)])
DOOR_S = (545, F1, 2767); put(DOOR_S, st('iron_door', facing='east', half='lower')); put((545, F1 + 1, 2767), st('iron_door', facing='east', half='upper'))
for y in (F1, F1 + 1): put((545, y, 2766), st('stone_bricks')); put((545, y, 2768), st('stone_bricks'))
for y in (F1 + 2, F1 + 3): put((545, y, 2767), st('stone_bricks'))
BTN_S = (546, F1 + 1, 2769); put((546, F1 + 1, 2769), st('stone_button', face='wall', facing='north'))
put((546, F1 + 1, 2770), st('stone_bricks'))
# 남쪽 목록실 → 발코니 굴 빛
light_ceiling(545, 576, 2766, 2768, F1 + 3, 'shroomlight', 5, (2, 1)); light_ceiling(573, 575, 2750, 2765, F1 + 3, 'shroomlight', 5, (1, 2))
light_ceiling(531, 533, 2721, 2732, F1 + 3, 'shroomlight', 5, (1, 2)); light_ceiling(535, 537, 2750, 2759, F1 + 3, 'shroomlight', 5, (1, 2))
# 발코니: 아트리움 쪽 난간, 상자(먹을 것 + 안내 책), 숨은 책장(동벽 x576)
for z in range(2733, 2750): put((567, F1, z), st('spruce_fence', north=z > 2733, south=z < 2749))
light_ceiling(567, 575, 2733, 2749, F1 + 4, 'lantern', 4, (2, 0))
for (x, y, z), v in list(D.items()):
    if v == st('lantern') and y == F1 + 5 and 567 <= x <= 575: D[(x, y, z)] = st('dark_oak_planks'); D[(x, y - 1, z)] = st('lantern', hanging=True)
chest((575, F1, 2734), 'west', 'bal', items=[(0, 'minecraft:bread', 4), (1, 'minecraft:glow_berries', 6)])
BCASE = [(576, y, z) for y in (F1, F1 + 1) for z in (2745, 2746)]
for p in BCASE: put(p, st('bookshelf'))
sign((568, F1 + 1, 2749), 'north', ['위층 발코니', '밑은 뿌리 기둥 둘레', '남쪽 굴: 목록실', '동쪽 책장은 꿈쩍 않음'])
# 아트리움(뿌리 기둥 둘레): 뿌리 기둥, 뿌리 틈, 바닥 빛
CX, CZ = 557, 2741
for y in range(F3 - 3, F1 + 5):
    r = 2 if y >= F1 + 3 or y <= F3 - 1 else 1
    for x in range(CX - r, CX + r + 1):
        for z in range(CZ - r, CZ + r + 1):
            if r == 2 and abs(x - CX) == 2 and abs(z - CZ) == 2: continue
            put((x, y, z), st('jungle_wood', axis='y'))
for y in range(F2, F1 + 3):                                      # 기둥 둘레 곁뿌리
    for x, z in ((CX - 2, CZ), (CX + 2, CZ), (CX, CZ - 2), (CX, CZ + 2)):
        if hsh('r', x, y, z) % 3 == 0: put((x, y, z), st('mangrove_roots'))
for x in range(CX - 3, CX + 4):
    for z in range(CZ - 3, CZ + 4):
        if (x, F1 + 4, z) in A and D.get((x, F1 + 5, z), '').endswith(('rooted_dirt', 'planks')) and hsh('h', x, z) % 2 == 0: put((x, F1 + 4, z), st('hanging_roots'))
HOLE = [(x, F2 - 1 - k, z) for x in range(CX - 1, CX + 2) for z in (CZ + 2, CZ + 3) for k in range(0, 5)]
for p in HOLE: put(p, AIR)
light_ceiling(548, 566, 2726, 2756, F1 + 4, 'shroomlight', 5, (2, 2))
for x in range(549, 566, 4):
    for z in range(2727, 2756, 4):
        if (x, F2, z) in A and not (CX - 3 <= x <= CX + 3 and CZ - 3 <= z <= CZ + 4) and not (548 <= x <= 550): put((x, F2 - 1, z), st('shroomlight'))
sign((551, F2 + 1, 2756), 'north', ['뿌리 기둥 둘레', '북동·남동: 서가 미로', '남: 지도실(잉크 열쇠)', '북: 잉크 공방'])
put((CX + 2, F2, CZ + 5), st('mossy_stone_bricks')); sign((CX + 2, F2, CZ + 4), 'north', ['뿌리 틈 ↓ 밑은 물', '떨어지면 서쪽 굴', '사다리로 잉크 공방', '으로 돌아온다'])
# 잉크 공방(열쇠)
light_ceiling(520, 533, 2704, 2718, F2 + 4, 'shroomlight', 4, (1, 1))
chest((521, F2, 2716), 'east', 'key', items=[(13, 'KEY', 1)])
put((522, F2, 2718), st('water_cauldron', level=3)); put((524, F2, 2718), st('crafting_table')); put((526, F2, 2718), st('water_cauldron', level=2))
for x in (528, 529): put((x, F2, 2718), st('barrel', facing='up'))
sign((527, F2 + 1, 2718), 'north', ['잉크 공방', '상자에 잉크 열쇠', '지도실 문 앞에서', '손에 들고 서라'])
TRAP = (530, F2 - 1, 2705); put(TRAP, st('iron_trapdoor', half='top', facing='south'))
for y in range(F3, F2 - 1): put((530, y, 2705), st('ladder', facing='south'))
LEVER_L = (531, 50, 2705); put(LEVER_L, st('lever', face='wall', facing='west'))
light_ceiling(534, 550, 2711, 2725, F2 + 3, 'shroomlight', 5, (2, 0))
# 지도실(잠김, 곁가지 보물)
light_ceiling(520, 533, 2762, 2776, F2 + 4, 'shroomlight', 4, (1, 1))
DOOR_M = (534, F2, 2766); put(DOOR_M, st('iron_door', facing='west', half='lower')); put((534, F2 + 1, 2766), st('iron_door', facing='west', half='upper'))
for y in (F2, F2 + 1): put((534, y, 2765), st('stone_bricks'))
for y in (F2 + 2, F2 + 3): put((534, y, 2766), st('stone_bricks'))
BTN_M = (533, F2 + 1, 2767); put(BTN_M, st('stone_button', face='wall', facing='west'))
sign((535, F2 + 1, 2767), 'east', ['지도실', '잉크 열쇠를 손에 들고', '문 앞에 서면', '열린다'])
chest((521, F2, 2770), 'east', 'map', loot='minecraft:chests/simple_dungeon')
put((524, F2, 2776), st('cartography_table')); put((526, F2, 2776), st('stripped_dark_oak_wood', axis='y'))
light_ceiling(534, 553, 2757, 2766, F2 + 3, 'shroomlight', 5, (1, 1))
# 서가 미로: 천장 빛, 북동은 바른 길 위 매달린 뿌리, 막다른 곳 책 상자
def dead_ends(m):
    deg = collections.Counter(c for e in m['E'] for c in e); return [c for c in deg if deg[c] == 1]
for nm, m in MZ.items():
    for i in range(8):
        for j in range(7):
            x, z = m['cells']((i, j))[0]
            put((x + (i + j) % 2, F2 + 5, z + (i + j) % 2), st('shroomlight'))
P1 = set(M1['path'])
for c in M1['path']:
    for x, z in M1['cells'](c):
        if D.get((x, F2 + 5, z)) != st('shroomlight') and hsh('hr', x, z) % 2 == 0: put((x, F2 + 4, z), st('hanging_roots'))
def far_dead(m, avoid, n):
    dist = {}; ent = m['ent']; par = {ent: 0}; q = [ent]
    while q:
        c = q.pop(0)
        for e in m['E']:
            if c in e:
                o = next(iter(e - {c}))
                if o not in par: par[o] = par[c] + 1; q.append(o)
    de = [c for c in dead_ends(m) if c not in avoid and c != m['ent']]
    de.sort(key=lambda c: -par[c]); out = []
    for c in de:
        if all(abs(c[0] - o[0]) + abs(c[1] - o[1]) >= 4 for o in out): out.append(c)
        if len(out) == n: break
    return out
BK1 = far_dead(M1, P1, 2)
def cell_chest(m, c, key, color, facing):
    (x, z) = m['cells'](c)[1]; chest((x, F2, z), facing, key, items=[(13, key.upper(), 1)])
    put((m['cells'](c)[2][0], F2, m['cells'](c)[2][1]), st(f'{color}_candle', candles=2, lit=True))
COL = {'r': 'red', 'b': 'blue', 'g': 'green'}
cell_chest(M1, BK1[0], 'r', 'red', 'north'); cell_chest(M1, BK1[1], 'b', 'blue', 'north')
# 북동 미로 끝: 붉은 책등 단추 → 책장 문(591, Y53–54, z2704–2705) 열림
SH1DOOR = [(591, y, z) for y in (F2, F2 + 1) for z in (2704, 2705)]
for p in SH1DOOR: put(p, st('bookshelf'))
SIGN_M1 = ['북동 서가 미로', '천장 뿌리를 따라가면', '붉은 책등 단추', '책 둘은 막다른 곳 상자']
SIGN_M2 = ['남동 서가 미로', '단추를 누를 때마다', '책장 둘이 자리를 바꾼다', '책 하나 + 발코니 길']
# 남동 미로: 갈림 책장 gK(책 쪽 길에 있음, 처음 열림) · 출구 책장 gX(z2757, 처음 닫힘)
P2 = M2['path']; BK2 = far_dead(M2, set(P2), 1)[0]; PK = mpath(M2['E'], M2['ent'], BK2)
div = max(i for i in range(min(len(P2), len(PK))) if P2[i] == PK[i]); a, b = PK[div + 1], PK[div + 2] if div + 2 < len(PK) else PK[div + 1]
ga, gb = (PK[div + 1], PK[div + 2]) if div + 2 < len(PK) else (PK[div], PK[div + 1])
def wall_between(m, a, b):
    a, b = sorted((a, b))
    if a[0] != b[0]: x = m['x0'] + 3 * a[0] + 2; z = m['z0'] + 3 * a[1]; return [(x, y, z + k) for y in (F2, F2 + 1, F2 + 2) for k in (0, 1)]
    z = m['z0'] + 3 * a[1] + 2; x = m['x0'] + 3 * a[0]; return [(x + k, y, z) for y in (F2, F2 + 1, F2 + 2) for k in (0, 1)]
GK = wall_between(M2, ga, gb)
GX = [(x, y, 2757) for x in (589, 590) for y in (F2, F2 + 1)]
for p in GX: put(p, st('bookshelf'))
cell_chest(M2, BK2, 'g', 'green', 'north')
# 단추: 미로 끝 칸(출구 앞), 갈림 너머(책 쪽), 계단 내림참(발코니 쪽에서 내려온 사람)
def wall_btn(m, c, side):
    xs = sorted({p[0] for p in m['cells'](c)}); zs = sorted({p[1] for p in m['cells'](c)})
    if side == 'S': p = (xs[0], F2 + 1, zs[1]); w = (xs[0], F2 + 1, zs[1] + 1); f = 'north'
    elif side == 'N': p = (xs[1], F2 + 1, zs[0]); w = (xs[1], F2 + 1, zs[0] - 1); f = 'south'
    elif side == 'W': p = (xs[0], F2 + 1, zs[0]); w = (xs[0] - 1, F2 + 1, zs[0]); f = 'east'
    else: p = (xs[1], F2 + 1, zs[1]); w = (xs[1] + 1, F2 + 1, zs[1]); f = 'west'
    return p, w, f
def free_side(m, c):
    for s, d_ in (('S', (0, 1)), ('W', (-1, 0)), ('E', (1, 0)), ('N', (0, -1))):
        n = (c[0] + d_[0], c[1] + d_[1])
        if frozenset((c, n)) in m['E']: continue
        p, w, f = wall_btn(m, c, s)
        if w not in A: return p, f
    return None
BTN2 = []
for c in (M2['ext'], gb, M2['ent']):
    r = free_side(M2, c)
    if r: put(r[0], st('crimson_button', face='wall', facing=r[1])); BTN2.append(r[0])
BTN2.append((589, F2 + 1, 2756)); put((589, F2 + 1, 2756), st('crimson_button', face='wall', facing='east')); put((588, F2 + 1, 2756), st('spruce_planks'))
r = free_side(M1, M1['ext']); BTN_1 = r[0]; put(BTN_1, st('mangrove_button', face='wall', facing=r[1]))
# 미로 들목 표지(들목 굴 벽)
sign((567, F2 + 1, 2724), 'east', SIGN_M1); sign((567, F2 + 1, 2757), 'east', SIGN_M2)
# 남동 미로 빛 다르게: 갈림 책장 위에 보라 초
# 계단·굴 빛
light_ceiling(567, 569, 2725, 2728, F2 + 3, 'shroomlight', 3, (1, 1)); light_ceiling(567, 569, 2754, 2756, F2 + 3, 'shroomlight', 3, (1, 1))
for z, f in STAIR2:
    for x in (592, 593):
        put((x, f - 1, z), st('stone_brick_stairs', facing='north'))
    if z % 3 == 0: put((592, f + 4, z), st('shroomlight'))
for z, f in STAIR3:
    for x in (589, 590):
        put((x, f - 1, z), st('stone_brick_stairs', facing='north'))
    if z % 3 == 0: put((589, f + 4, z), st('shroomlight'))
put((592, F2 + 4, 2704), st('shroomlight')); put((589, F2 + 4, 2756), st('shroomlight'))
light_ceiling(577, 590, 2745, 2746, F1 + 3, 'shroomlight', 4, (1, 0)); light_ceiling(590, 593, 2716, 2717, F3 + 3, 'shroomlight', 3, (0, 0))
# 3층: 뿌리 밑 물웅덩이
for x in range(CX - 5, CX + 6):
    for z in range(CZ - 4, CZ + 9):
        if (x, F3, z) in A and not (CX - 2 <= x <= CX + 2 and CZ - 2 <= z <= CZ + 2) and hsh('pool', x, z) % 7 != 0 or (CX - 1 <= x <= CX + 1 and z in (CZ + 2, CZ + 3)):
            if D.get((x, F3 - 1, z), '').endswith('jungle_wood'): continue
            put((x, F3 - 1, z), st('water')); put((x, F3 - 2, z), st('water')); put((x, F3 - 3, z), st('sea_lantern') if (x + z) % 4 == 0 else st('mud'))
light_ceiling(548, 566, 2728, 2754, F3 + 4, 'shroomlight', 5, (1, 1))
for x in range(CX - 4, CX + 5):
    for z in range(CZ - 4, CZ + 5):
        if (x, F3 + 4, z) in A and (x, F3 + 5, z) not in A and D.get((x, F3 + 5, z), AIR) != AIR and hsh('hr3', x, z) % 3 == 0: put((x, F3 + 4, z), st('hanging_roots'))
sign((548, F3 + 1, 2733), 'east', ['뿌리 밑 물웅덩이', '서쪽 굴 → 사다리로', '잉크 공방(레버)', '동쪽 수문: 봉인 뒤'])
# 굴 빛
for (x, y, z), zn in A.items():
    if zn == 'tun' and (x, y + 1, z) not in A and (x + z) % 5 == 0 and y == F3 + 2: put((x, y + 1, z), st('shroomlight'))
light_ceiling(522, 534, 2706, 2718, F3 + 4, 'shroomlight', 4, (1, 1))
sign((531, F3 + 1, 2706), 'south', ['사다리 꼭대기 레버', '→ 잉크 공방 다락문', '이 열린다', '(밑에서만)'])
# 봉인 서고: 색 독서대 셋(북벽), 봉인 문(z2723)
light_ceiling(571, 588, 2706, 2722, F3 + 4, 'shroomlight', 4, (1, 1))
for k, (c, x) in enumerate((('r', 575), ('b', 579), ('g', 583))):
    p = (x, F3, 2708); put(p, st('lectern', facing='south')); put((x, F3 - 1, 2708), st(f'{COL[c]}_wool'))
    put((x - 1, F3, 2707), st('chiseled_stone_bricks')); put((x - 1, F3 + 1, 2707), st(f'{COL[c]}_candle', candles=3, lit=True))
    put((x + 1, F3, 2707), st('chiseled_stone_bricks')); put((x + 1, F3 + 1, 2707), st(f'{COL[c]}_candle', candles=3, lit=True))
    for dz in (0, 1, 2): put((x, F3 - 1, 2709 + dz), st(f'{COL[c]}_wool'))
    LEC.append(dict(c=c, p=p))
DOOR_E = (579, F3, 2723); put(DOOR_E, st('iron_door', facing='south', half='lower')); put((579, F3 + 1, 2723), st('iron_door', facing='south', half='upper'))
for x in (578, 580):
    for y in (F3, F3 + 1, F3 + 2): put((x, y, 2723), st('stone_bricks'))
for y in (F3 + 2, F3 + 3): put((579, y, 2723), st('stone_bricks'))
for x in (578, 580): put((x, F3 + 3, 2723), st('stone_bricks'))
BTN_E = (578, F3 + 1, 2724); put(BTN_E, st('stone_button', face='wall', facing='south'))
sign((579, F3 + 2, 2722), 'north', ['봉인 서고', '책 세 권을 책 색과', '같은 색 독서대에', '오른쪽 클릭으로 올려라'])
sign((586, F3 + 1, 2722), 'north', ['붉은·푸른 책: 북동 미로', '초록 책: 남동 미로', '셋 다 맞으면 문이 열리고', '수문 물이 빠진다'])
light_ceiling(578, 580, 2724, 2756, F3 + 3, 'shroomlight', 5, (1, 2))
# 수문(뿌리 밑 → 첫 책의 방): 쇠창살 둘 사이 물
SLU_BAR = [(x, y, z) for x in (568, 569) for y in (F3, F3 + 1, F3 + 2) for z in (2753, 2760)]
SLU_W = [(x, y, z) for x in (568, 569) for y in (F3, F3 + 1, F3 + 2) for z in range(2754, 2760)]
for p in SLU_BAR: put(p, st('iron_bars', east=p[0] == 568, west=p[0] == 569))
for p in SLU_W: put(p, st('water'))
sign((569, F3 + 1, 2752), 'west', ['수문', '봉인 서고 독서대에', '책 셋이 맞으면', '물이 빠진다'])
# 첫 책의 방: 증표, 상자 둘, 승강 레버
light_ceiling(571, 588, 2757, 2773, F3 + 5, 'shroomlight', 4, (1, 1))
chest((587, F3, 2765), 'west', 'fin', items=[(11, 'minecraft:gold_ingot', 4), (13, 'minecraft:bread', 4), (15, 'minecraft:glow_berries', 8)])
chest((587, F3, 2768), 'west', 'fin2', loot='minecraft:chests/simple_dungeon')
put((579, F3, 2760), st('chiseled_stone_bricks'))
for x in range(576, 583):
    for z in range(2758, 2763):
        if (x, F3 + 5, z) in A and (x, F3 + 6, z) not in A and hsh('fr', x, z) % 3 == 0: put((x, F3 + 5, z), st('hanging_roots'))
LEVER_F = (571, F3 + 1, 2770); put(LEVER_F, st('lever', face='wall', facing='east'))
sign((571, F3 + 1, 2769), 'east', ['뿌리 승강 레버', '당기면 서쪽 굴 끝', '물기둥이 열려', '열람 마당으로 올라감'])
sign((576, F3 + 1, 2757), 'south', ['첫 책의 방', '여기 들어선 사람은', '뿌리 서고의 증표를', '받는다(한 번)'])
# 승강 굴 문 앞 표지·빛
sign((538, F3 + 1, 2749), 'south', ['뿌리 승강', '첫 책의 방 레버를', '당겼으면 문 안', '물기둥을 타라'])
light_ceiling(537, 570, 2749, 2772, F3 + 2, 'shroomlight', 5, (0, 0))
# ------------------------------------------------------------------ 장치 표(열림/닫힘)
def door_states(p, facing, hinge='left', mat='iron_door'):
    return ({p: st(mat, facing=facing, half='lower', hinge=hinge), (p[0], p[1] + 1, p[2]): st(mat, facing=facing, half='upper', hinge=hinge)},
            {p: st(mat, facing=facing, half='lower', hinge=hinge, open=True), (p[0], p[1] + 1, p[2]): st(mat, facing=facing, half='upper', hinge=hinge, open=True)})
DEV['문_목록'] = dict(zip(('닫힘', '열림'), door_states(DOOR_S, 'east')))
DEV['문_지도'] = dict(zip(('닫힘', '열림'), door_states(DOOR_M, 'west')))
DEV['문_봉인'] = dict(zip(('닫힘', '열림'), door_states(DOOR_E, 'south')))
DEV['책장_북동'] = {'닫힘': {p: st('bookshelf') for p in SH1DOOR}, '열림': {p: AIR for p in SH1DOOR}}
DEV['책장_gK'] = {'닫힘': {p: st('bookshelf') for p in GK}, '열림': {p: AIR for p in GK}}
DEV['책장_gX'] = {'닫힘': {p: st('bookshelf') for p in GX}, '열림': {p: AIR for p in GX}}
DEV['책장_발코니'] = {'닫힘': {p: st('bookshelf') for p in BCASE}, '열림': {p: AIR for p in BCASE}}
DEV['다락문'] = {'닫힘': {TRAP: st('iron_trapdoor', half='top', facing='south'), LEVER_L: st('lever', face='wall', facing='west')},
               '열림': {TRAP: st('iron_trapdoor', half='top', facing='south', open=True), LEVER_L: st('lever', face='wall', facing='west', powered=True)}}
LCOL = [(537, y, 2747) for y in range(F3, F1 - 1)]
DEV['승강'] = {'닫힘': {**{p: AIR for p in LCOL}, LIFT_TOP: st('iron_trapdoor', half='top', facing='north'), (537, F3 - 1, 2747): st('packed_mud'), LEVER_F: st('lever', face='wall', facing='east')},
              '열림': {**{p: st('bubble_column', drag=False) for p in LCOL}, LIFT_TOP: st('iron_trapdoor', half='top', facing='north', open=True, waterlogged=True), (537, F3 - 1, 2747): st('soul_sand'), LEVER_F: st('lever', face='wall', facing='east', powered=True)}}
DEV['수문'] = {'닫힘': {**{p: D[p] for p in SLU_BAR}, **{p: st('water') for p in SLU_W}}, '열림': {p: AIR for p in SLU_BAR + SLU_W}}
INIT_OPEN = {'책장_gK'}
for k, v in DEV.items():
    for p, s in v['열림' if k in INIT_OPEN else '닫힘'].items(): D[p] = s
# 증표 방·구역
ZONES = dict(던전=[(509, 40, 2702, 597, 72, 2780)], 계단=[(509, 73, 2738, 516, 80, 2744)], 끝방=[(571, F3, 2757, 588, F3 + 5, 2773)],
             잉크문=[(535, F2, 2765, 536, F2 + 1, 2766)], 접시=[PLATE])
