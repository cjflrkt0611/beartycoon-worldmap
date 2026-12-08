"""검토: 망루 시안 2판 독립 검사(세계 쓰기 0). 정본을 직접 읽고 plan_망루_3.json·설계.npz 를 얹어 '후' 세계를 만든 뒤 잰다.
python -I -X utf8 c1_검사.py"""
import sys, json, math, collections
from pathlib import Path
import numpy as np
from collections import deque
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/15-2/검토2/5판'))
import h_read as H
OUT = Path(__file__).parent/'3판'; SRC = OUT.parent.parent
CX, CZ = 1962, 2172
X0, Z0, X1, Z1, Y0, Y1 = 1895, 2105, 2030, 2240, 95, 190
A = H.read_crop(X0, Z0, X1, Z1, Y0, Y1)
KEYS = list(H.keys())
R = {}
def nm(s): return s.split('[')[0].replace('minecraft:', '')

# ---------- 1. plan '전' 대조 ----------
plan = json.load(open(SRC/'plan_망루_3.json', encoding='utf8'))['칸']
mis = []
for c in plan:
    cur = KEYS[A[c['y']-Y0, c['z']-Z0, c['x']-X0]]
    if cur != c['전']: mis.append((c['x'], c['y'], c['z'], c['전'], cur))
R['plan_칸'] = len(plan); R['전_불일치'] = len(mis); R['전_불일치_예'] = mis[:10]
D = np.load(SRC/'설계.npz'); POS, ST = D['pos'].tolist(), D['st'].tolist()
P = {tuple(p): s for p, s in zip(POS, ST)}
pk = {(c['x'], c['y'], c['z']): c['후'] for c in plan}
R['plan_후≠설계'] = sum(1 for k, s in pk.items() if P.get(k) != s)
# 설계에는 있는데 plan 에 없는 칸이 정말 같은지
miss = 0
for k, s in P.items():
    if k in pk: continue
    cur = KEYS[A[k[1]-Y0, k[2]-Z0, k[0]-X0]]
    if not (cur == s or (nm(cur).endswith('air') and nm(s).endswith('air'))): miss += 1
R['설계에만있고_다른칸'] = miss
# 전 블록 종류
before = collections.Counter(nm(c['전']) for c in plan)
R['전_종류'] = dict(before.most_common())
NAT = {'air', 'cave_air', 'grass_block', 'dirt', 'stone', 'andesite', 'diorite', 'granite', 'coarse_dirt', 'gravel', 'tuff', 'cobblestone', 'mossy_cobblestone', 'rooted_dirt', 'podzol', 'moss_block'}
PLANTS = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'dandelion', 'poppy', 'cornflower', 'wildflowers', 'oxeye_daisy',
          'azure_bluet', 'allium', 'lily_of_the_valley', 'sunflower', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'pink_petals', 'moss_carpet', 'rose_bush', 'peony', 'lilac'}
def isplant(n): return n in PLANTS or 'tulip' in n
touch = collections.defaultdict(list)
for c in plan:
    n = nm(c['전'])
    if n == 'dirt_path': touch['길'].append((c['x'], c['y'], c['z']))
    elif n in ('water', 'lava') or 'waterlogged=true' in c['전']: touch['물'].append((c['x'], c['y'], c['z']))
    elif 'leaves' in n or n.endswith('_log') or n.endswith('_wood'): touch['나무'].append((c['x'], c['y'], c['z'], n))
    elif n not in NAT and not isplant(n): touch['인공·기타'].append((c['x'], c['y'], c['z'], n))
# 놓는 블록 바로 밑이 길이면 길을 덮는 것
cover = []
for (x, y, z), s in P.items():
    if nm(s).endswith('air'): continue
    if Y0 <= y-1 and nm(KEYS[A[y-1-Y0, z-Z0, x-X0]]) == 'dirt_path' and (x, y-1, z) not in P: cover.append((x, y, z))
touch['길덮음'] = cover
R['건드림'] = {k: dict(칸=len(v), 예=v[:6]) for k, v in touch.items()}
# 둘레 50칸 안 길·물·나무가 있는지(참고)
near = collections.Counter()
for k in ('dirt_path', 'water'):
    ids = [i for i, s in enumerate(KEYS) if nm(s) == k]
    m = np.isin(A, ids); zz, xx = np.nonzero(m.any(0))
    if zz.size:
        d = np.hypot(xx+X0-CX, zz+Z0-CZ); near[k+'_최단거리'] = round(float(d.min()), 1)
R['둘레'] = dict(near)

# ---------- 후 세계 ----------
ALL = KEYS[:]; idx = {s: i for i, s in enumerate(ALL)}
def gid(s):
    if s not in idx: idx[s] = len(ALL); ALL.append(s)
    return idx[s]
B = A.astype(np.int32).copy()
for (x, y, z), s in P.items():
    if X0 <= x <= X1 and Z0 <= z <= Z1 and Y0 <= y <= Y1: B[y-Y0, z-Z0, x-X0] = gid(s)
N = [nm(s) for s in ALL]
def passable_n(n): return n.endswith('air') or isplant(n) or n in ('snow', 'ladder', 'vine', 'glow_lichen') or 'sapling' in n
PASS = np.array([passable_n(n) for n in N]); LAD = np.array([n == 'ladder' for n in N])
SOLID = ~PASS & ~np.array([n in ('water', 'lava') for n in N])
S = SOLID[B]; Sb = SOLID[np.concatenate([A.astype(np.int32)])] if False else None
def st(x, y, z): return ALL[B[y-Y0, z-Z0, x-X0]]

# ---------- 2. 뜬 덩어리 ----------
from scipy import ndimage as ndi
lab, n = ndi.label(S, structure=ndi.generate_binary_structure(3, 1))
ground = set(np.unique(lab[0][lab[0] > 0]).tolist())
placed_solid = [(x, y, z) for (x, y, z), s in P.items() if not passable_n(nm(s)) and nm(s) not in ('water',)]
float_cells = [(x, y, z) for (x, y, z) in placed_solid if lab[y-Y0, z-Z0, x-X0] not in ground]
# 원래 세계 칸이 새로 떠 버린 것(원래는 바닥에 닿던 덩어리)
S0 = SOLID[A.astype(np.int32)]; lab0, _ = ndi.label(S0, structure=ndi.generate_binary_structure(3, 1)); g0 = set(np.unique(lab0[0][lab0[0] > 0]).tolist())
newly = np.argwhere(S & ~np.isin(lab, list(ground)) & np.isin(lab0, list(g0)))
R['뜬칸_놓은것'] = len(float_cells); R['뜬칸_예'] = float_cells[:8]; R['원래칸_새로뜸'] = int(len(newly))
# 6이웃 단단한 칸 수(놓은 칸) — 1개뿐이면 약하게 붙음
weak = []
for (x, y, z) in placed_solid:
    c = 0
    for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        xx, yy, zz = x+d[0], y+d[1], z+d[2]
        if X0 <= xx <= X1 and Z0 <= zz <= Z1 and Y0 <= yy <= Y1 and S[yy-Y0, zz-Z0, xx-X0]: c += 1
    if c == 0: weak.append((x, y, z, '이웃0'))
    elif c == 1 and not S[y-1-Y0, z-Z0, x-X0]: weak.append((x, y, z, '옆1칸만'))
R['약하게붙음'] = dict(칸=len(weak), 예=weak[:10])
# 아래가 공기인 모래·자갈, 밑이 빈 식물
grav = []; floatplant = []
for y in range(1, B.shape[0]):
    for (z, x) in zip(*np.nonzero(np.isin(B[y], [i for i, n_ in enumerate(N) if n_ in ('sand', 'gravel', 'red_sand') or 'concrete_powder' in n_]) & PASS[B[y-1]])):
        grav.append((x+X0, y+Y0, z+Z0))
pl_ids = [i for i, n_ in enumerate(N) if isplant(n_)]
for y in range(1, B.shape[0]):
    for (z, x) in zip(*np.nonzero(np.isin(B[y], pl_ids) & ~SOLID[B[y-1]])):
        if not (np.isin(A[y, z, x], pl_ids) and not SOLID[A[y-1, z, x]]): floatplant.append((x+X0, y+Y0, z+Z0))
R['아래빈_모래자갈'] = len(grav); R['새로_밑빈식물'] = dict(칸=len(floatplant), 예=floatplant[:6])

# ---------- 외톨이 잔해(놓은 칸끼리 6이웃 덩어리, 땅 위 1칸짜리) ----------
ps = set(placed_solid)
seen = set(); comps = []
for c in ps:
    if c in seen: continue
    q = [c]; seen.add(c); comp = []
    while q:
        a = q.pop(); comp.append(a)
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            b = (a[0]+d[0], a[1]+d[1], a[2]+d[2])
            if b in ps and b not in seen: seen.add(b); q.append(b)
    comps.append(comp)
small = [c for c in comps if len(c) <= 2]
def above_ground(comp):  # 땅 위로 튀어나온(옆이 땅이 아닌) 칸 수
    k = 0
    for (x, y, z) in comp:
        side = sum(1 for d in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x+d[0], y, z+d[1]) not in ps and S[y-Y0, z+d[1]-Z0, x+d[0]-X0])
        if side < 3: k += 1
    return k
R['놓은덩어리'] = dict(수=len(comps), 크기1=sum(1 for c in comps if len(c) == 1), 크기2=sum(1 for c in comps if len(c) == 2),
                  크기1_예=[c[0] for c in comps if len(c) == 1][:12])
# 1칸 돌출: 놓은 칸 중 위가 비고, 4옆이 모두 자기보다 낮은 땅(12-13 B 검사 꼴)
def topY(x, z):
    col = S[:, z-Z0, x-X0]; return int(np.nonzero(col)[0].max())+Y0 if col.any() else Y0
bumps = []
cols_placed = {(x, z) for (x, y, z) in placed_solid}
for (x, z) in cols_placed:
    if math.hypot(x-CX, z-CZ) <= 9.3: continue
    t = topY(x, z); nb = [topY(x+a, z+b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    if all(t-v >= 1 for v in nb): bumps.append((x, t, z, t-max(nb)))
R['1칸돌출_탑밖'] = dict(열=len(bumps), 높이2이상=sum(1 for b in bumps if b[3] >= 2), 예=sorted(bumps, key=lambda b: -b[3])[:12])

# ---------- 최고 Y ----------
R['최고Y_놓은칸'] = max(y for (x, y, z), s in P.items() if not nm(s).endswith('air'))

# ---------- 3. 걷기 ----------
HALF = np.array([(n_.endswith('_slab') and 'type=bottom' in s) or (n_.endswith('_stairs') and 'half=bottom' in s) for n_, s in zip(N, ALL)])
def ok(x, y, z): return X0 < x < X1 and Z0 < z < Z1 and Y0 < y < Y1-2
def pas(x, y, z): return PASS[B[y-Y0, z-Z0, x-X0]]
def sol(x, y, z): return SOLID[B[y-Y0, z-Z0, x-X0]]
def lad(x, y, z): return LAD[B[y-Y0, z-Z0, x-X0]]
def stable(x, y, z): return sol(x, y-1, z) or lad(x, y, z)
def run(start, strict):
    prev = {start: None}; q = deque([start])
    while q:
        x, y, z = q.popleft()
        if abs(x-CX) > 30 or abs(z-CZ) > 30: continue
        nxt = []
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, c = x+dx, z+dz
            if not ok(a, y, c): continue
            if pas(a, y, c) and pas(a, y+1, c):          # 같은 높이 또는 내려감(3칸까지)
                yy = y; k = 0
                while not stable(a, yy, c) and k < 4 and pas(a, yy-1, c): yy -= 1; k += 1
                if stable(a, yy, c) and k <= 3: nxt.append((a, yy, c))
            elif pas(a, y+1, c) and pas(a, y+2, c) and sol(a, y, c):   # 1칸 오름
                half = HALF[B[y-Y0, c-Z0, a-X0]]
                if pas(x, y+2, z) or (not strict and half) or lad(x, y, z): nxt.append((a, y+1, c))
        if lad(x, y, z) and pas(x, y+1, z) and pas(x, y+2, z): nxt.append((x, y+1, z))
        if lad(x, y, z) and lad(x, y-1, z): nxt.append((x, y-1, z))
        for t in nxt:
            if t not in prev: prev[t] = (x, y, z); q.append(t)
    return prev
# 시작: 문 남쪽 12칸 땅 위
sx, sz = CX, CZ+13; sy = topY(sx, sz)+1
walk = {}
for strict in (True, False):
    pv = run((sx, sy, sz), strict)
    lv = {}
    for fl, fy in ((1, 137), (2, 146), (3, 155), (4, 164)):
        cells = [k for k in pv if k[1] == fy and abs(k[0]-CX) <= 5 and abs(k[2]-CZ) <= 5]
        lv[f'{fl}층_Y{fy}'] = len(cells)
    walk['엄격(오름마다 머리 위 3칸)' if strict else '보통(반칸 오름 점프 없이)'] = lv
    if not strict:
        # 4층까지 길 되짚기
        tgt = [k for k in pv if k[1] == 164 and abs(k[0]-CX) <= 5 and abs(k[2]-CZ) <= 5]
        if tgt:
            p = tgt[0]; path = []
            while p: path.append(p); p = pv[p]
            path = path[::-1]
            walk['4층까지_길_칸수'] = len(path)
            walk['길_요약'] = [p for i, p in enumerate(path) if i == 0 or p[1] != path[i-1][1]]
            # 문을 지나는지
            walk['문(1962,137,2178~2179)지남'] = any(p[0] in (CX-1, CX, CX+1) and p[2] in (CZ+6, CZ+7) and p[1] == 137 for p in path)
R['걷기'] = walk
# 계단·사다리 확인
chk = []
for (x, y, z), s in P.items():
    n_ = nm(s)
    if n_ == 'ladder':
        f = s.split('facing=')[1].split(',')[0].split(']')[0]
        bx, bz = {'east': (x-1, z), 'west': (x+1, z), 'south': (x, z-1), 'north': (x, z+1)}[f]
        if not sol(bx, y, bz): chk.append(('사다리뒤 빔', x, y, z, st(bx, y, bz)))
stairs_in = [(x, y, z, s) for (x, y, z), s in P.items() if nm(s).endswith('_stairs') and abs(x-CX) <= 5 and abs(z-CZ) <= 5 and 'half=bottom' in s]
for (x, y, z, s) in stairs_in:
    f = s.split('facing=')[1].split(',')[0]
    d = {'east': (1, 0), 'west': (-1, 0), 'south': (0, 1), 'north': (0, -1)}[f]
    nx_, nz_ = x+d[0], z+d[1]; bx_, bz_ = x-d[0], z-d[1]
    up = nm(st(nx_, y+1, nz_)).endswith('_stairs') or (sol(nx_, y+1, nz_) is False and sol(nx_, y, nz_))  # 오르는 쪽 다음 칸이 한 칸 위 계단
    nxt_up = nm(st(nx_, y+1, nz_)).endswith('_stairs') or sol(nx_, y, nz_)
    lo = nm(st(bx_, y-1, bz_)).endswith('_stairs') or sol(bx_, y-1, bz_)
    if not (pas(x, y+1, z) and pas(x, y+2, z)): chk.append(('계단위 머리 막힘', x, y, z, st(x, y+1, z), st(x, y+2, z)))
R['계단'] = dict(안쪽계단=len(stairs_in), 방향=collections.Counter(s.split('facing=')[1].split(',')[0] for (_, _, _, s) in stairs_in))
# 계단 줄 방향 대조: 같은 x 또는 z 줄에서 y가 커지는 쪽 = facing
lines = collections.defaultdict(list)
for (x, y, z, s) in stairs_in: lines[s.split('facing=')[1].split(',')[0]].append((x, y, z))
fdir = {}
for f, L in lines.items():
    L = sorted(L, key=lambda t: t[1])
    if len(L) >= 3:
        dx = np.sign(L[-1][0]-L[0][0]); dz = np.sign(L[-1][2]-L[0][2])
        fdir[f] = dict(칸=len(L), 오름쪽=('east' if dx > 0 else 'west' if dx < 0 else 'south' if dz > 0 else 'north'), 처음=L[0], 끝=L[-1])
R['계단줄'] = fdir
R['계단사다리문제'] = chk
# 사다리 꼭대기에서 4층 나갈 칸
lad_cells = sorted([k for k, s in P.items() if nm(s) == 'ladder'], key=lambda t: t[1])
if lad_cells:
    lx, ly, lz = lad_cells[-1]
    exits = [(lx+a, ly+1, lz+b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if sol(lx+a, ly, lz+b) and pas(lx+a, ly+1, lz+b) and pas(lx+a, ly+2, lz+b)]
    R['사다리'] = dict(칸=len(lad_cells), 아래=lad_cells[0], 위=lad_cells[-1], 꼭대기위2칸=[st(lx, ly+1, lz), st(lx, ly+2, lz)], 나갈칸=exits,
                    밑받침=st(lx, lad_cells[0][1]-1, lz))

# ---------- 4. 품질 ----------
def r_of(x, z): return math.hypot(x-CX, z-CZ)
def interior(dx, dz): return abs(dx) <= 5 and abs(dz) <= 5 and not (abs(dx) == 5 and abs(dz) == 5)
WALLN = {'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'cobblestone', 'tuff_bricks', 'chiseled_stone_bricks', 'mossy_cobblestone'}
# 벽 칸: 안이 아니고 반지름 8.7 이하, Y136↑
wall = {}
for dx in range(-9, 10):
    for dz in range(-9, 10):
        if interior(dx, dz) or math.hypot(dx, dz) > 8.7: continue
        for y in range(136, 181):
            s = st(CX+dx, y, CZ+dz)
            if SOLID[gid(s)]: wall[(CX+dx, y, CZ+dz)] = nm(s)
full = 0
for dx in range(-9, 10):
    for dz in range(-9, 10):
        r = math.hypot(dx, dz)
        if interior(dx, dz) or r > 8.7: continue
        full += (175-136+1) if r <= 7.9 else (175-157+1)
R['벽남음_비율(Y136–175, 온전=꽉찬 원통)'] = round(len([k for k in wall if k[1] <= 175]) / full, 3)
# 둘레 각도별 벽 꼭대기
crown = collections.defaultdict(int)
for (x, y, z) in wall:
    if r_of(x, z) < 6.0: continue
    a = int(((math.degrees(math.atan2(z-CZ, x-CX))+360) % 360)//10)
    # 그 열에서 136부터 이어진 꼭대기
    crown[(x, z)] = max(crown[(x, z)], y)
bins = collections.defaultdict(list)
for (x, z), y in crown.items(): bins[int(((math.degrees(math.atan2(z-CZ, x-CX))+360) % 360)//10)].append(y)
prof = [round(float(np.median(bins[b])), 1) if bins[b] else None for b in range(36)]
R['벽꼭대기_10도마다(0=동,90=남)'] = prof
low = [p is not None and p < 160 for p in prof]
segs = 0
for i in range(36):
    if low[i] and not low[i-1]: segs += 1
R['무너진곳(꼭대기<160 묶음)_수'] = segs
# 벽 속 구멍(꼭대기 아래 공기): 틈·문 빼고
holes = []
for (x, z), top in crown.items():
    for y in range(137, top):
        s = nm(st(x, y, z))
        if not SOLID[gid(st(x, y, z))]: holes.append((x, y, z))
R['벽속공기칸(틈·문 포함)'] = len(holes)
# 재질 덩어리: 벽 칸 6이웃 중 같은 재질 비율
same = tot = 0; per = collections.Counter(); perS = collections.Counter()
for (x, y, z), m in wall.items():
    if m not in WALLN: continue
    for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
        k = (x+d[0], y+d[1], z+d[2])
        if k in wall and wall[k] in WALLN:
            tot += 1; per[m] += 1
            if wall[k] == m: same += 1; perS[m] += 1
R['재질_같은이웃비율'] = round(same/tot, 3); R['재질별_같은이웃'] = {m: round(perS[m]/per[m], 2) for m in per}
R['벽재질'] = dict(collections.Counter(wall.values()).most_common())
# B21: 탑 발자국 밑 빈칸(땅까지)
gaps = []
for dx in range(-10, 11):
    for dz in range(-10, 11):
        if math.hypot(dx, dz) > 9.2: continue
        x, z = CX+dx, CZ+dz
        col = S[:, z-Z0, x-X0]
        for y in range(110, 136):
            if not col[y-Y0] and col[y-Y0+1:136-Y0+1].any() and col[:y-Y0].any(): gaps.append((x, y, z))
R['탑밑_빈칸'] = len(gaps); R['탑밑_빈칸_예'] = gaps[:6]
# 놓은 칸 밑 빈칸(잔해·비탈)
under = []
for (x, y, z) in placed_solid:
    if r_of(x, z) <= 9.3: continue
    if not sol(x, y-1, z) and not (x, y-1, z) in ps: under.append((x, y, z, st(x, y-1, z)))
R['탑밖_놓은칸_밑빈'] = dict(칸=len(under), 예=under[:8])
# 광원
lan = collections.Counter()
for (x, y, z), s in P.items():
    if nm(s) == 'lantern': lan[y] += 1; R.setdefault('랜턴', []).append((x, y, z, '밑', nm(st(x, y-1, z))))
R['랜턴_층'] = dict(lan)
# 드러난 밑동: 밑받침 테 칸(반지름 7.9–9.2)마다 바깥 이웃 땅 높이와 136 차
expo = []
for dx in range(-10, 11):
    for dz in range(-10, 11):
        r = math.hypot(dx, dz)
        if not (7.9 < r <= 9.2): continue
        x, z = CX+dx, CZ+dz
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if math.hypot(dx+a, dz+b) > 9.2:
                g = topY(x+a, z+b); expo.append((136-g, x+a, g, z+b))
expo.sort(reverse=True)
R['밑동드러남'] = dict(최대=expo[0][0], 칸3이상=sum(1 for e in expo if e[0] >= 3), 칸2=sum(1 for e in expo if e[0] == 2), 예=expo[:6])
# 비탈 바깥 끝 단차(반지름 13–17에서 이웃 높이차 2↑)
steps = []
for dx in range(-18, 19):
    for dz in range(-18, 19):
        r = math.hypot(dx, dz)
        if not (10 <= r <= 17): continue
        x, z = CX+dx, CZ+dz; t = topY(x, z)
        for a, b in ((1, 0), (0, 1)):
            t2 = topY(x+a, z+b)
            if abs(t-t2) >= 2:
                # 원래도 그랬는지
                def top0(xx, zz):
                    col = S0[:, zz-Z0, xx-X0]; return int(np.nonzero(col)[0].max())+Y0
                d0 = abs(top0(x, z)-top0(x+a, z+b))
                if abs(t-t2) > d0: steps.append((x, z, x+a, z+b, t, t2, d0))
R['탑둘레_새단차2↑'] = dict(쌍=len(steps), 예=steps[:10])
# 비탈 등고선 고리: 각도 10도마다 땅 윗면이 Y130·133 아래로 내려가는 반지름
rings = {}
for lv in (127, 130, 133):
    rad = []
    for b in range(72):
        th = math.radians(b*5)
        for rr in np.arange(9.5, 40, 0.5):
            x, z = int(round(CX+rr*math.cos(th))), int(round(CZ+rr*math.sin(th)))
            if topY(x, z) < lv: rad.append(rr); break
    rad0 = []
    for b in range(72):
        th = math.radians(b*5)
        for rr in np.arange(9.5, 40, 0.5):
            x, z = int(round(CX+rr*math.cos(th))), int(round(CZ+rr*math.sin(th)))
            col = S0[:, z-Z0, x-X0]
            if int(np.nonzero(col)[0].max())+Y0 < lv: rad0.append(rr); break
    if rad: rings[f'Y{lv}'] = dict(후_각도수=len(rad), 후_평균=round(float(np.mean(rad)), 1), 후_표준편차비=round(float(np.std(rad)/np.mean(rad)), 3),
                                   전_각도수=len(rad0), 전_평균=round(float(np.mean(rad0)), 1) if rad0 else None, 전_표준편차비=round(float(np.std(rad0)/np.mean(rad0)), 3) if rad0 else None)
R['등고선고리'] = rings
# 잔해 방향: 탑 밖 놓은 칸(r>9.3) 가중 평균 각도 vs 무너진 곳(벽 꼭대기 가장 낮은 각도)
out_cells = [(x, z) for (x, y, z) in placed_solid if r_of(x, z) > 9.3 and r_of(x, z) < 50 and nm(P[(x, y, z)]) not in ('dirt', 'grass_block', 'stone', 'andesite')]
vx = sum(math.cos(math.atan2(z-CZ, x-CX)) for x, z in out_cells); vz = sum(math.sin(math.atan2(z-CZ, x-CX)) for x, z in out_cells)
R['잔해_평균각도'] = round(math.degrees(math.atan2(vz, vx)), 1); R['잔해_칸'] = len(out_cells)
lo_b = min((p, i) for i, p in enumerate(prof) if p is not None)
R['가장낮은벽_각도'] = lo_b[1]*10+5; R['가장낮은벽_Y'] = lo_b[0]
# 잔해 놓인 땅 높이 vs 탑 밑(무너진 쪽 아래인지)
# 반블록 틈(leakcheck)
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\review\claude\07-2_마을건축')
try:
    import leakcheck as LK
    blocks = {(x, y, z): s for (x, y, z), s in P.items() if r_of(x, z) <= 9.3 and y >= 136 and not nm(s).endswith('air')}
    R['반블록틈_half_gaps'] = len(LK.half_gaps(blocks))
except Exception as e:
    R['반블록틈_half_gaps'] = f'실패 {e}'
# 꼭대기 근처 반블록 대각선만 닿음(B18)
diag = []
for (x, y, z), s in P.items():
    n_ = nm(s)
    if not (n_.endswith('_slab') or n_.endswith('_stairs')): continue
    c = sum(1 for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)) if sol(x+d[0], y+d[1], z+d[2]))
    if c == 0: diag.append((x, y, z, n_))
R['반블록_면이웃0'] = dict(칸=len(diag), 예=diag[:8])
json.dump(R, open(OUT/'검사_검토.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
np.savez_compressed(OUT/'후세계.npz', B=B, origin=np.array([X0, Y0, Z0]))
json.dump(ALL, open(OUT/'후세계_키.json', 'w', encoding='utf8'), ensure_ascii=False)
print(json.dumps(R, ensure_ascii=False, default=str, indent=0))
