"""06-3 적용: Editing/06-3_설계.npz 를 작업장 월드에 쓴다. 늘 백업/06-3/ 에서 다시 만든다(06-0 규칙 1). 06-2 적용 방식을 따름(윗면 10 마른 낙석 추가).
열 다시 만들기: 새 열 = 출처 열(DX,DZ; 제 열이면 0)의 블록 층을 윗면 맞춤(off = 출처 지면 − 새 지면)으로 옮겨 씀.
 - 윗면 TOPK: 1 낙석 2 암벽 4 모래 해변(모래 3 + 사암 2) 5 자갈(2) 6 잔디(+흙 3) 7 바위 해안 8 물속 모래(2) 9 녹색 절벽 발치 10 마른 낙석(조약돌·자갈·안산암·돌)
 - 위: NWAT 또는 출처가 바다 밑이면 바닷물(수면 Y62) · TOPK 0 이면 출처 덮개 식물 · 제 열의 옛 땅·물·풀은 비움(나무 잎·줄기는 둠)
 - 처마(땅 밑 빈 공간 위에 땅이 걸친 열: 아치 등)는 건너뜀
순서: ① 나무 → ② 열 → ③ 옮긴 나무 놓기·뜬 잎 정리 → ④ 물(바다와 이어진 Y≤62 빈칸 메움, 둘레 빈칸 막음) → ⑤ 바이옴 → 쓰기
실행: python -I Source/06-3_적용.py [write]"""
import sys, json, time, shutil, hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from collections import deque
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import REG, AIR, BIO, payload, parse, serialize, chunk_volume, store_volume, pack_heightmap, write_region, build_region, gint, chunk_biomes, store_biomes
WRITE = 'write' in sys.argv
ED = WS/'Editing'; QA = WS/'QA'; OUTD = WS/'산출물'; BK = WS/'백업/06-3'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
SEA = 62
YB0, YB1 = 0, 320
X0, Z0 = 3072, 0
BJ = json.loads((QA/'06-3_백업.json').read_text(encoding='utf8'))['리전']
D = np.load(ED/'06-3_설계.npz'); A = np.load(ED/'06-3_전판독.npz')
BIOS = json.loads((ED/'06-3_전이름.json').read_text(encoding='utf8'))['바이옴']
H, W = D['MOD'].shape
MOD = D['MOD'].copy(); NG = D['NG'].astype(np.int32); DX = D['DX'].astype(np.int32); DZ = D['DZ'].astype(np.int32); TOPK = D['TOPK']
NWAT = D['NWAT']; NBIO = D['NBIO']; BIOCOPY = D['BIOCOPY']; ITEM = D['ITEM']; TRUNK = D['TRUNK']
g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32)
water0 = (fl > g) & ~A['flv']
def G(a, x, z): return a[z-Z0, x-X0]
STAT = {}
mz_, mx_ = np.nonzero(MOD); mx = mx_+X0; mz = mz_+Z0
regs = {f'r.{x//512}.{z//512}.mca' for x, z in zip(mx.tolist(), mz.tolist())}
bz_, bx_ = np.nonzero(NBIO != 255)
regs |= {f'r.{(x*4+X0)//512}.{(z*4+Z0)//512}.mca' for x, z in zip(bx_.tolist(), bz_.tolist())}
regs = sorted(regs)
if 'r.9.3.mca' in regs: raise SystemExit('r.9.3 은 쓰지 않는다 — 중단')
bad = [r for r in regs if r not in BJ]
if bad: raise SystemExit(f'백업 밖 리전 {bad} — 중단')
for rn in regs:
    if hashlib.sha256((BK/rn).read_bytes()).hexdigest() != BJ[rn]['백업해시']: raise SystemExit(f'{rn}: 백업 해시가 기록과 다르다 — 중단')
log('쓸 리전', regs, '백업 해시 확인')
STAT['쓸리전'] = regs

S = REG.get
WATER = S('water', level='0'); STONE = S('stone'); DIRT = S('dirt'); GRAVEL = S('gravel'); COBBLE = S('cobblestone'); TUFF = S('tuff'); ANDES = S('andesite')
MOSSYC = S('mossy_cobblestone'); SAND = S('sand'); SANDST = S('sandstone'); GRASS = S('grass_block', snowy='false'); MOSS = S('moss_block')
ART_KW = ('planks', 'stairs', '_slab', 'fence', '_door', 'lantern', 'torch', 'brick', 'bell', 'banner', 'chain', 'wool', '_wall', 'stripped_', 'polished_',
          'chiseled_', 'smooth_stone', 'glass', 'trapdoor', 'ladder', 'barrel', 'chest', 'crafting', 'campfire', '_bed', 'sign', 'bookshelf', 'flower_pot',
          'scaffolding', 'rail', 'hay_block', 'glazed', 'concrete', 'iron_bars', 'cauldron', 'anvil', 'lectern', 'composter', 'dirt_path', 'candle', 'button',
          'pressure_plate', 'lever', 'furnace', 'smoker', 'loom', 'grindstone', 'stonecutter', 'jack_o_lantern', 'skull', 'head', 'shroomlight', 'sea_lantern',
          'glowstone', 'froglight', 'end_rod', 'quartz', 'cut_', 'tiles', 'pillar')
PLANT_KW = ('sapling', 'flower', 'tulip', 'poppy', 'dandelion', 'orchid', 'allium', 'bluet', 'daisy', 'cornflower', 'lily', 'rose', 'peony', 'lilac', 'sunflower',
            'bush', 'kelp', 'seagrass', 'sugar_cane', 'berry', 'mushroom', 'propagule', 'petals', 'dripleaf', 'azalea', 'eyeblossom', 'leaf_litter', 'carpet',
            'grass', 'fern', 'dry_grass', 'pitcher', 'torchflower', 'cactus_flower', 'firefly', 'wildflowers', 'snow', 'dead_bush', 'cobweb', 'roots', 'lichen', 'coral')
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
    plant = np.array([(not l and not f and not ar and not w and not ai) and (any(k in a for k in PLANT_KW) and a not in ('grass_block', 'mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block', 'snow_block') and not a.endswith('coral_block'))
                      for a, l, f, ar, w, ai in zip(nm, log_, leaf, art, wat, air)])
    mush = np.array([a in ('mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block') for a in nm])
    terr = ~(air | wat | log_ | leaf | art | plant | mush) & ~np.array([a == 'lava' for a in nm])
    fall = np.array([a in ('sand', 'red_sand', 'gravel', 'suspicious_sand', 'suspicious_gravel') or a.endswith('concrete_powder') for a in nm])
    wlog = np.array(['waterlogged=true' in k for k in ks])
    wplant = np.array([a in WATERPLANT or ('coral' in a and not a.endswith('block')) for a in nm])
    TBL.update(n=n, air=air, wat=wat, log=log_, leaf=leaf, art=art, plant=plant, mush=mush, terr=terr, fall=fall, wlog=wlog, wplant=wplant,
               clear=air | wat | plant | terr, place_ok=air | plant, dbl=np.array([a in DBL for a in nm]))
    return TBL

CH = {}; _raw = {}
def rawof(rn):
    if rn not in _raw: _raw[rn] = (BK/rn).read_bytes()
    return _raw[rn]
def chunk(cx, cz):
    k = (cx, cz)
    if k in CH: return CH[k]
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
for (cx, cz) in sorted(set(zip((mx//16).tolist(), (mz//16).tolist()))): chunk(cx, cz)
log('청크(바뀌는 열)', len(CH))

# ------------------------------------------------------------------ 처마(아치) 열 빼기: 옛 지면 아래 30칸 안에 빈 칸 3칸↑ 위에 땅이 걸친 열
T = tables()
OVER = 0
for k in range(len(mx)):
    x, z = int(mx[k]), int(mz[k]); o = ocol(x, z)
    if o is None: continue
    g0 = int(G(g, x, z))
    seg = o[max(0, g0-30-YB0):g0-YB0+1]
    tr = T['terr'][seg]
    if len(tr) > 4:
        holes = (~tr[:-1]) & ~T['wat'][seg[:-1]]
        # 지면 아래 빈 칸 연속 3칸 이상이고 그 위에 땅이 있으면 처마
        run = 0; mx_run = 0
        for v_ in holes[::-1]:
            run = run+1 if v_ else 0; mx_run = max(mx_run, run)
        if mx_run >= 3 and int(G(g, x, z))-int(NG[z-Z0, x-X0]) != 0:
            MOD[z-Z0, x-X0] = False; OVER += 1
STAT['처마건너뜀'] = OVER
mz_, mx_ = np.nonzero(MOD); mx = mx_+X0; mz = mz_+Z0
log('처마 건너뜀', OVER)

# ------------------------------------------------------------------ ① 나무
from scipy.ndimage import label
newwater_col = (NWAT | (water0[np.clip(np.arange(H)[:, None]+DZ, 0, H-1), np.clip(np.arange(W)[None, :]+DX, 0, W-1)])) & MOD
dG = np.where(MOD, NG-g, 0)
cand = TRUNK & MOD & ((dG != 0) | newwater_col)
tz, tx = np.nonzero(cand)
done = set(); TREES = dict(걷음=[], 옮김=[], 옮김_못놓은칸=0, 걷은칸=0, 옮긴칸=0, 밑동연장=0, 대상밑동열=int(len(tz)))
MOVES = []
S26 = np.ones((3, 3, 3), bool)
for k in range(len(tz)):
    x, z = int(tx[k])+X0, int(tz[k])+Z0
    if (x, z) in done: continue
    gy = int(G(g, x, z)); R = 14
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
    if T['art'][V[vox]].any(): continue
    inwater = any(G(newwater_col, bxx, bzz) and G(NG, bxx, bzz) < SEA for bxx, bzz, _ in bases)
    deltas = [int(G(dG, bxx, bzz)) for bxx, bzz, _ in bases]
    if inwater:
        for (a, b, c, s) in vlist: setv(a, b, c, AIR)
        TREES['걷음'].append(dict(자리=[x, gy+1, z], 칸=len(vlist), 종류=REG.names[vlist[0][3]] if vlist else ''))
        TREES['걷은칸'] += len(vlist)
    elif max(deltas) != 0 or min(deltas) != 0:
        dl = max(deltas)
        for (a, b, c, s) in vlist: setv(a, b, c, AIR)
        MOVES.append((vlist, dl, bases))
        TREES['옮김'].append(dict(자리=[x, gy+1, z], 높이변화=dl, 칸=len(vlist)))
log('나무', dict(걷음=len(TREES['걷음']), 옮김=len(TREES['옮김']), 걷은칸=TREES['걷은칸']))

# ------------------------------------------------------------------ ② 열 다시 만들기
CST = dict(열=0, 출처다른열=0, 물열=0, 덮개=0, 묻힌통나무건너뜀=0, 빈출처채움=0, 내륙물출처건너뜀=0, **{f'윗면{k}': 0 for k in range(11)})
def hsh(x, z, a=73856093, b=19349663): return (((x*a) ^ (z*b)) & 0xffff)/65535.0
def talus_block(x, z):
    r = hsh(x, z); return COBBLE if r < 0.35 else (GRAVEL if r < 0.7 else (TUFF if r < 0.85 else MOSSYC))
def outcrop_block(x, z): return ANDES if hsh(x, z, 83492791, 2654435761) < 0.45 else STONE
def rock_block(x, z):
    r = hsh(x, z, 2654435761, 40503); return STONE if r < 0.35 else (ANDES if r < 0.6 else (MOSSYC if r < 0.82 else COBBLE))
def dry_talus(x, z):
    r = hsh(x, z, 1597334677, 3812015801); return COBBLE if r < 0.3 else (GRAVEL if r < 0.55 else (ANDES if r < 0.8 else STONE))
def green_block(x, z):
    r = hsh(x, z, 97531, 1234567); return MOSS if r < 0.35 else (GRASS if r < 0.6 else (MOSSYC if r < 0.85 else COBBLE))
for z, x in zip(mz.tolist(), mx.tolist()):
    col = ncol(x, z); o = ocol(x, z)
    if col is None: continue
    sx, sz = x+int(G(DX, x, z)), z+int(G(DZ, x, z))
    s = ocol(sx, sz)
    if s is None: s = o; sx, sz = x, z
    T = tables()
    gs = int(G(g, sx, sz)); N_ = int(G(NG, x, z)); g0 = int(G(g, x, z))
    if G(water0, sx, sz) and int(G(fl, sx, sz)) > SEA: CST['내륙물출처건너뜀'] += 1; continue
    off = gs-N_
    ybase = max(YB0+abs(off)+2, min(g0, N_, gs)-8)
    CST['열'] += 1
    if (sx, sz) != (x, z): CST['출처다른열'] += 1
    def Y(y): return y-YB0
    f0 = int(G(fl, x, z)) if G(water0, x, z) else g0
    ytop = min(YB1-3, max(g0, f0, N_, SEA if G(water0, x, z) else 0)+3)
    for y in range(ybase+1, ytop+1):
        b = col[Y(y)]
        if T['clear'][b] or (T['wlog'][b] and not T['log'][b] and not T['leaf'][b]): col[Y(y)] = AIR
    for y in range(ybase+1, N_+1):
        cur = col[Y(y)]
        if T['log'][cur] or T['art'][cur]: CST['묻힌통나무건너뜀'] += 1; continue
        b = int(s[Y(y+off)])
        if not T['terr'][b] or T['art'][b]:
            b = STONE if y < N_-3 else DIRT; CST['빈출처채움'] += 1
        col[Y(y)] = b
    tk = int(G(TOPK, x, z)); CST[f'윗면{tk}'] += 1
    cov_src = None
    def put(y, b):
        if not (T['log'][col[Y(y)]] or T['art'][col[Y(y)]]): col[Y(y)] = b
    if tk == 1: put(N_, talus_block(x, z))
    elif tk == 2: put(N_, outcrop_block(x, z))
    elif tk == 4:
        for k_ in range(3): put(N_-k_, SAND)
        for k_ in range(3, 5): put(N_-k_, SANDST)
    elif tk == 5:
        put(N_, GRAVEL); put(N_-1, GRAVEL)
        if not T['terr'][col[Y(N_-2)]]: col[Y(N_-2)] = STONE
    elif tk == 6:
        put(N_, GRASS)
        for k_ in range(1, 4): put(N_-k_, DIRT)
    elif tk == 7:
        put(N_, rock_block(x, z)); put(N_-1, STONE)
    elif tk == 8:
        put(N_, SAND); put(N_-1, SAND)
        if not T['terr'][col[Y(N_-2)]]: col[Y(N_-2)] = SANDST
    elif tk == 9:
        b9 = green_block(x, z); put(N_, b9)
        if b9 in (GRASS, MOSS): put(N_-1, DIRT); put(N_-2, DIRT)
    elif tk == 10: put(N_, dry_talus(x, z))
    else: cov_src = (s, gs)
    if T['fall'][col[Y(N_)]] and not T['terr'][col[Y(N_-1)]]: col[Y(N_-1)] = DIRT
    if REG.names[col[Y(N_)]] in ('grass_block', 'podzol', 'mycelium', 'moss_block') and REG.names[col[Y(N_-1)]] in ('sand', 'gravel', 'clay', 'sandstone'): col[Y(N_-1)] = DIRT
    sw = bool(G(NWAT, x, z)) or (bool(G(water0, sx, sz)) and int(G(fl, sx, sz)) > gs)
    if sw and N_ < SEA:
        CST['물열'] += 1
        for y in range(N_+1, SEA+1):
            cur = col[Y(y)]
            if T['log'][cur] or T['leaf'][cur] or T['art'][cur]: continue
            b = int(s[Y(y+off)]) if YB0 <= y+off < YB1 else WATER
            col[Y(y)] = b if (T['wat'][b] or T['wplant'][b] or (T['wlog'][b] and not T['log'][b])) else WATER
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
    cxw, cyw, czw = d_['자리']; R2, R1 = 26, 16
    yb0 = max(YB0, cyw-30); yb1 = min(YB1, cyw+56)
    V = get_box('nv', cxw-R2, cxw+R2+1, czw-R2, czw+R2+1, yb0, yb1)
    T = tables()                     # 새 청크를 읽으면 블록 상태 표가 늘어남 → 읽은 뒤에 표를 만든다
    lg = T['log'][V]; lfm = np.array(['leaves' in a for a in REG.names])[V]
    if not lfm.any(): continue
    dist_ = nd.distance_transform_edt(~lg) if lg.any() else np.full(V.shape, 99.0)
    far = lfm & (dist_ > 7.0)
    far[:, :R2-R1] = False; far[:, R2+R1+1:] = False; far[:, :, :R2-R1] = False; far[:, :, R2+R1+1:] = False
    for b, c, a in zip(*np.nonzero(far)): setv(int(a+cxw-R2), int(b+yb0), int(c+czw-R2), AIR); TREES['뜬잎정리'] += 1
log('나무 놓기', {k: v for k, v in TREES.items() if not isinstance(v, list)})

# ------------------------------------------------------------------ ④ 물
SEAL = dict(메운칸=0, 막은칸=0, 물아래빈칸받침=0)
T = tables()
modset = set(zip(mx.tolist(), mz.tolist()))
q = deque()
def isw(b): return b is not None and (T['wat'][b] or (T['wlog'][b] and not T['log'][b]) or T['wplant'][b])
for (x, z) in modset:
    if int(G(NG, x, z)) >= SEA: continue
    col = ncol(x, z)
    if col is None: continue
    for y in range(max(YB0, int(G(NG, x, z))+1), SEA+1):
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
T = tables()
ISW = T['wat'] | (T['wlog'] & ~T['log']) | T['wplant']
for (x, z) in modset:
    col = ncol(x, z)
    if col is None: continue
    wy = np.nonzero(ISW[col[1:SEA+1-YB0]])[0]
    if not len(wy): continue
    for y in (wy+YB0+1).tolist():
        if T['place_ok'][col[y-1-YB0]] and not isw(int(col[y-1-YB0])): col[y-1-YB0] = STONE; SEAL['물아래빈칸받침'] += 1
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            xn, zn = x+dx, z+dz
            if (xn, zn) in modset: continue
            bn = getv('nv', xn, y, zn)
            if bn is not None and T['place_ok'][bn] and not isw(bn):
                gnx = int(G(g, xn, zn)) if 0 <= zn-Z0 < H and 0 <= xn-X0 < W else -999
                setv(xn, y, zn, DIRT if y >= gnx-3 else STONE); SEAL['막은칸'] += 1
log('물', SEAL)

# ------------------------------------------------------------------ ⑤ 바이옴: BIOCOPY 칸은 출처 칸 기둥, NBIO 칸은 지정 바이옴(기둥 전체)
BSTAT = dict(옮김칸=0, 지정칸=0)
nb_id = {i: BIO.get('minecraft:'+n) for i, n in enumerate(BIOS) if n != '?'}
newbio = {}
need = set()
for z4, x4 in zip(bz_.tolist(), bx_.tolist()): need.add(((x4*4+X0)//16, (z4*4+Z0)//16))
for k in need: chunk(*k)
for (cx, cz), c in list(CH.items()):
    if c is None: continue
    rn = f'r.{cx//32}.{cz//32}.mca'
    if rn not in regs: continue
    b = c['bio'].copy(); ch_ = False
    x0, z0 = cx*16, cz*16
    if not (0 <= z0-Z0 < H and 0 <= x0-X0 < W): continue
    bc = BIOCOPY[z0-Z0:z0-Z0+16, x0-X0:x0-X0+16] & MOD[z0-Z0:z0-Z0+16, x0-X0:x0-X0+16]
    if bc.any():
        for bz in range(4):
            for bx in range(4):
                if bc[bz*4:bz*4+4, bx*4:bx*4+4].sum() < 8: continue
                xc, zc = x0+bx*4+2, z0+bz*4+2
                sxc, szc = xc+int(G(DX, xc, zc)), zc+int(G(DZ, xc, zc))
                sc_ = chunk(sxc//16, szc//16)
                if sc_ is None: continue
                k = ((szc % 16)//4)*4+(sxc % 16)//4; kt = bz*4+bx
                for sec in range(24):
                    for yy in range(4):
                        v = sc_['bio'][sec, yy*16+k]
                        if v >= 0 and b[sec, yy*16+kt] != v: b[sec, yy*16+kt] = v; ch_ = True; BSTAT['옮김칸'] += 1
    nb = NBIO[(z0-Z0)//4:(z0-Z0)//4+4, (x0-X0)//4:(x0-X0)//4+4]
    for bz in range(4):
        for bx in range(4):
            if nb[bz, bx] == 255: continue
            v = nb_id[int(nb[bz, bx])]
            for sec in range(24):
                for yy in range(4):
                    if b[sec, yy*16+bz*4+bx] >= 0 and b[sec, yy*16+bz*4+bx] != v: b[sec, yy*16+bz*4+bx] = v; ch_ = True; BSTAT['지정칸'] += 1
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
for (cx, cz), c in CH.items():
    if c is None: continue
    rn = f'r.{cx//32}.{cz//32}.mca'
    if rn not in regs and (c['nv'] != c['v']).any(): outside.append([cx, cz, int((c['nv'] != c['v']).sum())])
if outside: raise SystemExit(f'쓸 리전 밖 청크 변경 {outside[:10]} — 중단')
STAT.update(리전=rstat, 열=CST, 나무=TREES, 물=SEAL, 바이옴=BSTAT)
np.save(ED/'06-3_적용MOD.npy', MOD)
if WRITE:
    for rn, (raw, patches) in newbytes.items():
        if patches: write_region(REGION/rn, raw, patches)
        else: shutil.copy2(BK/rn, REGION/rn)
        rstat[rn]['저장'] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((REGION/rn).stat().st_mtime))
        rstat[rn]['해시'] = hashlib.sha256((REGION/rn).read_bytes()).hexdigest()
    ch = [rn for rn in sorted(BJ) if hashlib.sha256((REGION/rn).read_bytes()).hexdigest() != BJ[rn]['백업해시']]
    (OUTD/'06-3_변경리전.txt').write_text(''.join(r+'\n' for r in ch), encoding='utf8')
    STAT['변경리전'] = ch
    lines = [f'region/{rn}\t{(REGION/rn).stat().st_size}\t{hashlib.sha256((REGION/rn).read_bytes()).hexdigest()}' for rn in sorted(BJ)]
    (QA/'06-3_저장해시.txt').write_text('\n'.join(lines)+'\n', encoding='utf8')
    log('저장 끝, 바뀐 리전', len(ch))
else:
    for rn, (raw, patches) in newbytes.items():
        if patches: rstat[rn]['시험바이트'] = len(build_region(raw, patches))
(QA/('06-3_적용_기록.json' if WRITE else '06-3_적용_시험.json')).write_text(json.dumps(STAT, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log('끝', '쓰기' if WRITE else '시험(쓰지 않음)')
