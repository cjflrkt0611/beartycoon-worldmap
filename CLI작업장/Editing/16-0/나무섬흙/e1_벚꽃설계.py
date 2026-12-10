"""16-0 나무섬흙 14: 쌍둥이 산 중턱 벚꽃나무 칸 설계(세계 쓰기 0).
사토리 선반: 연못 곁 크고 단독인 '어머니 벚나무' 1그루(직접 설계: 굵은 밑동·뿌리 턱 → 갈라진 큰 가지 4 + 잔가지 → 넓고 납작한 꽃 덩어리 + 늘어진 잎, 밑에 꽃잎),
둘레는 드물게 작은 벚나무 2그루, 다른 중턱(서봉·동봉 다른 쪽)에 5그루 드문드문(크기 서로 다름, 같은 간격 아님).
바꾸는 칸은 공기·풀(키 큰 풀은 짝 칸도 함께)뿐. 물·길·계단·꽃잎(기존)·분기점 둘레·보스 분지·협곡은 건드리지 않음.
python -I -X utf8 e1_벚꽃설계.py → 벚꽃_칸.json, e1_수치.json, e1_전후겉.npz"""
import sys, json, math, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); HERE = Path(__file__).parent; sys.path.insert(0, str(HERE))
import b94_lib as L, b31_io as io, vox
rng = np.random.default_rng(1614)
V, (X0, Z0) = L.read_box(1540, 3540, 2079, 4079)
NY, SZ, SX = V.shape
d = np.load(HERE/'d1_쌍둥이.npz'); H = d['H'].astype(int); W = d['water']; PATHM = d['path']; TREE = d['tree']
names = io.REG.names
REPL = L.lut(lambda i, n: n in ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dandelion', 'poppy', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'snow'))
DOUBLE = L.lut(lambda i, n: n in ('tall_grass', 'large_fern'))
GRASS = L.lut(lambda i, n: n == 'grass_block')
SOLID_GROUND = L.lut(lambda i, n: n in ('grass_block', 'dirt', 'coarse_dirt', 'stone', 'andesite', 'tuff', 'gravel', 'moss_block', 'podzol', 'rooted_dirt', 'cobblestone', 'mossy_cobblestone'))
PROT_BLOCK = L.lut(lambda i, n: n in ('pink_petals', 'water', 'dirt_path', 'mud_brick_slab') or 'stairs' in n or 'slab' in n or 'brick' in n or 'smooth_stone' in n)
# 지킬 곳(2D)
PROT = np.zeros((SZ, SX), bool)
PROT |= nd.binary_dilation(W, iterations=3)
PROT |= nd.binary_dilation(PATHM, iterations=4)
prot3 = PROT_BLOCK[V].any(0); PROT |= nd.binary_dilation(prot3, iterations=3)
zz, xx = np.indices((SZ, SX)); WX, WZ = xx+X0, zz+Z0
PROT |= np.hypot(WX-1844, WZ-3865) < 9                      # 동봉 분기점
PROT |= np.hypot(WX-1768, WZ-3852) < 80                      # 보스 분지(해자 밖 둘레까지)
PROT |= (WX > 1752) & (WX < 1822) & (WZ > 3600) & (WZ < 4000)  # 중앙 협곡
bx = json.load(open(WS/'Editing/15-2/나무2/설치상자_지금.json', encoding='utf8'))
for e in bx:
    a, b, c, d_, _, _ = e['box']; PROT |= (WX >= a-6) & (WX <= c+6) & (WZ >= b-6) & (WZ <= d_+6)
LOG = io.REG.get('minecraft:cherry_log', axis='y'); WOOD = io.REG.get('minecraft:cherry_wood', axis='y')
def leaf(dist): return io.REG.get('minecraft:cherry_leaves', distance=str(dist), persistent='true', waterlogged='false')
FAC = ('north', 'east', 'south', 'west')
def petal(n, f): return io.REG.get('minecraft:pink_petals', facing=f, flower_amount=str(n))
def flat_ok(x, z, r, tol):
    a = H[z-Z0-r:z-Z0+r+1, x-X0-r:x-X0+r+1]
    return a.size and a.max()-a.min() <= tol
def line(p0, p1, rad):
    p0 = np.array(p0, float); p1 = np.array(p1, float); n = int(np.ceil(np.linalg.norm(p1-p0)*2))+1; out = set()
    for t in np.linspace(0, 1, n):
        c = p0+(p1-p0)*t; r = rad[0]+(rad[1]-rad[0])*t; ri = int(np.ceil(r))
        for dx in range(-ri, ri+1):
            for dy in range(-ri, ri+1):
                for dz in range(-ri, ri+1):
                    if dx*dx+dy*dy+dz*dz <= r*r+0.25: out.add((int(round(c[0]))+dx, int(round(c[1]))+dy, int(round(c[2]))+dz))
    return out
def blob(c, rx, ry, rz, noise=0.22):
    out = set(); cx, cy, cz = c
    for dx in range(-int(rx)-1, int(rx)+2):
        for dy in range(-int(ry)-1, int(ry)+2):
            for dz in range(-int(rz)-1, int(rz)+2):
                q = (dx/rx)**2+(dy/ry)**2*(1.0 if dy >= 0 else 1.4)+(dz/rz)**2
                if q+rng.normal(0, noise) < 1.0: out.add((int(round(cx))+dx, int(round(cy))+dy, int(round(cz))+dz))
    return out
def make_tree(x, z, big):
    g = int(H[z-Z0, x-X0]); base = g+1
    wood = {}; leaves = set()
    lean = rng.normal(0, 0.12, 2)
    if big:
        hs = base+int(rng.integers(8, 11))
        for y in range(base, hs+1):
            t = (y-base)/(hs-base); r = 2.3-0.9*t; cx = x+lean[0]*(y-base); cz = z+lean[1]*(y-base)
            for dx in range(-3, 4):
                for dz in range(-3, 4):
                    if (dx+(cx-x))**2+(dz+(cz-z))**2 <= r*r: wood[(int(round(cx))+dx, y, int(round(cz))+dz)] = LOG
        # 뿌리 턱
        for a in rng.uniform(0, 360, 1)+np.array([0, 83, 171, 262])+rng.normal(0, 12, 4):
            ar = math.radians(a); Lr = int(rng.integers(3, 6))
            for k in range(1, Lr+1):
                px, pz = int(round(x+math.cos(ar)*(1.8+k))), int(round(z+math.sin(ar)*(1.8+k))); py = base+max(0, 2-k//2)
                for yy in range(base, py+1): wood[(px, yy, pz)] = WOOD
        top = np.array([x+lean[0]*(hs-base), hs, z+lean[1]*(hs-base)])
        az0 = rng.uniform(0, 360); azs = [az0, az0+rng.uniform(80, 110), az0+rng.uniform(160, 200), az0+rng.uniform(245, 285)]
        ends = []
        for i, az in enumerate(azs):
            ar = math.radians(az); el = math.radians(rng.uniform(28, 46)); Lb = rng.uniform(9, 15)
            mid = top+np.array([math.cos(ar)*Lb*0.5*math.cos(el), Lb*0.5*math.sin(el), math.sin(ar)*Lb*0.5*math.cos(el)])
            end = mid+np.array([math.cos(ar+rng.normal(0, 0.2))*Lb*0.5*math.cos(el*0.7), Lb*0.5*math.sin(el*0.7), math.sin(ar+rng.normal(0, 0.2))*Lb*0.5*math.cos(el*0.7)])
            for q in line(top, mid, (1.6, 1.1)) | line(mid, end, (1.0, 0.6)): wood.setdefault(q, WOOD)
            ends.append(end)
            if i % 2 == 0:       # 잔가지
                a2 = ar+rng.choice([-1, 1])*rng.uniform(0.5, 0.9); L2 = rng.uniform(5, 8)
                e2 = mid+np.array([math.cos(a2)*L2, rng.uniform(2, 4), math.sin(a2)*L2])
                for q in line(mid, e2, (0.7, 0.5)): wood.setdefault(q, WOOD)
                ends.append(e2)
        for e in ends:
            big_c = np.linalg.norm(e-top) > 9
            rx = rng.uniform(6.5, 8.5) if big_c else rng.uniform(4.5, 6); rz = rx*rng.uniform(0.8, 1.15); ry = rng.uniform(3.0, 4.0)
            leaves |= blob(e+np.array([0, 1.2, 0]), rx, ry, rz)
    else:
        th = base+int(rng.integers(3, 6))
        for y in range(base, th+1): wood[(int(round(x+lean[0]*(y-base))), y, int(round(z+lean[1]*(y-base))))] = LOG
        top = np.array([x+lean[0]*(th-base), th, z+lean[1]*(th-base)]); az0 = rng.uniform(0, 360); nb = int(rng.integers(2, 4))
        for i in range(nb):
            ar = math.radians(az0+i*(360/nb)+rng.normal(0, 25)); Lb = rng.uniform(3, 5.5)
            end = top+np.array([math.cos(ar)*Lb, rng.uniform(2, 3.5), math.sin(ar)*Lb])
            for q in line(top, end, (0.5, 0.5)): wood.setdefault(q, WOOD)
            leaves |= blob(end+np.array([0, 1.0, 0]), rng.uniform(3.4, 4.6), rng.uniform(2.0, 2.6), rng.uniform(3.4, 4.6))
    leaves -= set(wood)
    # 늘어진 잎: 덩어리 밑면 바깥 테
    lv = np.array(sorted(leaves)); cxz = np.array([x, z])
    hang = set()
    for p in leaves:
        if (p[0], p[1]-1, p[2]) in leaves or (p[0], p[1]-1, p[2]) in wood: continue
        rr = math.hypot(p[0]-x, p[2]-z)
        if rr > (5 if big else 2.5) and rng.random() < 0.33:
            for k in range(1, int(rng.integers(1, 4))+1): hang.add((p[0], p[1]-k, p[2]))
    leaves |= hang
    return wood, leaves, base
def place(tree, cells, tag):
    wood, leaves, base = tree; ok = 0; skip = 0
    for (x, y, z), b in wood.items():
        p = (y+64, z-Z0, x-X0)
        if not (0 <= p[1] < SZ and 0 <= p[2] < SX): continue
        if REPL[V[p]] and not PROT_BLOCK[V[p]]: cells[(x, y, z)] = (b, tag); ok += 1
        else: skip += 1
    # 잎 거리(원목에서 BFS, 최대 7)
    dist = {}; front = [q for q in wood]; seen = set(front); dcur = 0
    while front and dcur < 7:
        dcur += 1; nxt = []
        for (x, y, z) in front:
            for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                q = (x+dx, y+dy, z+dz)
                if q in leaves and q not in seen: seen.add(q); dist[q] = dcur; nxt.append(q)
        front = nxt
    for q in leaves:
        p = (q[1]+64, q[2]-Z0, q[0]-X0)
        if not (0 <= p[1] < SZ and 0 <= p[2] < SX) or q in cells: continue
        if REPL[V[p]] and not PROT_BLOCK[V[p]] and q in dist: cells[q] = (leaf(dist[q]), tag)
    return ok, skip
def petals(tree, cells, tag, rad, dens):
    wood, leaves, base = tree; xs = [p[0] for p in leaves]; zs = [p[2] for p in leaves]
    cx, cz = (min(xs)+max(xs))/2, (min(zs)+max(zs))/2; n = 0
    for x in range(int(cx-rad-3), int(cx+rad+4)):
        for z in range(int(cz-rad-3), int(cz+rad+4)):
            if not (0 <= x-X0 < SX and 0 <= z-Z0 < SZ) or PROT[z-Z0, x-X0]: continue
            rr = math.hypot(x-cx, z-cz); pr = dens*(1.0 if rr < rad*0.7 else max(0, 1-(rr-rad*0.7)/(rad*0.5)))
            if rng.random() > pr: continue
            g = int(H[z-Z0, x-X0]); p = (g+65, z-Z0, x-X0)
            if not GRASS[V[g+64, z-Z0, x-X0]] or not REPL[V[p]] or DOUBLE[V[p]] or (x, g+1, z) in cells: continue
            cells[(x, g+1, z)] = (petal(int(rng.integers(1, 5)), FAC[int(rng.integers(0, 4))]), tag); n += 1
    return n
cells = {}; info = []
# 1) 어머니 벚나무 자리: 선반 위, 연못 물가에서 7–13칸, 연못 북·북동쪽(분기점에서 연못 건너 보임, 남쪽 조망은 막지 않음)
cand = []
for z in range(3832, 3900):
    for x in range(1850, 1960):
        if PROT[z-Z0, x-X0] or W[z-Z0, x-X0] or not (135 <= H[z-Z0, x-X0] <= 138) or TREE[z-Z0, x-X0]: continue
        if not GRASS[V[H[z-Z0, x-X0]+64, z-Z0, x-X0]] or not flat_ok(x, z, 3, 1): continue
        dw = nd.distance_transform_edt(~W[z-Z0-20:z-Z0+21, x-X0-20:x-X0+21])[20, 20]
        if not 7 <= dw <= 13: continue
        ang = math.degrees(math.atan2(z-3865, x-1886))           # 연못 중심에서
        pen = 0 if -110 <= ang <= -10 else 6                       # 북~북동 선호
        cand.append((abs(dw-9)+pen+rng.random()*0.5, x, z))
cand.sort(); _, bx_, bz_ = cand[0]
T0 = make_tree(bx_, bz_, True); ok, sk = place(T0, cells, '어머니'); npet = petals(T0, cells, '어머니', 13, 0.45)
info.append(dict(이름='어머니 벚나무', x=bx_, z=bz_, 밑Y=int(T0[2]), 키=int(max(p[1] for p in T0[1])-T0[2]+1), 원목=ok, 잎=sum(1 for v in cells.values() if v[1] == '어머니' and names[v[0]] == 'cherry_leaves'), 꽃잎=npet, 원목건너뜀=sk))
print(info[-1])
# 2) 작은 벚나무: 선반 둘레 2 + 다른 중턱 5
def pick_small(region, n, mind, hrange, near=None, far=None):
    out = []; tries = 0
    while len(out) < n and tries < 40000:
        tries += 1
        x = int(rng.integers(region[0], region[1])); z = int(rng.integers(region[2], region[3]))
        if not (0 <= x-X0 < SX and 0 <= z-Z0 < SZ) or PROT[z-Z0, x-X0] or W[z-Z0, x-X0] or TREE[max(z-Z0-4, 0):z-Z0+5, max(x-X0-4, 0):x-X0+5].any(): continue
        h = H[z-Z0, x-X0]
        if not hrange[0] <= h <= hrange[1] or not GRASS[V[h+64, z-Z0, x-X0]] or not flat_ok(x, z, 2, 1): continue
        ring = H[max(z-Z0-7, 0):z-Z0+8, max(x-X0-7, 0):x-X0+8]
        if ring.max() > h+7 or (ring < h-12).mean() > 0.25: continue      # 좁은 틈·벼랑 끝 말고 트인 턱
        if near and not near[0] <= math.hypot(x-bx_, z-bz_) <= near[1]: continue
        allp = [(i['x'], i['z']) for i in info]+out
        if any(math.hypot(x-a, z-b) < mind for a, b in allp): continue
        out.append((x, z))
    return out
spots = [('선반 둘레', p) for p in pick_small((1830, 1975, 3815, 3915), 2, 30, (133, 140), near=(34, 58))]
spots += [('서봉 중턱', p) for p in pick_small((1560, 1740, 3640, 3960), 3, 45, (115, 185))]
spots += [('동봉 중턱', p) for p in pick_small((1830, 2010, 3640, 3820), 2, 45, (115, 185))]
for nm, (x, z) in spots:
    T = make_tree(x, z, False); tag = f'{nm}_{x}_{z}'; ok, sk = place(T, cells, tag); npet = petals(T, cells, tag, 5, 0.22)
    info.append(dict(이름=nm, x=x, z=z, 밑Y=int(T[2]), 키=int(max(p[1] for p in T[1])-T[2]+1), 원목=ok, 꽃잎=npet, 원목건너뜀=sk)); print(info[-1])
# 키 큰 풀 짝 칸: 바꾸는 칸이 키 큰 풀의 반쪽이면 다른 반쪽을 공기로
AIR = io.REG.get('minecraft:air')
for (x, y, z) in list(cells):
    p = (y+64, z-Z0, x-X0)
    if DOUBLE[V[p]]:
        half = io.REG.props[V[p]].get('half')
        q = (x, y+1, z) if half == 'lower' else (x, y-1, z)
        if q not in cells: cells[q] = (AIR, cells[(x, y, z)][1])
# 뜬 잎 검사(26방으로 원목에 이어짐)
newm = np.zeros(V.shape, bool); woodm = np.zeros(V.shape, bool)
for (x, y, z), (b, t) in cells.items():
    if names[b] != 'air': newm[y+64, z-Z0, x-X0] = True
    if names[b] in ('cherry_log', 'cherry_wood'): woodm[y+64, z-Z0, x-X0] = True
lab, n = nd.label(newm & ~np.isin(np.array(names), ['pink_petals'])[V*0+0] if False else newm, np.ones((3, 3, 3)))
float_n = 0
for k in range(1, n+1):
    m = lab == k
    if not (m & woodm).any():
        for y, z, x in zip(*np.nonzero(m)):
            key = (int(x+X0), int(y-64), int(z+Z0))
            if names[cells[key][0]] != 'pink_petals': cells.pop(key); float_n += 1
print('원목 없는 덩어리에서 뺀 칸', float_n)
out = []
for (x, y, z), (b, t) in sorted(cells.items()):
    cur = V[y+64, z-Z0, x-X0]
    if cur == b: continue
    out.append(dict(x=x, y=y, z=z, 전=io.REG.keys[cur], 후=io.REG.keys[b], 나무=t))
cnt = collections.Counter(names[io.REG.idx[c['후']]] for c in out)
print('바꿀 칸', len(out), dict(cnt))
json.dump(dict(설명='쌍둥이 산 벚꽃나무(어머니 벚나무 1 + 작은 벚나무). 전 = 지금, 후 = 바꿀 블록', 나무=info, 칸=out), open(HERE/'벚꽃_칸.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
json.dump(dict(나무=info, 바꿀칸=len(out), 후블록=dict(cnt), 뜬칸뺌=float_n, 리전=sorted({f'r.{c["x"] >> 9}.{c["z"] >> 9}.mca' for c in out})), open(HERE/'e1_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
V2 = V.copy()
for c in out: V2[c['y']+64, c['z']-Z0, c['x']-X0] = io.REG.idx[c['후']]
keys = np.array(io.REG.keys)
P0 = vox.surface(V, (X0, Z0), y_lo=55); P1 = vox.surface(V2, (X0, Z0), y_lo=55)
np.savez_compressed(HERE/'e1_전후겉.npz', x0=P0[0], y0=P0[1], z0=P0[2], k0=keys[P0[3]], t0=P0[4], x1=P1[0], y1=P1[1], z1=P1[2], k1=keys[P1[3]], t1=P1[4], origin=np.array([X0, Z0]))
print('저장')
