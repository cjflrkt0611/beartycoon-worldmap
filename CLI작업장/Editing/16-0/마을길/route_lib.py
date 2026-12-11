"""16-0 마을길 노선 도구(세계 읽기만): 비용 격자, 최소 비용 길(그래프 다익스트라), 입구 찾기(작은 3D 읽기), 잡음."""
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io   # noqa: E402

def noise(shape, sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal(shape).astype(np.float32), sig)
    return a/(a.std()+1e-6)

class Grid:
    """비용 격자 위 길 찾기. H = 높이(칸), cost = 칸 비용, block = 못 지나감, flat = 높이 차 벌점 없음(다리)"""
    def __init__(self, H, cost, block, flat=None):
        self.h, self.w = H.shape; self.H = H.astype(np.int32); self.flat = flat if flat is not None else np.zeros(H.shape, bool)
        self.block = block; self.set_cost(cost)
    def set_cost(self, cost):
        h, w = self.h, self.w; idx = np.arange(h*w).reshape(h, w); H = self.H; B = self.block; F = self.flat
        R, C, W = [], [], []
        for dz, dx, ln in ((0, 1, 1.0), (1, 0, 1.0), (1, 1, 1.4142), (1, -1, 1.4142)):
            zs = slice(0, h-dz); zd = slice(dz, h)
            if dx >= 0: xs = slice(0, w-dx); xd = slice(dx, w)
            else: xs = slice(1, w); xd = slice(0, w-1)
            a = idx[zs, xs]; b = idx[zd, xd]
            dh = np.abs(H[zs, xs]-H[zd, xd]); fl = F[zs, xs] | F[zd, xd]
            pen = np.where(fl, 0, np.where(dh == 0, 0.0, np.where(dh == 1, 1.2, np.where(dh == 2, 14.0, np.inf))))
            wt = 0.5*(cost[zs, xs]+cost[zd, xd])*ln+pen
            ok = ~B[zs, xs] & ~B[zd, xd] & np.isfinite(wt)
            if dz and dx:   # 모서리 끊기 금지
                ok &= ~B[zd, xs] & ~B[zs, xd]
            R.append(a[ok]); C.append(b[ok]); W.append(wt[ok])
        R = np.concatenate(R); C = np.concatenate(C); W = np.concatenate(W).astype(np.float64)
        self.G = coo_matrix((W, (R, C)), shape=(h*w, h*w)).tocsr()
    def from_sources(self, src_mask):
        s = np.flatnonzero(src_mask.ravel())
        d, p, _ = dijkstra(self.G, directed=False, indices=s, min_only=True, return_predecessors=True)
        return d.reshape(self.h, self.w), p
    def trace(self, pred, z, x):
        i = z*self.w+x; out = []
        while i >= 0:
            out.append(divmod(i, self.w)); i = pred[i]
        return out   # 목표에서 근원(망)까지

# ---------------------------------------------------------------- 3D 작은 상자 읽기: 걸을 수 있는 바닥
PASS_EXTRA = ('_door', '_carpet', '_pressure_plate', 'torch', '_sign', '_banner', '_button', 'rail', 'ladder', 'snow', 'lantern')
def _lut():
    N = io.REG.names
    OPEN = {'air', 'cave_air', 'void_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'snow', 'leaf_litter', 'wildflowers', 'firefly_bush', 'dandelion', 'poppy',
            'cornflower', 'oxeye_daisy', 'azure_bluet', 'pink_petals', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'moss_carpet', 'allium', 'lily_of_the_valley',
            'red_mushroom', 'brown_mushroom', 'vine', 'glow_lichen', 'pale_moss_carpet', 'red_tulip', 'orange_tulip', 'white_tulip', 'pink_tulip', 'blue_orchid', 'sunflower',
            'lilac', 'rose_bush', 'peony', 'torchflower', 'hanging_roots', 'pale_hanging_moss', 'cobweb', 'sugar_cane'}
    ps = np.array([n in OPEN or n.endswith(PASS_EXTRA) or n.endswith('_sapling') for n in N])
    fl = np.array([n in ('water', 'lava', 'bubble_column') for n in N])
    return ps, fl
def read3(x0, z0, x1, z1):
    V, (X0, Z0) = L.read_box(x0, z0, x1, z1)
    return V[:, z0-Z0:z1-Z0+1, x0-X0:x1-X0+1], (x0, z0)

DIRV = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
def door_front(V, o, door, maxwalk=10, art_mask=None, GNw=None):
    """문 앞 바깥 칸 찾기. V: 작은 상자(원점 o). 반환 (x, z, 바닥y, 거리, 방향)"""
    ps, fl = _lut(); ox, oz = o
    dx, dz = DIRV[door['facing']]; y = door['y']
    def roofed(x, z):
        c = V[y+64+2:y+64+12, z-oz, x-ox]; return bool((~ps[c]).any())
    def floor_at(x, z, ylo, yhi):
        col = V[:, z-oz, x-ox]
        for yy in range(yhi, ylo-1, -1):
            b = col[yy+64]
            if not ps[b] and not fl[b] and ps[col[yy+65]] and ps[col[yy+66]]: return yy
        return None
    best = None
    for sgn in (1, -1):
        for k in range(1, maxwalk+1):
            x, z = door['x']+sgn*dx*k, door['z']+sgn*dz*k
            if not (0 <= x-ox < V.shape[2] and 0 <= z-oz < V.shape[1]): break
            if roofed(x, z): continue
            fy = floor_at(x, z, y-14, y)
            if fy is None: break
            # 현관·계단(인공 바닥)이면 자연 지면 높이에 닿을 때까지 더 걸어 나감
            if GNw is not None:
                for k2 in range(k+1, k+9):
                    if fy <= GNw(x, z)+1: break
                    x2, z2 = door['x']+sgn*dx*k2, door['z']+sgn*dz*k2
                    if not (0 <= x2-ox < V.shape[2] and 0 <= z2-oz < V.shape[1]): break
                    f2 = floor_at(x2, z2, fy-1, fy+1)
                    if f2 is None: f2 = floor_at(x2, z2, fy-2, fy+1)
                    if f2 is None: break
                    x, z, fy, k = x2, z2, f2, k2
            if best is None or k < best[3]: best = (x, z, fy, k, sgn)
            break
    return best

def openings(V, o, box, ground_y, center):
    """문 없는 건물: 상자 둘레 바깥 칸에서 안쪽(지붕 밑)으로 걸어 들어갈 수 있는 곳 → 묶음 가운데 칸들. box = (x0,z0,x1,z1)"""
    ps, fl = _lut(); ox, oz = o
    x0, z0, x1, z1 = box
    def floor_at(x, z, ylo, yhi):
        if not (0 <= x-ox < V.shape[2] and 0 <= z-oz < V.shape[1]): return None
        col = V[:, z-oz, x-ox]
        for yy in range(yhi, ylo-1, -1):
            b = col[yy+64]
            if not ps[b] and not fl[b] and ps[col[yy+65]] and ps[col[yy+66]]: return yy
        return None
    def roofed(x, z, y):
        c = V[y+64+3:y+64+14, z-oz, x-ox]; return bool((~ps[c]).any())
    cand = []
    ring = [(x, z0-1, 0, 1) for x in range(x0, x1+1)]+[(x, z1+1, 0, -1) for x in range(x0, x1+1)]+[(x0-1, z, 1, 0) for z in range(z0, z1+1)]+[(x1+1, z, -1, 0) for z in range(z0, z1+1)]
    for x, z, ix, iz in ring:
        fo = floor_at(x, z, ground_y-6, ground_y+6)
        if fo is None or roofed(x, z, fo): continue
        # 안쪽으로 1–4칸 걸어 들어가 지붕 밑에 닿는지
        y = fo; okk = False
        for k in range(1, 6):
            xx, zz = x+ix*k, z+iz*k
            fi = floor_at(xx, zz, y-1, y+1)
            if fi is None: break
            y = fi
            if roofed(xx, zz, fi): okk = True; break
        if okk: cand.append((x, z, fo, ix, iz))
    if not cand: return []
    # 묶기(이웃 칸)
    cand.sort(); groups = []
    for c in cand:
        for g in groups:
            if any(abs(c[0]-q[0])+abs(c[1]-q[1]) <= 1 for q in g): g.append(c); break
        else: groups.append([c])
    out = []
    for g in groups:
        gx = np.mean([q[0] for q in g]); gz = np.mean([q[1] for q in g])
        q = min(g, key=lambda q: (q[0]-gx)**2+(q[1]-gz)**2)
        out.append(dict(x=q[0], z=q[1], y=q[2], 폭=len(g), 안쪽=(q[3], q[4]), 가운데거리=float(np.hypot(q[0]-center[0], q[1]-center[1]))))
    out.sort(key=lambda d: (-min(d['폭'], 3), d['가운데거리']))
    return out
