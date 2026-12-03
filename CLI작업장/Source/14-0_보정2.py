"""14-0 보정 2(독립 검토 review/claude/14-0_로비조경_검토.md 의 A·B·C):
 A) 길 위 머리 공간: 길 칸 표면 위 1–3칸의 잎·울타리 → 공기(새 나무 낮은 가지)
 B) 길 단차: 이웃 길 칸 표면 차(아래 반블록 +0.5) > 1.25 → 낮은 칸에 반블록(필요하면 블록+반블록)
 C) 끊긴 길: 길 조각(8연결)끼리 6칸 안이면 건물 상자를 피한 최단 칸 줄(폭 3)로 이어 칠함(흙길·자갈·거친 흙, 풀 틈 25%), 높이는 그 자리 땅
길 배열(Editing/14-0/길.npz ROAD)도 이은 칸을 더해 저장. 실행: python -I CLI작업장/Source/14-0_보정2.py [plan|write]"""
import sys, subprocess, collections, heapq
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
P = WS/'Editing/14-0/길.npz'; R = dict(np.load(P)); RX0, RZ0 = [int(v) for v in R['origin']]
ROAD, RH, G, BOXM = R['ROAD'].copy(), R['RH'], R['G'], R['BOXM']
SZ, SX = ROAD.shape
st = collections.Counter()
# ---------------------------------------------------------------- C 설계: 조각 잇기
lab, n = nd.label(ROAD, np.ones((3, 3)))
blocked = BOXM | R["wet"] | R["farm"]
NEW = np.zeros_like(ROAD)
cells = {i: np.argwhere(lab == i) for i in range(1, n+1)}
pairs = []
for a in range(1, n+1):
    for b in range(a+1, n+1):
        A_, B_ = cells[a], cells[b]
        # 가까운 점 찾기(표본)
        sa = A_[::max(1, len(A_)//400)]; sb = B_[::max(1, len(B_)//400)]
        d = np.hypot(sa[:, None, 0] - sb[None, :, 0], sa[:, None, 1] - sb[None, :, 1])
        k = np.unravel_index(np.argmin(d), d.shape)
        if d[k] <= 12: pairs.append((a, b, tuple(sa[k[0]]), tuple(sb[k[1]]), float(d[k])))
for a, b, p, q, dd in pairs:
    # 작은 창에서 막힌 칸 피한 최단 경로(8방)
    z0, z1 = max(min(p[0], q[0]) - 12, 0), min(max(p[0], q[0]) + 13, SZ); x0, x1 = max(min(p[1], q[1]) - 12, 0), min(max(p[1], q[1]) + 13, SX)
    blk = blocked[z0:z1, x0:x1] & ~ROAD[z0:z1, x0:x1]
    start, goal = (p[0]-z0, p[1]-x0), (q[0]-z0, q[1]-x0)
    dist = {start: 0}; prev = {}; h = [(0, start)]
    while h:
        c, u = heapq.heappop(h)
        if u == goal: break
        if c > dist[u]: continue
        for dz in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if not dz and not dx: continue
                v = (u[0]+dz, u[1]+dx)
                if not (0 <= v[0] < z1-z0 and 0 <= v[1] < x1-x0) or blk[v]: continue
                c2 = c + (1.414 if dz and dx else 1.0) + 3 * abs(int(G[v[0]+z0, v[1]+x0]) - int(G[u[0]+z0, u[1]+x0]))
                if c2 < dist.get(v, 1e9): dist[v] = c2; prev[v] = u; heapq.heappush(h, (c2, v))
    if goal not in dist: st['이음_실패'] += 1; continue
    path = [goal]
    while path[-1] != start: path.append(prev[path[-1]])
    m = np.zeros((SZ, SX), bool)
    for (i, j) in path: m[i+z0, j+x0] = True
    m = nd.binary_dilation(m, iterations=1) & ~blocked
    NEW |= m & ~ROAD; st['이은곳'] += 1
st['이은칸'] = int(NEW.sum())
lab2, n2 = nd.label(ROAD | NEW, np.ones((3, 3))); st['길조각_전'] = int(n); st['길조각_후'] = int(n2)
# ---------------------------------------------------------------- 적용(타일)
rng = np.random.default_rng(1405)
gapr = rng.random((SZ, SX))
SLAB = lambda: io.REG.get('cobblestone_slab', type='bottom', waterlogged='false')
ALLR = ROAD | NEW
for tz in range(RZ0, RZ0+SZ, 512):
    for tx in range(RX0, RX0+SX, 512):
        x1, z1 = min(tx+511, RX0+SX-1), min(tz+511, RZ0+SZ-1)
        V, (X0, Z0) = L.read_box(tx, tz, x1, z1); V0 = V.copy()
        N = io.REG.names
        zi, xi = Z0 - RZ0, X0 - RX0; hh, ww = min(V.shape[1], SZ-zi), min(V.shape[2], SX-xi)
        road = np.zeros(V.shape[1:], bool); road[:hh, :ww] = ALLR[zi:zi+hh, xi:xi+ww]
        new = np.zeros(V.shape[1:], bool); new[:hh, :ww] = NEW[zi:zi+hh, xi:xi+ww]
        rh = np.zeros(V.shape[1:], np.int32); rh[:hh, :ww] = np.where(NEW, G, RH)[zi:zi+hh, xi:xi+ww]
        hard = np.array([not (n in ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'bush', 'leaf_litter', 'wildflowers', 'dandelion', 'poppy', 'water')
                              or n.endswith(('_leaves', 'tulip', '_fence')) or (n.endswith(('_log', '_wood')))) for n in N])
        def surf(z, x):
            """표면 높이(반블록 +0.5): 설계 높이+3 이하의 가장 높은 단단한 칸"""
            col = V[:, z, x]; top = int(rh[z, x]) + 64 + 3
            for y in range(top, top - 10, -1):
                if hard[col[y]] or N[col[y]].endswith('_slab'):
                    nm = N[col[y]]; p_ = io.REG.props[col[y]]
                    return y + (0.5 if nm.endswith('_slab') and p_.get('type') == 'bottom' else 1.0), y
            return None, None
        # C 칠하기
        zs, xs = np.nonzero(new)
        for z, x in zip(zs.tolist(), xs.tolist()):
            col = V[:, z, x]; s, y = surf(z, x)
            if y is None: continue
            r_ = gapr[z + zi, x + xi]
            col[y] = io.REG.get('grass_block', snowy='false') if r_ < 0.25 else io.REG.get(['dirt_path', 'dirt_path', 'gravel', 'coarse_dirt'][int(r_ * 4) % 4])
            for k in range(1, 4):
                if N[col[y+k]] in ('short_grass', 'tall_grass', 'fern', 'bush', 'dandelion', 'poppy', 'wildflowers'): col[y+k] = io.AIR
            V[:, z, x] = col; st['C_칠한칸'] += 1
        # A 머리 공간
        zs, xs = np.nonzero(road)
        for z, x in zip(zs.tolist(), xs.tolist()):
            s, y = surf(z, x)
            if y is None: continue
            for k in range(1, 4):
                nm = N[V[y+k, z, x]]
                if nm.endswith(('_leaves', '_fence')): V[y+k, z, x] = io.AIR; st['A_머리공간_걷은칸'] += 1
        # B 단차
        S_ = {}
        for z, x in zip(zs.tolist(), xs.tolist()): S_[(z, x)] = surf(z, x)
        for (z, x), (s, y) in S_.items():
            if s is None: continue
            for dz, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                o = S_.get((z+dz, x+dx))
                if not o or o[0] is None: continue
                if o[0] - s > 1.25:                           # 이 칸이 낮음
                    col = V[:, z, x]
                    if s % 1 == 0:                            # 꽉 찬 윗면 → 반블록 하나
                        col[y+1] = SLAB(); s2 = s + 0.5
                    else:                                     # 이미 반블록 → 블록 + 반블록
                        col[y] = io.REG.get('cobblestone'); col[y+1] = SLAB(); s2 = s + 1.0
                    V[:, z, x] = col; S_[(z, x)] = (s2, y + 1); st['B_단차_고친칸'] += 1; break
        if MODE == 'write' and (V != V0).any(): L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
        st['바뀐칸'] += int((V != V0).sum())
if MODE == 'write':
    R['ROAD'] = ALLR; np.savez_compressed(P, **R)
print(dict(st), MODE)
