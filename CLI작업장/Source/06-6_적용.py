"""06-6 적용: Editing/06-6_설계.npz 를 작업장 월드에 쓴다. 늘 백업/06-6/ 에서 다시 만든다(06-0 규칙 1). 06-3 적용 방식(출처 열 층 옮김)을 이어 씀.
열 다시 만들기: 새 열 = 출처 열(DX,DZ; 제 열이면 0)의 블록 층을 윗면 맞춤(off = 출처 지면 − 새 지면)으로 옮겨 씀(눈 블록·잔디·흙 층이 함께 따라감).
 - 윗면 TOPK: 2 튀어나온 바위(돌·안산암) 10 마른 낙석(조약돌·자갈·안산암·돌) 11 바위 규칙(05-0B 층 1: 돌·안산암·응회암·자갈 무리) 12 흙으로 되돌림(눈밭은 눈 블록, 아니면 잔디+흙)
 - RPMOD(높이 그대로, 둘레 16칸에서 경사가 바뀌어 층 1 규칙 결과가 바뀐 칸): 윗면 블록만
 - 지층 띠(STRATA): 절벽 띠 열의 드러난 면(4방 최저 새 높이+1 ~ 새 지면−3)의 자연 바위를 비스듬한 띠 재질(돌·안산암·응회암)로
 - 처마(옛 지면 아래 빈칸 3칸↑ 위에 땅이 걸친 열)는 건너뜀
 - 눈(05-0B4): 추운 바이옴 + 눈밭(σ24 눈 비율 0.45↑) 칸의 바뀐 열은 맨 위에 눈층, 따뜻한 바이옴 칸으로 옮겨진 눈 블록·눈층은 잔디·공기로
고원 몸체 면(3D, 바람 몸체 11개 가장자리 열: 바깥 이웃이 12칸↑ 낮은 열): y = 바깥 지면+3 ~ 몸체 지면−5 만
 - 지층 띠 재질, 세로 홈(깊이 1–2), 띠 경계 선반·처마(바깥으로 1–2칸, 아래가 비면 처마). 꼭대기·윗면 변경 0
 - 뺌: 인공 블록+6, 길+3, 진입로·공사 흔적(E16), 처마 덩어리, 물+6, 동굴(몸체 안 빈칸 열)+14, SOFT(동굴① 북서 모서리)
순서: ① 나무 → ② 열 → ③ 윗면만 → ④ 고원 면 → ⑤ 옮긴 나무 놓기·뜬 잎 정리 → ⑥ 눈 → ⑦ 물 둘레 막기 → 쓰기
실행: python -I Source/06-6_적용.py [write]"""
import sys, json, time, shutil, hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import REG, AIR, BIO, payload, parse, serialize, chunk_volume, store_volume, pack_heightmap, write_region, build_region, gint, chunk_biomes
from b41_lib import noise2
WRITE = 'write' in sys.argv
ED = WS/'Editing'; QA = WS/'QA'; OUTD = WS/'산출물'; BK = WS/'백업/06-6'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
SEA = 62
YB0, YB1 = 0, 320
X0, Z0 = 2048, 0
BJ = json.loads((QA/'06-6_백업.json').read_text(encoding='utf8'))['리전']
D = np.load(ED/'06-6_설계.npz'); A = np.load(ED/'06-6_전판독.npz'); F = np.load(ED/'06-6_고정잠금.npz'); LK = np.load(ED/'06-6_잠금.npz')
NMJ = json.loads((ED/'06-6_전이름.json').read_text(encoding='utf8'))
H, W = D['MOD'].shape
MOD = D['MOD'].copy(); RPMOD = D['RPMOD'] & ~MOD; NG = D['NG'].astype(np.int32); DX = D['DX'].astype(np.int32); DZ = D['DZ'].astype(np.int32); TOPK = D['TOPK']
STRATA = D['STRATA']; TRUNK = D['TRUNK']
g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32)
water0 = (fl > g) & ~A['flv']
gname = np.array(NMJ['블록'])[A['gid']]; cname = np.array(NMJ['블록'])[A['cov']]
snowc = (cname == 'snow') | np.isin(gname, ['snow_block', 'powder_snow'])
SF = nd.gaussian_filter(snowc.astype(np.float32), 24) >= 0.45
def G(a, x, z): return a[z-Z0, x-X0]
def ss(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
STAT = {}
# ------------------------------------------------------------------ 고원 몸체 면 열
BODY = F['BODY']; BODYL = F['BODYL']
pad = np.pad(g, 1, mode='edge')
NBS = ((1, 0), (-1, 0), (0, 1), (0, -1))
nbh = np.stack([pad[1+dz:1+dz+H, 1+dx:1+dx+W] for dz, dx in NBS])
lo = nbh.min(0); arg = nbh.argmin(0)
gt = LK['gapTop'].astype(np.int32)
dedge = nd.distance_transform_edt(BODY)
cavecol = BODY & (gt > -64) & (dedge >= 5)
EXF = F['ART6'] | F['ROAD3'] | F['E16'] | F['OHK'] | nd.binary_dilation(water0, iterations=6) | (nd.distance_transform_edt(~cavecol) <= 14) | F['SOFT'] | F['NOBK'] | F['R31'] | F['ROUTE6'] | F['ICE12'] | F['STRUCT'] | F['LMK'] | F['TZ']
FACE = BODY & ((g-lo) >= 12) & ~EXF
fz_, fx_ = np.nonzero(FACE)
STAT['고원면'] = dict(가장자리열_전체=int((BODY & ((g-lo) >= 12)).sum()), 뺀열=int((BODY & ((g-lo) >= 12) & EXF).sum()), 대상열=int(FACE.sum()), 동굴열=int(cavecol.sum()))
mz_, mx_ = np.nonzero(MOD); mx = mx_+X0; mz = mz_+Z0
rz_, rx_ = np.nonzero(RPMOD)
regs = {f'r.{x//512}.{z//512}.mca' for x, z in zip(mx.tolist(), mz.tolist())}
regs |= {f'r.{(x+X0)//512}.{(z+Z0)//512}.mca' for x, z in zip(rx_.tolist(), rz_.tolist())}
regs |= {f'r.{(x+X0)//512}.{(z+Z0)//512}.mca' for x, z in zip(fx_.tolist(), fz_.tolist())}
regs = sorted(regs)
bad = [r for r in regs if r not in BJ]
if bad: raise SystemExit(f'백업 밖 리전 {bad} — 중단')
for rn in regs:
    if hashlib.sha256((BK/rn).read_bytes()).hexdigest() != BJ[rn]['백업해시']: raise SystemExit(f'{rn}: 백업 해시가 기록과 다르다 — 중단')
log('쓸 리전', len(regs), regs)
STAT['쓸리전'] = regs
# ---- 묶음 실행(메모리): grp=i/n → 쓸 리전을 n 묶음으로 나눠 i번째만. 묶음 밖 청크에 닿은 변경(나무·잎·선반·막기)은 넘침 파일로 남겨 마지막 spill 단계에서 붙임
GI, GN = 0, 1
for a in sys.argv:
    if a.startswith('grp='): GI, GN = map(int, a[4:].split('/'))
szg = -(-len(regs)//GN)
GROUP = regs[GI*szg:(GI+1)*szg]
INGRP = np.zeros((H, W), bool)
for rn in GROUP:
    rx, rz = map(int, rn.split('.')[1:3])
    INGRP[max(0, rz*512-Z0):rz*512+512-Z0, max(0, rx*512-X0):rx*512+512-X0] = True
MOD &= INGRP; RPMOD &= INGRP; FACE &= INGRP
fz_, fx_ = np.nonzero(FACE)
mz_, mx_ = np.nonzero(MOD); mx = mx_+X0; mz = mz_+Z0
rz_, rx_ = np.nonzero(RPMOD)
STAT['묶음'] = dict(번호=GI, 수=GN, 리전=GROUP)
log('묶음', GI, '/', GN, GROUP)

S = REG.get
WATER = S('water', level='0'); STONE = S('stone'); DIRT = S('dirt'); GRAVEL = S('gravel'); COBBLE = S('cobblestone'); TUFF = S('tuff'); ANDES = S('andesite')
GRASS = S('grass_block', snowy='false'); GRASS_S = S('grass_block', snowy='true'); SNOWB = S('snow_block'); SNOWL = S('snow', layers='1')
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
ROCKN = {'stone', 'andesite', 'tuff', 'diorite', 'granite', 'deepslate', 'calcite', 'cobblestone', 'mossy_cobblestone', 'dripstone_block', 'cobbled_deepslate'}
COLD = {'snowy_plains', 'snowy_taiga', 'snowy_slopes', 'snowy_beach', 'frozen_peaks', 'jagged_peaks', 'grove', 'ice_spikes', 'frozen_river', 'frozen_ocean', 'deep_frozen_ocean'}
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
    rock = np.array([a in ROCKN for a in nm])
    ice = np.array([a in ('ice', 'packed_ice', 'blue_ice') for a in nm])
    snowl = np.array([a == 'snow' for a in nm]); snowb = np.array([a in ('snow_block', 'powder_snow') for a in nm])
    TBL.update(n=n, air=air, wat=wat, log=log_, leaf=leaf, art=art, plant=plant, mush=mush, terr=terr, fall=fall, wlog=wlog, wplant=wplant, rock=rock, ice=ice,
               snowl=snowl, snowb=snowb, clear=air | wat | plant | terr, place_ok=air | plant, dbl=np.array([a in DBL for a in nm]))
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
def biome_at(x, y, z):
    c = chunk(x//16, z//16)
    if c is None: return ''
    n = (y+64)//16; yy = ((y+64) % 16)//4
    b = c['bio'][n, yy*16+((z % 16)//4)*4+(x % 16)//4]
    return BIO.names[b].split(':')[-1] if b >= 0 else ''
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

# ------------------------------------------------------------------ 처마(아치) 열 빼기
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
        run = 0; mx_run = 0
        for v_ in holes[::-1]:
            run = run+1 if v_ else 0; mx_run = max(mx_run, run)
        if mx_run >= 3 and g0-int(NG[z-Z0, x-X0]) != 0:
            MOD[z-Z0, x-X0] = False; OVER += 1
STAT['처마건너뜀'] = OVER
mz_, mx_ = np.nonzero(MOD); mx = mx_+X0; mz = mz_+Z0
log('처마 건너뜀', OVER)

# ------------------------------------------------------------------ ① 나무
from scipy.ndimage import label
dG = np.where(MOD, NG-g, 0)
cand = TRUNK & MOD & (dG != 0)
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
    deltas = [int(G(dG, bxx, bzz)) for bxx, bzz, _ in bases]
    if max(deltas) != 0 or min(deltas) != 0:
        dl = max(deltas)
        for (a, b, c, s) in vlist: setv(a, b, c, AIR)
        MOVES.append((vlist, dl, bases))
        TREES['옮김'].append(dict(자리=[x, gy+1, z], 높이변화=dl, 칸=len(vlist)))
log('나무', dict(옮김=len(TREES['옮김'])))

# ------------------------------------------------------------------ ② 열 다시 만들기
CST = dict(열=0, 출처다른열=0, 덮개=0, 묻힌통나무건너뜀=0, 빈출처채움=0, 지층띠칸=0, **{f'윗면{k}': 0 for k in (0, 2, 10, 11, 12)})
def hsh(x, z, a=73856093, b=19349663): return (((x*a) ^ (z*b)) & 0xffff)/65535.0
def outcrop_block(x, z): return ANDES if hsh(x, z, 83492791, 2654435761) < 0.45 else STONE
def dry_talus(x, z):
    r = hsh(x, z, 1597334677, 3812015801); return COBBLE if r < 0.3 else (GRAVEL if r < 0.55 else (ANDES if r < 0.8 else STONE))
# 층 1 바위 재질(05-0B: 돌 .35 안산암 .30 응회암 .15 자갈 .20, 2–16블록 무리; 안산암은 경사 0.6↑, 자갈은 σ1.5 경사 1.2↑에서 돌)
RM = (TOPK == 11)
rmz, rmx = np.nonzero(RM)
RMAT = {}
if len(rmz):
    xa, xb, za, zb = rmx.min(), rmx.max()+1, rmz.min(), rmz.max()+1
    Fm = np.stack([0.7*noise2(np.arange(xa, xb)+X0, np.arange(za, zb)+Z0, 8.0, 66100+i)+0.5*noise2(np.arange(xa, xb)+X0, np.arange(za, zb)+Z0, 24.0, 66200+i) for i in range(4)])
    Wl = np.log(np.array([.35, .30, .15, .20]))[:, None, None]
    rk = np.argmax(Fm/0.51+1.6*Wl, 0)
    ngf = NG.astype(np.float64)
    sA = np.hypot(*np.gradient(nd.gaussian_filter(ngf[za:zb, xa:xb], 3.0))); s15A = np.hypot(*np.gradient(nd.gaussian_filter(ngf[za:zb, xa:xb], 1.5)))
    mats = np.array([STONE, ANDES, TUFF, GRAVEL])[rk]
    mats = np.where((mats == ANDES) & (sA < 0.6), STONE, mats); mats = np.where((mats == GRAVEL) & (s15A > 1.2), STONE, mats)
    for z_, x_ in zip(rmz.tolist(), rmx.tolist()): RMAT[(x_+X0, z_+Z0)] = int(mats[z_-za, x_-xa])
def soil_top(x, z):
    return SNOWB if G(SF, x, z) else GRASS
# 지층 띠: 비스듬한 면(지역마다 기울기 방향)
def band_mat(x, y, z):
    th = 0.7 if z < 1300 else (2.1 if x > 4250 else 4.0)
    tilt = 0.12
    u = y+tilt*(x*np.cos(th)+z*np.sin(th))+3.0*(hsh(x//24, z//24, 2246822519, 3266489917)-0.5)
    P = 7.0
    b = int(np.floor(u/P))
    r = hsh(b, 7, 668265263, 374761393)
    return STONE if r < 0.45 else (ANDES if r < 0.78 else TUFF)
NG_ = NG
def nmin4(x, z):
    return min(int(NG_[z-Z0+dz, x-X0+dx]) if (0 <= z-Z0+dz < H and 0 <= x-X0+dx < W) else 999 for dz, dx in NBS)
for z, x in zip(mz.tolist(), mx.tolist()):
    col = ncol(x, z); o = ocol(x, z)
    if col is None: continue
    sx, sz = x+int(G(DX, x, z)), z+int(G(DZ, x, z))
    s = ocol(sx, sz)
    if s is None: s = o; sx, sz = x, z
    T = tables()
    gs = int(G(g, sx, sz)); N_ = int(G(NG, x, z)); g0 = int(G(g, x, z))
    off = gs-N_
    ybase = max(YB0+abs(off)+2, min(g0, N_, gs)-8)
    CST['열'] += 1
    if (sx, sz) != (x, z): CST['출처다른열'] += 1
    def Y(y): return y-YB0
    ytop = min(YB1-3, max(g0, N_)+3)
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
    tk = int(G(TOPK, x, z)); CST[f'윗면{tk}'] = CST.get(f'윗면{tk}', 0)+1
    cov_src = None
    def put(y, b):
        if not (T['log'][col[Y(y)]] or T['art'][col[Y(y)]]): col[Y(y)] = b
    if tk == 2: put(N_, outcrop_block(x, z))
    elif tk == 10: put(N_, dry_talus(x, z))
    elif tk == 11: put(N_, RMAT.get((x, z), STONE))
    elif tk == 12:
        put(N_, soil_top(x, z)); put(N_-1, DIRT)
    else: cov_src = (s, gs)
    if G(STRATA, x, z):
        lo_ = nmin4(x, z)
        for y in range(max(ybase+1, lo_+1), N_-2):
            if T['rock'][col[Y(y)]]: col[Y(y)] = band_mat(x, y, z); CST['지층띠칸'] += 1
    if T['fall'][col[Y(N_)]] and not T['terr'][col[Y(N_-1)]]: col[Y(N_-1)] = DIRT
    if REG.names[col[Y(N_)]] in ('grass_block', 'podzol', 'mycelium', 'moss_block') and REG.names[col[Y(N_-1)]] in ('sand', 'gravel', 'clay', 'sandstone'): col[Y(N_-1)] = DIRT
    if cov_src is not None and N_ >= SEA:
        cs, cg = cov_src
        c1 = int(cs[Y(cg+1)]); c2 = int(cs[Y(cg+2)])
        if T['plant'][c1] and not T['wplant'][c1] and not T['wlog'][c1] and T['air'][col[Y(N_+1)]]:
            if T['dbl'][c1]:
                if T['air'][col[Y(N_+2)]] and c2 != AIR and REG.names[c2] == REG.names[c1]: col[Y(N_+1)] = c1; col[Y(N_+2)] = c2; CST['덮개'] += 1
            elif REG.names[c1] != 'sugar_cane':
                col[Y(N_+1)] = c1; CST['덮개'] += 1
log('열', CST)

# ------------------------------------------------------------------ ③ 윗면만(높이 그대로)
RST = dict(바위로=0, 흙으로=0, 건너뜀=0)
for z_, x_ in zip(rz_.tolist(), rx_.tolist()):
    x, z = x_+X0, z_+Z0
    col = ncol(x, z)
    if col is None: continue
    T = tables(); y = int(G(g, x, z))
    cur = col[y-YB0]
    if not T['terr'][cur] or T['art'][cur]: RST['건너뜀'] += 1; continue
    tk = int(G(TOPK, x, z))
    if tk == 11: col[y-YB0] = RMAT.get((x, z), STONE); RST['바위로'] += 1
    elif tk == 12:
        col[y-YB0] = soil_top(x, z)
        if T['rock'][col[y-1-YB0]] or T['fall'][col[y-1-YB0]]: col[y-1-YB0] = DIRT
        RST['흙으로'] += 1
log('윗면만', RST)

# ------------------------------------------------------------------ ④ 고원 몸체 면(3D)
FST = dict(대상열=int(len(fz_)), 띠칸=0, 홈칸=0, 선반칸=0, 처마칸=0, 건너뜀_막힘=0)
for z_, x_ in zip(fz_.tolist(), fx_.tolist()):
    x, z = x_+X0, z_+Z0
    col = ncol(x, z)
    if col is None: continue
    gb = int(g[z_, x_]); gl = int(lo[z_, x_]); dz, dx = NBS[int(arg[z_, x_])]
    xo, zo = x+dx, z+dz
    if not (0 <= zo-Z0 < H and 0 <= xo-X0 < W) or BODY[zo-Z0, xo-X0] or EXF[zo-Z0, xo-X0]: FST['건너뜀_막힘'] += 1; continue
    colo = ncol(xo, zo); coli = ncol(x-dx, z-dz)
    if colo is None or coli is None: continue
    xi_, zi_ = x-dx-X0, z-dz-Z0
    iok = (0 <= zi_ < H and 0 <= xi_ < W) and not EXF[zi_, xi_] and BODY[zi_, xi_]
    gi_in = int(g[zi_, xi_]) if iok else -999          # 안쪽 열은 몸체·잠금 밖일 때만, 그 지면 5칸 아래까지만 건드림
    T = tables()
    y0, y1 = gl+3, gb-5
    if y1-y0 < 4: continue
    bl = int(BODYL[z_, x_])
    # 세로 홈: 열 노이즈(가로 약 9칸) 무리 + 세로 길이 노이즈
    ng = hsh(x//3, z//3, 40503+bl, 2654435761); ng2 = hsh(x//7, z//7, 97531+bl, 1234567)
    groove = (ng*0.6+ng2*0.4) > 0.80
    gdeep = (ng*0.6+ng2*0.4) > 0.90
    gy0 = y0+int((y1-y0)*0.25*hsh(x//9, z//9, 7919, 104729)); gy1 = y1-int((y1-y0)*0.3*hsh(x//9, z//9, 15485863, 32452843))
    prevb = None
    for y in range(y0, y1+1):
        cur = col[y-YB0]
        if not T['rock'][cur]: prevb = None; continue
        bm = band_mat(x, y, z)
        if groove and gy0 <= y <= gy1 and T['air'][colo[y-YB0]]:
            col[y-YB0] = AIR; FST['홈칸'] += 1
            if gdeep and y <= gi_in-5 and T['rock'][coli[y-YB0]] and y < gy1-1: coli[y-YB0] = AIR; FST['홈칸'] += 1
            prevb = None; continue
        if cur != bm: col[y-YB0] = bm; FST['띠칸'] += 1
        if y <= gi_in-5 and T['rock'][coli[y-YB0]] and coli[y-YB0] != bm: coli[y-YB0] = bm
        # 띠 경계 선반·처마(바깥 이웃 칸에 1–2칸)
        b_ = int(np.floor((y+0.12*(x*np.cos(0.7 if z < 1300 else (2.1 if x > 4250 else 4.0))+z*np.sin(0.7 if z < 1300 else (2.1 if x > 4250 else 4.0)))+3.0*(hsh(x//24, z//24, 2246822519, 3266489917)-0.5))/7.0))
        if prevb is not None and b_ != prevb and hsh(x//5, z//5, 1597334677+y//7, 3812015801) > 0.55 and y+1 < y1:
            if T['air'][colo[y-YB0]] and T['air'][colo[y+1-YB0]]:
                colo[y-YB0] = bm; FST['선반칸'] += 1
                if not T['terr'][colo[y-1-YB0]]: FST['처마칸'] += 1
                x2, z2 = xo+dx, zo+dz
                if hsh(x, z, 19349663, 83492791) > 0.7 and 0 <= z2-Z0 < H and 0 <= x2-X0 < W and not EXF[z2-Z0, x2-X0] and not BODY[z2-Z0, x2-X0]:
                    c2 = ncol(x2, z2)
                    if c2 is not None and T['air'][c2[y-YB0]] and T['air'][c2[y+1-YB0]]: c2[y-YB0] = bm; FST['선반칸'] += 1
        prevb = b_
log('고원 면', FST)

# ------------------------------------------------------------------ ⑤ 옮긴 나무 놓기 + 뜬 잎 정리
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
for d_ in TREES['옮김']:
    cxw, cyw, czw = d_['자리']; R2, R1 = 26, 16
    yb0 = max(YB0, cyw-30); yb1 = min(YB1, cyw+56)
    V = get_box('nv', cxw-R2, cxw+R2+1, czw-R2, czw+R2+1, yb0, yb1)
    T = tables()
    lg = T['log'][V]; lfm = np.array(['leaves' in a for a in REG.names])[V]
    if not lfm.any(): continue
    dist_ = nd.distance_transform_edt(~lg) if lg.any() else np.full(V.shape, 99.0)
    far = lfm & (dist_ > 7.0)
    far[:, :R2-R1] = False; far[:, R2+R1+1:] = False; far[:, :, :R2-R1] = False; far[:, :, R2+R1+1:] = False
    for b, c, a in zip(*np.nonzero(far)): setv(int(a+cxw-R2), int(b+yb0), int(c+czw-R2), AIR); TREES['뜬잎정리'] += 1
log('나무 놓기', {k: v for k, v in TREES.items() if not isinstance(v, list)})

# ------------------------------------------------------------------ ⑥ 눈(05-0B4 규칙)
SST = dict(눈층덮음=0, 따뜻한칸_눈블록_잔디로=0, 따뜻한칸_눈층걷음=0, 추운칸_눈밭밖=0)
allc = set(zip(mx.tolist(), mz.tolist())) | {(x+X0, z+Z0) for z, x in zip(rz_.tolist(), rx_.tolist())}
for (x, z) in allc:
    col = ncol(x, z)
    if col is None: continue
    T = tables()
    nz = np.nonzero(~T['air'][col])[0]
    if not len(nz): continue
    ytop = int(nz.max())+YB0
    yg = ytop
    while yg > YB0 and (T['plant'][col[yg-YB0]] or T['leaf'][col[yg-YB0]] or T['log'][col[yg-YB0]]): yg -= 1
    if T['leaf'][col[ytop-YB0]] or T['log'][col[ytop-YB0]]: continue        # 수관 아래는 그대로
    top = col[yg-YB0]
    if not T['terr'][top]: continue
    bn = biome_at(x, yg+1, z)
    cold = bn in COLD
    above = col[yg+1-YB0]
    if cold:
        if G(SF, x, z):
            if T['air'][above] and not T['ice'][top] and not T['snowb'][top] and not T['snowl'][top]:
                col[yg+1-YB0] = SNOWL; SST['눈층덮음'] += 1
                if REG.names[top] == 'grass_block': col[yg-YB0] = GRASS_S
        else: SST['추운칸_눈밭밖'] += 1
    else:
        if T['snowb'][top]: col[yg-YB0] = GRASS; SST['따뜻한칸_눈블록_잔디로'] += 1
        if T['snowl'][above]: col[yg+1-YB0] = AIR; SST['따뜻한칸_눈층걷음'] += 1
        if REG.keys[col[yg-YB0]] == REG.keys[GRASS_S]: col[yg-YB0] = GRASS
log('눈', SST)

# ------------------------------------------------------------------ ⑦ 물 둘레 막기(바뀐 열 옆 물이 새지 않게)
SEAL = dict(막은칸=0)
T = tables()
ISW = T['wat'] | (T['wlog'] & ~T['log']) | T['wplant']
modset = set(zip(mx.tolist(), mz.tolist()))
for (x, z) in modset:
    col = ncol(x, z)
    if col is None: continue
    for dx, dz in NBS:
        cn = ncol(x+dx, z+dz)
        if cn is None: continue
        T = tables(); ISW = T['wat'] | (T['wlog'] & ~T['log']) | T['wplant']       # 이웃 청크를 새로 읽으면 표가 늘어남
        wy = np.nonzero(ISW[cn])[0]
        for yi in wy.tolist():
            if T['place_ok'][col[yi]]:
                col[yi] = DIRT if yi+YB0 >= int(G(NG, x, z))-3 else STONE; SEAL['막은칸'] += 1
log('물', SEAL)

# ------------------------------------------------------------------ 쓰기(이 묶음 리전만) + 넘침(묶음 밖 청크 변경)
byreg = {}
for (cx, cz), c in CH.items():
    if c is None: continue
    byreg.setdefault(f'r.{cx//32}.{cz//32}.mca', []).append((cx, cz))
def patch_chunk(raw, i, nvband):
    name, root = parse(payload(raw, i))
    v = chunk_volume(root); nv = v.copy(); nv[YB0+64:YB1+64] = nvband
    delta = nv != v
    nt = nbe = 0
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
    return serialize(name, root), int(delta.sum()), nt, nbe
newbytes = {}; rstat = {}
for rn in GROUP:
    raw = rawof(rn); patches = {}; nb_ = nt = nbe = 0
    for (cx, cz) in byreg.get(rn, []):
        c = CH[(cx, cz)]
        if not (c['nv'] != c['v']).any(): continue
        i = 32*(cz % 32)+cx % 32
        patches[i], a, b, d = patch_chunk(raw, i, c['nv']); nb_ += a; nt += b; nbe += d
    newbytes[rn] = (raw, patches)
    rstat[rn] = dict(바뀐청크=len(patches), 바뀐블록=nb_, 지운틱=nt, 지운블록엔티티=nbe)
    log(rn, rstat[rn])
# 넘침: 묶음 밖 청크 변경(위치·옛 상태·새 상태 이름)
SP = dict(cx=[], cz=[], idx=[], old=[], new=[]); spn = 0
for (cx, cz), c in CH.items():
    if c is None: continue
    rn = f'r.{cx//32}.{cz//32}.mca'
    if rn in GROUP: continue
    d = (c['nv'] != c['v']).ravel()
    if not d.any(): continue
    if rn not in regs and rn not in BJ: raise SystemExit(f'백업 밖 리전 청크 변경 {rn} — 중단')
    ix = np.nonzero(d)[0]
    SP['cx'].append(np.full(len(ix), cx, np.int32)); SP['cz'].append(np.full(len(ix), cz, np.int32)); SP['idx'].append(ix.astype(np.int32))
    SP['old'].append(c['v'].ravel()[ix].astype(np.int32)); SP['new'].append(c['nv'].ravel()[ix].astype(np.int32)); spn += len(ix)
STAT.update(리전=rstat, 열=CST, 윗면만=RST, 고원면=dict(STAT['고원면'], **FST), 나무=TREES, 눈=SST, 물=SEAL, 넘침칸=spn)
np.save(ED/f'06-6_적용MOD_g{GI}.npy', MOD)
if WRITE:
    np.savez_compressed(ED/f'06-6_넘침_g{GI}.npz', keys=np.array(REG.keys), **{k: (np.concatenate(v) if v else np.zeros(0, np.int32)) for k, v in SP.items()})
    for rn, (raw, patches) in newbytes.items():
        if patches: write_region(REGION/rn, raw, patches)
        else: shutil.copy2(BK/rn, REGION/rn)
        rstat[rn]['저장'] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((REGION/rn).stat().st_mtime))
else:
    for rn, (raw, patches) in newbytes.items():
        if patches: rstat[rn]['시험바이트'] = len(build_region(raw, patches))
(QA/(f'06-6_적용_기록_g{GI}.json' if WRITE else f'06-6_적용_시험_g{GI}.json')).write_text(json.dumps(STAT, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log('끝', '쓰기' if WRITE else '시험(쓰지 않음)', '넘침칸', spn)
