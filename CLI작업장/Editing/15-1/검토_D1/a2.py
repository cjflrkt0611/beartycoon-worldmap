"""D1 다리 독립 검토 본 계산. 세계 읽기만(캐시)."""
import json, collections, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\검토_D1')
d = np.load(OUT/'cache.npz'); V, B, X0, Z0 = d['V'], d['B'], int(d['X0']), int(d['Z0'])
NM = json.load(open(OUT/'names.json', encoding='utf8')); N = [n.split('[')[0] for n in NM]
D = json.load(open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\15-0\D1다리_설계.json', encoding='utf8'))['블록']
DC = {tuple(map(int, k.split(','))) for k in D}
R = {}
def g(A, x, y, z): return A[y + 64, z - Z0, x - X0]
def n_(x, y, z, A=None): return N[g(V if A is None else A, x, y, z)]
def f_(x, y, z, A=None): return NM[g(V if A is None else A, x, y, z)]
PASS = {'air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'water', 'seagrass', 'tall_seagrass',
        'kelp', 'kelp_plant', 'dandelion', 'poppy', 'torch', 'vine', 'snow', 'bush', 'leaf_litter', 'firefly_bush', 'wildflowers', 'oxeye_daisy', 'cornflower', 'azure_bluet', 'sugar_cane', 'lily_pad'}
def passable(n): return n in PASS or n.endswith(('_flower', 'tulip', 'sapling', 'button', 'carpet', 'pressure_plate'))
def ctop(x, y, z):
    """그 칸의 충돌 윗면(블록 바닥 기준 0~1.5), 없으면 None"""
    s = f_(x, y, z); n = s.split('[')[0]
    if passable(n) or n == 'lantern': return None
    if n.endswith('_slab'): return 0.5 if 'type=bottom' in s else 1.0
    if n.endswith('_wall') or n.endswith('_fence'): return 1.5
    if n.endswith('_stairs'): return 1.0
    return 1.0
def surface(x, z, ymax=95, ymin=40):
    for y in range(ymax, ymin, -1):
        t = ctop(x, y, z)
        if t is not None: return y + t, y
    return None, None
XW, XE = 3933, 4112; PIERS = [(3997, 4001), (4035, 4039)]
# ---------------- 1 통행: 걷는 칸
walk = {}
for x in range(XW, XE + 1):
    op = any(a <= x <= b for a, b in PIERS)
    for z in range(2745 if op else 2748, (2755 if op else 2752) + 1):
        walk[(x, z)] = None
# 걷는 칸 높이: 설계 맨 위 블록 기준
dtop = collections.defaultdict(lambda: -999)
for (x, y, z) in DC: dtop[(x, z)] = max(dtop[(x, z)], y)
bad_head, deck_walls = [], []
for (x, z) in list(walk):
    y = dtop[(x, z)]; t = ctop(x, y, z)
    n = n_(x, y, z)
    if n.endswith('_wall'):                            # 발코니 옆 난간(x=a,b) → 걷는 칸 아님
        deck_walls.append((x, y, z)); del walk[(x, z)]; continue
    s = y + (t if t is not None else 0)
    walk[(x, z)] = s
    k0 = int(math.floor(s)) + (1 if s % 1 else 0)       # 반블록 위면 그 위 칸부터
    for yk in range(k0, k0 + 2):
        nb = n_(x, yk, z)
        if not passable(nb): bad_head.append((x, yk, z, nb))
R['걷는칸'] = len(walk); R['머리막힘'] = bad_head[:30]; R['머리막힘수'] = len(bad_head)
# 갑판 안 이웃 단차
steps = collections.Counter(); bigsteps = []
for (x, z), s in walk.items():
    for dx, dz in ((1, 0), (0, 1)):
        q = (x + dx, z + dz)
        if q in walk:
            dd = abs(walk[q] - s); steps[dd] += 1
            if dd > 0.5 + 1e-9: bigsteps.append(((x, z), q, s, walk[q]))
R['갑판단차분포'] = {str(k): v for k, v in sorted(steps.items())}; R['갑판1칸이상단'] = bigsteps[:30]; R['갑판1칸이상단수'] = len(bigsteps)
# 가운데 줄 높이 옆모습
prof = [(x, walk.get((x, 2750))) for x in range(XW, XE + 1)]
R['가운데줄높이'] = {str(x): s for x, s in prof if x % 6 == 0 or x in (XW, XE)}
# 양 끝 이어짐: 다리 끝 바깥 1..6칸 지면
ends = {}
for name, xs, xin in (('서', range(XW - 1, XW - 8, -1), XW), ('동', range(XE + 1, XE + 8), XE)):
    rows = {}
    for z in range(2746, 2755):
        rows[z] = [(x, surface(x, z)[0], n_(x, surface(x, z)[1], z) if surface(x, z)[1] else None) for x in xs]
    ends[name] = dict(다리끝높이={z: walk.get((xin, z)) for z in range(2748, 2753)}, 바깥=rows)
R['끝'] = ends
# ---------------- 2 난간 틈
wset = set(walk)
gaps = []
for (x, z), s in walk.items():
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        q = (x + dx, z + dz)
        if q in wset: continue
        # 이웃 칸 장벽 높이: s-0.5 .. s+1.5 범위 충돌 최고
        bar = -99; sur = None
        for y in range(int(math.floor(s)) + 2, int(math.floor(s)) - 30, -1):
            t = ctop(q[0], y, q[1])
            if t is not None:
                if sur is None: sur = y + t
                if y <= s + 1: bar = max(bar, y + t)
        sur = sur if sur is not None else -99
        if sur - s > 0.6:                              # 막힘(벽·난간)
            continue
        drop = s - sur
        diag = dx != 0 and dz != 0
        if diag:
            a, b = (x + dx, z), (x, z + dz)
            if a in wset or b in wset: continue        # 다른 걷는 칸 거쳐 옴 → 그쪽에서 잡힘
        gaps.append(dict(걷는칸=(x, z), 이웃=q, 대각=diag, 갑판=s, 이웃면=sur, 낙차=round(drop, 1)))
R['난간틈'] = gaps[:40]; R['난간틈수'] = len(gaps)
# 난간 높이(걷는 면 위 몇 칸): 1.0이면 점프로 올라섬
rail_h = collections.Counter()
for x in range(XW, XE + 1):
    for z in (2747, 2753):
        if (x, z) in wset: continue
        s = walk.get((x, 2748 if z == 2747 else 2752))
        if s is None: continue
        top = None
        for y in range(int(s) + 3, int(s) - 2, -1):
            t = ctop(x, y, z)
            if t is not None: top = y + t; break
        if top is not None: rail_h[round(top - s, 1)] += 1
R['난간높이분포'] = {str(k): v for k, v in sorted(rail_h.items())}
# 담 상태값: 이웃이 공기인데 팔(low/tall)이 뻗은 쪽
arm_bad = 0; arm_ex = []
for (x, y, z) in DC:
    s = f_(x, y, z)
    if '_wall' not in s: continue
    for side, (dx, dz) in dict(north=(0, -1), south=(0, 1), east=(1, 0), west=(-1, 0)).items():
        if f'{side}=low' in s or f'{side}=tall' in s:
            nb = n_(x + dx, y, z + dz)
            conn = nb.endswith(('_wall', 'fence_gate', 'iron_bars', 'glass_pane')) or (not passable(nb) and not nb.endswith(('_slab', '_stairs', 'lantern')))
            if not conn: arm_bad += 1; arm_ex.append((x, y, z, side, nb))
R['담팔_허공'] = arm_bad; R['담팔예'] = arm_ex[:8]
# ---------------- 3 물 샘
Dm = V != B
zone = nd.binary_dilation(Dm, iterations=3)
iswat = np.array([n == 'water' or 'waterlogged=true' in s for n, s in zip(N, NM)])
isair = np.array([n in ('air', 'cave_air') for n in N])
W = iswat[V]; A = isair[V]
side = np.zeros_like(A)
for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)): side |= np.roll(A, sh, ax)
below = np.zeros_like(A); below[1:] = A[:-1]
leak = W & (side | below) & zone
lk = sorted({(int(X0 + c), int(a - 64), int(Z0 + b)) for a, b, c in zip(*np.nonzero(leak))})
WB = iswat[B]; AB = isair[B]; sideB = np.zeros_like(AB)
for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)): sideB |= np.roll(AB, sh, ax)
belowB = np.zeros_like(AB); belowB[1:] = AB[:-1]
leakB = WB & (sideB | belowB) & zone
R['물샘_지금'] = len(lk); R['물샘_백업같은구역'] = int(leakB.sum()); R['물샘예'] = lk[:40]
# 물 표면이 흐르는 물(level≠0) 칸 — 새로 생긴 것
flow = np.array([n == 'water' and 'level=0' not in s for n, s in zip(N, NM)])
nf = flow[V] & ~flow[B] & zone
R['새흐르는물'] = int(nf.sum()); R['새흐르는물예'] = sorted({(int(X0 + c), int(a - 64), int(Z0 + b)) for a, b, c in zip(*np.nonzero(nf))})[:20]
# ---------------- 4 교각 밑·물속 공기
pier_bot = []
for (x, z) in {(x, z) for (x, y, z) in DC}:
    lo = min(y for (xx, y, zz) in DC if False) if False else None
cols = collections.defaultdict(list)
for (x, y, z) in DC: cols[(x, z)].append(y)
for (x, z), ys in cols.items():
    lo = min(ys)
    if lo <= 58:
        b = n_(x, lo - 1, z)
        if passable(b) or b in ('air', 'cave_air'): pier_bot.append((x, lo - 1, z, b))
R['교각밑빈'] = pier_bot[:20]; R['교각밑빈수'] = len(pier_bot)
# 다리 기둥 열 중 설계 밑 빈칸(둑 위 받침 포함): 설계 최저칸 아래가 공기/물 & 그 아래 땅까지 거리
hang = []
for (x, z), ys in cols.items():
    lo = min(ys)
    if lo > 58:
        b = n_(x, lo - 1, z)
        if b in ('air', 'cave_air'):
            # 아치 밑은 정상: 아치 밑면이면 위에 아치가 있음. 아치 경간 x 범위 제외
            if not (3968 <= x <= 4068): hang.append((x, lo - 1, z))
R['둑위다리밑공기'] = len(hang); R['둑위다리밑공기예'] = hang[:20]
# 물속 공기(y≤62, 강 범위)
pocket = []
for x in range(3955, 4085):
    for z in range(2700, 2790):
        for y in range(45, 63):
            if n_(x, y, z) in ('air', 'cave_air'):
                # 위나 옆에 물이 있으면 주머니
                nbw = any(n_(x + dx, y + dy, z + dz) == 'water' for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0)))
                if nbw: pocket.append((x, y, z, n_(x, y, z, B)))
R['물옆공기_y62이하'] = len(pocket); R['물옆공기예'] = pocket[:30]
# ---------------- 5 옛 다리 남은 칸
old_n = collections.Counter(); old_ex = []
for x in range(3990, 4150):
    for z in range(2525, 2556):
        for y in range(60, 80):
            n = n_(x, y, z)
            if n.startswith('dark_oak') and not n.endswith(('_log', '_leaves', '_wood')): old_n[n] += 1; old_ex.append((x, y, z, n))
R['북쪽다리남음'] = dict(old_n); R['북쪽다리남음예'] = old_ex[:10]
BR = ('stone_brick', 'mossy_stone_brick', 'cracked_stone_brick', 'chiseled_stone_brick', 'cobblestone', 'mossy_cobblestone', 'lantern', 'sandstone_slab', 'smooth_sandstone', 'cut_sandstone')
south = collections.Counter(); south_ex = []
for x in range(3860, 4200):
    for z in range(2735, 2790):
        for y in range(55, 95):
            n = n_(x, y, z)
            if n.startswith(BR) and (x, y, z) not in DC:
                south[n] += 1; south_ex.append((x, y, z, n, n_(x, y, z, B)))
R['설계밖석재'] = dict(south); R['설계밖석재예'] = south_ex[:60]
json.dump(R, open(OUT/'a2.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
for k, v in R.items():
    s = json.dumps(v, ensure_ascii=False, default=str)
    print(k, ':', s[:900])
