"""16-0 늪 개선 B '젖은 숲 무리·물가 덮개·수련' 칸 설계(세계 쓰기 0).
→ 늪숲_칸.json (칸마다 x,y,z,전,후,부분), 늪숲_수치.json, 늪숲_그루.json
 - '전' = 지금 정본. A(늪물길) 칸이 있는 열과 그 둘레 1칸에는 아무것도 넣지 않음(A·B 겹침 0).
 - 나무: 맹그로브(물가·얕은 물, 바닐라 맹그로브 꼴을 본뜬 생성: 들린 줄기·가지·사방으로 휘어 내려가 물·진흙 바닥에 닿는 뿌리·넓은 잎),
         덩굴 참나무(맵 나무 도감 참나무 소·중 + 잎 가장자리 덩굴), 짙은 참나무(도감 짙은 참나무), 고사목(도감 고사목). 자작 0. 잎 persistent=true.
 - 수련: 지금 물(윗면 Y66) 한 칸 위 공기에만, 물가 7칸 안 굽은 무리.
 - 땅 덮개: 풀·고사리·큰 고사리·이끼 깔개·반딧불이 덤불·덤불·푸른 난초(물가). 윗면이 잔디·진흙·이끼·포드졸·흙이고 위 칸(큰 고사리는 두 칸)이 공기인 곳만.
 - 지킬 곳: 흙길 3(덮개 1)·인공 4(덮개 2)·장대 마을 6(덮개 3)·설치 상자 7·학원 상자 둘레·시선 통로 3줄(나무만)."""
import sys, json, math, random, time, collections, importlib.util
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
HERE = Path(__file__).resolve().parent; UP = HERE.parent; WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
spec = importlib.util.spec_from_file_location('s3', WS/'Editing/15-2/나무/s3_배정.py'); s3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s3)
s3.load_lib(); LIB = s3.LIB
BADW = ('jungle', 'acacia', 'mangrove', 'cherry', 'pale_oak', 'birch', 'crimson', 'warped', 'azalea', 'spruce')
for t in list(LIB):
    if any(any(b_ in io.REG.names[int(i)] for b_ in BADW) for i in np.unique(LIB[t]['b'])): del LIB[t]
def pool(fam, cls_list, shapes=None):
    return [t for t, dl in LIB.items() if dl['fam'] == fam and dl['cls'] in cls_list and not dl['special'] and (shapes is None or dl['shape'] in shapes)]
def fix_detached():
    K0 = s3.luts(); fixed = {}
    for t, dl in LIB.items():
        islog = K0['LOG'][dl['b']]
        if not islog.any(): continue
        y, z, x = dl['y'][islog], dl['z'][islog], dl['x'][islog]
        g = np.zeros((y.max()+1, z.max()-z.min()+1, x.max()-x.min()+1), bool); g[y, z-z.min(), x-x.min()] = True
        lab, n = nd.label(g, np.ones((3, 3, 3), bool)); base = set(np.unique(lab[0][g[0]]).tolist()) - {0}
        det = np.array([lab[a, b_-z.min(), c-x.min()] not in base for a, b_, c in zip(y, z, x)])
        if not det.any(): continue
        lfs = dl['b'][K0['LF'][dl['b']]]
        idx = np.nonzero(islog)[0][det]
        if len(lfs): dl['b'] = dl['b'].copy(); dl['b'][idx] = np.bincount(lfs).argmax()
        else:
            keep = np.ones(len(dl['b']), bool); keep[idx] = False
            for k_ in ('x', 'y', 'z', 'b'): dl[k_] = dl[k_][keep]
        dl.pop('var', None); fixed[t] = int(det.sum())
    return fixed
print('떨어진 원목 고침', fix_detached(), flush=True)
POOL = {'oak': pool('oak', ('소', '중'), {'둥근형', '우산형(넓게 퍼짐)'}), 'dark': pool('dark', ('소', '중', '대')), 'dead': pool('dead', ('소', '중'))}
print('도감', {k: len(v) for k, v in POOL.items()}, flush=True)
d = np.load(UP/'판독_늪개선.npz'); M = np.load(UP/'늪_마스크.npz'); AM = np.load(HERE/'늪물길_마스크.npz')
X0, Z0, X1, Z1 = [int(v) for v in d['box']]
HG = d['hg'].astype(np.int32); WY = d['wy'].astype(np.int32); WET = WY > HG
SW, SEA, IW, LAND, VIL, INST = [M[k] for k in ('SW', 'SEA', 'IW', 'LAND', 'VIL', 'INST')]
ART, PATH, TREE = d['art'], d['path'], d['tree']
dist = lambda m: nd.distance_transform_edt(~m)
def box(a, b, c, e):
    m = np.zeros_like(SW); m[max(b-Z0, 0):e-Z0, max(a-X0, 0):c-X0] = True; return m
AX = nd.binary_dilation(AM['W'] | AM['NEAR'], iterations=1)          # A 열 + 둘레 1
# A 칸 목록의 열도 더함(둑 깎기 밖 진흙 칸 등)
for c in json.load(open(HERE/'늪물길_칸.json', encoding='utf8'))['칸']:
    AX[c['z']-Z0, c['x']-X0] = True
AX = nd.binary_dilation(AX, iterations=1) | AX
ACAD = box(1549, 4524, 1868, 4914)
D_PATH, D_ART, D_VIL, D_INST = dist(PATH), dist(ART), dist(VIL), dist(INST); INSTSQ = nd.binary_dilation(INST, np.ones((3, 3), bool), iterations=8)
def corridor(p, q, w):
    m = np.zeros_like(SW); n_ = int(math.dist(p, q))
    for t in np.linspace(0, 1, n_):
        x = int(p[0]+(q[0]-p[0])*t)-X0; z = int(p[1]+(q[1]-p[1])*t)-Z0
        if 0 <= z < m.shape[0] and 0 <= x < m.shape[1]: m[z, x] = True
    return dist(m) <= w/2
CORR = corridor((1907, 4112), (1800, 4600), 34) | corridor((2032, 4299), (1830, 4560), 30) | corridor((1940, 4430), (1840, 4480), 20)
NOTREE = AX | (D_PATH <= 3) | (D_ART <= 4) | (D_VIL <= 6) | INSTSQ | nd.binary_dilation(ACAD, iterations=7) | CORR | ~nd.binary_erosion(SW, iterations=3) | SEA | (dist(TREE) <= 4)
NOCOVER = AX | (D_PATH <= 1) | (D_ART <= 2) | (D_VIL <= 3) | INSTSQ | nd.binary_dilation(ACAD, iterations=7) | ~SW | SEA
def field(sig, seed):
    r = np.random.default_rng(seed).standard_normal(HG.shape).astype(np.float32); f = nd.gaussian_filter(r, sig); return f/f.std()
D_IW, D_LAND = dist(IW), dist(LAND)
DEPTH = np.where(WET, WY-HG, 0)
# ---------- 밑동 자리 ----------
rng = np.random.default_rng(1611); rnd = random.Random(1611)
CLU = 1.3*(field(22, 7)+0.6*field(8, 8))+1.8*np.clip(1-D_IW/14, 0, 1)
ELB = SW & ~NOTREE & ((LAND & (HG-66 <= 9) & (HG >= 66)) | (IW & (DEPTH <= 2) & (WY == 66) & (D_LAND <= 3)))
thr = np.quantile(CLU[ELB], 0.80); FOREST = ELB & (CLU >= thr)
pts = []; occ = np.zeros_like(SW)
class _PT:
    def __init__(s): s.p = []; s.t = None; s.n = 0
    def query_ball_point(s, q, r):
        if s.t is None or len(s.p) - s.n > 200: s.t = cKDTree(np.array(s.p)) if s.p else None; s.n = len(s.p)
        out = s.t.query_ball_point(q, r) if s.t is not None else []
        out += [i for i in range(s.n, len(s.p)) if math.dist(q, s.p[i]) < r]
        return out
pts_tree = _PT()
def pts_tree_add(q): pts_tree.p.append(q)
# 무리 꼴(토마스 과정): 무리 안 어미 자리(간격 12–22) → 어미마다 새끼 1–6그루가 정규 분포(σ 2.5–5)로 모임, 밑동끼리 최소 3칸.
# 무리 밖은 드문 외톨이(간격 18–30).
def add_pt(x, z, inF):
    wet = bool(IW[z, x]); h = int(HG[z, x])-66
    if wet or D_IW[z, x] <= 2: kind = 'mangrove'
    elif rnd.random() < 0.09: kind = 'dead'
    elif h <= 3: kind = 'oak'
    else: kind = 'dark'
    pts_tree_add((x, z)); pts.append((x+X0, z+Z0, kind, inF))
cz, cx = np.nonzero(FOREST); par = []; PA = np.zeros((20000, 2))
for i in rng.permutation(len(cz)):
    z, x = int(cz[i]), int(cx[i])
    if rng.random() > 0.08: continue
    r_ = rng.uniform(12, 22)
    if par and (np.hypot(PA[:len(par), 0]-x, PA[:len(par), 1]-z) < r_).any(): continue
    PA[len(par)] = (x, z)
    par.append((x, z))
for (px, pz) in par:
    sg = rng.uniform(2.5, 5.0)
    for _ in range(int(rng.integers(1, 7))):
        for _t in range(6):
            x = int(round(px+rng.normal(0, sg))); z = int(round(pz+rng.normal(0, sg)))
            if not (0 <= z < HG.shape[0] and 0 <= x < HG.shape[1]) or not ELB[z, x]: continue
            if pts_tree.query_ball_point((x, z), 3.0): continue
            add_pt(x, z, True); break
cz, cx = np.nonzero(ELB & ~FOREST)
for i in rng.permutation(len(cz)):
    if rng.random() > 0.0015: continue
    z, x = int(cz[i]), int(cx[i])
    if pts_tree.query_ball_point((x, z), rng.uniform(18, 30)): continue
    add_pt(x, z, False)
# 같은 간격 곧은 줄(4그루↑, ±1칸) 이 생기는 자리는 셋째 칸 빼기(B1)
def drop_rows(pts):
    XY = np.array([[p[0], p[1]] for p in pts], float); tr = cKDTree(XY); bad = set()
    for i, p in enumerate(XY):
        for j in tr.query_ball_point(p, 12):
            if j <= i or j in bad or i in bad: continue
            dv = XY[j]-p
            if np.hypot(*dv) < 3: continue
            a = tr.query_ball_point(XY[j]+dv, 1.0); b = tr.query_ball_point(XY[j]+2*dv, 1.0)
            if a and b: bad.add(a[0])
    return [p for k, p in enumerate(pts) if k not in bad], len(bad)
pts, nrow = drop_rows(pts); print('같은 간격 줄 때문에 뺀 밑동', nrow)
print('밑동 자리', len(pts), collections.Counter(p[2] for p in pts), flush=True)
# ---------- 블록 ----------
K = {}
def luts():
    n0 = len(io.REG.names)
    if K.get('n') == n0: return K
    K.update(s3.luts()); K['n'] = n0
    K['SOLIDG'] = K['G'] & ~K['WAT']
    K['COVERTOP'] = np.array([n in ('grass_block', 'mud', 'moss_block', 'podzol', 'dirt', 'coarse_dirt', 'rooted_dirt') for n in io.REG.names])
    return K
MLOG = {a: io.REG.get('minecraft:mangrove_log', axis=a) for a in 'xyz'}
MROOT = {w: io.REG.get('minecraft:mangrove_roots', waterlogged=w) for w in ('true', 'false')}
def mleaf(dd): return io.REG.get('minecraft:mangrove_leaves', distance=str(dd), persistent='true', waterlogged='false')
def vine(face): return io.REG.get('minecraft:vine', **{k: ('true' if k == face else 'false') for k in ('east', 'north', 'south', 'up', 'west')})
WATER = io.REG.get('minecraft:water', level='0'); MUDB = io.REG.get('minecraft:mud')
LILY = io.REG.get('minecraft:lily_pad')
COV = {'fern': io.REG.get('minecraft:fern'), 'short_grass': io.REG.get('minecraft:short_grass'), 'moss_carpet': io.REG.get('minecraft:moss_carpet'),
       'firefly_bush': io.REG.get('minecraft:firefly_bush'), 'bush': io.REG.get('minecraft:bush'), 'blue_orchid': io.REG.get('minecraft:blue_orchid'),
       'large_fern_l': io.REG.get('minecraft:large_fern', half='lower'), 'large_fern_u': io.REG.get('minecraft:large_fern', half='upper')}
PERS = {}
def pers(i):
    if i in PERS: return PERS[i]
    nmx = io.REG.names[i]
    if nmx.endswith('_leaves'):
        pr = dict(io.REG.props[i]); pr['persistent'] = 'true'; PERS[i] = io.REG.get('minecraft:'+nmx, **pr)
    else: PERS[i] = i
    return PERS[i]
DIR4 = [(1, 0, 'west'), (-1, 0, 'east'), (0, 1, 'north'), (0, -1, 'south')]      # 덩굴 칸 = 잎 + (dx,dz) → 덩굴이 붙는 면(잎 쪽)
def mangrove(V, lx, lz, K):
    """바닐라 맹그로브 꼴 본뜸. 성공하면 [(y,z,x,id)] 돌려줌"""
    HY, HZ, HX = V.shape
    col = V[:, lz, lx]
    g = K['SOLIDG'][col]; gy = HY-1-np.argmax(g[::-1])
    wtop = gy
    while wtop+1 < HY and K['WAT'][col[wtop+1]]: wtop += 1
    if wtop-gy > 2: return None
    yb = wtop+1+rnd.randint(1, 3)                      # 들린 줄기 밑
    h = rnd.randint(5, 8)
    out = {}
    def put(y, z, x, b, okwater=False):
        if not (0 <= y < HY and 2 <= z < HZ-2 and 2 <= x < HX-2): return False
        cur = V[y, z, x]
        if K['A'][cur] or K['SOFT'][cur] or (okwater and K['WAT'][cur] and io.REG.names[cur] == 'water'):
            out[(y, z, x)] = b; return True
        return (y, z, x) in out
    for y in range(yb, yb+h):
        if not put(y, lz, lx, MLOG['y']): return None
    tops = [(yb+h-1, lz, lx)]
    # 가지 1–2: 비스듬히 위로
    for _ in range(rnd.randint(1, 2)):
        y0 = rnd.randint(yb+2, yb+h-2); dx, dz = rnd.choice([(1, 0), (-1, 0), (0, 1), (0, -1)]); x, z, y = lx, lz, y0
        for s in range(rnd.randint(2, 3)):
            x += dx; z += dz
            if not put(y, z, x, MLOG['x' if dx else 'z']): return None
            y += 1
            if not put(y, z, x, MLOG['y']): return None
        tops.append((y, z, x))
    # 뿌리: 줄기 밑에서 바닥까지, 사방 3–5줄이 밖으로 휘며 내려감
    roots = [(0, 0)] + rnd.sample([(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)], rnd.randint(3, 5))
    for (dx, dz) in roots:
        x, z, y = lx, lz, yb-1
        steps = 0 if (dx, dz) == (0, 0) else rnd.randint(1, 3)
        for s in range(steps):
            x += dx; z += dz
            w = 'true' if K['WAT'][V[y, z, x]] else 'false'
            if not put(y, z, x, MROOT[w], True): return None
            y -= 1
        n_ = 0
        while True:
            cur = V[y, z, x]
            if K['SOLIDG'][cur]: break                   # 바닥(진흙·흙)에 닿음
            w = 'true' if K['WAT'][cur] else 'false'
            if not put(y, z, x, MROOT[w], True): return None
            y -= 1; n_ += 1
            if n_ > 7: return None
        gn = io.REG.names[V[y, z, x]]
        if gn in ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block'): out[(y, z, x)] = MUDB      # 뿌리가 닿는 땅은 진흙
        elif gn not in ('mud', 'clay', 'muddy_mangrove_roots'): return None
    for (y, z, x), b in list(out.items()):
        if b in MROOT.values() and (y-1, z, x) not in out and io.REG.names[V[y-1, z, x]] in ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block'):
            out[(y-1, z, x)] = MUDB
    # 잎: 가지·줄기 끝마다 넓은 덩이
    leaves = set()
    for (ty, tz, tx) in tops:
        rx = rnd.uniform(2.6, 3.8)
        for dy in range(-2, 3):
            for dz in range(-4, 5):
                for dx in range(-4, 5):
                    rr = math.sqrt((dx/rx)**2+(dz/rx)**2+(dy/1.8)**2)
                    if rr <= 1.0 and not (rr > 0.85 and rnd.random() < 0.45):
                        leaves.add((ty+dy+1, tz+dz, tx+dx))
    for (y, z, x) in leaves:
        if (y, z, x) in out: continue
        put(y, z, x, -1)
    # 잎 distance: 원목에서 6방 거리
    logs = [k for k, b in out.items() if b in MLOG.values()]
    lf = {k for k, b in out.items() if b == -1}
    distm = {k: 0 for k in logs}; fr = list(logs)
    while fr:
        nf = []
        for (y, z, x) in fr:
            for dy, dz, dx in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                k = (y+dy, z+dz, x+dx)
                if k in lf and k not in distm: distm[k] = distm[(y, z, x)]+1; nf.append(k)
        fr = nf
    for k in lf:
        if k in distm and distm[k] <= 6: out[k] = mleaf(distm[k])
        else: del out[k]
    # 덩굴 몇 줄
    for (y, z, x) in rnd.sample(sorted(k for k in out if io.REG.names[out[k]] == 'mangrove_leaves'), min(4, len(lf)//10)):
        dx, dz, face = rnd.choice(DIR4); x2, z2 = x+dx, z+dz
        for yy in range(y, y-rnd.randint(1, 4), -1):
            if (yy, z2, x2) in out or not (0 <= z2 < HZ and 0 <= x2 < HX) or not K['A'][V[yy, z2, x2]]: break
            out[(yy, z2, x2)] = vine(face)
    return [(y, z, x, b) for (y, z, x), b in out.items()]
for _f in ('east', 'north', 'south', 'west'): vine(_f)
for _d in range(1, 8): mleaf(_d)
def add_vines(V, placed_leaf, K, nogo, p=0.10):
    res = []
    HY, HZ, HX = V.shape
    for (y, z, x) in placed_leaf:
        if rnd.random() > p: continue
        dx, dz, face = rnd.choice(DIR4); x2, z2 = x+dx, z+dz
        if not (0 <= z2 < HZ and 0 <= x2 < HX) or nogo(np.array([z2]), np.array([x2])).any(): continue
        for yy in range(y, y-rnd.randint(1, 5), -1):
            if not K['A'][V[yy, z2, x2]] or not K['A'][V[yy-1, z2, x2]]: break
            V[yy, z2, x2] = vine(face); res.append((yy, z2, x2))
    return res
WIN, MG = 128, 24
tiles = sorted({(p[0]//WIN*WIN, p[1]//WIN*WIN) for p in pts}, key=lambda t: (t[1], t[0]))
CELLS = {}; placed = []; st = collections.Counter(); t0 = time.time()
for (wx, wz) in tiles:
    V0, (OX, OZ) = L.read_box(wx-MG, wz-MG, wx+WIN+MG-1, wz+WIN+MG-1)
    V = V0.copy(); HY, HZ, HX = V.shape
    for (x, y, z), (a, b, p) in CELLS.items():
        if OX <= x < OX+HX and OZ <= z < OZ+HZ: V[y+64, z-OZ, x-OX] = s3.pkey(b)
    Vp = V.copy(); K_ = luts(); Hg = s3.ground(V, K_)
    sz0, sx0 = OZ-Z0, OX-X0
    def nogo(zl, xl):          # 창 칸 → 지킬 곳(2D)
        gz, gx = zl+sz0, xl+sx0
        return (gz < 0) | (gz >= SW.shape[0]) | (gx < 0) | (gx >= SW.shape[1]) | NOTREE[np.clip(gz, 0, SW.shape[0]-1), np.clip(gx, 0, SW.shape[1]-1)]
    for (x, z, kind, inF) in [p for p in pts if wx <= p[0] < wx+WIN and wz <= p[1] < wz+WIN]:
        lx, lz = x-OX, z-OZ; K_ = luts(); done = False
        if kind == 'mangrove':
            for _ in range(3):
                res = mangrove(V, lx, lz, K_)
                if res is None: st['맹그로브실패'] += 1; continue
                ys, zs_, xs_ = np.array([r[0] for r in res]), np.array([r[1] for r in res]), np.array([r[2] for r in res])
                if nogo(zs_, xs_).any(): st['지킬곳닿음'] += 1; break
                for (y, z_, x_, b) in res: V[y, z_, x_] = b
                placed.append(dict(x=x, z=z, kind='맹그로브', 칸=len(res))); done = True; break
        else:
            cands = list(POOL[kind]); rnd.shuffle(cands)
            for t in cands[:6]:
                dl = LIB[t]; rr = rnd.randrange(4); vx, vz, vb = s3.variant(t, rr); islog = K_['LOG'][vb]
                gy = Hg[lz, lx]
                if gy <= 0: continue
                Xl, Zl, Yl = vx+lx, vz+lz, dl['y']+gy+1
                if (Xl < 0).any() or (Xl >= HX).any() or (Zl < 0).any() or (Zl >= HZ).any(): st['창밖'] += 1; continue
                if nogo(Zl, Xl).any(): st['지킬곳닿음'] += 1; continue
                cur = V[Yl, Zl, Xl]
                if K_['WAT'][cur].any(): st['물닿음'] += 1; continue
                if (K_['LF'][cur] | K_['LOG'][cur]).sum() > 0.20*len(cur): st['나무겹침'] += 1; continue
                free = K_['A'][cur] | K_['SOFT'][cur] | K_['EX'][cur]
                if (islog & ~free).any(): st['줄기막힘'] += 1; continue
                if (~free & ~islog).sum() > 0.15*(~islog).sum(): st['잎막힘'] += 1; continue
                bl = (dl['y'] == 0) & islog; bad = False
                for xx, zz in zip(Xl[bl], Zl[bl]):
                    if not K_['SOLIDG'][V[gy, zz, xx]] or K_['WAT'][V[gy+1, zz, xx]]: bad = True; break
                if bad: st['밑동뜸'] += 1; continue
                Yi, Zi, Xi, Bi = Yl[free], Zl[free], Xl[free], vb[free]
                dbl = K_['DBL'][cur[free]]
                for yy, zz, xx in zip(Yi[dbl], Zi[dbl], Xi[dbl]):
                    for oy in (-1, 1):
                        if K_['DBL'][V[yy+oy, zz, xx]]: V[yy+oy, zz, xx] = io.AIR
                V[Yi, Zi, Xi] = np.array([pers(int(b)) for b in Bi])
                if kind == 'oak':
                    lfp = [(int(a), int(b_), int(c)) for a, b_, c, isl in zip(Yi, Zi, Xi, K_['LF'][V[Yi, Zi, Xi]]) if isl]
                    K_ = luts(); add_vines(V, lfp, K_, nogo)
                placed.append(dict(x=x, z=z, kind={'oak': '덩굴 참나무', 'dark': '짙은 참나무', 'dead': '고사목'}[kind], t=t, cls=dl['cls'], h=dl['h'])); done = True; break
        if not done: st['못심음'] += 1
    # 원목에 안 닿은 새 잎 걷기
    K_ = luts(); newm = V != Vp
    TL = K_['LOG'][V] | K_['LF'][V]
    lab, n = nd.label(TL, np.ones((3, 3, 3), bool))
    if n:
        hl = np.zeros(n+1, bool); hl[np.unique(lab[K_['LOG'][V]])] = True; hl[0] = True
        orph = K_['LF'][V] & ~hl[lab] & newm
        st['줄기없는잎걷음'] += int(orph.sum()); V[orph] = Vp[orph]
    # 받침 없는 덩굴 걷기(위가 같은 면 덩굴도 아니고 붙은 면이 잎·단단한 칸도 아님)
    for _ in range(6):
        vz, vy_, vx_ = None, None, None
        vm = np.array([io.REG.names[i] == 'vine' for i in range(len(io.REG.names))])[V] & newm
        rm = 0
        for yy, zz, xx in zip(*np.nonzero(vm)):
            pr = io.REG.props[V[yy, zz, xx]]; face = [k for k in ('east', 'west', 'north', 'south') if pr.get(k) == 'true'][0]
            ox, oz = {'east': (1, 0), 'west': (-1, 0), 'north': (0, -1), 'south': (0, 1)}[face]
            sup = V[yy, zz+oz, xx+ox]; K_ = luts()
            if K_['LF'][sup] or K_['G'][sup] or K_['LOG'][sup]: continue
            if V[yy+1, zz, xx] == V[yy, zz, xx]: continue
            V[yy, zz, xx] = Vp[yy, zz, xx]; rm += 1
        st['받침없는덩굴걷음'] += rm
        if not rm: break
    ch = np.nonzero(V != Vp)
    for yy, zz, xx in zip(*ch):
        key = (int(xx+OX), int(yy-64), int(zz+OZ))
        nb = io.REG.keys[int(V[yy, zz, xx])]
        if key in CELLS: CELLS[key] = (CELLS[key][0], nb, '나무')
        else: CELLS[key] = (io.REG.keys[int(V0[yy, zz, xx])], nb, '나무')
    st['창'] += 1
    print('창', st['창'], '/', len(tiles), '그루', len(placed), '칸', len(CELLS), f'{time.time()-t0:.0f}s', flush=True)
# ---------- 수련·덮개(창마다 정본 + 나무 칸 얹고) ----------
LILYM = IW & ~AX & (WY == 66) & (D_LAND <= 7) & (field(4, 9) > 0.9) & (D_VIL > 3) & (D_ART > 2) & ~INSTSQ
PATCH = field(10, 11)+0.5*field(3, 12)
dens = np.clip(0.42+0.30*PATCH, 0.0, 0.95)                # 덮개 밀도(굽은 무리, 평균 ~0.45 + 기존 덮개)
SPN = field(7, 13); SPN2 = field(5, 14)
RNG = np.random.default_rng(23).random(HG.shape)
COVM = LAND & ~NOCOVER & (d['soft'] == 0) & (RNG < dens)
cov_tiles = sorted({((x+X0)//WIN*WIN, (z+Z0)//WIN*WIN) for z, x in zip(*np.nonzero(COVM | LILYM))}, key=lambda t: (t[1], t[0]))
for (wx, wz) in cov_tiles:
    V0, (OX, OZ) = L.read_box(wx, wz, wx+WIN-1, wz+WIN-1)
    V = V0.copy(); HY, HZ, HX = V.shape
    for (x, y, z), (a, b, p) in CELLS.items():
        if OX <= x < OX+HX and OZ <= z < OZ+HZ: V[y+64, z-OZ, x-OX] = s3.pkey(b)
    Vp = V.copy(); K_ = luts()
    sz0, sx0 = OZ-Z0, OX-X0
    G_ = K_['G'][V]; top = HY-1-np.argmax(G_[::-1], 0)
    for zl in range(HZ):
        for xl in range(HX):
            gz, gx = zl+sz0, xl+sx0
            if not (0 <= gz < SW.shape[0] and 0 <= gx < SW.shape[1]): continue
            if LILYM[gz, gx]:
                col = V[:, zl, xl]; y = 66+64
                if io.REG.names[col[y]] == 'water' and K_['A'][col[y+1]] and K_['A'][col[y+2]] and K_['A'][col[y+3]]: V[y+1, zl, xl] = LILY; st['수련'] += 1
                continue
            if not COVM[gz, gx]: continue
            t_ = top[zl, xl]; col = V[:, zl, xl]
            if not K_['COVERTOP'][col[t_]] or not K_['A'][col[t_+1]]: continue
            low = HG[gz, gx]-66 <= 1; nearw = D_IW[gz, gx] <= 4; tb = io.REG.names[col[t_]]
            s, s2 = SPN[gz, gx], SPN2[gz, gx]
            if nearw and s2 > 1.1: k = 'blue_orchid'
            elif (tb in ('mud', 'moss_block') or low) and s > 0.3: k = 'moss_carpet'
            elif s > 0.9: k = 'large_fern' if K_['A'][col[t_+2]] else 'fern'
            elif s > -0.1: k = 'fern'
            elif s2 > 1.3: k = 'firefly_bush'
            elif s2 < -1.4: k = 'bush'
            else: k = 'short_grass'
            if k == 'large_fern': V[t_+1, zl, xl] = COV['large_fern_l']; V[t_+2, zl, xl] = COV['large_fern_u']
            else: V[t_+1, zl, xl] = COV[k]
            st['덮개_'+k] += 1
    ch = np.nonzero(V != Vp)
    for yy, zz, xx in zip(*ch):
        key = (int(xx+OX), int(yy-64), int(zz+OZ))
        nb = io.REG.keys[int(V[yy, zz, xx])]; part = '수련' if nb.endswith('lily_pad') else '덮개'
        CELLS[key] = (io.REG.keys[int(V0[yy, zz, xx])], nb, part)
print('수련·덮개 끝', dict(st), f'{time.time()-t0:.0f}s', flush=True)
cells = [dict(x=x, y=y, z=z, 전=a, 후=b, 부분=p) for (x, y, z), (a, b, p) in sorted(CELLS.items(), key=lambda kv: (kv[0][2], kv[0][0], kv[0][1])) if a != b]
json.dump(dict(칸=cells), open(HERE/'늪숲_칸.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
json.dump(placed, open(HERE/'늪숲_그루.json', 'w', encoding='utf8'), ensure_ascii=False)
# 같은 간격 검사(Clark-Evans): 심은 밑동
P = np.array([[p['x'], p['z']] for p in placed], float); tr = cKDTree(P); dd, _ = tr.query(P, 2)
area = float(ELB.sum()); R_ce = float(dd[:, 1].mean()/(0.5/math.sqrt(len(P)/area)))
cov_n = sum(1 for c in cells if c['부분'] == '덮개' and not c['후'].endswith('upper]'))
out = dict(칸=len(cells), 부분=dict(collections.Counter(c['부분'] for c in cells)), 그루=len(placed), 종류=dict(collections.Counter(p['kind'] for p in placed)),
           도감크기=dict(collections.Counter(p.get('cls', '맹그로브') for p in placed)), 거름=dict(st), 클라크에반스R=round(R_ce, 2),
           덮개_새칸=cov_n, 땅덮개_전=round(float((d['soft'][LAND] > 0).mean())*100, 1), 땅덮개_후=round(float(((d['soft'][LAND] > 0).sum()+cov_n)/LAND.sum())*100, 1),
           자작=sum('birch' in c['후'] for c in cells), 리전=sorted({f"r.{c['x']>>9}.{c['z']>>9}.mca" for c in cells}), 최고Y=max(c['y'] for c in cells))
json.dump(out, open(HERE/'늪숲_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False))
