"""14-0 3단계 적용(사용자 승인 12/03: 길 C 추천 · 스폰 3082,170,3219 동쪽 · 분수 나무 t072·t082 섞음 · 바깥 진입로까지 · t367 0.7배).
순서(타일 512×512 + 둘레 16칸):
 1) 지면 다듬기: 사용자 WorldEdit로 바뀐 땅(설치 전 작업장 세계와 높이 다름) 중 ①같은 높이로 되풀이되는 1칸 계단 띠는 높이를 부드럽게 + 잡음(최대 ±3칸)
    ②드러난 돌·흙·조약돌 윗면은 잔디(+흙). 지킴: 건물 상자+3, 길+2, 밭·오두막+3, 물+2, 나무 줄기+2, t367 자리, 동굴 천장 5칸.
    새로 깐 잔디에 지면 식물 40%(풀·고사리·꽃 섞음).
 2) 길: 14-0_길시안.apply(variant C). 길 칸에 줄기가 걸리는 샘플 나무는 통째 걷음.
 3) t367(0.7배, 270°) 밑동 3070,3219, 뿌리 밑 빈칸은 흙으로 메움. 건물 상자 안 칸은 놓지 않음.
 4) 분수 나무: 분수 위 참나무 4그루 걷고 t072·t082 번갈아(같은 밑동), 덤불 4개 그대로.
 5) 나무 +25%(734 → +184): 건물 사이(상자에서 4–12칸, 문 앞 5칸·길 2칸 비움)에 먼저, 남으면 고원 숲 가장자리. 참나무 샘플(09-4와 같은 목록)·북쪽 가문비, 자작 금지.
 6) 스폰 3082,(길 높이+1),3219, 동쪽 보기(yaw -90 그대로).
 7) 떠 있는 잎 지움.
실행: python -I CLI작업장/Source/14-0_적용.py [plan|write]"""
import sys, json, gzip, math, time, shutil, collections, importlib.util, subprocess
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower():
    sys.exit('게임(javaw)이 켜져 있어 쓰지 않음')
QA = WS/'QA/14-0'; PV = WS/'Preview/14-0'; ED = WS/'Editing/14-0'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
spec = importlib.util.spec_from_file_location('road', WS/'Source/14-0_길시안.py'); road = importlib.util.module_from_spec(spec); spec.loader.exec_module(road)
R = np.load(ED/'길.npz'); RX0, RZ0 = [int(v) for v in R['origin']]
ROAD, RING, G, BOXM, tree0, wet, farm = R['ROAD'], R['RING'], R['G'], R['BOXM'], R['tree'], R['wet'], R['farm']
SZ, SX = G.shape
WR = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
TILE = 512; MG = 48
TILES = [(x, z) for z in range(RZ0, RZ0+SZ, TILE) for x in range(RX0, RX0+SX, TILE)]
OPENSET = road.OPENSET
CX, CZ = 3070, 3219
st = collections.Counter()
# ---------------------------------------------------------------- 1차: 높이·흔적·동굴 천장·줄기(2D)
Gw = np.zeros((SZ, SX), np.int32); BARE = np.zeros((SZ, SX), bool); CEIL = np.full((SZ, SX), -999, np.int32); TRUNK = np.zeros((SZ, SX), bool)
for (tx, tz) in TILES:
    x1, z1 = min(tx+TILE, RX0+SX)-1, min(tz+TILE, RZ0+SZ)-1
    V, (X0, Z0) = L.read_box(tx, tz, x1, z1); N = io.REG.names
    W_, _ = L.read_box(tx, tz, x1, z1, base=WR)
    sl = (slice(Z0-RZ0, Z0-RZ0+V.shape[1]), slice(X0-RX0, X0-RX0+V.shape[2]))
    h_, w_ = min(V.shape[1], SZ-sl[0].start), min(V.shape[2], SX-sl[1].start)
    sl = (slice(sl[0].start, sl[0].start+h_), slice(sl[1].start, sl[1].start+w_))
    V = V[:, :h_, :w_]; W_ = W_[:, :h_, :w_]
    N = io.REG.names
    openw = np.array([n in OPENSET or n.endswith(('_leaves', 'tulip')) or (n.endswith(('_log', '_wood')) and not n.startswith('stripped')) or n in ('water', 'lava') for n in N])
    sw = ~openw[W_]; Gw[sl] = (383 - np.argmax(sw[::-1], 0)) - 64
    g = G[sl] + 64
    top = np.take_along_axis(V, g[None].astype(np.int64), 0)[0]
    BARE[sl] = np.isin(np.array(N)[top], ['stone', 'andesite', 'dirt', 'cobblestone', 'gravel', 'coarse_dirt', 'diorite', 'granite', 'tuff', 'mossy_cobblestone', 'rooted_dirt'])
    air = np.array([n in ('air', 'cave_air') for n in N])[V]
    yy = np.arange(384)[:, None, None]
    under = air & (yy < g[None] - 1) & (yy > g[None] - 70)
    has = under.any(0); CEIL[sl] = np.where(has, 383 - np.argmax(under[::-1], 0) - 64, -999)
    lg = np.array([n.endswith(('_log', '_wood')) and not n.startswith('stripped') for n in N])[V]
    TRUNK[sl] = (lg & (yy >= g[None]) & (yy <= g[None] + 3)).any(0)
    del V, W_
log('1차 읽기 끝')
WE = (G != Gw) & ~BOXM
step = (np.abs(np.diff(G, axis=0, prepend=G[:1])) == 1) | (np.abs(np.diff(G, axis=1, prepend=G[:, :1])) == 1)
dens = nd.uniform_filter(step.astype(np.float32), 9)
gy, gx = np.gradient(nd.gaussian_filter(G.astype(np.float32), 1.0)); slope = np.hypot(gx, gy)
REP = (dens > 0.28) & WE & (slope < 1.2)
REP = nd.binary_dilation(nd.binary_opening(REP, np.ones((3, 3))), iterations=3) & WE
COT = np.zeros((SZ, SX), bool); COT[2990-RZ0:3012-RZ0, 3207-RX0:3228-RX0] = True
T = np.load(ED/'t367_07.npz'); tdx, tdz = T['dx'].astype(int), T['dz'].astype(int); trx, trz = tdz, -tdx
TFOOT = np.zeros((SZ, SX), bool); TFOOT[trz[T['dy'] <= 3] + CZ - RZ0, trx[T['dy'] <= 3] + CX - RX0] = True
PROT = nd.binary_dilation(BOXM, iterations=3) | nd.binary_dilation(ROAD, iterations=2) | nd.binary_dilation(farm | COT, iterations=3) | nd.binary_dilation(wet, iterations=2) \
       | nd.binary_dilation(TRUNK, iterations=2) | nd.binary_dilation(TFOOT, iterations=4)
rng = np.random.default_rng(1404)
def noise(sig, seed):
    a = nd.gaussian_filter(np.random.default_rng(seed).standard_normal((SZ, SX)).astype(np.float32), sig); return a / (a.std() + 1e-6)
Gs = nd.gaussian_filter(G.astype(np.float32), 3.0) + 0.7 * noise(4, 3)
wgt = np.clip(nd.distance_transform_edt(~PROT) / 4.0, 0, 1) * REP
NH = np.round(G + np.clip(Gs - G, -3, 3) * wgt).astype(np.int32)
cave = CEIL > -999
NH = np.where(cave & (NH < G) & (NH < CEIL + 6), np.minimum(G, CEIL + 6), NH)          # 동굴 천장 6칸은 남김
PLATC = nd.binary_erosion(nd.binary_fill_holes(G >= 163), iterations=20)        # 고원 가장자리 절벽 20칸은 손대지 않음(뒤 단계 지형 작업 보존)
NH = np.where(PLATC, NH, G)
GRASSIFY = ((WE & BARE & (slope < 1.0)) | (NH != G)) & ~PROT & PLATC
st['지면_높이바꾼열'] = int((NH != G).sum()); st['지면_올린칸'] = int((NH - G).clip(0).sum()); st['지면_내린칸'] = int((G - NH).clip(0).sum())
st['지면_잔디로_열'] = int(GRASSIFY.sum()); st['반복계단띠_열'] = int(REP.sum())
log('지면 설계', {k: st[k] for k in list(st)[:5]})
# ---------------------------------------------------------------- 걷을 샘플 나무(길에 줄기가 걸림)
PLF = WS/'Editing/09-4/샘플나무목록.json'; PL = json.load(open(PLF))
RD2 = nd.binary_dilation(ROAD, iterations=2)
def inwin(x, z): return 0 <= z - RZ0 < SZ and 0 <= x - RX0 < SX
cut = [p for p in PL if inwin(p['x'], p['z']) and (RD2[p['z']-RZ0, p['x']-RX0] or TFOOT[p['z']-RZ0, p['x']-RX0] or nd.binary_dilation(TFOOT, iterations=6)[p['z']-RZ0, p['x']-RX0])]
keepPL = [p for p in PL if p not in cut]
st['길·t367에걸린나무_걷음'] = len(cut)
# ---------------------------------------------------------------- 새 나무 자리(+25%)
spec2 = importlib.util.spec_from_file_location('tz', WS/'Source/09-5_자작바꾸기.py')
src = (WS/'Source/09-5_자작바꾸기.py').read_text(encoding='utf8')
nsT = {'__file__': str(WS/'Source/09-5_자작바꾸기.py')}
exec(compile(src[:src.index('PL = json.load')], 'tz', 'exec'), nsT)                       # load_tree·rot_props·OAKS
OAKS = nsT['OAKS']; load_tree = nsT['load_tree']
SPR = []
for t in 't148 t285 t206 t208 t220 t009'.split():
    tr = load_tree(t)
    tr['cells'] = [(x, y, z, s.replace('oak_', 'spruce_') if (s.startswith('oak_') and s.endswith(('_log', '_wood', '_fence'))) else s, p) for x, y, z, s, p in tr['cells']]
    SPR.append(tr)
nplant = int(round(len(PL) * 0.25))
crownT = np.zeros((SZ, SX), bool); crownT[trz + CZ - RZ0, trx + CX - RX0] = True; crownT = nd.binary_dilation(crownT, iterations=3)
ENT = json.load(open(QA/'조사.json', encoding='utf8'))['입구']
DOOR = np.zeros((SZ, SX), bool)
for e in ENT:
    if inwin(e['x'], e['z']): DOOR[e['z']-RZ0, e['x']-RX0] = True
DOOR = nd.binary_dilation(DOOR, iterations=5)
PLAT = G >= 163
OKT = PLAT & ~nd.binary_dilation(ROAD, iterations=2) & ~nd.binary_dilation(BOXM, iterations=4) & ~DOOR & ~nd.binary_dilation(farm | COT | wet, iterations=4) & ~crownT \
      & ~nd.binary_dilation(tree0, iterations=3) & (slope < 0.8)
dB = nd.distance_transform_edt(~BOXM)
QB = json.load(open(QA/'조사.json', encoding='utf8'))['건물']
OUTERW = ('진입로', '거석', '야영지', '마굿간', '아치', '우물')
VB = np.zeros((SZ, SX), bool)
for b_ in QB:
    bb = b_['box']
    if any(w in b_['label'] for w in OUTERW): continue
    if math.hypot((bb['x1']+bb['x2'])/2 - CX, (bb['z1']+bb['z2'])/2 - CZ) > 260: continue
    VB[max(bb['z1']-RZ0, 0):bb['z2']-RZ0+1, max(bb['x1']-RX0, 0):bb['x2']-RX0+1] = True
dVB = nd.distance_transform_edt(~VB)
BETWEEN = OKT & (dVB >= 4) & (dVB <= 12) & (noise(6, 9) > -0.3)          # 마을 건물 사이만, 잡음으로 고리처럼 두르지 않게
cand = []
for msk, w in ((BETWEEN, 'between'), (OKT & ~BETWEEN & (nd.distance_transform_edt(~tree0) <= 14), 'edge')):
    zs, xs = np.nonzero(msk); o = rng.permutation(len(zs))
    cand += [(int(xs[k]) + RX0, int(zs[k]) + RZ0, w) for k in o]
taken = []; grid = collections.defaultdict(list)
for x, z, w in cand:
    if len(taken) >= nplant * 3: break
    if w == 'edge' and sum(1 for t in taken if t[2] == 'between') < min(nplant, int(BETWEEN.sum() / 60)): pass
    ok = True
    for gx_ in range(x//16-1, x//16+2):
        for gz_ in range(z//16-1, z//16+2):
            for (a, b) in grid[(gx_, gz_)]:
                if (a-x)**2 + (b-z)**2 < 10*10: ok = False; break
    if ok:
        north = z < 3000
        lst = SPR if (north and rng.random() < 0.5) else OAKS
        tr = lst[int(rng.integers(len(lst)))]
        taken.append((x, z, w, tr, int(rng.integers(4)))); grid[(x//16, z//16)].append((x, z))
tc = collections.Counter(((x-RX0)//TILE*TILE+RX0, (z-RZ0)//TILE*TILE+RZ0) for x, z, *_ in taken)
QUOTA = {k: int(round(nplant * v / max(len(taken), 1))) + 1 for k, v in tc.items()}
st['새나무_목표'] = nplant; st['새나무_자리'] = len(taken); st['새나무_건물사이'] = sum(1 for t in taken if t[2] == 'between')
log('나무 자리', st['새나무_자리'], '건물사이', st['새나무_건물사이'])
# ---------------------------------------------------------------- 분수 나무
FOUNT = [(3095, 3197), (3139, 3197), (3095, 3241), (3139, 3241)]
FTREE = [load_tree('t072'), load_tree('t082')]
# ---------------------------------------------------------------- 타일마다 적용
TREEB = None
SAFE = ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'bush', 'leaf_litter', 'wildflowers', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet')
def place_tree(V, X0, Z0, x, z, tr, rot, names, fill_wood='oak_wood', force=False, soft=False):
    i, k = x - X0, z - Z0
    col = V[:, k, i]; s_ = np.array([names[v] not in SAFE and not names[v].endswith(('_leaves', '_log', '_wood')) for v in col]); top = int(np.nonzero(s_)[0].max())
    if not force and not soft and names[col[top]] not in ('grass_block', 'dirt', 'podzol', 'coarse_dirt', 'moss_block'): return 'ground'
    y0 = top + 1; cells = []
    for (dx, dy, dz, s2, p2) in tr['cells']:
        dx, dz = [(dx, dz), (-dz, dx), (-dx, -dz), (dz, -dx)][rot]; cells.append((dx, dy, dz, s2, nsT['rot_props'](p2, rot)))
    for (dx, dy, dz, s2, p2) in cells:
        if not (0 <= i+dx < V.shape[2] and 0 <= k+dz < V.shape[1]): return 'edge'
        cur = names[V[y0+dy, k+dz, i+dx]]
        if not force and cur not in SAFE and not cur.endswith('_leaves') and (s2.endswith(('_log', '_wood')) or (dy < 3 and not soft)): return 'blocked'
    for (dx, dy, dz, s2, p2) in cells:
        cur = names[V[y0+dy, k+dz, i+dx]]
        if s2.endswith(('_log', '_wood')) or cur in SAFE or force: V[y0+dy, k+dz, i+dx] = io.REG.get(s2.replace('birch_', 'oak_'), **p2)
    for (bx, bz) in tr['base']:
        bx, bz = [(bx, bz), (-bz, bx), (-bx, -bz), (bz, -bx)][rot]; yy_ = y0 - 1
        while names[V[yy_, k+bz, i+bx]] in SAFE and yy_ > y0 - 4: V[yy_, k+bz, i+bx] = io.REG.get(fill_wood, axis='y'); yy_ -= 1
    return 'ok'
newPL = []
SH = {}
for (tx, tz) in TILES:
    x1, z1 = min(tx+TILE, RX0+SX)-1, min(tz+TILE, RZ0+SZ)-1
    V, (X0, Z0) = L.read_box(max(tx-MG, RX0), max(tz-MG, RZ0), min(x1+MG, RX0+SX-1), min(z1+MG, RZ0+SZ-1)); V0 = V.copy()
    sz_, sx_ = V.shape[1], V.shape[2]
    zi, xi = Z0 - RZ0, X0 - RX0
    sl = (slice(zi, zi+sz_), slice(xi, xi+sx_))
    hh, ww = min(sz_, SZ-zi), min(sx_, SX-xi)
    core = np.zeros((sz_, sx_), bool); core[tz-Z0:z1-Z0+1, tx-X0:x1-X0+1] = True
    names = io.REG.names
    openl = np.array([n in OPENSET or n.endswith('tulip') for n in names])
    # 1) 지면
    g = G[sl][:hh, :ww]; nh = NH[sl][:hh, :ww]; gr = GRASSIFY[sl][:hh, :ww] & core[:hh, :ww]
    zs, xs = np.nonzero(gr)
    GRASS, DIRT = io.REG.get('grass_block', snowy='false'), io.REG.get('dirt')
    plants = [io.REG.get('short_grass')]*6 + [io.REG.get('fern')]*2 + [io.REG.get('poppy'), io.REG.get('dandelion'), io.REG.get('oxeye_daisy'), io.REG.get('cornflower')]
    pr = np.random.default_rng(tx*7 + tz)
    for z, x in zip(zs.tolist(), xs.tolist()):
        a, b = int(g[z, x]) + 64, int(nh[z, x]) + 64
        col = V[:, z, x]
        if b > a: col[a:b] = DIRT
        elif b < a:
            for y in range(b+1, a+1): col[y] = io.AIR
            for y in range(a+1, a+4):
                if openl[col[y]]: col[y] = io.AIR
        col[b] = GRASS; col[b-1] = DIRT if names[col[b-1]] in ('stone', 'andesite', 'cobblestone', 'gravel', 'air', 'cave_air') and b - 1 > a - 4 else col[b-1]
        if openl[col[b+1]] and pr.random() < 0.40: col[b+1] = plants[int(pr.integers(len(plants)))]
        V[:, z, x] = col
    st['지면_고친열'] += int(len(zs))
    # 2) 길 위 나무 걷기(줄기가 길에 걸린 샘플 나무: 원기둥 반지름 7 안의 나무 칸)
    tre = np.array([n.endswith('_leaves') or (n.endswith(('_log', '_wood')) and not n.startswith('stripped')) for n in io.REG.names])
    for p in cut:
        i, k = p['x'] - X0, p['z'] - Z0
        if not (0 <= i < sx_ and 0 <= k < sz_) or not core[k, i]: continue
        z0_, z1_, x0_, x1_ = max(0, k-7), min(sz_, k+8), max(0, i-7), min(sx_, i+8)
        sub = V[p['y']+64-3:p['y']+64+p['h']+3, z0_:z1_, x0_:x1_]
        zz_, xx_ = np.mgrid[z0_:z1_, x0_:x1_]; cyl = np.hypot(zz_-k, xx_-i) <= 7.2
        m = tre[sub] & cyl[None]; sub[m] = io.AIR; st['걷은나무칸'] += int(m.sum())
    road.apply(V, (X0, Z0), 'C', stats=None, tree=False)
    # 3) t367
    if tx <= CX < tx + TILE and tz <= CZ < tz + TILE:
        keys = [str(k) for k in T['keys']]
        ROTN = {'north': 'east', 'east': 'south', 'south': 'west', 'west': 'north'}
        def rk(k):
            n = k.split('[')[0]; p = dict(kv.split('=', 1) for kv in k[:-1].split('[', 1)[1].split(',')) if '[' in k else {}
            for _ in range(3):
                q = dict(p)
                if p.get('axis') in ('x', 'z'): q['axis'] = 'z' if p['axis'] == 'x' else 'x'
                if p.get('facing') in ROTN: q['facing'] = ROTN[p['facing']]
                p = q
            if n.endswith('_leaves'): p['persistent'] = 'true'
            return io.REG.get(n, **p)
        ids = {i: rk(k) for i, k in enumerate(keys)}
        g0 = int(G[CZ-RZ0, CX-RX0]); nb = 0; skip = 0
        boxl = BOXM[sl][:hh, :ww]
        for a, b, c, p in zip(trx + CX - X0, T['dy'].astype(int) + g0 + 1 + 64, trz + CZ - Z0, T['p'].astype(int)):
            if not p or not (0 <= a < sx_ and 0 <= c < sz_): continue
            if c < hh and a < ww and boxl[c, a]: skip += 1; continue
            V[b, c, a] = ids[int(p)]; nb += 1
        # 뿌리·줄기 밑 메움
        base = (T['dy'] == 0) & (np.array(keys)[T['p']] != '')
        for a, c in zip((trx + CX - X0)[base], (trz + CZ - Z0)[base]):
            y = g0 + 64
            while io.REG.names[V[y, c, a]] in OPENSET and y > g0 + 64 - 6: V[y, c, a] = io.REG.get('dirt'); y -= 1
        st['t367_놓은칸'] = nb; st['t367_건물상자라_뺀칸'] = skip
    # 4) 분수 나무
    for k_, (fx, fz) in enumerate(FOUNT):
        i, k = fx - X0, fz - Z0
        if not (0 <= i < sx_ and 0 <= k < sz_) or not core[k, i]: continue
        sub = V[170+64-1:170+64+14, k-6:k+7, i-6:i+7]
        m = np.array([n in ('oak_leaves', 'oak_log', 'oak_wood') for n in io.REG.names])[sub]
        sub[m] = io.AIR; st['분수_걷은칸'] += int(m.sum())
        for tr_, rot_ in [(FTREE[k_ % 2], r_) for r_ in range(4)] + [(FTREE[1 - k_ % 2], r_) for r_ in range(4)]:
            r = place_tree(V, X0, Z0, fx, fz, tr_, (k_ + rot_) % 4, io.REG.names, soft=True)
            if r == 'ok': st[f'분수나무_{tr_["t"]}'] += 1; break
        st[f'분수나무_{r}'] += 1
    # 5) 새 나무
    quota = QUOTA.get((tx, tz), 0); done_t = 0
    for (x, z, w, tr, rot) in taken:
        if done_t >= quota: break
        i, k = x - X0, z - Z0
        if not (0 <= i < sx_ and 0 <= k < sz_) or not core[k, i]: continue
        wood = 'spruce_wood' if tr in SPR else 'oak_wood'
        r = place_tree(V, X0, Z0, x, z, tr, rot, io.REG.names, fill_wood=wood)
        st[f'새나무_{r}'] += 1
        if r == 'ok': done_t += 1
        if r == 'ok': newPL.append(dict(x=x, y=int(G[z-RZ0, x-RX0]) + 1, z=z, kind='14-0_' + w, t=tr['t'], fam='spruce' if tr in SPR else 'oak', rot=rot, h=tr['h']))
    # 7) 떠 있는 잎(이 타일 안)
    names = io.REG.names
    leaf = np.array([n.endswith('_leaves') for n in names])[V]; lg = np.array([n.endswith(('_log', '_wood', '_fence')) for n in names])[V]
    op = np.array([n in ('air', 'cave_air', 'water', 'short_grass', 'tall_grass', 'fern', 'bush', 'vine', 'glow_lichen') for n in names])[V]
    lab, n = nd.label(leaf, np.ones((3, 3, 3)))
    if n:
        sup = nd.binary_dilation(lg | (~op & ~leaf), nd.generate_binary_structure(3, 1)) & leaf
        okc = np.zeros(n+1, bool); okc[np.unique(lab[sup])] = True
        fl = leaf & ~okc[lab] & core[None]
        V[fl] = io.AIR; st['떠있는잎_지움'] += int(fl.sum())
    keepD = V != V0                                     # 둘레 칸도 씀(이웃 타일이 다시 읽어 같은 결과로 이어 감, 나무 수관 잘림 방지)
    st['바뀐칸'] += int((keepD & core[None]).sum())
    if MODE == 'write' and keepD.any(): L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
    # 그림용 위 지도
    s_ = ~np.array([n in ('air', 'cave_air') for n in io.REG.names])[V]
    tp = 383 - np.argmax(s_[::-1], 0); SH[(tx, tz)] = (X0, Z0, np.take_along_axis(V, tp[None].astype(np.int64), 0)[0].copy(), tp)
    log('타일', tx, tz, int(keepD.sum()))
    del V, V0
# 6) 스폰
sy = int(R['RH'][3219-RZ0, 3082-RX0]) + 1
st['스폰'] = [3082, sy, 3219]
if MODE == 'write':
    lvp = L.AW/'level.dat'; name, root = io.parse(gzip.decompress(lvp.read_bytes()))
    sp = root['Data'][1]['spawn'][1]
    import struct
    sp['pos'] = (11, struct.pack('>3i', 3082, sy, 3219))
    lvp.write_bytes(gzip.compress(io.serialize(name, root)))
    json.dump(keepPL + newPL, open(PLF, 'w'), indent=0)
st['나무수_전'] = len(PL); st['나무수_후'] = len(keepPL) + len(newPL) + 1
log(dict(st))
json.dump(dict(st), open(QA/f'적용_통계{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
# 그림: 지면 높이 바뀐 곳·새 나무 자리·걷은 나무(2D)
img = np.stack([np.clip((G-140)*3, 0, 255)]*3, -1).astype(np.float32) * 0.7
img[NH > G] = (90, 200, 90); img[NH < G] = (220, 120, 60); img[GRASSIFY & (NH == G)] = (120, 160, 230)
img[ROAD] = (240, 230, 200); img[BOXM] = (90, 90, 110)
im = Image.fromarray(img.astype(np.uint8)); d = ImageDraw.Draw(im)
for (x, z, w, tr, rot) in taken: d.ellipse([x-RX0-2, z-RZ0-2, x-RX0+2, z-RZ0+2], fill=(30, 140, 30) if w == 'between' else (20, 90, 20))
for p in cut: d.ellipse([p['x']-RX0-2, p['z']-RZ0-2, p['x']-RX0+2, p['z']-RZ0+2], outline=(255, 0, 0))
im.save(PV/f'적용_지면나무{"" if MODE == "write" else "_시험"}.png')
log('끝', MODE)
