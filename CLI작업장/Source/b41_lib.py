"""04-1B 공용 도구: 결정적 노이즈, 작업 상자(백업에서 읽고 메모리에서 고침), 빛 BFS, 걷기 그래프, 모양 검사.
상자 배열 V[y, z, x] = 전역 블록 상태 번호(b31_io.REG). 월드 쓰기는 하지 않는다(쓰기는 04-1B_적용.py 한 곳)."""
import sys, math, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_vol import load_box, BK41, REGION, B3REG, B3OFF, ALLOW41, names_arr
from b31_io import REG, AIR

def S(n, **p): return REG.get(n, **p)
for _n in ('stone', 'andesite', 'tuff', 'cobblestone', 'mossy_cobblestone', 'gravel', 'coarse_dirt', 'dirt', 'moss_block', 'calcite', 'blackstone', 'smooth_basalt',
           'soul_sand', 'shroomlight', 'sea_lantern', 'amethyst_block', 'spruce_planks', 'clay', 'dripstone_block', 'cobbled_deepslate', 'deepslate', 'cave_air'):
    S(_n)

# ---------------------------------------------------------------- 노이즈 (월드 좌표 결정적, 격자 해시 + 3차 보간)
def _hash(i, j, k, seed):
    h = (i.astype(np.int64)*73856093) ^ (j.astype(np.int64)*19349663) ^ (k.astype(np.int64)*83492791) ^ (seed*2654435761)
    h &= 0xffffffff
    h ^= (h >> 13); h = (h*1274126177) & 0xffffffff; h ^= (h >> 16)
    return (h/4294967295.0)*2-1

def noise3(X, Y, Z, scale, seed, sy=None):
    """X,Y,Z: 1차원 좌표 배열(각 축) → (len(Y), len(Z), len(X)) 값 -1..1. sy: Y 방향 크기(없으면 scale)"""
    sy = sy or scale
    X = np.asarray(X, float); Y = np.asarray(Y, float); Z = np.asarray(Z, float)
    gx0, gx1 = int(np.floor(X.min()/scale))-2, int(np.floor(X.max()/scale))+3
    gy0, gy1 = int(np.floor(Y.min()/sy))-2, int(np.floor(Y.max()/sy))+3
    gz0, gz1 = int(np.floor(Z.min()/scale))-2, int(np.floor(Z.max()/scale))+3
    I, J, K = np.meshgrid(np.arange(gy0, gy1), np.arange(gz0, gz1), np.arange(gx0, gx1), indexing='ij')
    lat = _hash(K, I, J, seed)
    cy = (Y/sy-gy0)[:, None, None]; cz = (Z/scale-gz0)[None, :, None]; cx = (X/scale-gx0)[None, None, :]
    cy, cz, cx = np.broadcast_arrays(cy, cz, cx)
    v = nd.map_coordinates(lat, [cy.ravel(), cz.ravel(), cx.ravel()], order=3, mode='nearest')
    return v.reshape(cy.shape)

def noise2(X, Z, scale, seed):
    return noise3(X, [0.0], Z, scale, seed)[0]

def fbm3(X, Y, Z, scales, amps, seed, ystretch=1.0):
    v = 0
    for i, (s, a) in enumerate(zip(scales, amps)):
        v = v+a*noise3(X, Y, Z, s, seed+97*i, sy=s*ystretch)
    return v

# ---------------------------------------------------------------- 작업 상자
class Box:
    def __init__(self, name, x0, z0, x1, z1, y0, y1, src=BK41):
        self.name = name; self.x0, self.z0, self.x1, self.z1, self.y0, self.y1 = x0, z0, x1, z1, y0, y1
        self.V = load_box(x0, z0, x1, z1, y0, y1, src=src)
        self.V0 = self.V.copy()
        self.ny, self.nz, self.nx = self.V.shape
        self.X = np.arange(x0, x1); self.Z = np.arange(z0, z1); self.Y = np.arange(y0, y1)
        self.tag = np.zeros(self.V.shape, np.uint8)     # 쓰임 표시(그림·검사용): 1 동굴공기 2 웅덩이 3 폭포 4 기포 5 길 6 받침 7 사다리·덩굴 8 빛 9 복구 10 다리 11 문 12 운석
        self.lock = np.zeros(self.V.shape, bool)        # 나중 단계가 바꾸면 안 되는 칸(기포 기둥 둘레·물 둘레 등)
    def ix(self, x, y, z): return int(y)-self.y0, int(z)-self.z0, int(x)-self.x0
    def inside(self, x, y, z):
        return self.x0 <= x < self.x1 and self.z0 <= z < self.z1 and self.y0 <= y < self.y1
    def grids(self):
        return np.meshgrid(self.Y, self.Z, self.X, indexing='ij')
    def get(self, x, y, z):
        return self.V[int(y)-self.y0, int(z)-self.z0, int(x)-self.x0]
    def put(self, x, y, z, s, tag=None, force=False):
        iy, iz, ix = int(y)-self.y0, int(z)-self.z0, int(x)-self.x0
        if not (0 <= iy < self.ny and 0 <= iz < self.nz and 0 <= ix < self.nx): return False
        if self.lock[iy, iz, ix] and not force: return False
        self.V[iy, iz, ix] = s
        if tag is not None: self.tag[iy, iz, ix] = tag
        return True
    def edits(self):
        d = self.V != self.V0
        yy, zz, xx = np.nonzero(d)
        return np.stack([xx+self.x0, yy+self.y0, zz+self.z0, self.V[d]], 1).astype(np.int32), self.V0[d].astype(np.int32)

def save_edits(box, path, extra=None):
    """편집 목록 저장: e = (x,y,z,새 상태 번호), old = 백업 상태 번호, keys = 상태 이름표(번호 → 이름). tag 도 함께."""
    e, old = box.edits()
    d = box.V != box.V0
    np.savez_compressed(path, e=e, old=old, tag=box.tag[d], keys=np.array(REG.keys, dtype=object), box=np.array([box.x0, box.z0, box.x1, box.z1, box.y0, box.y1]),
                        **(extra or {}))
    return len(e)

def load_edits(path):
    Z = np.load(path, allow_pickle=True)
    keys = list(Z['keys'])
    def st(k):
        if '[' not in k: return REG.get(k)
        n, rest = k.split('[', 1)
        return REG.get(n, **dict(kv.split('=') for kv in rest[:-1].split(',')))
    mp = np.array([st(k) for k in keys], np.int32)
    e = Z['e'].copy(); e[:, 3] = mp[e[:, 3]]
    old = mp[Z['old']]
    return e, old, Z

# ---------------------------------------------------------------- 블록 성질
_P = {}
def props():
    n = len(REG.names)
    if _P.get('n') == n: return _P
    nm = REG.names; ks = REG.keys
    air = np.array([a in ('air', 'cave_air', 'void_air') for a in nm])
    water = np.array([a in ('water', 'bubble_column') or 'waterlogged=true' in k for a, k in zip(nm, ks)])
    src = np.array([(a == 'water' and 'level=0' in k) or a == 'bubble_column' for a, k in zip(nm, ks)])
    climb = np.array([a in ('ladder', 'vine', 'cave_vines', 'cave_vines_plant', 'scaffolding') for a in nm])
    soft = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'snow', 'glow_lichen', 'moss_carpet', 'vine', 'ladder', 'cave_vines', 'cave_vines_plant',
            'hanging_roots', 'spore_blossom', 'brown_mushroom', 'red_mushroom', 'dead_bush', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'stone_button',
            'light', 'dandelion', 'poppy', 'short_dry_grass', 'tall_dry_grass', 'leaf_litter', 'pink_petals', 'wildflowers', 'firefly_bush', 'bush',
            'small_amethyst_bud', 'sweet_berry_bush', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium', 'blue_orchid', 'lily_of_the_valley'}
    passable = air | np.array([a in soft or a in ('water', 'bubble_column') or a.endswith('_carpet') or a.endswith('_button') or a.endswith('_sapling') for a in nm])
    slab_b = np.array([a.endswith('_slab') and 'type=bottom' in k for a, k in zip(nm, ks)])
    stairs = np.array([a.endswith('_stairs') for a in nm])
    fence = np.array([a.endswith('_fence') or a.endswith('_wall') or a == 'iron_bars' for a in nm])
    door = np.array([a.endswith('_door') for a in nm])
    solid = ~passable & ~door
    full = solid & ~slab_b & ~stairs & ~fence & np.array([not (a.endswith('_slab') and 'type=top' in k) for a, k in zip(nm, ks)]) \
        & np.array([a not in ('lantern', 'soul_lantern', 'chain', 'pointed_dripstone', 'amethyst_cluster', 'large_amethyst_bud', 'medium_amethyst_bud',
                              'cobweb', 'big_dripleaf', 'big_dripleaf_stem', 'iron_door', 'end_rod', 'sea_pickle', 'water_cauldron', 'cactus') and 'leaves' not in a for a in nm])
    from b41_vol import LIGHT_EMIT
    emit = np.array([LIGHT_EMIT.get(a, 0) for a in nm], np.int16)
    for i, (a, k) in enumerate(zip(nm, ks)):
        if a in ('cave_vines', 'cave_vines_plant') and 'berries=true' not in k: emit[i] = 0
        if a == 'sea_pickle' and 'waterlogged=true' not in k: emit[i] = 0
    # 빛을 막는 칸: 꽉 찬 고체(잎·유리 제외). 반블록·계단·울타리는 통과로 본다(보수적이지 않게 약간 낙관 — 검사에서 따로 표시)
    opaque = full & np.array(['glass' not in a and 'leaves' not in a and a not in ('ice', 'slime_block', 'honey_block') for a in nm])
    log = np.array([a.endswith('_log') or a.endswith('_wood') for a in nm])
    leaf = np.array(['leaves' in a for a in nm])
    plant = np.array([a in soft or a.endswith('_sapling') or 'leaves' in a or a.endswith('_log') or a in ('sugar_cane', 'cactus', 'bamboo') for a in nm]) & ~air
    art = np.array([any(t in a for t in ('planks', 'fence', 'ladder', 'stone_brick', 'slab', 'stairs', 'door', 'button', 'lantern', 'torch', 'cobblestone_wall',
                                          'stripped_')) for a in nm])
    _P.update(n=n, air=air, water=water, src=src, climb=climb, passable=passable, slab_b=slab_b, stairs=stairs, fence=fence, door=door, solid=solid, full=full,
              emit=emit, opaque=opaque, log=log, leaf=leaf, plant=plant, art=art)
    return _P

def is_(V, key):
    P = props(); return P[key][V]

# ---------------------------------------------------------------- 빛 (블록 빛 BFS, 6이웃, 1칸마다 -1)
def block_light(V, extra_emit=None):
    P = props()
    L = P['emit'][V].astype(np.int16)
    if extra_emit is not None: L = np.maximum(L, extra_emit)
    tr = ~P['opaque'][V]
    for _ in range(15):
        m = L.copy()
        for ax in range(3):
            for sh in (1, -1):
                r = np.roll(L, sh, ax)
                if sh == 1: idx = [slice(None)]*3; idx[ax] = 0; r[tuple(idx)] = 0
                else: idx = [slice(None)]*3; idx[ax] = -1; r[tuple(idx)] = 0
                m = np.maximum(m, r-1)
        new = np.where(tr, m, L)
        if (new == L).all(): break
        L = new
    return np.clip(L, 0, 15)

# ---------------------------------------------------------------- 설 수 있는 칸(몹 생성 검사·걷기 그래프 공용)
def stand_cells(V):
    """발 칸 y 가 공기류이고 아래(y-1)가 꽉 찬 고체 윗면, 머리(y+1)도 지나갈 수 있음 → 설 수 있음(몹 생성 후보).
    반환: stand(bool, V와 같은 크기), feet2(설 수 있는 칸의 발 높이 ×2, 반블록 위면 +1)"""
    P = props()
    pas = P['passable'][V] & ~P['water'][V] & ~P['climb'][V]
    full = P['full'][V]; slab = P['slab_b'][V] | P['stairs'][V]
    below_full = np.zeros_like(full); below_full[1:] = full[:-1]
    up1 = np.zeros_like(pas); up1[:-1] = pas[1:]
    up2 = np.zeros_like(pas); up2[:-2] = pas[2:]
    st_full = pas & below_full & up1
    st_slab = slab & up1 & up2          # 반블록·계단 위(발은 그 칸 위쪽 반)
    return st_full, st_slab

def walk_graph(V, y0, starts, goals, speed=4.3, allow_jump=False, max_drop=3, extra_nodes=None):
    """3D 걷기 그래프 최단 시간(초). 노드: (발 높이×2, z, x). 걷기 이웃 8방향, 오름 ≤0.5(점프 없음), 내림 ≤ max_drop(물로 떨어지면 제한 없음).
    사다리·덩굴: 2.35블록/초, 기포 기둥(위로): 10블록/초[추정], 물: 수영 2블록/초(물 위로 1칸 나오기 허용).
    starts/goals: [(x,y,z)] 월드 좌표(발 칸). 반환: dict(시간, 경로점)"""
    import heapq
    P = props()
    ny, nz, nx = V.shape
    st_full, st_slab = stand_cells(V)
    climb = P['climb'][V]; water = P['water'][V]
    bub = np.array([n == 'bubble_column' for n in REG.names])[V]
    srcw = P['src'][V]          # 폭포(흐르는 물)는 거슬러 헤엄쳐 오르지 않는 것으로 본다(의도한 길만 잼)
    pas = P['passable'][V]
    # 노드 키: (h2, z, x) h2 = 발 높이 ×2 (전역 Y 기준 상대: y-y0)
    nodes = {}
    def node_of(y, z, x):
        return None
    # 발 높이 표
    feet = {}
    yy, zz, xx = np.nonzero(st_full)
    for y, z, x in zip(yy, zz, xx): feet[(2*y, z, x)] = 0
    yy, zz, xx = np.nonzero(st_slab)
    for y, z, x in zip(yy, zz, xx): feet[(2*y+1, z, x)] = 0
    # 계단: 아래 단(y+0.5)과 윗면(y+1) 두 노드 — 아래 단에서 윗면으로 바로 이어짐
    stairs = P['stairs'][V]
    stair_pairs = set()
    yy, zz, xx = np.nonzero(stairs)
    for y, z, x in zip(yy, zz, xx):
        if y+2 < ny and pas[y+1, z, x] and pas[y+2, z, x]:
            feet[(2*y+2, z, x)] = 0; stair_pairs.add((2*y+1, z, x))
    yy, zz, xx = np.nonzero(climb | water)
    for y, z, x in zip(yy, zz, xx):
        if y+1 < ny and (pas[y+1, z, x] or climb[y+1, z, x]): feet[(2*y, z, x)] = 1 if climb[y, z, x] else 2   # 1 사다리 2 물
    def headroom(h2, z, x):
        y = h2//2
        if h2 % 2: return y+2 < ny and pas[y+1, z, x] and pas[y+2, z, x]
        return y+1 < ny and pas[y, z, x] | climb[y, z, x] and (pas[y+1, z, x] or climb[y+1, z, x])
    dist = {}
    pq = []
    for (x, y, z) in starts:
        k = None
        for dh in (0, 1, -1, 2, -2):
            kk = (2*(y-y0)+dh, z, x)
            if kk in feet: k = kk; break
        if k is None: continue
        dist[k] = 0.0; heapq.heappush(pq, (0.0, k))
    goalset = {}
    for gi, (x, y, z) in enumerate(goals):
        for dh in range(-2, 3): goalset[(2*(y-y0)+dh, z, x)] = gi
    prev = {}
    found = {}
    D8 = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
    while pq:
        d, k = heapq.heappop(pq)
        if d > dist.get(k, 1e18): continue
        if k in goalset and goalset[k] not in found: found[goalset[k]] = (d, k)
        if len(found) == len(goals): break
        h2, z, x = k; kind = feet[k]; y = h2//2
        nbrs = []
        if kind == 0:
            if k in stair_pairs and (h2+1, z, x) in feet: nbrs.append(((h2+1, z, x), 0.05))
            for dz, dx, c in D8:
                z2, x2 = z+dz, x+dx
                if not (0 <= z2 < nz and 0 <= x2 < nx): continue
                if c > 1.1 and not ((h2, z, x2) in feet or (h2, z2, x) in feet): continue   # 대각선은 옆 칸이 있어야
                for dh in (0, 1, -1, -2, -3, -4, -5, -6):
                    k2 = (h2+dh, z2, x2)
                    if k2 in feet:
                        if dh <= -2*max_drop-1 and feet[k2] != 2: break
                        nbrs.append((k2, c/speed)); break
                # 아래로 떨어져 물에 닿기(낙하 제한 없음)
                for yy2 in range(y-1, max(y-150, 0), -1):
                    if water[yy2, z2, x2]:
                        if (2*yy2, z2, x2) in feet: nbrs.append(((2*yy2, z2, x2), 1.0+0.03*(y-yy2)))
                        break
                    if not pas[yy2, z2, x2]: break
            # 사다리 붙잡기
            for dz, dx in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                k2 = (2*y, z+dz, x+dx)
                if feet.get(k2) == 1: nbrs.append((k2, 0.3))
        elif kind == 1:   # 사다리·덩굴
            for dh, c in ((2, 1/2.35), (-2, 1/3.0)):
                k2 = (h2+dh, z, x)
                if k2 in feet: nbrs.append((k2, c))
            for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (0, 0)):
                for dh in (0, 1, 2):
                    k2 = (h2+dh, z+dz, x+dx)
                    if k2 in feet and feet[k2] == 0: nbrs.append((k2, 0.4))
        else:             # 물
            for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                for dh in (0, 2, -2):
                    k2 = (h2+dh, z+dz, x+dx)
                    if k2 in feet: nbrs.append((k2, 0.5)); break
            k2 = (h2+2, z, x)
            if k2 in feet and srcw[y, z, x] and (srcw[y+1, z, x] or not water[y+1, z, x]): nbrs.append((k2, 0.1 if bub[y, z, x] else 0.5))
            k2 = (h2-2, z, x)
            if k2 in feet and feet[k2] == 2 and not bub[y, z, x]: nbrs.append((k2, 0.5))
            # 물 밖으로(수면 위 1칸 턱까지)
            if y+1 < ny and not water[y+1, z, x]:
                for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    for dh in (0, 1, 2, 3):
                        k2 = (h2+dh, z+dz, x+dx)
                        if k2 in feet and feet[k2] == 0: nbrs.append((k2, 0.8)); break
        for k2, c in nbrs:
            nd_ = d+c
            if nd_ < dist.get(k2, 1e18):
                dist[k2] = nd_; prev[k2] = k; heapq.heappush(pq, (nd_, k2))
    out = {}
    for gi, (d, k) in found.items():
        path = [k]
        while path[-1] in prev: path.append(prev[path[-1]])
        out[gi] = dict(시간=round(d, 1), 점=[(int(p[2]), int(p[0]//2+y0), int(p[1])) for p in path[::-1]])
    return out, dist

# ---------------------------------------------------------------- 모양 검사(수평 단면)
def shape_metrics(m):
    """m: 2D bool 단면. 원형도 4πA/P² (P = 노출 변 × π/4), 타원 맞춤 IoU, 거울 대칭(주축 기준) IoU, 가장 긴 직선 경계"""
    A = int(m.sum())
    if A < 20: return None
    e = 0
    for ax in (0, 1):
        for sh in (1, -1):
            r = np.roll(m, sh, ax); e += int((m & ~r).sum())
    P = e*math.pi/4
    circ = 4*math.pi*A/(P*P)
    zz, xx = np.nonzero(m)
    cz, cx = zz.mean(), xx.mean()
    cov = np.cov(np.stack([xx-cx, zz-cz]))
    w, v = np.linalg.eigh(cov)
    a, b = 2*np.sqrt(np.maximum(w, 1e-6))
    Zg, Xg = np.mgrid[0:m.shape[0], 0:m.shape[1]]
    d = np.stack([Xg-cx, Zg-cz], -1) @ v
    ell = (d[..., 0]/a)**2+(d[..., 1]/b)**2 <= 1
    iou = (ell & m).sum()/max(1, (ell | m).sum())
    # 주축 거울: 주축(v[:,1]) 기준 반사
    best = 0
    for k in (0, 1):
        n = v[:, k]
        dx, dz = Xg-cx, Zg-cz
        p = dx*n[0]+dz*n[1]
        rx_, rz_ = Xg-2*p*n[0], Zg-2*p*n[1]
        ri, rj = np.round(rz_).astype(int), np.round(rx_).astype(int)
        ok = (ri >= 0) & (ri < m.shape[0]) & (rj >= 0) & (rj < m.shape[1])
        mr = np.zeros_like(m); mr[ok] = m[ri[ok], rj[ok]]
        best = max(best, (mr & m).sum()/max(1, (mr | m).sum()))
    # 가장 긴 직선 경계(축·대각 방향 연속 경계칸)
    edge = m & ~nd.binary_erosion(m)
    run = 0
    for (dz, dx) in ((0, 1), (1, 0), (1, 1), (1, -1)):
        E = edge.copy().astype(np.int32)
        cur = E.copy()
        for _ in range(60):
            sh = np.zeros_like(cur)
            src = cur[max(0, -dz):cur.shape[0]-max(0, dz), max(0, -dx):cur.shape[1]-max(0, dx)]
            sh[max(0, dz):, max(0, dx):][:src.shape[0], :src.shape[1]] = src if dx >= 0 else 0
            if dx < 0:
                sh = np.zeros_like(cur); sh[dz:, :dx] = cur[:cur.shape[0]-dz, -dx:]
            nxt = np.where(E > 0, sh+1, 0)
            if (nxt == cur).all(): break
            cur = np.maximum(cur, nxt)
        run = max(run, int(cur.max()))
    return dict(면적=A, 원형도=round(circ, 3), 타원IoU=round(float(iou), 3), 대칭IoU=round(float(best), 3), 직선경계=run, 길이비=round(float(max(a, b)/max(1e-6, min(a, b))), 2))
