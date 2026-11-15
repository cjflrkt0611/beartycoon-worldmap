"""06-1 적용: Editing/06-1_설계.npz + 06-1_T12.npz 를 작업장 월드에 쓴다. 늘 백업/06-1/ 에서 다시 만든다(06-0 규칙 1).
열 다시 만들기: 새 열 = 출처 열(DX,DZ; 제 열이면 0)의 블록 층을 윗면 맞춤(off = 출처 지면 − 새 지면)으로 옮겨 씀(지면 재질·물가 모래·절벽 돌이 그대로 따라감).
 - 새 지면 아래 8칸 밑은 제 열 그대로(동굴 6칸 잠금 열은 설계에서 이미 뺌)
 - 윗면: TOPK 1 낙석(조약돌·자갈·응회암), 2 암벽(돌·안산암), 3 부드러운 땅(가까운 안 바뀐 잔디류 열의 윗면·덮개)
 - 위: 출처가 물 밑이면 물(수면 Y62 그대로) · 아니면 출처 덮개 식물 · 제 열의 옛 땅·물·풀은 비움(나무 잎·줄기는 둠)
순서: ① 나무(바뀐 열 밑동 = 통째로 위아래 이동, 새 물 속 = 걷음) → ② 열 → ③ 옮긴 나무 놓기·뜬 잎 정리 → ④ 물(바다와 이어진 Y≤62 빈칸 메움, 그 밖 물 옆 빈칸 막음)
→ ⑤ 바이옴(BIOCOPY 칸은 출처 칸 기둥 옮김, T12 층 덮어씀) → 쓰기
실행: python -I Source/06-1_적용.py [write]"""
import sys, json, time, shutil, hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import REG, AIR, BIO, payload, parse, serialize, chunk_volume, store_volume, pack_heightmap, write_region, build_region, gint, chunk_biomes, store_biomes
from b41_lib import noise2
WRITE = 'write' in sys.argv
ED = WS/'Editing'; QA = WS/'QA'; OUTD = WS/'산출물'; BK = WS/'백업/06-1'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
SEA = 62
YB0, YB1 = 0, 320
BJ = json.loads((QA/'06-1_백업.json').read_text(encoding='utf8'))['리전']
D = np.load(ED/'06-1_설계.npz'); A = np.load(ED/'06-1_전판독.npz'); L = np.load(ED/'06-1_잠금.npz'); F = np.load(ED/'06-1_고정잠금.npz')
T12 = np.load(ED/'06-1_T12.npz')['NB']; T12N = json.loads((ED/'06-1_T12_이름.json').read_text(encoding='utf8'))
H, W = D['MOD'].shape
MOD = D['MOD']; NG = D['NG'].astype(np.int32); DX = D['DX'].astype(np.int32); DZ = D['DZ'].astype(np.int32); TOPK = D['TOPK']; TSX = D['TSX'].astype(np.int32); TSZ = D['TSZ'].astype(np.int32)
BIOCOPY = D['BIOCOPY']; NWAT = D['NWAT']; ITEM = D['ITEM']
g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32)
water0 = (fl > g) & ~A['flv']
STAT = {}
# 쓸 리전 = 바뀌는 열·T12 층이 있는 리전
mz, mx = np.nonzero(MOD)
regs = {f'r.{x//512}.{z//512}.mca' for x, z in zip(mx.tolist(), mz.tolist())}
t12c = (T12 != 255).any(2)
tz_, tx_ = np.nonzero(t12c)
regs |= {f'r.{(x*4)//512}.{(z*4)//512}.mca' for x, z in zip(tx_.tolist(), tz_.tolist())}
regs = sorted(regs)
bad = [r for r in regs if r not in BJ]
if bad: raise SystemExit(f'백업 밖 리전 {bad} — 중단')
if 'r.9.3.mca' in regs: raise SystemExit('r.9.3 은 쓰지 않는다 — 중단')
for rn in regs:
    if hashlib.sha256((BK/rn).read_bytes()).hexdigest() != BJ[rn]['백업해시']: raise SystemExit(f'{rn}: 백업 해시가 기록과 다르다 — 중단')
log('쓸 리전', len(regs), '백업 해시 확인')
STAT['쓸리전'] = regs

# ------------------------------------------------------------------ 블록 성질
S = REG.get
WATER = S('water', level='0'); STONE = S('stone'); DIRT = S('dirt'); GRAVEL = S('gravel'); COBBLE = S('cobblestone'); TUFF = S('tuff'); ANDES = S('andesite')
MOSSYC = S('mossy_cobblestone')
ART_KW = ('planks', 'stairs', '_slab', 'fence', '_door', 'lantern', 'torch', 'brick', 'bell', 'banner', 'chain', 'wool', '_wall', 'stripped_', 'polished_',
          'chiseled_', 'smooth_stone', 'glass', 'trapdoor', 'ladder', 'barrel', 'chest', 'crafting', 'campfire', '_bed', 'sign', 'bookshelf', 'flower_pot',
          'scaffolding', 'rail', 'hay_block', 'glazed', 'concrete', 'iron_bars', 'cauldron', 'anvil', 'lectern', 'composter', 'dirt_path', 'candle', 'button',
          'pressure_plate', 'lever', 'furnace', 'smoker', 'loom', 'grindstone', 'stonecutter', 'jack_o_lantern', 'skull', 'head', 'shroomlight', 'sea_lantern',
          'glowstone', 'froglight', 'end_rod', 'quartz', 'cut_', 'tiles', 'pillar')
PLANT_KW = ('sapling', 'flower', 'tulip', 'poppy', 'dandelion', 'orchid', 'allium', 'bluet', 'daisy', 'cornflower', 'lily', 'rose', 'peony', 'lilac', 'sunflower',
            'bush', 'kelp', 'seagrass', 'sugar_cane', 'berry', 'mushroom', 'propagule', 'petals', 'dripleaf', 'azalea', 'eyeblossom', 'leaf_litter', 'carpet',
            'grass', 'fern', 'dry_grass', 'pitcher', 'torchflower', 'cactus_flower', 'firefly', 'wildflowers', 'snow', 'dead_bush', 'cobweb', 'roots', 'lichen')
WATERPLANT = {'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant'}
DBL = {'tall_grass', 'large_fern', 'rose_bush', 'peony', 'lilac', 'sunflower', 'pitcher_plant', 'tall_dry_grass'}
TBL = {}
def tables():
    n = len(REG.names)
    if TBL.get('n') == n: return TBL
    nm = REG.names; ks = REG.keys
    air = np.array([a.endswith('air') for a in nm]); wat = np.array([a in ('water', 'bubble_column') for a in nm])
    log_ = np.array([(a.endswith('_log') or a.endswith('_wood') or a.endswith('_stem') and a != 'mushroom_stem') for a in nm])
    leaf = np.array([('leaves' in a) or a in ('vine', 'cocoa', 'bee_nest') for a in nm])
    art = np.array([any(k in a for k in ART_KW) and a != 'moss_carpet' for a in nm])
    plant = np.array([(not l and not f and not ar and not w and not ai) and (any(k in a for k in PLANT_KW) and a not in ('grass_block', 'mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block', 'snow_block'))
                      for a, l, f, ar, w, ai in zip(nm, log_, leaf, art, wat, air)])
    mush = np.array([a in ('mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block') for a in nm])
    terr = ~(air | wat | log_ | leaf | art | plant | mush) & ~np.array([a == 'lava' for a in nm])
    fall = np.array([a in ('sand', 'red_sand', 'gravel', 'suspicious_sand', 'suspicious_gravel') or a.endswith('concrete_powder') for a in nm])
    wlog = np.array(['waterlogged=true' in k for k in ks])
    wplant = np.array([a in WATERPLANT for a in nm])
    TBL.update(n=n, air=air, wat=wat, log=log_, leaf=leaf, art=art, plant=plant, mush=mush, terr=terr, fall=fall, wlog=wlog, wplant=wplant,
               clear=air | wat | plant | terr, place_ok=air | plant, dbl=np.array([a in DBL for a in nm]))
    return TBL
for k_ in (WATER, STONE, DIRT, GRAVEL, COBBLE, TUFF, ANDES, MOSSYC): pass

# ------------------------------------------------------------------ 청크(필요할 때 올림)
CH = {}; _raw = {}
def rawof(rn):
    if rn not in _raw: _raw[rn] = (BK/rn).read_bytes()
    return _raw[rn]
def chunk(cx, cz):
    k = (cx, cz)
    c = CH.get(k)
    if c is not None: return c
    rn = f'r.{cx//32}.{cz//32}.mca'
    if rn not in BJ: CH[k] = None; return None
    pl = payload(rawof(rn), 32*(cz % 32)+cx % 32)
    if pl is None: CH[k] = None; return None
    _, root = parse(pl)
    v = chunk_volume(root)[YB0+64:YB1+64]
    assert len(REG.keys) < 32000
    c = dict(v=v.astype(np.int16), nv=v.astype(np.int16).copy(), bio=chunk_biomes(root))
    CH[k] = c; return c
def ocol(x, z):
    c = chunk(x//16, z//16)
    return None if c is None else c['v'][:, z % 16, x % 16]
def ncol(x, z):
    c = chunk(x//16, z//16)
    return None if c is None else c['nv'][:, z % 16, x % 16]
def getv(key, x, y, z):
    c = chunk(x//16, z//16)
    if c is None or not (YB0 <= y < YB1): return None
    return int(c[key][y-YB0, z % 16, x % 16])
def setv(x, y, z, s):
    c = chunk(x//16, z//16)
    if c is None or not (YB0 <= y < YB1): return False
    c['nv'][y-YB0, z % 16, x % 16] = s; return True
def get_box(key, x0, x1, z0, z1, y0, y1):
    V = np.full((y1-y0, z1-z0, x1-x0), AIR, np.int32)
    for cz in range(z0//16, (z1-1)//16+1):
        for cx in range(x0//16, (x1-1)//16+1):
            c = chunk(cx, cz)
            if c is None: continue
            ax0, ax1 = max(x0, cx*16), min(x1, cx*16+16); az0, az1 = max(z0, cz*16), min(z1, cz*16+16)
            V[:, az0-z0:az1-z0, ax0-x0:ax1-x0] = c[key][y0-YB0:y1-YB0, az0-cz*16:az1-cz*16, ax0-cx*16:ax1-cx*16]
    return V
# 미리 올림: 바뀌는 열의 청크
for (cx, cz) in sorted(set(zip((mx//16).tolist(), (mz//16).tolist()))): chunk(cx, cz)
log('청크(바뀌는 열)', len(CH))

# ------------------------------------------------------------------ ① 나무
from scipy.ndimage import label
TRUNK = L['trunk']
newwater_col = NWAT & MOD
dG = np.where(MOD, NG-g, 0)
cand = TRUNK & MOD & ((dG != 0) | newwater_col)
tz, tx = np.nonzero(cand)
done = set(); TREES = dict(걷음=[], 옮김=[], 옮김_못놓은칸=0, 걷은칸=0, 옮긴칸=0, 밑동연장=0, 대상밑동열=int(len(tz)))
MOVES = []
S26 = np.ones((3, 3, 3), bool)
for k in range(len(tz)):
    x, z = int(tx[k]), int(tz[k])
    if (x, z) in done: continue
    gy = int(g[z, x]); R = 14
    bx0, bz0, by0 = x-R, z-R, gy-1
    V = get_box('v', bx0, x+R+1, bz0, z+R+1, by0, min(YB1, gy+48))
    T = tables()
    lg = T['log'][V]
    if not lg[gy+1-by0, R, R]: continue
    lab, _ = label(lg, structure=S26)
    cid = lab[gy+1-by0, R, R]
    comp = lab == cid
    cy, cz_, cx_ = np.nonzero(comp)
    bases = [(int(xx_+bx0), int(zz_+bz0), int(yy+by0)) for yy, zz_, xx_ in zip(cy, cz_, cx_) if yy > 0 and T['terr'][V[yy-1, zz_, xx_]]]
    for (bxx, bzz, _) in bases: done.add((bxx, bzz))
    if not bases: continue
    lf = T['leaf'][V]
    dist_, ind = nd.distance_transform_edt(~lg, return_indices=True)
    near_lab = lab[ind[0], ind[1], ind[2]]
    vox = comp | (lf & (near_lab == cid) & (dist_ <= 6.5))
    vy, vz, vx = np.nonzero(vox)
    vlist = [(int(a+bx0), int(b+by0), int(c+bz0), int(V[b, c, a])) for b, c, a in zip(vy, vz, vx)]
    # 인공 블록이 섞인 덩어리(구조물 통나무)는 건드리지 않음
    if T['art'][V[vox]].any(): continue
    inwater = any(newwater_col[bzz, bxx] and NG[bzz, bxx] < SEA for bxx, bzz, _ in bases)
    deltas = [int(dG[bzz, bxx]) for bxx, bzz, _ in bases]
    if inwater:
        for (a, b, c, s) in vlist: setv(a, b, c, AIR)
        TREES['걷음'].append(dict(자리=[x, gy+1, z], 칸=len(vlist), 종류=REG.names[vlist[0][3]] if vlist else ''))
        TREES['걷은칸'] += len(vlist)
    elif max(deltas) != 0 or min(deltas) != 0:
        dl = max(deltas)                     # 어느 밑동도 묻히지 않게 가장 많이 오른 만큼(뜬 밑동은 ③에서 땅까지 줄기를 이음)
        for (a, b, c, s) in vlist: setv(a, b, c, AIR)
        MOVES.append((vlist, dl, bases))
        TREES['옮김'].append(dict(자리=[x, gy+1, z], 높이변화=dl, 칸=len(vlist)))
log('나무', dict(걷음=len(TREES['걷음']), 옮김=len(TREES['옮김']), 걷은칸=TREES['걷은칸']))

# ------------------------------------------------------------------ ② 열 다시 만들기
XS = np.arange(W); ZS = np.arange(H)
nsel = noise2(np.arange(0, W, dtype=float), np.arange(0, H, dtype=float), 6.0, 61301) if False else None
rng = np.random.default_rng(61302)
CST = dict(열=0, 출처다른열=0, 물열=0, 덮개=0, 낙석=0, 암벽=0, 부드러운땅=0, 묻힌통나무건너뜀=0, 빈출처채움=0)
def talus_block(x, z):
    h = (x*73856093 ^ z*19349663) & 0xffff
    r = h/65535.0
    return COBBLE if r < 0.35 else (GRAVEL if r < 0.7 else (TUFF if r < 0.85 else MOSSYC))
def outcrop_block(x, z):
    h = (x*83492791 ^ z*2654435761) & 0xffff
    return ANDES if (h/65535.0) < 0.45 else STONE
WCOLS = []         # 새로 물이 된 열 (x, z, ylo, yhi)
for z, x in zip(mz.tolist(), mx.tolist()):
    col = ncol(x, z); o = ocol(x, z)
    if col is None: continue
    sx, sz = x+int(DX[z, x]), z+int(DZ[z, x])
    s = ocol(sx, sz)
    if s is None: s = o; sx, sz = x, z
    T = tables()
    gs = int(g[sz, sx]); N_ = int(NG[z, x]); g0 = int(g[z, x])
    off = gs-N_
    ybase = max(YB0+abs(off)+2, min(g0, N_, gs)-8)
    CST['열'] += 1
    if (sx, sz) != (x, z): CST['출처다른열'] += 1
    def Y(y): return y-YB0
    # 제 열 위쪽 정리(땅·물·풀만; 나무 잎·줄기는 둠)
    f0 = int(fl[z, x]) if water0[z, x] else g0
    ytop = min(YB1-3, max(g0, f0, N_, SEA if water0[z, x] else 0)+3)
    for y in range(ybase+1, ytop+1):
        b = col[Y(y)]
        if T['clear'][b] or (T['wlog'][b] and not T['log'][b] and not T['leaf'][b]): col[Y(y)] = AIR
    # 새 땅
    for y in range(ybase+1, N_+1):
        cur = col[Y(y)]
        if T['log'][cur] or T['art'][cur]: CST['묻힌통나무건너뜀'] += 1; continue
        b = int(s[Y(y+off)])
        if not T['terr'][b] or T['art'][b]:
            b = STONE if y < N_-3 else DIRT; CST['빈출처채움'] += 1
        col[Y(y)] = b
    # 윗면
    tk = int(TOPK[z, x]); cov_src = None
    if tk == 1: col[Y(N_)] = talus_block(x, z); CST['낙석'] += 1
    elif tk == 2: col[Y(N_)] = outcrop_block(x, z); CST['암벽'] += 1
    elif tk == 3:
        tsx_, tsz_ = x+int(TSX[z, x]), z+int(TSZ[z, x]); ts = ocol(tsx_, tsz_)
        if ts is not None:
            tg = int(g[tsz_, tsx_]); tb = int(ts[Y(tg)])
            if T['terr'][tb] and not T['art'][tb]: col[Y(N_)] = tb; CST['부드러운땅'] += 1
            cov_src = (ts, tg)
    else: cov_src = (s, gs)
    # 아래 받침: 떨어지는 블록 밑이 빈칸이면 흙
    if T['fall'][col[Y(N_)]] and not T['terr'][col[Y(N_-1)]]: col[Y(N_-1)] = DIRT
    if REG.names[col[Y(N_)]] in ('grass_block', 'podzol', 'mycelium', 'moss_block') and REG.names[col[Y(N_-1)]] in ('sand', 'gravel', 'clay'): col[Y(N_-1)] = DIRT
    # 위: 물 또는 덮개
    sw = water0[sz, sx] and int(fl[sz, sx]) > gs
    if sw and N_ < SEA:
        CST['물열'] += 1
        for y in range(N_+1, SEA+1):
            cur = col[Y(y)]
            if T['log'][cur] or T['leaf'][cur] or T['art'][cur]: continue
            b = int(s[Y(y+off)]) if YB0 <= y+off < YB1 else WATER
            col[Y(y)] = b if (T['wat'][b] or T['wplant'][b] or (T['wlog'][b] and not T['log'][b])) else WATER
        WCOLS.append((x, z, N_+1, SEA))
    elif cov_src is not None and N_ >= SEA:
        cs, cg = cov_src
        c1 = int(cs[Y(cg+1)]); c2 = int(cs[Y(cg+2)])
        if T['plant'][c1] and not T['wplant'][c1] and not T['wlog'][c1] and T['air'][col[Y(N_+1)]]:
            if T['dbl'][c1]:
                if T['air'][col[Y(N_+2)]] and c2 != AIR and REG.names[c2] == REG.names[c1]: col[Y(N_+1)] = c1; col[Y(N_+2)] = c2; CST['덮개'] += 1
            elif REG.names[c1] != 'sugar_cane':
                col[Y(N_+1)] = c1; CST['덮개'] += 1
log('열', CST)

# ------------------------------------------------------------------ ③ 옮긴 나무 놓기 + 뜬 잎 정리
for vlist, dl, bases in MOVES:
    T = tables()
    for (a, b, c, s) in vlist:
        cur = getv('nv', a, b+dl, c)
        if cur is None: TREES['옮김_못놓은칸'] += 1; continue
        if T['place_ok'][cur]: setv(a, b+dl, c, s); TREES['옮긴칸'] += 1
        else: TREES['옮김_못놓은칸'] += 1
    st_of = {(a, b, c): s for (a, b, c, s) in vlist}
    for (bxx, bzz, by) in bases:
        stem = st_of.get((bxx, by, bzz))
        if stem is None: continue
        y = by+dl-1; k = 0
        while k < 14 and y >= YB0 and tables()['place_ok'][getv('nv', bxx, y, bzz)]:
            setv(bxx, y, bzz, stem); y -= 1; k += 1; TREES['밑동연장'] += 1
TREES['뜬잎정리'] = 0
for d_ in TREES['걷음']+TREES['옮김']:
    cxw, cyw, czw = d_['자리']; T = tables(); R2, R1 = 26, 16
    yb0 = max(YB0, cyw-30); yb1 = min(YB1, cyw+56)
    V = get_box('nv', cxw-R2, cxw+R2+1, czw-R2, czw+R2+1, yb0, yb1)
    lg = T['log'][V]; lfm = np.array(['leaves' in a for a in REG.names])[V]
    if not lfm.any(): continue
    dist_ = nd.distance_transform_edt(~lg) if lg.any() else np.full(V.shape, 99.0)
    far = lfm & (dist_ > 7.0)
    far[:, :R2-R1] = False; far[:, R2+R1+1:] = False; far[:, :, :R2-R1] = False; far[:, :, R2+R1+1:] = False
    for b, c, a in zip(*np.nonzero(far)): setv(int(a+cxw-R2), int(b+yb0), int(c+czw-R2), AIR); TREES['뜬잎정리'] += 1
log('나무 놓기', {k: v for k, v in TREES.items() if not isinstance(v, list)})

# ------------------------------------------------------------------ ④ 물: 바뀐 열의 Y≤62 빈칸이 물과 닿으면 메움(바다와 이어짐), 바뀐 열 둘레 바뀌지 않은 열의 빈칸은 막음
SEAL = dict(메운칸=0, 막은칸=0, 물아래빈칸받침=0)
T = tables()
modset = set(zip(mx.tolist(), mz.tolist()))
from collections import deque
q = deque()
def isw(b): return b is not None and (T['wat'][b] or (T['wlog'][b] and not T['log'][b]) or T['wplant'][b])
for (x, z) in modset:
    if int(NG[z, x]) >= SEA: continue
    col = ncol(x, z)
    if col is None: continue
    for y in range(max(YB0, int(NG[z, x])+1), SEA+1):
        if not T['place_ok'][col[y-YB0]]: continue
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if isw(getv('nv', x+dx, y, z+dz)): q.append((x, y, z)); break
while q:
    x, y, z = q.popleft()
    b = getv('nv', x, y, z)
    if b is None or not tables()['place_ok'][b] or (x, z) not in modset: continue
    T = tables()
    setv(x, y, z, WATER); SEAL['메운칸'] += 1
    for dx, dz, dy in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, -1)):
        xn, zn, yn = x+dx, z+dz, y+dy
        if yn <= SEA and (xn, zn) in modset:
            bn = getv('nv', xn, yn, zn)
            if bn is not None and T['place_ok'][bn]: q.append((xn, yn, zn))
# 둘레(바뀌지 않은 열)의 빈칸이 새 물 옆이면 막음 + 물 밑 빈칸 받침
T = tables()
ISW = T['wat'] | (T['wlog'] & ~T['log']) | T['wplant']
for (x, z) in modset:
    col = ncol(x, z)
    if col is None: continue
    wy = np.nonzero(ISW[col[YB0+1-YB0:SEA+1-YB0]])[0]
    if not len(wy): continue
    for y in (wy+YB0+1).tolist():
        if T['place_ok'][col[y-1-YB0]] and not isw(int(col[y-1-YB0])): col[y-1-YB0] = STONE; SEAL['물아래빈칸받침'] += 1
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            xn, zn = x+dx, z+dz
            if (xn, zn) in modset: continue
            bn = getv('nv', xn, y, zn)
            if bn is not None and T['place_ok'][bn] and not isw(bn):
                gnx = int(g[zn, xn]) if 0 <= zn < H and 0 <= xn < W else -999
                setv(xn, y, zn, DIRT if y >= gnx-3 else STONE); SEAL['막은칸'] += 1
log('물', SEAL)

# ------------------------------------------------------------------ ⑤ 바이옴
BSTAT = dict(옮김칸=0, T12칸=0)
t12bio = [BIO.get(n) for n in T12N]
newbio = {}
for (cx, cz), c in list(CH.items()):
    if c is None: continue
    rn = f'r.{cx//32}.{cz//32}.mca'
    if rn not in regs: continue
    b = c['bio'].copy(); ch_ = False
    x0, z0 = cx*16, cz*16
    bc = BIOCOPY[z0:z0+16, x0:x0+16]
    if bc.any():
        for bz in range(4):
            for bx in range(4):
                cell = bc[bz*4:bz*4+4, bx*4:bx*4+4]
                if cell.sum() < 8: continue
                xc, zc = x0+bx*4+2, z0+bz*4+2
                sxc, szc = xc+int(DX[zc, xc]), zc+int(DZ[zc, xc])
                sc_ = chunk(sxc//16, szc//16)
                if sc_ is None: continue
                k = ((szc % 16)//4)*4+(sxc % 16)//4; kt = bz*4+bx
                for sec in range(24):
                    for yy in range(4):
                        v = sc_['bio'][sec, yy*16+k]
                        if v >= 0 and b[sec, yy*16+kt] != v: b[sec, yy*16+kt] = v; ch_ = True; BSTAT['옮김칸'] += 1
    if x0 < 2048 and z0 < 4096:
        nb = T12[z0//4:z0//4+4, x0//4:x0//4+4]       # (4,4,96)
        if (nb != 255).any():
            for bz in range(4):
                for bx in range(4):
                    for L_ in np.nonzero(nb[bz, bx] != 255)[0]:
                        sec, yy = L_//4, L_ % 4
                        v = t12bio[nb[bz, bx, L_]]
                        if b[sec, yy*16+bz*4+bx] != v and b[sec, yy*16+bz*4+bx] >= 0: b[sec, yy*16+bz*4+bx] = v; ch_ = True; BSTAT['T12칸'] += 1
    if ch_: newbio[(cx, cz)] = b
# T12 만 있는 청크(바뀌는 열이 없는 청크)도 올려서 처리
for z_, x_ in zip(tz_.tolist(), tx_.tolist()):
    cx, cz = (x_*4)//16, (z_*4)//16
    if (cx, cz) in CH: continue
    c = chunk(cx, cz)
    if c is None: continue
    b = c['bio'].copy(); ch_ = False; x0, z0 = cx*16, cz*16
    nb = T12[z0//4:z0//4+4, x0//4:x0//4+4]
    for bz in range(4):
        for bx in range(4):
            for L_ in np.nonzero(nb[bz, bx] != 255)[0]:
                sec, yy = L_//4, L_ % 4; v = t12bio[nb[bz, bx, L_]]
                if b[sec, yy*16+bz*4+bx] != v and b[sec, yy*16+bz*4+bx] >= 0: b[sec, yy*16+bz*4+bx] = v; ch_ = True; BSTAT['T12칸'] += 1
    if ch_: newbio[(cx, cz)] = b
log('바이옴', BSTAT)

# ------------------------------------------------------------------ 쓰기
byreg = {}
for (cx, cz), c in CH.items():
    if c is None: continue
    byreg.setdefault(f'r.{cx//32}.{cz//32}.mca', []).append((cx, cz))
newbytes = {}; rstat = {}; outside = []
for rn in regs:
    raw = rawof(rn); patches = {}; nb_ = 0; nbe = 0; nt = 0; nbio = 0
    for (cx, cz) in byreg.get(rn, []):
        c = CH[(cx, cz)]
        dband = c['nv'] != c['v']
        bnew = newbio.get((cx, cz))
        if not dband.any() and bnew is None: continue
        i = 32*(cz % 32)+cx % 32
        name, root = parse(payload(raw, i))
        v = chunk_volume(root); nv = v.copy(); nv[YB0+64:YB1+64] = c['nv']
        delta = nv != v
        if delta.any():
            nb_ += int(delta.sum())
            for tag in ('fluid_ticks', 'block_ticks'):
                if tag in root:
                    et, arr = root[tag][1]; n0 = len(arr)
                    arr2 = [e_ for e_ in arr if not delta[gint(e_, 'y')+64, gint(e_, 'z') % 16, gint(e_, 'x') % 16]]
                    nt += n0-len(arr2); root[tag] = (9, (et, arr2))
            if 'block_entities' in root:
                et, arr = root['block_entities'][1]; n0 = len(arr)
                arr2 = [e_ for e_ in arr if not delta[gint(e_, 'y')+64, gint(e_, 'z') % 16, gint(e_, 'x') % 16]]
                nbe += n0-len(arr2); root['block_entities'] = (9, (et, arr2))
            store_volume(root, nv, v)
            T = tables()
            nonair = ~T['air'][nv]
            t_ = 384-np.argmax(nonair[::-1], axis=0); t_[~nonair.any(0)] = 0
            hms = root['Heightmaps'][1]
            hms['WORLD_SURFACE'] = (12, pack_heightmap(t_))
            for k in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(k, None)
        if bnew is not None:
            bold = chunk_biomes(root)
            nbio += int((bnew != bold).sum()); store_biomes(root, bnew, bold)
        patches[i] = serialize(name, root)
    newbytes[rn] = (raw, patches)
    rstat[rn] = dict(바뀐청크=len(patches), 바뀐블록=nb_, 지운틱=nt, 지운블록엔티티=nbe, 바이옴칸=nbio)
    log(rn, rstat[rn])
# 쓸 리전 밖 청크에 바뀐 것이 있으면(나무 잎 등) 기록
for (cx, cz), c in CH.items():
    if c is None: continue
    rn = f'r.{cx//32}.{cz//32}.mca'
    if rn not in regs and (c['nv'] != c['v']).any(): outside.append([cx, cz, int((c['nv'] != c['v']).sum())])
if outside: raise SystemExit(f'쓸 리전 밖 청크 변경 {outside[:10]} — 중단')
STAT.update(리전=rstat, 열=CST, 나무=TREES, 물=SEAL, 바이옴=BSTAT)
if WRITE:
    for rn, (raw, patches) in newbytes.items():
        if patches: write_region(REGION/rn, raw, patches)
        else: shutil.copy2(BK/rn, REGION/rn)
        rstat[rn]['저장'] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((REGION/rn).stat().st_mtime))
        rstat[rn]['해시'] = hashlib.sha256((REGION/rn).read_bytes()).hexdigest()
    ch = [rn for rn in sorted(BJ) if hashlib.sha256((REGION/rn).read_bytes()).hexdigest() != BJ[rn]['백업해시']]
    (OUTD/'06-1_변경리전.txt').write_text(''.join(r+'\n' for r in ch), encoding='utf8')
    STAT['변경리전'] = ch
    lines = [f'region/{rn}\t{(REGION/rn).stat().st_size}\t{hashlib.sha256((REGION/rn).read_bytes()).hexdigest()}' for rn in sorted(BJ)]
    (QA/'06-1_저장해시.txt').write_text('\n'.join(lines)+'\n', encoding='utf8')
    log('저장 끝, 바뀐 리전', len(ch))
else:
    for rn, (raw, patches) in newbytes.items():
        if patches: rstat[rn]['시험바이트'] = len(build_region(raw, patches))
(QA/('06-1_적용_기록.json' if WRITE else '06-1_적용_시험.json')).write_text(json.dumps(STAT, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log('끝', '쓰기' if WRITE else '시험(쓰지 않음)')
