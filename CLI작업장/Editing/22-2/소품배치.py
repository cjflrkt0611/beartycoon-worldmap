"""22-2 마을 생활 소품·오솔길 배치(세계 읽기만 → 바뀐 칸 목록 + 그림).
python -I -X utf8 소품배치.py <마을> [--그림]
  마을: 로비 | 설원
→ QA/22-2/<마을>.json ({x,y,z,전,후}), <마을>_요약.json, Editing/22-2/시안_<마을>_위.png·_눈.png

놓는 법
- 자리: 소품 바닥 칸(맨 아래 층 y=0 열 + 밭 y=-1)이 모두 자연 땅(풀·흙·눈·모래·이끼 등), 높이차 1 이하, 위 4칸 빔(풀·눈 겹은 걷음),
  건물(설치 상자 + 인공 블록이 서 있는 열) 1칸 밖, 길 칸 위 아님, 나무 줄기·잎 2칸 밖.
- 낮은 칸은 둘레 땅 블록으로 한 칸 메워 바닥을 맞춤(밭은 높이차 0만).
- 앵커(길 1–4칸 옆 또는 건물 2–6칸 밖) 가까운 자리를 고르고, 소품 앞(남쪽 면)이 가장 가까운 길을 보게 돌림.
- 소품끼리 바깥 모서리 거리 5칸 이상.
- 오솔길(설원): 문 앞 자리끼리 높이차 1 이하로 걷는 길(A*), 폭 2, 거친 흙·흙길·회백토, 위 눈 겹 걷음.
"""
import sys, json, heapq, random, collections, math
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; ROOT = WS.parent
sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/22-0')); sys.path.insert(0, str(ROOT/'review/claude/07-2_마을건축'))
import numpy as np, b94_lib as L, b31_io as io, scan151
import 건물대조 as G
import kit2, schemlib, village_props as VP

VIL = sys.argv[1]; PIC = '--그림' in sys.argv
OUT = WS/'QA/22-2'; OUT.mkdir(parents=True, exist_ok=True); HERE = Path(__file__).parent

NAT = ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'snow_block', 'sand', 'red_sand', 'moss_block', 'mud', 'stone', 'andesite', 'tuff', 'packed_mud', 'gravel_no')
PATHN = ('dirt_path', 'cobblestone', 'mossy_cobblestone', 'cobblestone_slab', 'mossy_cobblestone_slab', 'andesite_slab', 'stone_brick_slab', 'cut_red_sandstone',
         'smooth_sandstone', 'polished_basalt', 'stone_bricks', 'mossy_stone_bricks', 'cracked_stone_bricks', 'polished_andesite', 'bricks', 'mud_bricks')

CFG = {
    '로비': dict(box=(2990, 3000, 3330, 3325), wood='oak', seed=2201,
                # (소품, 개수, 앵커: path|bld)
                want=[('prop_stall', 3, 'plaza'), ('prop_bench', 5, 'path'), ('prop_goods', 3, 'bld'), ('prop_cart', 2, 'path'), ('prop_trough', 2, 'path'),
                      ('prop_laundry', 2, 'bld'), ('prop_woodpile', 2, 'bld'), ('prop_garden', 2, 'edge'), ('prop_hay', 1, 'bld')],
                plaza=(3117, 3219, 45)),
    '사막': dict(box=(5080, 2979, 5329, 3208), wood='acacia', seed=2203,
                want=[('prop_stall', 3, 'path'), ('prop_goods', 3, 'bld'), ('prop_trough', 2, 'path'), ('prop_cart', 2, 'path'), ('prop_bench', 2, 'path'), ('prop_laundry', 1, 'bld'), ('prop_firepit', 1, 'bld')]),
    '바람천막': dict(box=(4619, 1349, 4809, 1598), wood='spruce', seed=2204,
                want=[('prop_hay', 2, 'bld'), ('prop_trough', 2, 'path'), ('prop_laundry', 2, 'bld'), ('prop_firepit', 2, 'bld'), ('prop_woodpile', 1, 'bld'), ('prop_goods', 1, 'bld'), ('prop_bench', 1, 'path')]),
    '바람유목': dict(box=(5288, 1994, 5524, 2254), wood='spruce', seed=2205,
                want=[('prop_hay', 3, 'bld'), ('prop_trough', 2, 'bld'), ('prop_laundry', 1, 'bld'), ('prop_firepit', 1, 'bld'), ('prop_woodpile', 1, 'bld'), ('prop_cart', 1, 'path')]),
    '스팀': dict(box=(3072, 4969, 3358, 5221), wood='dark_oak', seed=2206,
                want=[('prop_goods', 4, 'bld'), ('prop_cart', 3, 'path'), ('prop_bench', 4, 'path'), ('prop_stall', 2, 'path'), ('prop_woodpile', 1, 'bld'), ('prop_trough', 1, 'path')]),
    '설원': dict(box=(3694, 321, 3818, 423), wood='spruce', seed=2202,
                want=[('prop_firepit', 1, 'near:3732,408,14'), ('prop_goods', 1, 'near:3760,398,10'), ('prop_bench', 1, 'near:3734,380,9'), ('prop_laundry', 1, 'near:3752,410,12')],
                trail=[(3744, 415), (3719, 414), (3770, 402), (3734, 376), (3792, 328)],
                trail_links=[(0, 1), (0, 2), (0, 3), (3, 4)]),
}
C = CFG[VIL]; rng = random.Random(C['seed'])
X0, Z0, X1, Z1 = C['box']
if '--땅' in ' '.join(sys.argv):
    import shutil, tempfile                       # 백업에 없는 리전은 지금 세계에서: 둘을 합친 임시 폴더
    _bk = Path([q for q in sys.argv if q.startswith('--땅=')][0][4:]); _tmp = Path(tempfile.mkdtemp(prefix='bt222_'))
    for rx in range((X0 - 2) // 512, (X1 + 2) // 512 + 1):
        for rz in range((Z0 - 2) // 512, (Z1 + 2) // 512 + 1):
            fn = f'r.{rx}.{rz}.mca'; shutil.copy2(_bk/fn if (_bk/fn).exists() else L.AR/fn, _tmp/fn)
    L.AR = _tmp
V, (ox, oz) = L.read_box(X0 - 2, Z0 - 2, X1 + 2, Z1 + 2); T = scan151.tables(); KEYS = list(io.REG.keys)
NM = np.array([s.split('[')[0].split(':')[-1] for s in KEYS] + [''] * (len(T['air']) - len(KEYS)))
isnat = np.isin(NM, NAT); ispath = np.isin(NM, PATHN)
issnowl = np.array([s.startswith('minecraft:snow[') for s in KEYS] + [False] * (len(T['air']) - len(KEYS)))
soft = T['air'] | T['plant'] | issnowl
tree = T['leaf'] | np.array([n.endswith(('_log', '_wood')) for n in NM])
W_, H_ = X1 - X0 + 1, Z1 - Z0 + 1
sub = V[:, Z0 - oz:Z1 - oz + 1, X0 - ox:X1 - ox + 1]
solid = ~(soft | T['fluid'] | T['leaf'])[sub]
top = (sub.shape[0] - 1 - np.argmax(solid[::-1], axis=0))          # 맨 위 단단한 칸 인덱스(y+64)
tb = np.take_along_axis(sub, top[None], 0)[0]
gy = top - 64                                                     # 땅 높이(맨 위 단단한 칸 y)
nat = isnat[tb]; pathm = ispath[tb]
# 건물 열: 설치 상자 + 땅 위 1–6칸에 인공 블록
bld = np.zeros((H_, W_), bool)
for d in G.log_entries():
    b = d.get('box')
    if not b: continue
    a0, a1 = max(min(b['x1'], b['x2']), X0), min(max(b['x1'], b['x2']), X1)
    c0, c1 = max(min(b['z1'], b['z2']), Z0), min(max(b['z1'], b['z2']), Z1)
    if a0 <= a1 and c0 <= c1: bld[c0 - Z0:c1 - Z0 + 1, a0 - X0:a1 - X0 + 1] = True
if VIL == '설원':     # 22-0 산장 다섯 채: 설계 칸(지형 재료 아닌 것)의 둘레 상자를 건물로(곰 굴 둔덕 바위 포함)
    TER = {'snow_block', 'dirt', 'stone', 'andesite', 'cobblestone', 'mossy_cobblestone', 'tuff', 'coarse_dirt', 'air'}
    SS = json.load(open(WS/'QA/22-0/산장_요약.json', encoding='utf8'))['자리']
    by = collections.defaultdict(list)
    for e in json.load(open(WS/'QA/22-0/산장2.json', encoding='utf8')):
        if e['후'].split('[')[0].split(':')[-1] in TER: continue
        nm = min(SS, key=lambda n: (SS[n][1] - e['x']) ** 2 + (SS[n][2] - e['z']) ** 2); by[nm].append((e['x'], e['z']))
    for nm, pts in by.items():
        xs = [p_[0] for p_ in pts]; zs = [p_[1] for p_ in pts]
        r = 3 if nm == '곰굴' else 1
        bld[max(min(zs) - r - Z0, 0):max(zs) + r - Z0 + 1, max(min(xs) - r - X0, 0):max(xs) + r - X0 + 1] = True
art = T['art'] & ~ispath
for d in range(1, 7):
    c = np.take_along_axis(sub, np.minimum(top + d, sub.shape[0] - 1)[None], 0)[0]
    bld |= art[c]
bld |= art[tb] & ~pathm & ~nat
treem = np.zeros((H_, W_), bool)
for d in range(0, 8):
    c = np.take_along_axis(sub, np.minimum(top + d, sub.shape[0] - 1)[None], 0)[0]
    treem |= tree[c]
water = np.zeros((H_, W_), bool)
for d in range(1, 3):
    c = np.take_along_axis(sub, np.minimum(top + d, sub.shape[0] - 1)[None], 0)[0]
    water |= T['fluid'][c]


def grow(m, r):
    o = m.copy()
    for dz in range(-r, r + 1):
        for dx in range(-r, r + 1):
            o |= np.roll(np.roll(m, dz, 0), dx, 1)
    return o


def dist(m, cap=12):
    """맨해튼 거리 근사(4방 번짐)."""
    d = np.full(m.shape, 99, np.int16); d[m] = 0; cur = m.copy()
    for k in range(1, cap + 1):
        cur = grow(cur, 1) & (d == 99); d[cur] = k; cur = d <= k
    return d


todo = {}           # (x,y,z) -> 후


def cur_state(x, y, z):
    return todo.get((x, y, z)) or KEYS[V[y + 64, z - oz, x - ox]]


# ---------------- 오솔길(설원) ----------------
trail_cells = set()
if 'trail' in C:
    blk = grow(bld, 1) | treem | water

    _VG = {}

    def vnoise(x, z, step=5):
        """-1..1 값 잡음(5칸 격자) — 길이 곧게 뻗지 않게 비용에 얼룩."""
        def h(i, j):
            if (i, j) not in _VG: _VG[(i, j)] = random.Random(i * 92821 + j * 68917 + C['seed']).uniform(-1, 1)
            return _VG[(i, j)]
        i, j = x // step, z // step; fx, fz = (x % step) / step, (z % step) / step
        fx, fz = fx * fx * (3 - 2 * fx), fz * fz * (3 - 2 * fz)
        return (h(i, j) * (1 - fx) + h(i + 1, j) * fx) * (1 - fz) + (h(i, j + 1) * (1 - fx) + h(i + 1, j + 1) * fx) * fz

    def astar(a, b):
        sa = (a[0] - X0, a[1] - Z0); sb = (b[0] - X0, b[1] - Z0)
        h = lambda p: abs(p[0] - sb[0]) + abs(p[1] - sb[1])
        g = {sa: 0}; prev = {}; pq = [(h(sa), 0, sa)]
        while pq:
            f, gc, p = heapq.heappop(pq)
            if p == sb: break
            if gc > g.get(p, 1e9): continue
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                q = (p[0] + dx, p[1] + dz)
                if not (0 <= q[0] < W_ and 0 <= q[1] < H_): continue
                if blk[q[1], q[0]] and min(abs(q[0] - sb[0]) + abs(q[1] - sb[1]), abs(q[0] - sa[0]) + abs(q[1] - sa[1])) > 4: continue
                dh = abs(int(gy[q[1], q[0]]) - int(gy[p[1], p[0]]))
                if dh > 1: continue
                n = (math.hypot(dx, dz) + 0.8 * dh + 2.4 * (1 + vnoise(q[0], q[1])) + 0.2) * (0.7 if (q[0] + X0, q[1] + Z0) in trail_cells else 1)
                ng = gc + n
                if ng < g.get(q, 1e9):
                    g[q] = ng; prev[q] = p; heapq.heappush(pq, (ng + h(q), ng, q))
        if sb not in prev: return None
        path = [sb]
        while path[-1] != sa: path.append(prev[path[-1]])
        return [(p[0] + X0, p[1] + Z0) for p in path[::-1]]
    found = []
    for i, j in C['trail_links']:
        pth = astar(C['trail'][i], C['trail'][j])
        found.append(len(pth) if pth else None)
        if not pth: continue
        for (x, z) in pth:
            for (ax, az) in ((0, 0), (1, 0), (0, 1)) if rng.random() < 0.7 else ((0, 0), (1, 0)):
                q = (x + ax, z + az)
                if not (X0 <= q[0] <= X1 and Z0 <= q[1] <= Z1): continue
                if bld[q[1] - Z0, q[0] - X0] or treem[q[1] - Z0, q[0] - X0]: continue
                if (ax or az) and int(gy[q[1] - Z0, q[0] - X0]) != int(gy[z - Z0, x - X0]): continue
                trail_cells.add(q)
    TM = {'coarse_dirt': 3, 'dirt_path': 2, 'podzol': 1, 'packed_mud': 1}
    tw = sum(TM.values())
    for (x, z) in trail_cells:
        y = int(gy[z - Z0, x - X0]); s = KEYS[V[y + 64, z - oz, x - ox]]
        if not isnat[V[y + 64, z - oz, x - ox]]: continue
        r = random.Random(x * 7919 + z * 104729).random() * tw
        for m, w in TM.items():
            r -= w
            if r < 0: break
        if random.Random(x * 31 + z * 17).random() < 0.18: continue          # 군데군데 눈 남김(밟힌 자국 느낌)
        if m == 'dirt_path' and not T['air'][V[y + 65, z - oz, x - ox]] and not issnowl[V[y + 65, z - oz, x - ox]] and not T['plant'][V[y + 65, z - oz, x - ox]]:
            m = 'coarse_dirt'
        todo[(x, y, z)] = 'minecraft:' + m
        for dy in (1, 2):
            c = V[y + dy + 64, z - oz, x - ox]
            if issnowl[c] or T['plant'][c]: todo[(x, y + dy, z)] = 'minecraft:air'
    pathm = pathm.copy()
    for (x, z) in trail_cells: pathm[z - Z0, x - X0] = True

# ---------------- 소품 ----------------
ENT = {k: (k, t, f) for k, t, f in VP.DESIGNS}


def make(key, seed):
    b = ENT[key][2](seed=seed, W=C['wood'])
    return {p: s for p, s in b.b.items()}


_pc = np.zeros(pathm.shape, np.int16)
for dz in range(-2, 3):
    for dx in range(-2, 3): _pc += np.roll(np.roll(pathm, dz, 0), dx, 1)
pathm = pathm & (_pc >= 6)
dpath = dist(pathm, 12); dbld = dist(bld, 12)
occ = np.zeros((H_, W_), bool)          # 놓인 소품 + 둘레 5
placed = []
area_ok = nat & ~bld & ~pathm & ~treem & ~water
ok_grow = grow(bld, 1) | grow(treem, 2)
area_ok &= ~ok_grow
_lo = gy.copy()
for dz in range(-4, 5):
    for dx in range(-4, 5): _lo = np.minimum(_lo, np.roll(np.roll(gy, dz, 0), dx, 1))
area_ok &= (gy - _lo) <= 4                                                      # 4칸 안에 5칸 넘게 꺼진 곳(굴·절벽 끝) 뺌 (22-2 검토 4)
_cave = np.zeros_like(area_ok)
for d in range(1, 12):
    c = np.take_along_axis(sub, np.maximum(top - d, 0)[None], 0)[0]; _cave |= np.array([KEYS[i].endswith('cave_air') if i < len(KEYS) else False for i in range(len(T['air']))])[c]
area_ok &= ~_cave                                                               # 바로 아래 굴 뺌
_ent = np.zeros_like(area_ok); _isent = np.array([any(t in n for t in ('_stairs', '_door', 'ladder', '_fence_gate')) for n in NM])
for d in range(0, 4):
    c = np.take_along_axis(sub, np.minimum(top + d, sub.shape[0] - 1)[None], 0)[0]; _ent |= _isent[c]
area_ok &= ~grow(_ent, 3)                                                       # 계단·문·사다리 3칸 안 뺌 (검토 6·7)
def _near(m, dx, dz, r=5):
    o = np.zeros_like(m)
    for k in range(1, r + 1): o |= np.roll(np.roll(m, dz * k, 0), dx * k, 1)
    return o
area_ok &= ~((_near(bld, 1, 0) & _near(bld, -1, 0)) | (_near(bld, 0, 1) & _near(bld, 0, -1)))   # 건물 사이 좁은 골목 뺌 (검토 5)
_m = np.zeros_like(area_ok); _m[10:-10, 10:-10] = True; area_ok &= (_m if 'trail' not in C else True)         # 범위 가장자리 10칸은 마을 밖으로 봄
_gm = float(np.median(gy[bld])) if bld.any() else float(np.median(gy))
area_ok &= np.abs(gy - _gm) <= 14                                               # 마을 바닥에서 너무 낮거나 높은 곳(굴·절벽 위) 뺌


def fits(cells, x, z):
    """cells: 돌린 소품 칸 {(dx,y,dz)}. 바닥 열 = y<=0 인 열. 반환 (바닥 y, 메울 칸) 또는 None."""
    cols = {(dx, dz) for (dx, y, dz) in cells}
    hs = []
    for (dx, dz) in cols:
        a, c = x + dx - X0, z + dz - Z0
        if not (0 <= a < W_ and 0 <= c < H_): return None
        if not area_ok[c, a] or occ[c, a]: return None
        hs.append(int(gy[c, a]))
    lo, hi = min(hs), max(hs)
    farm = any(y < 0 for (dx, y, dz) in cells)
    if hi - lo > (0 if farm else 1): return None
    y0 = int(hi + 1)
    for (dx, dz) in cols:                              # 위 5칸 빔
        for yy in range(y0, y0 + 5):
            c = V[yy + 64, z + dz - oz, x + dx - ox]
            if not (T['air'][c] or T['plant'][c] or issnowl[c]): return None
    return y0


def anchor_score(kind, a, c):
    if kind == 'path':
        d = dpath[c, a]; return None if not (1 <= d <= 4) or dbld[c, a] > 12 else d   # 마을 안(건물 12칸 안)만
    if kind == 'bld':
        d = dbld[c, a]; return None if not (2 <= d <= 6) else d + 0.3 * min(dpath[c, a], 8)
    if kind == 'plaza':
        px, pz, r = C['plaza']; dd = math.hypot(a + X0 - px, c + Z0 - pz)
        return None if dd > r or not (1 <= dpath[c, a] <= 3) else dd / 10 + dpath[c, a]
    if kind.startswith('near'):
        nx_, nz_, nr = map(int, kind.split(':')[1].split(','))
        dd = math.hypot(a + X0 - nx_, c + Z0 - nz_)
        return None if dd > nr or dbld[c, a] < 2 else dd / 4 + abs(dpath[c, a] - 2)
    if kind == 'edge':
        d = dbld[c, a]; return None if not (6 <= d <= 12) or dpath[c, a] > 10 else -d + dpath[c, a] * 0.5
    return None


def face_k(a, c):
    """가장 가까운 길 쪽으로 앞(남)이 보이게: 돌림 k(시계)."""
    best = None
    for k, (dx, dz) in enumerate(((0, 1), (-1, 0), (0, -1), (1, 0))):
        for r in range(1, 7):
            aa, cc = a + dx * r, c + dz * r
            if 0 <= aa < W_ and 0 <= cc < H_ and pathm[cc, aa]:
                if best is None or r < best[0]: best = (r, k)
                break
    return best[1] if best else rng.randrange(4)


cand = np.argwhere(area_ok)
cand = [(int(p[0]), int(p[1])) for p in cand]; rng.shuffle(cand)
summary = []
for key, n, kind in C['want']:
    for i in range(n):
        base = make(key, C['seed'] + i * 13 + len(placed))
        scored = []
        for (c, a) in cand:
            s = anchor_score(kind, a, c)
            if s is not None: scored.append((s + rng.random() * 1.5, a, c))
        scored.sort()
        done = False
        for s, a, c in scored[:4000]:
            k = face_k(a, c)
            if key in ('prop_bench', 'prop_stall', 'prop_garden'): k = (k + 2) % 4   # 이 셋은 설계 앞이 북쪽(-z) (22-2 검토 1·2·9)
            cells = {}
            for (x, y, z), st_ in base.items():
                rx, rz = kit2.rot_xz(x, z, k); cells[(rx, y, rz)] = kit2.rot_state(st_, k)
            x, z = int(a + X0), int(c + Z0)
            y0 = fits(cells, x, z)
            if y0 is None: continue
            cols = {(dx, dz) for (dx, y, dz) in cells}
            for (dx, dz) in cols:                       # 바닥 맞춤(낮은 칸 메움) + 위 풀·눈 걷음
                g = int(gy[z + dz - Z0, x + dx - X0])
                fillm = KEYS[V[g + 64, z + dz - oz, x + dx - ox]]
                for yy in range(g + 1, y0):
                    todo[(x + dx, yy, z + dz)] = fillm
                for yy in range(y0, y0 + 5):
                    cc = V[yy + 64, z + dz - oz, x + dx - ox]
                    if T['plant'][cc] or issnowl[cc]: todo[(x + dx, yy, z + dz)] = 'minecraft:air'
            for (dx, y, dz), st_ in cells.items():
                s2 = st_ if st_.startswith('minecraft:') else 'minecraft:' + st_
                todo[(x + dx, y0 + y, z + dz)] = s2.replace('minecraft:chain[', 'minecraft:iron_chain[')
            xs = [x + dx for (dx, dz) in cols]; zs = [z + dz for (dx, dz) in cols]
            occ[max(min(zs) - Z0 - 5, 0):max(zs) - Z0 + 6, max(min(xs) - X0 - 5, 0):max(xs) - X0 + 6] = True
            placed.append(dict(소품=key, x=x, y=int(y0), z=z, 돌림=int(k), 앵커=kind)); done = True
            break
        if not done: summary.append(dict(소품=key, 못놓음=kind))

lst = []
for (x, y, z), s in sorted(todo.items()):
    before = KEYS[V[y + 64, z - oz, x - ox]]
    if before == s or (s == 'minecraft:air' and T['air'][V[y + 64, z - oz, x - ox]]): continue
    lst.append(dict(x=int(x), y=int(y), z=int(z), 전=before, 후=s))
(shutil.rmtree(_tmp) if '--땅' in ' '.join(sys.argv) else None)
json.dump(lst, open(OUT/f'{VIL}.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump(dict(놓음=placed, 못놓음=summary, 오솔길칸=len(trail_cells), 바뀐칸=len(lst)), open(OUT/f'{VIL}_요약.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('오솔길 길이', found if 'trail' in C else '-'); print('놓음', len(placed), collections.Counter(p['소품'] for p in placed)); print('못놓음', summary); print('오솔길칸', len(trail_cells), '바뀐칸', len(lst))

if PIC:
    from PIL import Image, ImageDraw
    # 위에서: 땅 음영 + 건물 회색 + 길 + 소품 빨강
    img = np.zeros((H_, W_, 3), np.uint8)
    sh = np.clip(110 + (gy - gy.mean()) * 3, 40, 220)
    img[..., 0] = sh * 0.75; img[..., 1] = sh * 0.9; img[..., 2] = sh * 0.7
    img[bld] = (150, 150, 150); img[treem] = (40, 90, 40); img[ispath[tb]] = (190, 170, 120); img[water] = (60, 90, 200)
    for (x, z) in trail_cells: img[z - Z0, x - X0] = (150, 110, 70)
    for (x, y, z) in todo:
        if todo[(x, y, z)].split('[')[0].split(':')[-1] not in ('air',) and y >= gy[z - Z0, x - X0] + 1:
            img[z - Z0, x - X0] = (230, 40, 40)
    sc = max(2, 900 // max(W_, H_))
    im = Image.fromarray(img).resize((W_ * sc, H_ * sc), Image.NEAREST); d = ImageDraw.Draw(im)
    for p in placed:
        d.text(((p['x'] - X0) * sc + 3, (p['z'] - Z0) * sc - 10), p['소품'].replace('prop_', ''), fill=(255, 255, 255))
    im.save(HERE/f'시안_{VIL}_위.png')
    # 소품마다 둘레 잘라 등각 그림(앞 6개)
    FX = todo; tiles = []
    for p in placed[:8]:
        cx, cz, y0 = p['x'], p['z'], p['y']; R = 7
        bl = {}
        for x in range(cx - R, cx + R + 1):
            for z in range(cz - R, cz + R + 1):
                for y in range(y0 - 4, y0 + 7):
                    s = FX.get((x, y, z)) or KEYS[V[y + 64, z - oz, x - ox]]
                    if s.endswith('air') or T['air'][V[y + 64, z - oz, x - ox]] and (x, y, z) not in FX: continue
                    bl[(x - cx, y - y0 + 4, z - cz)] = s.split(':', 1)[-1]
        f = HERE/f'_t_{len(tiles)}.png'; schemlib.render(bl, str(f), p['소품'].replace('prop_', '') + f" {p['x']},{p['y']},{p['z']}", a=12)
        t = Image.open(f).convert('RGB'); tiles.append(t.crop((0, 0, t.width * 2 // 5 + 10, t.height))); f.unlink()
    if tiles:
        w = max(t.width for t in tiles); h = max(t.height for t in tiles); cols = 4
        S = Image.new('RGB', (w * cols, h * ((len(tiles) + cols - 1) // cols)), 'white')
        for i, t in enumerate(tiles): S.paste(t, ((i % cols) * w, (i // cols) * h))
        S.save(HERE/f'시안_{VIL}_눈.png')
    print('그림 저장')
