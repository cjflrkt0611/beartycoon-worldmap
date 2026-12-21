"""21-1 바람이 시작하는 곳 A안 물길 설계(읽기만): 고원 위 샘·시내 → 곶 끝 폭포(절벽에 파인 물받이 골) → 곶 밑에 이미 있는 계단 웅덩이(높이 9)와 합침.
물높이: 고원 W0=131, 물받이 W1=9(이미 있는 웅덩이와 같은 높이). 이미 있는 물은 바꾸지 않고, 그 옆 둑을 공기로 만들지 않음. 모든 물은 고인 물(source), 떨어지는 곳만 떨어지는 물(level 8)을 미리 놓음.
→ QA/21-1/물길.json(고칠 칸), QA/21-1/물길_요약.json"""
import sys, json, math, collections; from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import numpy as np, b94_lib as L, b31_io as io, scan151
from scipy import ndimage as ndi
X0, Z0, X1, Z1 = 5040, 2170, 5400, 2560
V, (ox, oz) = L.read_box(X0, Z0, X1, Z1); V0 = V.copy(); T = scan151.tables(); NM = np.array(io.REG.names).astype(str)
ny, nzz, nxx = V.shape; W0, W1, W2 = 131, 9, -9
G = lambda n, **p: io.REG.get('minecraft:'+n, **p)
AIR, WAT, FALL = G('air'), G('water', level='0'), G('water', level='8')
for n in ('gravel', 'sand', 'clay', 'dirt', 'grass_block', 'stone', 'mossy_cobblestone', 'andesite', 'cobblestone', 'coarse_dirt', 'mud', 'sugar_cane', 'lily_pad', 'moss_block', 'tuff'): G(n)
G('water', level='1')
def tabs():
    global T, NM, lg; T = scan151.tables(); NM = np.array(io.REG.names).astype(str); lg = (np.char.endswith(NM, '_log') | np.char.endswith(NM, '_wood'))
tabs()
soft = lambda v: (T['air'] | T['plant'])[v]
solid = lambda v: ~(T['air'] | T['plant'] | T['leaf'] | T['fluid'])[v]
def top(x, z):
    c = V[:, z-oz, x-ox]; s = solid(c); s &= ~lg[c]; i = np.nonzero(s)[0]; return int(i.max())-64 if len(i) else -64
TOP = np.array([[top(x, z) for x in range(ox, ox+nxx)] for z in range(oz, oz+nzz)])
TOP0 = TOP.copy(); art = T['art'][V].any(0)
OLDW = (T['fluid'][V]); PROT = ndi.binary_dilation(OLDW.any(0), iterations=3)   # 이미 있는 물(16-0 계단 웅덩이 등) 둘레 3칸은 건드리지 않음
rng = np.random.default_rng(211)
noise = lambda s: (lambda a: (a-a.mean())/a.std())(ndi.gaussian_filter(rng.standard_normal((nzz, nxx)), s))
N3, N8 = noise(3), noise(8)
water = np.zeros(V.shape, bool); fall = set(); log = collections.Counter(); SK = collections.Counter()
OLDWY = OLDW & (V == G('water', level='0')) | OLDW
def setb(x, y, z, b):
    zi, xi, yi = z-oz, x-ox, y+64
    if OLDW[yi, zi, xi] and not T['fluid'][b] if b < len(T['fluid']) else OLDW[yi, zi, xi]: log['있는 물이라 건너뜀'] += 1; SK[(x//16*16, z//16*16)] += 1; return
    if b == AIR and not OLDW[yi, zi, xi] and any(OLDW[yi, zi+dz, xi+dx] for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= zi+dz < nzz and 0 <= xi+dx < nxx): log['있는 물 둑이라 건너뜀'] += 1; SK[(x//16*16, z//16*16)] += 1; return
    if b == AIR and not OLDW[yi, zi, xi] and yi+1 < ny and OLDW[yi+1, zi, xi]: log['있는 물 바닥이라 건너뜀'] += 1; return
    V[y+64, z-oz, x-ox] = b
def getb(x, y, z): return V[y+64, z-oz, x-ox]
def carve_col(x, z, ylo, yhi):
    for y in range(ylo, yhi+1):
        v = getb(x, y, z)
        if not T['air'][v]: setb(x, y, z, AIR); log['파냄'] += 1
def channel(pts, rad, wl, depth, bankslope=1.0, fillbank=True, name=''):
    """중심선 pts를 따라 반지름 rad(배열) 물길: 물 wl까지, 바닥 wl-depth(가운데)…, 둑 위는 비스듬히 깎고 낮으면 둑을 쌓음."""
    P = np.array(pts, float); cells = {}
    for i, (x, z) in enumerate(P):
        r = rad[i]; R = int(r+8)
        for dz in range(-R, R+1):
            for dx in range(-R, R+1):
                X, Z = int(round(x))+dx, int(round(z))+dz; dd = math.hypot(X-x, Z-z)
                if (X, Z) not in cells or dd-r < cells[(X, Z)][0]: cells[(X, Z)] = (dd-r, r)
    for (X, Z), (e, r) in cells.items():
        if not (ox <= X < ox+nxx and oz <= Z < oz+nzz): continue
        zi, xi = Z-oz, X-ox; t = TOP[zi, xi]
        if e <= 0:                      # 물 칸
            bed = wl - max(1, int(round(depth*min(1, -e/max(r, 1)+.35)+.3*N3[zi, xi])))
            carve_col(X, Z, wl+1, max(t, wl+1)+3)
            for y in range(bed+1, wl+1): setb(X, y, Z, WAT); water[y+64, zi, xi] = True
            b = 'gravel' if N3[zi, xi] > .4 else 'sand' if N3[zi, xi] < -.6 else 'clay' if N8[zi, xi] > 1 else 'gravel'
            for y in range(bed-1, bed+1):
                if not solid(getb(X, y, Z)) or NM[getb(X, y, Z)] in ('grass_block', 'dirt', 'podzol', 'stone', 'andesite', 'coarse_dirt'): setb(X, y, Z, G(b))
            TOP[zi, xi] = bed
        elif e < 8:                     # 둑: 물보다 1칸 위에서 비스듬히
            lim = wl+1+int(e*bankslope)
            if t > lim and not art[zi, xi]:
                carve_col(X, Z, lim+1, t); setb(X, lim, Z, G('grass_block') if e > 1.5 else G('sand' if N3[zi, xi] < 0 else 'gravel')); TOP[zi, xi] = lim
            if fillbank and t < wl+1 and e < 2.5:       # 둑이 물보다 낮으면 쌓음
                for y in range(t+1, wl+2): setb(X, y, Z, G('dirt')); log['둑 쌓음'] += 1
                setb(X, wl+1, Z, G('grass_block')); TOP[zi, xi] = wl+1
def smooth_line(p, n=400, wig=0., wl=36.):
    p = np.array(p, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; u = np.linspace(0, s[-1], n)
    q = np.c_[np.interp(u, s, p[:, 0]), np.interp(u, s, p[:, 1])]; q = ndi.gaussian_filter1d(q, 6, axis=0, mode='nearest')
    if wig:
        t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; nrm = np.c_[-t[:, 1], t[:, 0]]; taper = np.clip(np.sin(np.pi*u/u[-1]), 0, 1)**.7
        q += nrm*(wig*np.sin(2*np.pi*u/wl+.7)*taper)[:, None]
    return q
S = {}
# ① 고원 위 시내
path = np.load(WS/'QA/21-1/시내길.npy')
up = smooth_line(path, 300, wig=3.2, wl=34)
edge = ndi.distance_transform_edt(TOP0 >= 128)
def pull(q, need):          # 가장자리까지 거리가 need보다 짧으면 안쪽(거리 늘어나는 쪽)으로 옮김
    gz, gx = np.gradient(edge)
    for i in range(len(q)):
        for _ in range(12):
            zi, xi = int(round(q[i, 1]))-oz, int(round(q[i, 0]))-ox
            if edge[zi, xi] >= need[i] or i >= len(q)-4: break
            g = np.array([gx[zi, xi], gz[zi, xi]]); q[i] += .7*g/(np.linalg.norm(g)+1e-9)
    return ndi.gaussian_filter1d(q, 3, axis=0, mode='nearest')
# 곶 끝 쪽 마지막: 남쪽 가장자리까지 곧게 이어 붙임
tip = up[-1]; lipx = int(round(tip[0]))
ext = [tip+np.array([0, k]) for k in np.arange(.5, 6, .5) if TOP[int(round(tip[1]+k))-oz, lipx-ox] >= 130]
up = np.r_[up, np.array(ext)] if ext else up
rad = np.clip(1.4+.25*np.sin(np.linspace(0, 9, len(up)))+np.linspace(0, 1.0, len(up)), 1.2, 2.6)
up = pull(up, rad+4.5); rad = np.minimum(rad, np.array([edge[int(round(z))-oz, int(round(x))-ox]-3.5 for x, z in up]).clip(1.2, 9)); rad[-12:] = 2.5
channel(up, rad, W0, 2, name='고원 시내')
# 샘: 시작 둥근 못 + 둘레 돌
sx, sz = up[0]; channel([(sx, sz)], [3.3], W0, 3)
for a in np.linspace(0, 2*np.pi, 15, endpoint=False):
    if rng.random() < .55:
        X, Z = int(round(sx+5*math.cos(a))), int(round(sz+5*math.sin(a))); y = TOP[Z-oz, X-ox]
        if y < W0: continue
        setb(X, y+1, Z, G(rng.choice(['mossy_cobblestone', 'andesite', 'cobblestone', 'mossy_cobblestone']))); log['샘 돌'] += 1
# ② 폭포 자리: 시내 끝 칸 중 남쪽 이웃이 절벽(높이 < 125)인 칸 = 물턱, 그 남쪽 칸 = 떨어지는 줄기
lip = []
for zi, xi in zip(*np.nonzero(water[W0+64])):
    if TOP0[zi+1, xi] < 125 and not water[W0+64, zi+1, xi]: lip.append((xi+ox, zi+1+oz))
lip = sorted(set(lip)); S['물턱 칸'] = len(lip); lz = int(np.median([q[1] for q in lip])); lx = int(np.mean([q[0] for q in lip]))
# 물받이 골(절벽에 파인 반원 골): 위는 좁고 아래로 넓게, 밑은 W1 물
for y in range(W1-4, W0+1):
    f = (y-(W1-4))/(W0-(W1-4)); rx = 8-4.5*f+0.6*math.sin(y/7); rz = 11-7.6*f; cz = lz+9-6*f
    for z in range(int(cz-rz)-1, int(cz+rz)+2):
        for x in range(int(lx-rx)-1, int(lx+rx)+2):
            if ((x-lx)/rx)**2+((z-cz)/rz)**2 <= 1 and z >= lz - (0 if y > 100 else 4):
                if y <= W1: 
                    if y >= W1-3+(((x-lx)/rx)**2+((z-cz)/rz)**2 > .6): setb(x, y, z, WAT); water[y+64, z-oz, x-ox] = True
                    else: setb(x, y, z, G('gravel' if rng.random() < .6 else 'stone'))
                elif not T['air'][getb(x, y, z)] and not water[y+64, z-oz, x-ox]: setb(x, y, z, AIR); log['골 파냄'] += 1
for x, z in lip:                                   # 떨어지는 줄기
    for y in range(W1+1, W0+1): setb(x, y, z, G('water', level='1') if y == W0 else FALL); fall.add((x, y, z))
S['폭포 높이'] = W0-W1; S['폭포 폭'] = len({q[0] for q in lip})
tabs()
for y, zi, xi in zip(*np.nonzero(V != V0)):
    pass
dirtlike = np.isin(NM, ['dirt', 'coarse_dirt', 'grass_block', 'podzol', 'rooted_dirt'])
for y in range(W1+64, W0+64):
    sl = V[y]; ex = dirtlike[sl] & (np.roll(T['air'][V[y]] & (V[y] != V0[y]) | (T['air'][V[y]] & T['air'][V0[y]] == False) & T['air'][V[y]], 1, 0) | np.roll(T['air'][V[y]], -1, 0) | np.roll(T['air'][V[y]], 1, 1) | np.roll(T['air'][V[y]], -1, 1))
    near = ndi.binary_dilation((V[y] != V0[y]), iterations=2)
    for zi, xi in zip(*np.nonzero(ex & near & ~PROT)):
        if y-64 > 12 and not T['air'][V[y+1, zi, xi]]: V[y, zi, xi] = G('stone' if N3[zi, xi] > -.4 else 'andesite'); log['드러난 흙→돌'] += 1
tabs()
# 샐 자리 고치기
for rep in range(3):
    fixn = collections.Counter()
    for y, zi, xi in zip(*np.nonzero(water)):
        for dy, dz, dx in ((-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            a, b, c = y+dy, zi+dz, xi+dx
            if not (0 <= b < nzz and 0 <= c < nxx) or not T['air'][V[a, b, c]] or (c+ox, a-64, b+oz) in fall: continue
            k = a
            while k > 0 and T['air'][V[k, b, c]]: k -= 1
            if water[k, b, c] and dy == 0:
                for q in range(k+1, a+1): V[q, b, c] = FALL; fall.add((c+ox, q-64, b+oz))
                fixn['떨어지는 물로'] += 1
            else: V[a, b, c] = G('stone' if a-64 > 60 else 'dirt'); fixn['막음'] += 1
    log.update({'샐 자리 '+k_: v for k_, v in fixn.items()})
    if not fixn: break
# 물 둘레가 새는지: 물 칸의 옆·아래가 공기(계획 밖)
leak = 0; LK = collections.Counter()
for y, zi, xi in zip(*np.nonzero(water)):
    for dy, dz, dx in ((-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        a, b, c = y+dy, zi+dz, xi+dx
        if 0 <= b < nzz and 0 <= c < nxx and T['air'][V[a, b, c]] and (c+ox, a-64, b+oz) not in fall: leak += 1; LK[(int(c+ox)//4*4, int(a-64), int(b+oz)//4*4, (dy, dz, dx))] += 1
S['샐 자리'] = leak; print(LK.most_common(30))
# 묻힌 식물 정리: 새 블록 위에 남은 키 큰 풀 윗부분
out = []
ch = np.nonzero(V != V0)
for y, zi, xi in zip(*ch):
    out.append(dict(x=int(xi+ox), y=int(y-64), z=int(zi+oz), 전=io.REG.keys[V0[y, zi, xi]], 후=io.REG.keys[V[y, zi, xi]]))
S['칸'] = len(out); S.update(log); S['물턱'] = (lx, lz)
S['나무 칸 건드림'] = int(sum(lg[V0[y, zi, xi]] or T['leaf'][V0[y, zi, xi]] for y, zi, xi in zip(*ch)))
S['인공 칸 건드림'] = int(sum(T['art'][V0[y, zi, xi]] for y, zi, xi in zip(*ch)))
json.dump(out, open(WS/'QA/21-1/물길.json', 'w', encoding='utf8'), ensure_ascii=False)
json.dump({k: (v if not isinstance(v, (np.integer,)) else int(v)) for k, v in S.items()}, open(WS/'QA/21-1/물길_요약.json', 'w', encoding='utf8'), ensure_ascii=False, default=str)
print(S); print(SK.most_common(12))
