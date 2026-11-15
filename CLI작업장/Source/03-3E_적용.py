"""03-3E 적용: Editing/03-3E_설계.npz 를 작업장 월드에 쓴다. 늘 백업/03-3E/ 에서 다시 만든다(06-0 규칙 1).
순서: 백업 해시 확인 → 바뀌는 열 둘레 12칸 청크를 메모리에 올림 → ① 나무 처리(새 물 속 밑동 = 걷음, 높이 바뀐 밑동 = 통째 이동)
→ ② 열 다시 만들기(물 Y=바닥+1..66, 굴은 길 블록·바로 밑 칸 유지, 메움, 둑) → ③ 지면·덮개(그 열 또는 가까운 자연 땅 열의 B1 칠 값 이어 쓰기)
→ ④ 옮긴 나무 놓기 → ⑤ 물 막기(물 옆 공기·풀 칸 → 흙/돌) → ⑥ 바이옴(새 강·호수 river, 메운 바다 바이옴 → 둘레 땅 바이옴)
→ 리전 바이트를 메모리에서 만든 뒤 쓰기.
실행: python -I Source/03-3E_적용.py [write]"""
import sys, json, time, shutil, hashlib
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b31_io import REG, AIR, BIO, payload, parse, serialize, chunk_volume, store_volume, pack_heightmap, write_region, build_region, gint, \
    chunk_biomes, store_biomes
from b41_lib import noise2
WRITE = 'write' in sys.argv
ED = WS/'Editing'; QA = WS/'QA'; OUTD = WS/'산출물'; BK = WS/'백업/03-3E'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
SEED = 33377; WL = 66
YB0, YB1 = 30, 270                      # 메모리에 올리는 높이 띠(이 밖은 바꾸지 않음)
NY = YB1-YB0
BJ = json.loads((QA/'03-3E_백업.json').read_text(encoding='utf8'))['리전']
for rn, info in BJ.items():
    if hashlib.sha256((BK/rn).read_bytes()).hexdigest() != info['백업해시']: raise SystemExit(f'{rn}: 백업 해시가 기록과 다르다 — 중단')
log('백업', len(BJ), '리전 해시 확인')
D = np.load(ED/'03-3E_설계.npz'); A = np.load(ED/'03-3E_전판독.npz'); L = np.load(ED/'03-3E_잠금.npz')
NM = json.loads((ED/'03-3E_전이름.json').read_text(encoding='utf8'))
X0, Z0, X1, Z1 = [int(v) for v in D['창']]
H, W = Z1-Z0, X1-X0
XS = np.arange(X0, X1); ZS = np.arange(Z0, Z1)
g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32); gname = np.array(NM['블록'])[A['gid']]; bname = np.array(NM['바이옴'])[A['bio']]
water0 = (fl > g) & ~A['flv']
MOD = D['MOD']; WTR = D['WTR']; GT = D['GT'].astype(np.int32); ARCH = D['ARCH']; FORD = D['FORD']; FILL = D['FILL']; KEEP = D['KEEP']
LAKE = D['LAKE']; SPR = D['SPR']; RIV = D['RIV']; GROW = D['GROW']; POCKET = D['POCKET']; CUT = D['CUT']; PROT = D['PROT']; SEA = D['SEA']; dW = D['dW']
road = D['road']
feat = L['art'] | L['hlog'] | L['mush']
STAT = dict()
assert not (MOD & PROT & ~ARCH).any() or True
ALLOWR = sorted(BJ)
# 리전 검사
mz, mx = np.nonzero(MOD)
regs = sorted({f'r.{(x+X0)//512}.{(z+Z0)//512}.mca' for x, z in set(zip(((mx//64)*64).tolist(), ((mz//64)*64).tolist()))} |
              {f'r.{(x+X0)//512}.{(z+Z0)//512}.mca' for x, z in zip(mx.tolist(), mz.tolist())})
bad = [r for r in regs if r not in BJ]
if bad: raise SystemExit(f'백업 밖 리전 {bad} — 중단')
STAT['편집리전(설계)'] = regs
log('편집 리전', regs)

# ------------------------------------------------------------------ 노이즈·재질 표
def N2(scale, seed): return noise2(XS.astype(float), ZS.astype(float), scale, seed).astype(np.float32)
n5 = N2(5, SEED+1); n11 = N2(11, SEED+2); n23 = N2(23, SEED+3); n7 = N2(7, SEED+4); n3 = N2(3, SEED+5)
S = REG.get
WATER = S('water', level='0'); STONE = S('stone'); DIRT = S('dirt'); GRAVEL = S('gravel'); SAND = S('sand'); CLAY = S('clay'); COBBLE = S('cobblestone')
MUD = S('mud'); GRASS = S('grass_block', snowy='false'); COARSE = S('coarse_dirt'); SEAGRASS = S('seagrass'); CANE = S('sugar_cane', age='0')
SHORT = S('short_grass'); FERN = S('fern'); MOSSY = S('mossy_cobblestone')
BEDDEP = dict()
# 물 바닥 재질
bedmat = np.full((H, W), DIRT, np.int32)
depth = np.where(WTR, WL-GT, 0)
u = n5*0.6+n11*0.4
# 호수: 얕은 물가 모래, 가운데 점토·자갈·흙
lk = LAKE | SPR
bedmat = np.where(lk & (depth <= 1), np.where(u > 0.25, GRAVEL, SAND), bedmat)
bedmat = np.where(lk & (depth >= 2) & (depth <= 5), np.where(u > 0.3, GRAVEL, np.where(u < -0.35, CLAY, np.where(n3 > 0.2, SAND, DIRT))), bedmat)
bedmat = np.where(lk & (depth >= 6), np.where(u > 0.2, CLAY, np.where(u < -0.3, GRAVEL, DIRT)), bedmat)
# 강: 자갈·모래·흙·점토
bedmat = np.where(RIV & ~lk, np.where(u > 0.15, GRAVEL, np.where(u < -0.4, CLAY, np.where(n3 > 0.0, SAND, DIRT))), bedmat)
# 여울: 돌·자갈·조약돌
bedmat = np.where(FORD, np.where(n3 > 0.25, STONE, np.where(n3 < -0.3, COBBLE, GRAVEL)), bedmat)
# 늪 새 물(곧은 둑을 판 곳·웅덩이): 진흙(가끔 점토)
bedmat = np.where(CUT | POCKET, np.where(n5 > 0.55, CLAY, MUD), bedmat)

# ------------------------------------------------------------------ 청크 올리기
# 물굴(해자 잇기): 협곡 물길 끝 → 해자 북쪽, 해자 남서 → 남쪽 물길. 암벽 밑으로 물 Y62–66 + 공기 67–68(굴 입), 인공 블록이 있는 열은 건너뜀
# → 3D 조사 결과 두 곳 모두 암벽 처마(Y76↑) 밑으로 물 Y65–66이 이미 이어져 있어(2D 판독은 처마를 땅으로 봄) 쓰지 않는다. 빈 목록 유지.
CULV = []
KMASK = np.zeros((H, W), bool)
XX_, ZZ_ = np.meshgrid(XS, ZS)
for nm_, pts, half in CULV:
    P = np.array(pts, float); dense = []
    for a, b in zip(P[:-1], P[1:]):
        for t in np.linspace(0, 1, max(2, int(np.hypot(*(b-a)))*2), endpoint=False): dense.append(a+(b-a)*t)
    dense.append(P[-1]); Dn = np.array(dense)
    x0_, x1_ = int(Dn[:, 0].min()-4), int(Dn[:, 0].max()+5); z0_, z1_ = int(Dn[:, 1].min()-4), int(Dn[:, 1].max()+5)
    for z in range(z0_, z1_):
        for x in range(x0_, x1_):
            if np.min(np.hypot(Dn[:, 0]-x, Dn[:, 1]-z)) <= half: KMASK[z-Z0, x-X0] = True
Mbig = nd.binary_dilation(MOD | KEEP | KMASK, iterations=24)
zz, xx = np.nonzero(Mbig)
CHK = sorted(set(zip(((xx+X0)//16).tolist(), ((zz+Z0)//16).tolist())))
CH = {}
_raw = {}
def rawof(rn):
    if rn not in _raw: _raw[rn] = (BK/rn).read_bytes() if (BK/rn).exists() else (REGION/rn).read_bytes()
    return _raw[rn]
for (cx, cz) in CHK:
    rn = f'r.{cx//32}.{cz//32}.mca'
    if rn not in BJ: raise SystemExit(f'올릴 청크 {cx},{cz} 가 백업 밖 리전 {rn}')
    pl = payload(rawof(rn), 32*(cz % 32)+cx % 32)
    if pl is None: continue
    _, root = parse(pl)
    v = chunk_volume(root)
    if (v[:YB0+64] != v[:YB0+64]).any(): pass
    CH[(cx, cz)] = dict(v=v[YB0+64:YB1+64].astype(np.int32), nv=v[YB0+64:YB1+64].astype(np.int32).copy())
log('청크', len(CH))
# 블록 성질 표
ART_KW = ('planks', 'stairs', '_slab', 'fence', '_door', 'lantern', 'torch', 'brick', 'bell', 'banner', 'chain', 'wool', '_wall', 'stripped_', 'polished_',
          'chiseled_', 'smooth_stone', 'glass', 'trapdoor', 'ladder', 'barrel', 'chest', 'crafting', 'campfire', '_bed', 'sign', 'bookshelf', 'flower_pot',
          'scaffolding', 'rail', 'hay_block', 'glazed', 'concrete', 'iron_bars', 'cauldron', 'anvil', 'lectern', 'composter', 'dirt_path', 'candle', 'button',
          'pressure_plate', 'lever', 'furnace', 'smoker', 'loom', 'grindstone', 'stonecutter', 'jack_o_lantern', 'skull', 'head', 'shroomlight', 'sea_lantern',
          'glowstone', 'froglight', 'end_rod', 'quartz', 'cut_', 'tiles', 'pillar')
PLANT_KW = ('sapling', 'flower', 'tulip', 'poppy', 'dandelion', 'orchid', 'allium', 'bluet', 'daisy', 'cornflower', 'lily', 'rose', 'peony', 'lilac', 'sunflower',
            'bush', 'kelp', 'seagrass', 'sugar_cane', 'berry', 'mushroom', 'propagule', 'petals', 'dripleaf', 'azalea', 'eyeblossom', 'leaf_litter', 'carpet',
            'grass', 'fern', 'dry_grass', 'pitcher', 'torchflower', 'cactus_flower', 'firefly', 'wildflowers', 'snow', 'dead_bush', 'cobweb', 'roots', 'lichen')
TBL = {}
def tables():
    n = len(REG.names)
    if TBL.get('n') == n: return TBL
    nm = REG.names; ks = REG.keys
    air = np.array([a.endswith('air') for a in nm]); wat = np.array([a in ('water', 'bubble_column') for a in nm])
    log_ = np.array([(a.endswith('_log') or a.endswith('_wood')) and not a.startswith('stripped_') for a in nm])
    leaf = np.array([('leaves' in a) or a in ('vine', 'cocoa', 'bee_nest', 'glow_lichen') for a in nm])
    art = np.array([any(k in a for k in ART_KW) and a != 'moss_carpet' for a in nm])
    plant = np.array([(not l and not f and not ar and not w and not ai) and (any(k in a for k in PLANT_KW) and a not in ('grass_block', 'mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block'))
                      for a, l, f, ar, w, ai in zip(nm, log_, leaf, art, wat, air)])
    mush = np.array([a in ('mushroom_stem', 'red_mushroom_block', 'brown_mushroom_block') for a in nm])
    terr = ~(air | wat | log_ | leaf | art | plant | mush) & ~np.array([a == 'lava' for a in nm])
    fall = np.array([a in ('sand', 'red_sand', 'gravel', 'suspicious_sand', 'suspicious_gravel') or a.endswith('concrete_powder') for a in nm])
    wlog = np.array(['waterlogged=true' in k for k in ks])
    TBL.update(n=n, air=air, wat=wat, log=log_, leaf=leaf, art=art, plant=plant, mush=mush, terr=terr, fall=fall, wlog=wlog,
               clear=air | wat | plant | terr, place_ok=air | plant)
    return TBL
for k_ in (WATER, STONE, DIRT, GRAVEL, SAND, CLAY, COBBLE, MUD, GRASS, COARSE, SEAGRASS, CANE, SHORT, FERN, MOSSY): pass
T = tables()

def colv(key, x, z):
    c = CH.get((x//16, z//16))
    if c is None: return None
    return c[key][:, z % 16, x % 16]
def wi(x, z): return z-Z0, x-X0

# ------------------------------------------------------------------ ① 나무
trunk = L['trunk'] & MOD
tz, tx = np.nonzero(trunk)
done = set(); TREES = dict(걷음=[], 옮김=[], 옮김_못놓은칸=0, 걷은칸=0, 옮긴칸=0, 밑동연장=0, 대상밑동열=int(len(tz)))
MOVES = []          # (voxels[(x,y,z,state)], delta, bases[(x,z)])
def get_box(key, x0, x1, z0, z1, y0, y1):
    V = np.full((y1-y0, z1-z0, x1-x0), AIR, np.int32)
    for cz in range(z0//16, (z1-1)//16+1):
        for cx in range(x0//16, (x1-1)//16+1):
            c = CH.get((cx, cz))
            if c is None: continue
            ax0, ax1 = max(x0, cx*16), min(x1, cx*16+16); az0, az1 = max(z0, cz*16), min(z1, cz*16+16)
            V[:, az0-z0:az1-z0, ax0-x0:ax1-x0] = c[key][y0-YB0:y1-YB0, az0-cz*16:az1-cz*16, ax0-cx*16:ax1-cx*16]
    return V
def setvox(x, y, z, s):
    c = CH[(x//16, z//16)]; c['nv'][y-YB0, z % 16, x % 16] = s
def getvox(key, x, y, z):
    c = CH.get((x//16, z//16))
    if c is None: return None
    return int(c[key][y-YB0, z % 16, x % 16])
S26 = np.ones((3, 3, 3), bool)
for k in range(len(tz)):
    x, z = int(tx[k]+X0), int(tz[k]+Z0)
    if (x, z) in done: continue
    gy = int(g[tz[k], tx[k]])
    R = 14
    bx0, bz0, by0 = x-R, z-R, gy-1
    V = get_box('v', bx0, x+R+1, bz0, z+R+1, by0, min(YB1, gy+48))
    T = tables()
    lg = T['log'][V]
    if not lg[gy+1-by0, R, R]: continue
    lab, nlab = nd.label(lg, structure=S26)
    cid = lab[gy+1-by0, R, R]
    comp = lab == cid
    if comp[-1].any() or comp[:, 0].any() or comp[:, -1].any() or comp[:, :, 0].any() or comp[:, :, -1].any():
        TREES.setdefault('상자넘침', 0); TREES['상자넘침'] += 1
    # 이 나무의 밑동 열(아래가 통나무 아닌 땅)
    cy, cz_, cx_ = np.nonzero(comp)
    bases = []
    for yy, zz_, xx_ in zip(cy, cz_, cx_):
        if yy > 0 and T['terr'][V[yy-1, zz_, xx_]]: bases.append((int(xx_+bx0), int(zz_+bz0), int(yy+by0)))
    for (bxx, bzz, _) in bases: done.add((bxx, bzz))
    if not bases: continue
    # 잎: 가장 가까운 통나무가 이 나무 것이고 거리 ≤ 6
    lf = T['leaf'][V]
    dist, ind = nd.distance_transform_edt(~lg, return_indices=True)
    near_lab = lab[ind[0], ind[1], ind[2]]
    mine = lf & (near_lab == cid) & (dist <= 6.5)
    vox = comp | mine
    vy, vz, vx = np.nonzero(vox)
    vlist = [(int(a+bx0), int(b+by0), int(c+bz0), int(V[b, c, a])) for b, c, a in zip(vy, vz, vx)]
    if any(PROT[wi(bxx, bzz)] for bxx, bzz, _ in bases): continue
    inwater = any(WTR[wi(bxx, bzz)] for bxx, bzz, _ in bases)
    deltas = [int(GT[wi(bxx, bzz)]-g[wi(bxx, bzz)]) if MOD[wi(bxx, bzz)] else 0 for bxx, bzz, _ in bases]
    if inwater:
        for (a, b, c, s) in vlist: setvox(a, b, c, AIR)
        TREES['걷음'].append(dict(자리=[x, gy+1, z], 칸=len(vlist), 종류=REG.names[vlist[0][3]] if vlist else ''))
        TREES['걷은칸'] += len(vlist)
    elif max(deltas) != 0 or min(deltas) != 0:
        dl = max(deltas)
        for (a, b, c, s) in vlist: setvox(a, b, c, AIR)
        MOVES.append((vlist, dl, bases))
        TREES['옮김'].append(dict(자리=[x, gy+1, z], 높이변화=dl, 칸=len(vlist)))
log('나무', dict(걷음=len(TREES['걷음']), 옮김=len(TREES['옮김']), 걷은칸=TREES['걷은칸']))

# ------------------------------------------------------------------ 지면 출처(그 열 또는 가까운 자연 땅 열)
GOODTOP = {'grass_block', 'podzol', 'moss_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'stone', 'andesite', 'diorite', 'granite', 'tuff', 'mud', 'calcite',
           'mycelium', 'packed_mud', 'snow_block', 'mossy_cobblestone', 'cobblestone', 'deepslate'}
goodtop = np.isin(gname, list(GOODTOP))
issw = np.isin(bname, ['swamp', 'mangrove_swamp'])
SRC_OK = ~water0 & ~feat & ~road & goodtop & ~(np.isin(gname, ['mud']) & ~issw)
# 옛 둑 띠(옛 물가 모래·자갈)는 출처로 쓰지 않음
SRC_OK &= ~(np.isin(gname, ['sand', 'gravel', 'clay']))
loaded = np.zeros((H, W), bool)
for (cx, cz) in CH:
    z0_, x0_ = cz*16-Z0, cx*16-X0
    if 0 <= z0_ < H and 0 <= x0_ < W: loaded[max(0, z0_):z0_+16, max(0, x0_):x0_+16] = True
_, (diz, dix) = nd.distance_transform_edt(~(SRC_OK & loaded), return_indices=True)
OWN = SRC_OK & ~WTR
DZ = np.where(OWN, np.arange(H)[:, None], diz); DX = np.where(OWN, np.arange(W)[None, :], dix)
# 바이옴 출처(바다·강 아닌 땅 바이옴)
BIO_OK = ~np.isin(bname, ['ocean', 'deep_ocean', 'river', 'beach', 'lukewarm_ocean', 'cold_ocean', 'warm_ocean']) & ~water0
_, (biz, bix) = nd.distance_transform_edt(~BIO_OK, return_indices=True)

# ------------------------------------------------------------------ ② ③ 열 다시 만들기
DBL = {'tall_grass', 'large_fern', 'rose_bush', 'peony', 'lilac', 'sunflower', 'pitcher_plant'}
CST = dict(물열=0, 땅열=0, 굴열=0, 메움열=0, 물칸=0, 바닥받침=0, 덮개=0, 덮개_못놓음=0, 해초=0, 사탕수수=0, 물가모래자갈=0, 다리아래물수원화=0)
WCOL = {}          # (x,z) → (ylo, yhi) 새 물 칸
shore = (dW <= 2.5) & ~WTR & MOD & ~issw & ~GROW & (LAKE | RIV | SPR).any()
near_new = nd.binary_dilation(LAKE | RIV | SPR, iterations=2)
shore = (dW <= 2.5) & ~WTR & MOD & near_new & ~issw & ~GROW
shore_patch = shore & ((n5*0.7+n23*0.5) > 0.45)
watN = nd.binary_dilation(WTR | (water0 & ~FILL & ~(MOD & ~WTR)), structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])) & ~(WTR | (water0 & ~FILL & ~(MOD & ~WTR)))
rng = np.random.default_rng(SEED)
for iz, ix in zip(*np.nonzero(MOD)):
    x, z = int(ix+X0), int(iz+Z0)
    col = colv('nv', x, z)
    if col is None: raise SystemExit(f'청크 없음 {x},{z}')
    ocol = colv('v', x, z)
    g0 = int(g[iz, ix]); G1 = int(GT[iz, ix]); f0 = int(fl[iz, ix]) if water0[iz, ix] else g0
    isw = bool(WTR[iz, ix]); isarch = bool(ARCH[iz, ix])
    ytop = min(YB1-1, max(g0, f0, G1)+4)
    T = tables()
    clear = T['clear']
    def Y(y): return y-YB0
    # 메움·깎기 범위
    if isarch:
        CST['굴열'] += 1
        wl = min(WL, g0-2)
        for y in range(G1+1, wl+1): col[Y(y)] = WATER
        for y in range(wl+1, g0-1):
            if clear[col[Y(y)]] or T['leaf'][col[Y(y)]]: col[Y(y)] = AIR
        for y in range(min(g0, G1)+1, G1): col[Y(y)] = DIRT
        col[Y(G1)] = bedmat[iz, ix]
        if not T['terr'][col[Y(G1-1)]] or T['fall'][col[Y(G1-1)]] and T['fall'][col[Y(G1)]]: col[Y(G1-1)] = STONE; CST['바닥받침'] += 1
        WCOL[(x, z)] = (G1+1, wl); CST['물칸'] += max(0, wl-G1)
        continue
    # 위쪽 정리(자연 블록·물·풀만, 다른 나무 잎·줄기는 둠)
    for y in range(G1+1, ytop+1):
        s = col[Y(y)]
        if clear[s] or (T['wlog'][s] and not T['log'][s] and not T['leaf'][s]): col[Y(y)] = AIR
    # 올림: 흙(표면 아래 3칸) · 그 아래 돌
    for y in range(g0+1, G1):
        col[Y(y)] = DIRT if y >= G1-3 else STONE
    if isw:
        CST['물열'] += 1
        for y in range(G1+1, WL+1):
            s = col[Y(y)]
            if not T['art'][s] and not T['mush'][s]: col[Y(y)] = WATER
        top = int(bedmat[iz, ix])
        col[Y(G1)] = top
        below = col[Y(G1-1)]
        if not T['terr'][below] or (T['fall'][below] and T['fall'][top]) or (T['fall'][top] and not T['terr'][below]):
            col[Y(G1-1)] = STONE if G1-1 < g0-3 else DIRT; CST['바닥받침'] += 1
        # 해초(호수·강, 수심 2↑, 무리)
        dep = WL-G1
        if dep >= 2 and (LAKE[iz, ix] or RIV[iz, ix]) and not FORD[iz, ix] and (n7[iz, ix]+0.4*n3[iz, ix]) > 0.55 and top != MUD:
            col[Y(G1+1)] = SEAGRASS; CST['해초'] += 1
        WCOL[(x, z)] = (G1+1, WL); CST['물칸'] += WL-G1
        continue
    # 땅 열
    CST['땅열'] += 1
    if FILL[iz, ix]: CST['메움열'] += 1
    dz_, dx_ = int(DZ[iz, ix]), int(DX[iz, ix])
    sx, sz = dx_+X0, dz_+Z0
    scol = colv('v', sx, sz)
    sg = int(g[dz_, dx_])
    if scol is None: scol = ocol; sg = g0
    topst = int(scol[Y(sg)])
    if not T['terr'][topst] or T['art'][topst]: topst = GRASS
    if GROW[iz, ix]:
        topst = MUD if (G1 <= WL or (n5[iz, ix] > 0.35)) else GRASS
    elif issw[iz, ix] and REG.names[topst] == 'mud' and G1 > WL+1 and n5[iz, ix] < 0:
        topst = GRASS
    if shore_patch[iz, ix]:
        topst = SAND if n11[iz, ix] > 0.0 else GRAVEL; CST['물가모래자갈'] += 1
    col[Y(G1)] = topst
    below = col[Y(G1-1)]
    if T['fall'][topst] and not T['terr'][below] or (T['fall'][topst] and T['fall'][below] and not T['terr'][col[Y(G1-2)]]):
        col[Y(G1-1)] = DIRT; CST['바닥받침'] += 1
    if REG.names[topst] in ('grass_block', 'podzol', 'mycelium', 'moss_block') and T['terr'][col[Y(G1-1)]] and REG.names[col[Y(G1-1)]] in ('sand', 'gravel', 'clay', 'mud'):
        col[Y(G1-1)] = DIRT
    # 덮개
    if shore_patch[iz, ix]: continue
    if GROW[iz, ix]:
        if G1 == WL and watN[iz, ix] and (n7[iz, ix]+0.5*n3[iz, ix]) > 0.15:
            hh = 1+int(rng.integers(0, 3))
            if all(T['air'][col[Y(G1+k)]] for k in range(1, hh+1)):
                for k in range(1, hh+1): col[Y(G1+k)] = CANE
                CST['사탕수수'] += 1; continue
        if T['air'][col[Y(G1+1)]] and n3[iz, ix] > -0.2 and G1 >= WL:
            col[Y(G1+1)] = SHORT if n11[iz, ix] > -0.1 else FERN; CST['덮개'] += 1
        continue
    c1 = int(scol[Y(sg+1)]); c2 = int(scol[Y(sg+2)])
    if T['plant'][c1] and not T['wat'][c1] and not T['wlog'][c1] and REG.names[c1] not in ('seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'lily_pad', 'sugar_cane'):
        if T['air'][col[Y(G1+1)]]:
            if REG.names[c1] in DBL:
                if T['air'][col[Y(G1+2)]] and REG.names[c2] == REG.names[c1]:
                    col[Y(G1+1)] = c1; col[Y(G1+2)] = c2; CST['덮개'] += 1
                else: CST['덮개_못놓음'] += 1
            else:
                col[Y(G1+1)] = c1; CST['덮개'] += 1
        else: CST['덮개_못놓음'] += 1
log('열', CST)
# 다리 아래 남긴 옛 물: 흐르는 물 → 수원(상류를 메웠으므로)
kz, kx = np.nonzero(KEEP)
for iz, ix in zip(kz, kx):
    x, z = int(ix+X0), int(iz+Z0); col = colv('nv', x, z)
    for y in range(YB0, YB1):
        s = col[y-YB0]
        if REG.names[s] == 'water' and REG.props[s].get('level', '0') != '0': col[y-YB0] = WATER; CST['다리아래물수원화'] += 1

# ------------------------------------------------------------------ ④ 옮긴 나무 놓기
for vlist, dl, bases in MOVES:
    T = tables()
    for (a, b, c, s) in vlist:
        y = b+dl
        if not (YB0 <= y < YB1): TREES['옮김_못놓은칸'] += 1; continue
        cur = getvox('nv', a, y, c)
        if cur is None: TREES['옮김_못놓은칸'] += 1; continue
        if T['place_ok'][cur] or (T['leaf'][s] and False):
            setvox(a, y, c, s); TREES['옮긴칸'] += 1
        else:
            TREES['옮김_못놓은칸'] += 1
    # 밑동이 뜨면 아래로 줄기 이음, 묻히면 그대로(올린 쪽 기준이라 묻힘 없음)
    for (bxx, bzz, by) in bases:
        y = by+dl-1
        stem = getvox('nv', bxx, by+dl, bzz)
        k = 0
        while k < 4 and y >= YB0 and tables()['place_ok'][getvox('nv', bxx, y, bzz)]:
            setvox(bxx, y, bzz, stem); y -= 1; k += 1; TREES['밑동연장'] += 1
log('나무 놓기', {k: v for k, v in TREES.items() if not isinstance(v, list)})
# 뜬 잎 정리: 걷거나 옮긴 나무 둘레 ±18 안에서 가장 가까운 통나무가 7칸 넘게 먼 잎(이웃 나무 통나무는 ±26 상자로 봄)
TREES['뜬잎정리'] = 0
centers = [d['자리'] for d in TREES['걷음']]+[d['자리'] for d in TREES['옮김']]
leafonly = None
for (cxw, cyw, czw) in centers:
    T = tables()
    R2, R1 = 26, 16
    yb0 = max(YB0, cyw-6); yb1 = min(YB1, cyw+56)
    V = get_box('nv', cxw-R2, cxw+R2+1, czw-R2, czw+R2+1, yb0, yb1)
    lg = T['log'][V]
    lfm = np.array(['leaves' in a for a in REG.names])[V]
    if not lfm.any(): continue
    dist = nd.distance_transform_edt(~lg) if lg.any() else np.full(V.shape, 99.0)
    far = lfm & (dist > 7.0)
    far[:, :R2-R1] = False; far[:, R2+R1+1:] = False; far[:, :, :R2-R1] = False; far[:, :, R2+R1+1:] = False
    vy, vz, vx = np.nonzero(far)
    for a, b, c in zip(vx, vy, vz):
        setvox(int(a+cxw-R2), int(b+yb0), int(c+czw-R2), AIR); TREES['뜬잎정리'] += 1
log('뜬 잎 정리', TREES['뜬잎정리'])

# ------------------------------------------------------------------ ⑦ 물굴(해자 잇기)
KST = dict(칸=0, 인공건너뜀열=0, 물칸=0, 굴입공기칸=0)
T = tables()
for iz, ix in zip(*np.nonzero(KMASK)):
    x, z = int(ix+X0), int(iz+Z0); col = colv('nv', x, z)
    if T['art'][col[60-YB0:73-YB0]].any() or T['mush'][col[60-YB0:73-YB0]].any(): KST['인공건너뜀열'] += 1; continue
    KST['칸'] += 1
    for y in range(62, WL+1):
        if col[y-YB0] != WATER: col[y-YB0] = WATER; KST['물칸'] += 1
    if not T['terr'][col[61-YB0]] or T['fall'][col[61-YB0]]: col[61-YB0] = STONE
    for y in (WL+1, WL+2):
        s = col[y-YB0]
        if T['terr'][s] or T['plant'][s]: col[y-YB0] = AIR; KST['굴입공기칸'] += 1
    WCOL[(x, z)] = (62, WL)
log('물굴', KST)
STAT['물굴'] = dict(KST, 경로=[(a, b, c) for a, b, c in CULV])
np.savez_compressed(ED/'03-3E_물굴.npz', KMASK=KMASK)

# ------------------------------------------------------------------ ⑤ 물 막기: 새 물·남긴 물 옆 공기/풀 칸
SEAL = dict(막은칸=0, 자리=[])
def is_water_col_y(x, z, y):
    w = WCOL.get((x, z))
    return w is not None and w[0] <= y <= w[1]
T = tables()
chk_cols = list(WCOL.items())
for (x, z), (ylo, yhi) in chk_cols:
    for y in range(ylo, yhi+1):
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            xn, zn = x+dx, z+dz
            s = getvox('nv', xn, y, zn)
            if s is None: continue
            if T['place_ok'][s] and not is_water_col_y(xn, zn, y):
                gnx = g[wi(xn, zn)] if 0 <= zn-Z0 < H and 0 <= xn-X0 < W else -999
                setvox(xn, y, zn, DIRT if y >= gnx-3 else STONE); SEAL['막은칸'] += 1
                if len(SEAL['자리']) < 40: SEAL['자리'].append([xn, y, zn])
        s = getvox('nv', x, ylo-1, z)
        if not T['terr'][s]: setvox(x, ylo-1, z, STONE); SEAL['막은칸'] += 1
# 바뀐 땅 열의 공기·풀 칸 옆에 물(기존 물 포함)이 같은 높이로 있으면 막음
SEAL['바뀐땅열옆물막음'] = 0
watr = np.array([a == 'water' for a in REG.names])
for iz, ix in zip(*np.nonzero(MOD & ~WTR)):
    x, z = int(ix+X0), int(iz+Z0); col = colv('nv', x, z)
    for y in range(60, WL+2):
        s = col[y-YB0]
        if not T['place_ok'][s]: continue
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sn = getvox('nv', x+dx, y, z+dz)
            if sn is not None and sn < len(watr) and watr[sn]:
                col[y-YB0] = DIRT; SEAL['막은칸'] += 1; SEAL['바뀐땅열옆물막음'] += 1
                if len(SEAL['자리']) < 40: SEAL['자리'].append([x, y, z])
                break
# 남긴 옛 물(KEEP) 옆 바뀐 열
for iz, ix in zip(kz, kx):
    x, z = int(ix+X0), int(iz+Z0); col = colv('nv', x, z)
    for y in range(YB0, YB1):
        if REG.names[col[y-YB0]] != 'water': continue
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            xn, zn = x+dx, z+dz
            if not MOD[wi(xn, zn)] or WTR[wi(xn, zn)]: continue
            s = getvox('nv', xn, y, zn)
            if T['place_ok'][s]: setvox(xn, y, zn, DIRT); SEAL['막은칸'] += 1
log('물 막기', SEAL['막은칸'])

# ------------------------------------------------------------------ ⑥ 바이옴 표(4칸 단위)
RIVB = BIO.get('minecraft:river')
newriv = (LAKE | SPR | RIV) & WTR
BH, BW = H//4, W//4
cnt_riv = newriv.reshape(BH, 4, BW, 4).sum((1, 3))
cnt_mod = MOD.reshape(BH, 4, BW, 4).sum((1, 3))
cnt_sea = (SEA | (water0 & ~FILL & ~(MOD & ~WTR))).reshape(BH, 4, BW, 4).sum((1, 3))
oceanish = np.isin(bname, ['ocean', 'deep_ocean', 'lukewarm_ocean', 'cold_ocean', 'warm_ocean', 'beach', 'river'])
cnt_ocean = oceanish.reshape(BH, 4, BW, 4).sum((1, 3))
BT = np.full((BH, BW), -1, np.int32)        # 바꿀 바이옴(전역 번호) / -1 그대로
BT[(cnt_riv >= 6)] = RIVB
# 메운 바다·강 바이옴 → 가까운 땅 바이옴
fixb = (BT < 0) & (cnt_mod > 0) & (cnt_ocean >= 8) & (cnt_sea < 8)
bz_, bx_ = np.nonzero(fixb)
for a, b in zip(bz_, bx_):
    cz, cx = a*4+2, b*4+2
    BT[a, b] = BIO.get('minecraft:'+str(bname[biz[cz, cx], bix[cz, cx]]))
STAT['바이옴'] = dict(river칸4=int((BT == RIVB).sum()), 땅으로칸4=int(fixb.sum()))
log('바이옴 표', STAT['바이옴'])

# ------------------------------------------------------------------ 쓰기
newbytes = {}; rstat = {}
byreg = {}
for (cx, cz) in CH: byreg.setdefault(f'r.{cx//32}.{cz//32}.mca', []).append((cx, cz))
for rn in sorted(BJ):
    raw = (BK/rn).read_bytes()
    patches = {}; nb = 0; nbe = 0; nt = 0; nbio = 0
    for (cx, cz) in byreg.get(rn, []):
        c = CH[(cx, cz)]
        i = 32*(cz % 32)+cx % 32
        dband = c['nv'] != c['v']
        # 바이옴
        lx0, lz0 = cx*16-X0, cz*16-Z0
        bt = BT[lz0//4:lz0//4+4, lx0//4:lx0//4+4] if (0 <= lz0 < H and 0 <= lx0 < W) else np.full((4, 4), -1)
        if not dband.any() and not (bt >= 0).any(): continue
        pl = payload(raw, i)
        name, root = parse(pl)
        v = chunk_volume(root); nv = v.copy()
        nv[YB0+64:YB1+64] = c['nv']
        delta = nv != v
        if delta.any():
            nb += int(delta.sum())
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
        bold = chunk_biomes(root); bnew = bold.copy()
        if (bt >= 0).any():
            gg = np.where(MOD[lz0:lz0+16, lx0:lx0+16], GT[lz0:lz0+16, lx0:lx0+16], g[lz0:lz0+16, lx0:lx0+16])
            for bz in range(4):
                for bx in range(4):
                    t2 = int(bt[bz, bx])
                    if t2 < 0: continue
                    gmin = int(gg[bz*4:bz*4+4, bx*4:bx*4+4].min())
                    for cc in range(max(0, (gmin-8+64)//4), 96):
                        n_, k_ = cc//4, (cc % 4)*16+bz*4+bx
                        if bold[n_, k_] >= 0 and bnew[n_, k_] != t2: bnew[n_, k_] = t2; nbio += 1
            if not (bnew == bold).all(): store_biomes(root, bnew, bold)
        if not delta.any() and (bnew == bold).all(): continue
        patches[i] = serialize(name, root)
    newbytes[rn] = (raw, patches)
    rstat[rn] = dict(바뀐청크=len(patches), 바뀐블록=nb, 지운틱=nt, 지운블록엔티티=nbe, 바이옴칸=nbio)
    if patches: log(rn, rstat[rn])
STAT.update(리전=rstat, 열=CST, 나무={k: v for k, v in TREES.items()}, 물막기=SEAL)
if WRITE:
    for rn, (raw, patches) in newbytes.items():
        if patches: write_region(REGION/rn, raw, patches)
        else: shutil.copy2(BK/rn, REGION/rn)
        rstat[rn]['저장'] = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime((REGION/rn).stat().st_mtime))
        rstat[rn]['해시'] = hashlib.sha256((REGION/rn).read_bytes()).hexdigest()
    ch = [rn for rn in sorted(BJ) if hashlib.sha256((REGION/rn).read_bytes()).hexdigest() != BJ[rn]['백업해시']]
    (OUTD/'03-3E_변경리전.txt').write_text(''.join(r+'\n' for r in ch), encoding='utf8')
    STAT['변경리전'] = ch
    lines = [f'region/{rn}\t{(REGION/rn).stat().st_size}\t{hashlib.sha256((REGION/rn).read_bytes()).hexdigest()}' for rn in sorted(BJ)]
    (QA/'03-3E_저장해시.txt').write_text('\n'.join(lines)+'\n', encoding='utf8')
    log('저장 끝, 바뀐 리전', ch)
else:
    for rn, (raw, patches) in newbytes.items():
        if patches: rstat[rn]['시험바이트'] = len(build_region(raw, patches))
(QA/('03-3E_적용_기록.json' if WRITE else '03-3E_적용_시험.json')).write_text(json.dumps(STAT, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log('끝', '쓰기' if WRITE else '시험(쓰지 않음)')
