"""15-1 길 독립 검토 결함 → 고칠 칸 목록(읽기만). 출력 Editing/15-1/고침_길.json
1 R4 끝 구간(1958,1502 → 2090,1402) 깔기: 노선 점을 부드럽게 굽혀(곧은 70칸 줄 방지) 폭 4, 땅 따라 높이(가우스 2.5, 이미 깐 길 높이를 닻으로), 재질은 둘레 기존 R4 길 재질 비율대로.
  둑은 1–3칸 원뿔(|높이차| ≤2인 칸만, 원래 윗블록 그대로) — 15-0 의 잔디 칠하기·깊은 깎기 안 씀.
2 J4: 15-0 길 칸 중 노면이 사라진 칸을 지금 땅 높이에 다시 깔고, 떠 버린 사암 반블록 걷기.
3 바위 비탈 새 잔디층 → 원래 윗블록(검토 json '원래'), 위 풀 걷기.
7 엘프 남숲: 줄기 밑으로 들어간 길 대신 줄기 사이 틈(z3252–3254)으로 돌아가는 길 칠하기.
8 화산 길 위 흑암 1칸 걷기. 9 버섯 밑 길 칠하기."""
import sys, json, collections, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L, scan151
def refresh():
    global T, nm, keys, OPEN, LEAF, LOG, NAT
    T = scan151.tables(); nm = io.REG.names; keys = io.REG.keys
    OPEN = T['air'] | T['plant']
    LEAF = np.array([n.endswith('_leaves') for n in nm]); LOG = np.array([n.endswith(('_log', '_wood')) for n in nm])
    NAT = np.array([n in NATN or n.endswith('terracotta') for n in nm])
S = lambda n, **p: (io.REG.get(n, **p), refresh())[0]
NATN = ('stone', 'dirt', 'grass_block', 'gravel', 'andesite', 'diorite', 'granite', 'tuff', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block', 'clay', 'sand', 'red_sand',
        'calcite', 'deepslate', 'mud', 'dirt_path', 'mycelium', 'sandstone', 'red_sandstone', 'cobblestone', 'mossy_cobblestone', 'basalt', 'smooth_basalt', 'blackstone',
        'packed_mud', 'snow_block', 'magma_block')
_rb = L.read_box
def RB(*a, **k):
    r = _rb(*a, **k); refresh(); return r
refresh()
ROADMAT = ('dirt_path', 'coarse_dirt', 'gravel', 'rooted_dirt', 'packed_mud', 'cobblestone', 'tuff_bricks', 'sandstone', 'smooth_sandstone', 'mossy_cobblestone')
cells = {}; note = collections.Counter()
def emit(V, N, X0, Z0, why):
    for (a, b, c) in np.argwhere(N != V):
        k = (int(X0+c), int(a-64), int(Z0+b)); cells[k] = dict(x=k[0], y=k[1], z=k[2], 전=keys[V[a, b, c]], 후=keys[N[a, b, c]], 왜=why); note[why] += 1
def ground(V):
    g = NAT[V] & ~LOG[V]
    return np.where(g.any(0), 383 - np.argmax(g[::-1], 0), 0)
P = np.load(WS/'Editing/15-0/길/길칸.npz'); PX, PZ = [int(v) for v in P['origin']]; PROAD = P['ROAD']; PRH = P['RH']
O = np.load(WS/'Editing/14-2/길칸.npz'); OX, OZ = [int(v) for v in O['origin']]; OROAD = O['ROAD']
def roadmask(x0, z0, x1, z1):
    """이미 깐 길(15-0, 14-2) 칸 [z,x]"""
    m = np.zeros((z1-z0+1, x1-x0+1), bool)
    for R, ox, oz in ((PROAD, PX, PZ), (OROAD, OX, OZ)):
        a0, a1 = max(z0, oz), min(z1, oz+R.shape[0]-1); b0, b1 = max(x0, ox), min(x1, ox+R.shape[1]-1)
        if a0 <= a1 and b0 <= b1: m[a0-z0:a1-z0+1, b0-x0:b1-x0+1] |= R[a0-oz:a1-oz+1, b0-ox:b1-ox+1]
    return m
def noise(shape, sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal(shape).astype(np.float32), sig); return a/(a.std()+1e-6)
def mat_sampler(V, G, mask):
    c = collections.Counter(nm[V[G[z, x], z, x]] for z, x in zip(*np.nonzero(mask)) if nm[V[G[z, x], z, x]] in ROADMAT)
    tot = sum(c.values()); items = c.most_common(4)
    cum = np.cumsum([v for _, v in items])/max(1, sum(v for _, v in items))
    return items, cum, c
def lay(V, N, X0, Z0, NEW, anchor, G, seed, slab='sandstone_slab'):
    """NEW 칸에 길 깔기. anchor: 이미 깐 길 칸(높이 닻). G: 땅 윗블록 y(+64)"""
    H = np.where(NEW | anchor, G, 0).astype(np.float32); m = (NEW | anchor).astype(np.float32)
    Hs = nd.gaussian_filter(H, 2.5)/np.maximum(nd.gaussian_filter(m, 2.5), 1e-3)
    RH = np.where(anchor, G, np.where(NEW, np.round(Hs), G)).astype(int)
    for _ in range(10):
        mx = nd.grey_dilation(np.where(NEW | anchor, RH, -9999), size=(3, 3)); mn = -nd.grey_dilation(np.where(NEW | anchor, -RH, -9999), size=(3, 3))
        RH = np.where(NEW & (mx-RH >= 2), RH+1, RH); RH = np.where(NEW & (RH-mn >= 2) & (mx-RH < 2), RH-1, RH)
    items, cum, _ = mat_sampler(V, G, anchor)
    if not items: items, cum = [('dirt_path', 1)], np.array([1.0])
    nz = (noise(NEW.shape, 1.3, seed)*0.5+0.5).clip(0, 0.999)
    gap = (noise(NEW.shape, 1.6, seed+1) > 1.35) & NEW & (nd.distance_transform_edt(NEW) <= 1.5)
    for z, x in zip(*np.nonzero(NEW)):
        y = RH[z, x]; g = G[z, x]
        if g > y: N[y+1:g+1, z, x] = io.AIR
        elif g < y: N[g+1:y, z, x] = S('dirt'); N[g, z, x] = S('dirt') if nm[V[g, z, x]] == 'grass_block' else V[g, z, x]
        if gap[z, x]: N[y, z, x] = S('grass_block', snowy='false')
        else: N[y, z, x] = S(items[int(np.searchsorted(cum, nz[z, x]))][0])
        for k in range(1, 5):
            if OPEN[N[y+k, z, x]] or LEAF[N[y+k, z, x]]: N[y+k, z, x] = io.AIR
        for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            z2, x2 = z+dz, x+dx
            if 0 <= z2 < NEW.shape[0] and 0 <= x2 < NEW.shape[1] and (NEW | anchor)[z2, x2] and RH[z2, x2] == y+1:
                N[y+1, z, x] = S(slab, type='bottom', waterlogged='false'); break
    # 둑: 1–3칸 원뿔, 바뀌는 높이 ≤2인 칸만, 원래 윗블록 유지
    road = NEW | anchor
    d, (iz, ix) = nd.distance_transform_edt(~road, return_indices=True)
    ring = (d > 0) & (d <= 3) & nd.binary_dilation(NEW, iterations=3) & ~road
    for z, x in zip(*np.nonzero(ring)):
        g = G[z, x]; top = V[g, z, x]; r = RH[iz[z, x], ix[z, x]]; k = int(math.ceil(d[z, x]))
        if not NAT[top] or g < 70: continue
        t = int(np.clip(g, r-k, r+k))
        if t == g or abs(t-g) > 2: continue
        if (LOG[V[g+1:g+6, z, x]]).any(): continue
        if t < g: N[t+1:g+1, z, x] = io.AIR; N[t, z, x] = top
        else: N[g:t, z, x] = S('dirt') if nm[top] in ('grass_block', 'podzol') else top; N[t, z, x] = top
        for kk in range(1, 4):
            if OPEN[V[g+kk, z, x]] and kk+t <= g+3 and t < g: pass
        if t > g:
            for kk in range(1, 3):
                if OPEN[V[g+kk, z, x]] and N[t+kk, z, x] == io.AIR: N[t+kk, z, x] = V[g+kk, z, x]
        note['둑 원뿔 열'] += 1
    return RH

# ---------------------------------------------------------------- 1 R4 끝
J = json.load(open(WS/'QA/15-0/길노선.json', encoding='utf8'))
R4 = next(r for r in J['노선'] if r['이름'].startswith('화산 아랫마을 남쪽'))
pts = np.array([p for p in R4['점'] if p[1] <= 1506], float)
# 1칸 단위로 늘린 뒤 가우스로 굽힘(끝 두 점 고정) + 곧은 동서 구간에 완만한 굽이
dense = []
for a, b in zip(pts[:-1], pts[1:]):
    n = int(max(abs(b-a)))+1
    for t in np.linspace(0, 1, n, endpoint=False): dense.append(a+(b-a)*t)
dense.append(pts[-1]); dense = np.array(dense)
sm = np.stack([nd.gaussian_filter1d(dense[:, i], 6, mode='nearest') for i in (0, 1)], 1)
s = np.linspace(0, 1, len(sm)); sm[:, 1] += 3.0*np.sin(s*np.pi*2.2)*np.clip(s*4, 0, 1)*np.clip((1-s)*6, 0, 1)
sm[0] = dense[0]; sm[-1] = dense[-1]
x0, z0, x1, z1 = 1920, 1380, 2130, 1525
V, (X0, Z0) = RB(x0, z0, x1, z1); N = V.copy()
seed = np.zeros(V.shape[1:], bool)
for x, z in sm: seed[int(round(z))-Z0, int(round(x))-X0] = True
wn = noise(seed.shape, 4.0, 1511)
NEW = nd.distance_transform_edt(~seed) <= 2.3+0.25*wn
NEW = nd.binary_closing(NEW, np.ones((3, 3)))
old = roadmask(X0, Z0, X0+V.shape[2]-1, Z0+V.shape[1]-1)
anchor = old & nd.binary_dilation(NEW, iterations=6)
NEW &= ~nd.binary_dilation(old, iterations=1)
G = ground(V)
# 물·인공 위는 빼기
top = np.take_along_axis(V, G[None], 0)[0]
NEW &= NAT[top] & (G > 0)
# 줄기 밑 빼기
yy = np.arange(384)[:, None, None]
NEW &= ~((LOG[V]) & (yy > G[None]) & (yy <= G[None]+4)).any(0)
note['R4 새 길 칸'] = int(NEW.sum())
RH = lay(V, N, X0, Z0, NEW, anchor, G, 1561)
emit(V, N, X0, Z0, '1 R4 끝 구간 깔기')
np.savez_compressed(WS/'Editing/15-1/R4끝_길칸.npz', ROAD=NEW, RH=RH-64, origin=np.array([X0, Z0]))
# ---------------------------------------------------------------- 2 J4
x0, z0, x1, z1 = 4090, 2738, 4175, 2775
V, (X0, Z0) = RB(x0, z0, x1, z1); N = V.copy(); G = ground(V)
rm = roadmask(X0, Z0, X0+V.shape[2]-1, Z0+V.shape[1]-1)
top = np.take_along_axis(V, G[None], 0)[0]
ok = np.array([n in ROADMAT for n in nm])[top]
art_above = np.zeros_like(rm)
for k in range(1, 4): art_above |= T['art'][np.take_along_axis(V, (G+k)[None], 0)[0]] & ~np.array([n.endswith('_slab') and n.startswith('sandstone') for n in nm])[np.take_along_axis(V, (G+k)[None], 0)[0]]
bridge = T['art'][top] | art_above
prh = np.full(rm.shape, -999); a0, b0 = Z0-PZ, X0-PX; prh[:] = PRH[a0:a0+rm.shape[0], b0:b0+rm.shape[1]]
p15 = PROAD[a0:a0+rm.shape[0], b0:b0+rm.shape[1]]
LOST = p15 & (G-64 != prh) & ~bridge & (G > 0)
ANCH = rm & ~LOST & ~bridge
note['J4 다시 깔 칸'] = int(LOST.sum())
# 떠 버린 사암 반블록(밑이 공기·풀)
for (a, b, c) in np.argwhere(np.array([n == 'sandstone_slab' for n in nm])[V]):
    if OPEN[V[a-1, b, c]]: N[a, b, c] = io.AIR; note['J4 뜬 사암 반블록'] += 1
V2 = N.copy(); lay(V2, N, X0, Z0, LOST, ANCH, G, 1571)
emit(V, N, X0, Z0, '2 J4 노면 다시 깔기')
# ---------------------------------------------------------------- 3 새 잔디층
E = json.load(open(WS/'QA/15-1/검토_길.json', encoding='utf8'))['결함']['새흙잔디층']
by = collections.defaultdict(list)
for e in E: by[(e['x'] >> 6, e['z'] >> 6)].append(e)
for (bx, bz), es in by.items():
    V, (X0, Z0) = RB(bx*64, bz*64, bx*64+63, bz*64+63); N = V.copy()
    for e in es:
        a, b, c = e['y']+64, e['z']-Z0, e['x']-X0
        if nm[V[a, b, c]] not in ('grass_block', 'dirt') or not OPEN[V[a+1, b, c]]: note['3 건너뜀'] += 1; continue
        N[a, b, c] = S(e['원래'])
        for k in (1, 2):
            if T['plant'][V[a+k, b, c]]: N[a+k, b, c] = io.AIR
    emit(V, N, X0, Z0, '3 바위 비탈 잔디층 → 원래 재질')
# ---------------------------------------------------------------- 8 흑암
V, (X0, Z0) = RB(1081, 1616, 1081, 1616); N = V.copy()
if nm[V[66+64, 0, 0]] == 'blackstone': N[66+64, 0, 0] = io.AIR
emit(V, N, X0, Z0, '8 화산 길 위 흑암 걷기')
# ---------------------------------------------------------------- 7 엘프 남숲 돌아가는 길 / 9 버섯 밑
def paint(x0, z0, x1, z1, mask_fn, why, seed):
    V, (X0, Z0) = RB(x0-8, z0-8, x1+8, z1+8); N = V.copy(); G = ground(V)
    rm = roadmask(X0, Z0, X0+V.shape[2]-1, Z0+V.shape[1]-1)
    zz, xx = np.mgrid[0:V.shape[1], 0:V.shape[2]]
    M = mask_fn(xx+X0, zz+Z0) & ~rm & (G > 0)
    top = np.take_along_axis(V, G[None], 0)[0]; M &= NAT[top]
    for z, x in zip(*np.nonzero(M)):
        g = G[z, x]
        if not all(OPEN[V[g+k, z, x]] for k in (1, 2, 3)): note[why+' 머리 막힘 건너뜀'] += 1; continue
    lay(V.copy(), N, X0, Z0, M & np.array([[all(OPEN[V[G[z, x]+k, z, x]] for k in (1, 2, 3)) for x in range(V.shape[2])] for z in range(V.shape[1])]), rm & nd.binary_dilation(M, iterations=4), G, seed, slab='mossy_cobblestone_slab')
    emit(V, N, X0, Z0, why)
paint(955, 3250, 975, 3268, lambda X, Z: ((Z >= 3252) & (Z <= 3254) & (X >= 958) & (X <= 973)) | ((X >= 971) & (X <= 973) & (Z >= 3252) & (Z <= 3266)) | ((X >= 957) & (X <= 959) & (Z >= 3252) & (Z <= 3257)), '7 엘프 남숲 줄기 틈으로 돌아가는 길', 1581)
paint(1205, 3333, 1219, 3343, lambda X, Z: (X >= 1207) & (X <= 1217) & (Z >= 3336) & (Z <= 3340), '9 버섯 밑 길 잇기', 1591)
json.dump({'칸': list(cells.values())}, open(WS/'Editing/15-1/고침_길.json', 'w', encoding='utf8'), ensure_ascii=False)
print(len(cells), dict(note))
