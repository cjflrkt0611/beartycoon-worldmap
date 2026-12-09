"""15-2b 엘프 고목 둘레 조명 나무 심기(세계 쓰기 0). 15-2 나무/s3_배정.py 복사본을 고친 것: 지역 '고목'(거목 원 반지름 205, 12/08 엘프 배정에서 뺐던 곳),
조명 나무(도감 t289–t298 색유리·발광석) 우선, 가는 나무 금지 번호(BAN) 안 씀, 고목·기존 나무와 겹침 0·한 칸 띄움, 설치 상자는 지금 기록(설치상자_지금.json),
정본 위에 엘프 가는 나무 빼기 목록(plan_엘프가는나무빼기.json)을 먼저 얹은 상태에서 계산(전 = 뺀 뒤 상태).
원래 설명: 15-2 나무 배정(지역 전체, 세계 쓰기 0). 15-1 `나무시안/s2_시안.py` 복사본을 고친 것. 정본·도감 원본은 읽기만 한다.
 - 창: 128칸 격자(x//128, z//128). 범위 마스크(r1_마스크.py)가 걸친 창만. 번호 = 북→남, 서→동 순.
 - 황혼(replace): A 재기(창마다 밑동이 창 안·범위 안인 나무를 재고 걷을 칸 기록) → B 심기(모든 창 걷기를 먼저 얹고,
   앞 번호 이웃 창의 심은 나무를 얹은 뒤 같은 줄기 자리·같은 크기 등급으로 심음).
 - 엘프(clear): B 심기만(빈 땅, 밀도 5, 시안 '엘프숲' 규칙). 기존 나무는 그대로.
 - 나무 하나는 밑동이 있는 창 하나에만 속한다(창 밖으로 뻗은 가지·잎도 그 창 목록에). 이웃 창이 먼저 심은 나무는 얹어 두고 피한다.
 - C 합치기: 칸마다 한 번만(전 = 지금 정본, 후 = 마지막 상태) → plan_<지역>_<번호>.json
 - D 검사: plan 파일을 다시 읽어 정본 위에 얹어 보고 검사·그림.
실행: python -I -X utf8 s3_배정.py <지역> <단계 A|B|C|D|E> [창 번호 시작] [끝]"""
import sys, json, csv, math, random, re, zipfile, io as pyio, collections, time, zlib
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵')
sys.path.insert(0, str(ROOT/'CLI작업장/Source'))
import b94_lib as L, b31_io as io
HERE = Path(__file__).resolve().parent
WD = HERE/'w'; WD.mkdir(exist_ok=True)
PREV = ROOT/'CLI작업장/Preview/15-2'; PREV.mkdir(parents=True, exist_ok=True)
TDIR = ROOT/'review/claude/나무분류/나무'
CSVR = {r['번호']: r for r in csv.DictReader(open(ROOT/'review/claude/나무분류/나무분류.csv', encoding='utf-8-sig'))}
INST = json.load(open(Path(__file__).resolve().parent/'설치상자_지금.json', encoding='utf-8'))
ROADS = []
for f in ('CLI작업장/Editing/15-0/길/길칸.npz', 'CLI작업장/Editing/14-2/길칸.npz'):
    d = np.load(ROOT/f); ROADS.append((int(d['origin'][0]), int(d['origin'][1]), d['ROAD']))
WIN = 128
FALLS = (1271, 2791, 1350, 2854)   # 엘프 폭포 상자(15-1 독립검토 길)

GAPN = [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if (a, b, c) != (0, 0, 0)] + [(2, 0, 0), (3, 0, 0)]
LITCAP = 22      # 조명 설계 하나당 최대 그루(되풀이 줄이기)
SAMED = 24       # 같은 설계끼리 최소 거리
LIT = ['t289', 't290', 't291', 't292', 't293', 't294', 't295', 't296', 't297', 't298']
BANT = {'t075', 't111', 't109', 't110', 't159', 't098', 't097', 't165', 't160', 't284'}
_RM = {}
def apply_removal(V, X0, Z0):
    """엘프 가는 나무 빼기 목록을 상자 위에 얹음(전 = 정본 지금 → 후)."""
    if 'c' not in _RM:
        d = json.load(open(HERE/'plan_엘프가는나무빼기.json', encoding='utf8'))['칸']
        _RM['c'] = (np.array([e['x'] for e in d]), np.array([e['y'] for e in d]), np.array([e['z'] for e in d]), [e['후'] for e in d])
    x, y, z, n = _RM['c']; HY, HZ, HX = V.shape
    ok = (x >= X0) & (x < X0+HX) & (z >= Z0) & (z < Z0+HZ)
    for i in np.nonzero(ok)[0]: V[y[i]+64, z[i]-Z0, x[i]-X0] = pkey(n[i])
    return int(ok.sum())
SITES = {
    '고목': dict(mode='clear', mask='마스크_고목.npz', special=True, shapes=None, lit=0.7, strict=True,
                 dflt=(5.0, {'중': .3, '대': .45, '거대': .2, '초대형': .05})),
    '황혼': dict(mode='replace', mask='마스크_황혼.npz', fam={'spruce': 'oakmix', 'dark_oak': 'darkmix'}, small_mix=True, snow_spruce=True, special=False),
    '엘프': dict(mode='clear', mask='마스크_엘프.npz', special=True, shapes=None, base='elf',
                 dflt=(5.0, {'중': .3, '대': .45, '거대': .2, '초대형': .05})),
}
CLS = [('소', 0, 8), ('중', 9, 15), ('대', 16, 25), ('거대', 26, 40), ('초대형', 41, 999)]
CORDER = [c[0] for c in CLS]
def cls_of(h): return next(c for c, a, b in CLS if a <= h <= b)
FAM_DEFAULT = {'oak': 'oak', 'azalea': 'oak', 'flowering_azalea': 'oak', 'birch': 'oak', 'dark_oak': 'dark', 'spruce': 'spruce',
               'jungle': 'jungle', 'mangrove': 'jungle', 'acacia': 'jungle', 'cherry': 'oak', 'pale_oak': 'oak', 'none': 'dead'}
DEFSHAPES = {'둥근형', '우산형(넓게 퍼짐)', '원뿔형', '잎 없음(고사목)', '앙상함(가지 위주)'}

# ---------------- 도감 나무 (s2 그대로) ----------------
def pkey(s):
    m = re.match(r'([^\[]+)(?:\[(.*)\])?$', s); name = m.group(1); props = {}
    if m.group(2):
        for kv in m.group(2).split(','): k, v = kv.split('='); props[k] = v
    return io.REG.get(name, **props)
LIB = {}
STRIP = {}
SKIPT = {}
BADSUB = ('wool', 'terracotta', 'sandstone', 'melon', 'pumpkin', 'cobweb', 'nether_brick', 'carpet', 'concrete', 'bed', 'banner', 'head', 'skull')
DIRS = ['north', 'east', 'south', 'west']
ROTC = {}
def rot_id(i, r):
    if r == 0: return i
    k = (i, r)
    if k in ROTC: return ROTC[k]
    nm = io.REG.keys[i].split('[')[0]; pr = dict(io.REG.props[i]); np_ = dict(pr)
    if 'axis' in pr and r % 2 == 1 and pr['axis'] in ('x', 'z'): np_['axis'] = 'z' if pr['axis'] == 'x' else 'x'
    if pr.get('facing') in DIRS: np_['facing'] = DIRS[(DIRS.index(pr['facing'])+r) % 4]
    for dname in DIRS:
        if dname in pr: np_[DIRS[(DIRS.index(dname)+r) % 4]] = pr[dname]
    ROTC[k] = io.REG.get(nm, **np_); return ROTC[k]
def variant(t, r):
    d = LIB[t]
    if r == 0: return d['x'], d['z'], d['b']
    if r in d.get('var', {}): return d['var'][r]
    x, z = d['x'], d['z']
    for _ in range(r): x, z = -z, x
    return x, z, np.array([rot_id(int(b), r) for b in d['b']])
def famof(r):
    g = r['계열']
    if g.startswith('참나무'): return 'oak'
    if g.startswith('침엽수'): return 'spruce'
    if g.startswith('정글'): return 'jungle'
    if g.startswith('짙은'): return 'dark' if r['잎종류'] == '짙은참나무' else 'acacia'
    if g.startswith('고사목'): return 'dead'
    return 'other'
def load_lib():
    for f in sorted(TDIR.glob('t*.npz')):
        t = f.stem; r = CSVR.get(t)
        if r is None or r['계열'].startswith('자작'): continue
        d = np.load(f, allow_pickle=True); pal = [str(s) for s in d['pal']]
        if any('birch' in s for s in pal): continue
        v = d['v'][75:]
        ids = np.array([pkey(s) for s in pal]); air = np.array([s.split('[')[0].endswith(':air') for s in pal])
        y, z, x = np.nonzero(~air[v])
        if len(y) == 0: continue
        b = ids[v[y, z, x]]
        # 도감 세계의 이름표(표지판)는 나무가 아니다 → 뺀다. 양털·테라코타·사암·수박·호박·거미줄·지옥벽돌 울타리가 든 나무는 아예 안 쓴다
        bn = [io.REG.names[int(i)] for i in b]
        if any(any(s in n for s in BADSUB) for n in bn): SKIPT[t] = sorted({n for n in bn if any(s in n for s in BADSUB)}); continue
        ks = np.array([not n.endswith('sign') for n in bn])
        y, z, x, b = y[ks], z[ks], x[ks], b[ks]
        if len(y) == 0: continue
        # 도감 설계에 있는 '아무 블록에도 닿지 않은 잎 조각'(공중에 뜬 잎)은 뺀다
        K_ = luts(); vb_ = np.full(v.shape, io.AIR, np.int64); vb_[y, z, x] = b
        LFm = K_['LF'][vb_]; OTm = ~K_['A'][vb_] & ~LFm
        lab_, n_ = nd.label(LFm | OTm, structure=np.ones((3, 3, 3)))
        hk = np.zeros(n_+1, bool); hk[np.unique(lab_[OTm])] = True
        keepc = ~(LFm[y, z, x] & ~hk[lab_[y, z, x]])
        STRIP[t] = int((~keepc).sum())
        y, z, x, b = y[keepc], z[keepc], x[keepc], b[keepc]
        lg = K_['LOG'][b]
        if not lg.any(): continue
        y = y - y[lg].min()               # 가장 낮은 원목 층 = 0(그 아래 울타리·잎은 땅에 박히면 안 놓음)
        base = lg & (y == 0)              # 기준점 = 가장 낮은 원목 층의 원목 가운데
        cz, cx = z[base].mean(), x[base].mean()
        LIB[t] = dict(y=y.astype(np.int32), z=(z-round(cz)).astype(np.int32), x=(x-round(cx)).astype(np.int32), b=b,
                      h=int(y.max()+1), w=int(max(x.max()-x.min(), z.max()-z.min())+1), fam=famof(r), shape=r['모양'],
                      special=bool(r['특수블록'] or r['장식']) or r['계열'].startswith(('분홍', '색')), cls=cls_of(int(y.max()+1)))
    for t in LIB: LIB[t]['var'] = {r: variant(t, r) for r in (1, 2, 3)}

# ---------------- 블록 분류 ----------------
SOFTN = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'bush', 'firefly_bush', 'leaf_litter', 'sweet_berry_bush', 'snow',
         'dandelion', 'poppy', 'blue_orchid', 'allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'sunflower', 'lilac',
         'rose_bush', 'peony', 'torchflower', 'pitcher_plant', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'pale_moss_carpet', 'pink_petals',
         'wildflowers', 'short_dry_grass', 'tall_dry_grass', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'sugar_cane', 'lily_pad', 'cactus_flower',
         'open_eyeblossom', 'closed_eyeblossom', 'glow_lichen', 'hanging_roots', 'pale_hanging_moss', 'spore_blossom', 'big_dripleaf', 'big_dripleaf_stem', 'small_dripleaf'}
NAT = ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'mycelium', 'moss_block', 'pale_moss_block', 'mud', 'muddy_mangrove_roots', 'clay',
       'gravel', 'sand', 'red_sand', 'sandstone', 'red_sandstone', 'stone', 'deepslate', 'andesite', 'granite', 'diorite', 'tuff', 'calcite',
       'snow_block', 'powder_snow', 'ice', 'packed_ice', 'blue_ice', 'basalt', 'smooth_basalt', 'blackstone', 'magma_block', 'obsidian',
       'dripstone_block', 'suspicious_sand', 'suspicious_gravel', 'dirt_path', 'farmland', 'cobblestone', 'mossy_cobblestone', 'lava', 'water', 'netherrack')
_KC = {}
def luts():
    n0 = len(io.REG.names)
    if _KC.get('n') == n0: return _KC['K']
    N = io.REG.names
    A = np.array([n in ('air', 'cave_air', 'void_air') for n in N])
    LOG = np.array([(n.endswith(('_log', '_wood')) and 'stripped' not in n) or n in ('mangrove_roots', 'muddy_mangrove_roots') for n in N])
    LF = np.array([n.endswith('_leaves') for n in N])
    EX = np.array([n in ('vine', 'cocoa', 'bee_nest') for n in N])
    SOFT = np.array([n in SOFTN or n.endswith(('_tulip', '_sapling')) for n in N])
    WAT = np.array([n in ('water', 'bubble_column') or io.REG.props[i].get('waterlogged') == 'true' for i, n in enumerate(N)])
    G = ~(A | LOG | LF | EX | SOFT | np.array([n in ('water', 'bubble_column') for n in N]))
    FEN = np.array([n.endswith('_fence') for n in N])
    NATL = np.array([n in NAT or n.endswith('terracotta') or n.endswith('_ore') for n in N])
    BIR = np.array(['birch' in n for n in N])
    DBL = np.array([('half' in io.REG.props[i]) and (N[i] in SOFTN) for i in range(len(N))])
    SNOWY = np.array([io.REG.props[i].get('snowy') == 'true' or n in ('snow_block', 'powder_snow', 'snow') for i, n in enumerate(N)])
    K = dict(A=A, LOG=LOG, LF=LF, EX=EX, SOFT=SOFT, WAT=WAT, G=G, FEN=FEN, NATL=NATL, BIR=BIR, DBL=DBL, SNOWY=SNOWY)
    _KC['n'] = n0; _KC['K'] = K
    return K
def leafkind(n): return n.replace('_leaves', '')

# ---------------- 색·그림 (s2 그대로) ----------------
JAR = Path(r'C:\Users\처리\AppData\Roaming\.minecraft\versions\26.2\26.2.jar')
TEX = {}
with zipfile.ZipFile(JAR) as zf:
    for nmz in zf.namelist():
        if nmz.startswith('assets/minecraft/textures/block/') and nmz.endswith('.png'):
            im = np.asarray(Image.open(pyio.BytesIO(zf.read(nmz))).convert('RGBA'), np.float32)[:16]
            a = im[..., 3:]/255
            if a.sum() < 1: continue
            TEX[nmz.split('/')[-1][:-4]] = (im[..., :3]*a).sum((0, 1))/a.sum()
FIX = {'grass_block': (100, 160, 60), 'short_grass': (105, 168, 62), 'tall_grass': (105, 168, 62), 'fern': (85, 140, 55), 'large_fern': (85, 140, 55),
       'vine': (70, 130, 40), 'water': (55, 95, 200), 'lava': (220, 100, 20), 'lily_pad': (40, 130, 40), 'dirt_path': (150, 122, 65),
       'oak_leaves': (72, 140, 40), 'dark_oak_leaves': (48, 104, 30), 'jungle_leaves': (60, 158, 32), 'acacia_leaves': (96, 140, 44),
       'mangrove_leaves': (82, 128, 40), 'spruce_leaves': (62, 98, 70), 'birch_leaves': (150, 200, 80), 'azalea_leaves': (100, 128, 50),
       'flowering_azalea_leaves': (130, 120, 110), 'cherry_leaves': (232, 165, 196), 'pale_oak_leaves': (165, 172, 160), 'snow': (245, 250, 252),
       'snow_block': (240, 246, 250), 'powder_snow': (240, 246, 250), 'birch_log': (225, 225, 215), 'birch_wood': (225, 225, 215)}
SUF = ('_stairs', '_slab', '_wall', '_fence_gate', '_fence', '_pressure_plate', '_button', '_trapdoor', '_door', '_sign', '_carpet')
CC = {}
def color(n):
    if n in CC: return CC[n]
    c = FIX.get(n)
    if c is None:
        b = n.replace('waxed_', ''); cands = [b, b+'_top', b+'_side']
        for s in SUF:
            if b.endswith(s):
                base = b[:-len(s)]; cands += [base, base+'s', base+'_planks', base.replace('brick', 'bricks'), base.replace('tile', 'tiles'), base+'_block', base.replace('_wood', '_log')]
        cands += [b.replace('_wood', '_log'), b+'_block', b+'_planks']
        for k in cands:
            if k in TEX: c = TEX[k]; break
        if c is None:
            hit = [k for k in TEX if k.startswith(b)]; c = TEX[hit[0]] if hit else (150, 150, 150)
    CC[n] = np.asarray(c, np.float32); return CC[n]
def palette(): return np.array([color(n) for n in io.REG.names], np.float32)
def top_arr(V, invis):
    col = palette(); s = ~invis[V]
    t = V.shape[0]-1-np.argmax(s[::-1], 0); t[~s.any(0)] = 0
    ids = np.take_along_axis(V, t[None], 0)[0]
    c = col[ids]
    gx = np.gradient(t.astype(np.float32), axis=1); gz = np.gradient(t.astype(np.float32), axis=0)
    sh = np.clip(1+(-gx-gz)*0.07, 0.55, 1.3)
    return np.clip(c*sh[..., None], 0, 255).astype(np.uint8)
def _tmpl(s=2):
    S = 4*s//2; out = []
    for py in range(0, 4*S):
        for px in range(-S, S):
            X, Y = px+0.5, py+0.5
            if abs(X)/S+abs(Y-S/2)/(S/2) <= 1: out.append((px, py, 1.0))
            elif X < 0 and (S/2+(X+S)/2) <= Y < (S/2+(X+S)/2)+S: out.append((px, py, 0.82))
            elif X >= 0 and (S-X/2) <= Y < (S-X/2)+S: out.append((px, py, 0.64))
    return out
TM = _tmpl(2)
def iso_img(V, invis, s=2):
    col = palette(); S = 2*s
    vis = ~invis[V]
    op = np.ones_like(vis); op[:-1] = ~vis[1:]
    ox = np.ones_like(vis); ox[:, :, :-1] = ~vis[:, :, 1:]
    oz = np.ones_like(vis); oz[:, :-1, :] = ~vis[:, 1:, :]
    ex = vis & (op | ox | oz)
    y, z, x = np.nonzero(ex); ids = V[y, z, x]
    PX = (x-z)*S; PY = (x+z)*(S//2)-y*S
    PX = PX-PX.min()+S if len(PX) else PX; PY = PY-PY.min() if len(PY) else PY
    Wd = int(PX.max())+2*S+2; Ht = int(PY.max())+2*S+2
    img = np.zeros((Ht*Wd, 3), np.float32); img[:] = (236, 240, 245)
    dep = (x+y+z).astype(np.int64)
    order = np.argsort(dep, kind='stable'); PX, PY, ids = PX[order], PY[order], ids[order]
    c = col[ids]
    for (dx, dy, f) in TM:
        img[(PY+dy)*Wd+(PX+dx)] = c*f
    return Image.fromarray(np.clip(img.reshape(Ht, Wd, 3), 0, 255).astype(np.uint8))
def font(sz):
    try: return ImageFont.truetype('malgun.ttf', sz)
    except Exception: return ImageFont.load_default()

# ---------------- 나무 재기 (s2 그대로) ----------------
def measure(V, K, X0, Z0, B3):
    LG = K['LOG'][V]; LF = K['LF'][V]
    ys = np.nonzero((LG | LF).any((1, 2)))[0]
    if len(ys) == 0: return [], np.zeros(LG.shape, np.int32), LG, np.zeros_like(LG)
    ya, yb = max(ys.min()-1, 0), ys.max()+2
    lab, n = nd.label(LG[ya:yb], structure=np.ones((3, 3, 3)))
    if n == 0: return [], np.zeros(LG.shape, np.int32), LG, np.zeros_like(LG)
    dist, ind = nd.distance_transform_edt(lab == 0, return_indices=True)
    own = lab[ind[0], ind[1], ind[2]]; own[dist > 10] = 0
    LFs = LF[ya:yb]; lown = np.where(LFs, own, 0)
    trees = []
    sl = nd.find_objects(lab)
    lcnt = np.bincount(lown.ravel(), minlength=n+1)
    LY, LZ, LXX = np.nonzero(lown); LO = lown[LY, LZ, LXX]; od = np.argsort(LO, kind='stable')
    LY, LZ, LXX, LO = LY[od], LZ[od], LXX[od], LO[od]; starts = np.searchsorted(LO, np.arange(n+2))
    for i, s in enumerate(sl):
        if s is None: continue
        m = lab[s] == i+1
        yy, zz, xx = np.nonzero(m); yy = yy+s[0].start+ya; zz = zz+s[1].start; xx = xx+s[2].start
        prot = bool(B3[yy, zz, xx].any())
        base = yy.min(); bm = yy == base
        bx, bz = int(round(xx[bm].mean())), int(round(zz[bm].mean()))
        below = V[base-1, bz, bx] if base > 0 else 0
        nl = int(lcnt[i+1]); a_, b_ = starts[i+1], starts[i+2]
        top = yy.max()
        if nl:
            wy, wz, wx = LY[a_:b_], LZ[a_:b_], LXX[a_:b_]; top = max(top, wy.max()+ya)
            xs_ = np.concatenate([xx, wx]); zs_ = np.concatenate([zz, wz])
        else: xs_, zs_ = xx, zz
        h = int(top-base+1); w = int(max(xs_.max()-xs_.min(), zs_.max()-zs_.min())+1)
        if nl < 8 and (h < 4 or len(yy) < 4): continue
        lk = 'none'
        if nl:
            bb_ = V[wy+ya, wz, wx]; lk = leafkind(io.REG.names[np.bincount(bb_).argmax()])
        trunk = io.REG.names[np.bincount(V[yy, zz, xx]).argmax()]
        trees.append(dict(id=i+1, x=bx+X0, z=bz+Z0, lx=bx, lz=bz, base=int(base-64), h=h, w=w, cls=cls_of(h), leaf=lk, trunk=trunk,
                          logs=int(len(yy)), leaves=nl, prot=prot, ground=io.REG.keys[below]))
    OWN = np.zeros(LG.shape, np.int32); OWN[ya:yb] = np.where(LG[ya:yb], lab, lown)
    orphan = np.zeros(LG.shape, bool); orphan[ya:yb] = LFs & (dist > 10)
    return trees, OWN, LG, orphan

# ---------------- 공통 ----------------
def load_mask(S):
    d = np.load(HERE/S['mask']); return int(d['origin'][0]), int(d['origin'][1]), d['M']
def mask_box(S, X0, Z0, HZ, HX):
    mx, mz, M = load_mask(S) if '_M' not in S else S['_M']
    S['_M'] = (mx, mz, M)
    out = np.zeros((HZ, HX), np.uint8)
    a, b = max(X0, mx), min(X0+HX, mx+M.shape[1]); c, e = max(Z0, mz), min(Z0+HZ, mz+M.shape[0])
    if a < b and c < e: out[c-Z0:e-Z0, a-X0:b-X0] = M[c-mz:e-mz, a-mx:b-mx]
    return out
def road_box(X0, Z0, HZ, HX):
    R = np.zeros((HZ, HX), bool)
    for ox, oz, G in ROADS:
        a, b = max(X0, ox), min(X0+HX, ox+G.shape[1]); c, e = max(Z0, oz), min(Z0+HZ, oz+G.shape[0])
        if a < b and c < e: R[c-Z0:e-Z0, a-X0:b-X0] |= G[c-oz:e-oz, a-ox:b-ox]
    return R
def inst_box(V, X0, Z0):
    HY, HZ, HX = V.shape
    B3 = np.zeros(V.shape, bool); B2 = np.zeros((HZ, HX), bool); blds = []
    for b in INST:
        bx1, bz1, bx2, bz2, by1, by2 = b['box']
        if bx2 < X0 or bx1 >= X0+HX or bz2 < Z0 or bz1 >= Z0+HZ: continue
        a, c = max(bx1-X0, 0), min(bx2-X0+1, HX); d, e = max(bz1-Z0, 0), min(bz2-Z0+1, HZ)
        B3[max(by1+64, 0):by2+65, d:e, a:c] = True; B2[d:e, a:c] = True; blds.append(b['label'])
    return B3, B2, blds
def ground(V, K):
    G = K['G'][V]; HY = V.shape[0]
    Hg = HY-1-np.argmax(G[::-1], 0); Hg[~G.any(0)] = 0
    return Hg
def windows(S):
    mx, mz, M = load_mask(S)
    out = []
    for wz in range(mz//WIN*WIN, mz+M.shape[0], WIN):
        for wx in range(mx//WIN*WIN, mx+M.shape[1], WIN):
            a, b = max(wx, mx), min(wx+WIN, mx+M.shape[1]); c, e = max(wz, mz), min(wz+WIN, mz+M.shape[0])
            if a >= b or c >= e: continue
            if (M[c-mz:e-mz, a-mx:b-mx] > 0).sum() >= 200: out.append((wx, wz))
    return {i+1: w for i, w in enumerate(out)}
def nb(WS_, k):
    wx, wz = WS_[k]; inv = {v: kk for kk, v in WS_.items()}
    return [inv[(wx+dx*WIN, wz+dz*WIN)] for dz in (-1, 0, 1) for dx in (-1, 0, 1) if (wx+dx*WIN, wz+dz*WIN) in inv]
def enc(x, y, z): return (np.asarray(x, np.int64)*8192+np.asarray(z, np.int64))*512+(np.asarray(y, np.int64)+64)
def dec(c): return (c//512)//8192, c % 512-64, (c//512) % 8192
def save_cells(path, xs, ys, zs, new, orig, why, extra):
    keys = sorted(set(int(v) for v in new) | set(int(v) for v in orig))
    km = {k: i for i, k in enumerate(keys)}
    whys = sorted(set(why)); wm = {w: i for i, w in enumerate(whys)}
    np.savez_compressed(path, x=np.array(xs, np.int32), y=np.array(ys, np.int32), z=np.array(zs, np.int32),
                        n=np.array([km[int(v)] for v in new], np.int32), o=np.array([km[int(v)] for v in orig], np.int32),
                        w=np.array([wm[v] for v in why], np.int32), keys=np.array([io.REG.keys[k] for k in keys]), whys=np.array(whys),
                        extra=np.array(json.dumps(extra, ensure_ascii=False)))
def load_cells(path):
    d = np.load(path)
    ks = np.array([pkey(str(s)) for s in d['keys']], np.int64) if len(d['keys']) else np.zeros(0, np.int64)
    return dict(x=d['x'], y=d['y'], z=d['z'], n=ks[d['n']] if len(d['n']) else d['n'], o=ks[d['o']] if len(d['o']) else d['o'],
                w=np.array([str(s) for s in d['whys']])[d['w']] if len(d['w']) else np.array([], str), extra=json.loads(str(d['extra'])))
def apply_cells(V, X0, Z0, c, use='n'):
    if len(c['x']) == 0: return
    lx = c['x']-X0; lz = c['z']-Z0; ly = c['y']+64
    ok = (lx >= 0) & (lx < V.shape[2]) & (lz >= 0) & (lz < V.shape[1]) & (ly >= 0) & (ly < V.shape[0])
    V[ly[ok], lz[ok], lx[ok]] = c[use][ok]
def log(nm, s):
    with open(HERE/f'log_{nm}.txt', 'a', encoding='utf-8') as f: f.write(time.strftime('%H:%M:%S ')+s+'\n')
    print(s, flush=True)

# ---------------- A: 재기(replace) ----------------
def stage_A(nm, k, w):
    S = SITES[nm]; x0, z0 = w; M_ = 40
    V0, (X0, Z0) = L.read_box(x0-M_, z0-M_, x0+WIN+M_-1, z0+WIN+M_-1)
    K = luts(); HY, HZ, HX = V0.shape
    B3, B2, blds = inst_box(V0, X0, Z0)
    MK = mask_box(S, X0, Z0, HZ, HX)
    trees, OWN, LG, orphan = measure(V0, K, X0, Z0, B3)
    wx0, wz0 = x0-X0, z0-Z0
    core = np.zeros((HZ, HX), bool); core[wz0:wz0+WIN, wx0:wx0+WIN] = True
    for t in trees:
        if t['leaves'] < 8: t['prot'] = True
        t['mine'] = bool(core[t['lz'], t['lx']] and MK[t['lz'], t['lx']] > 0)
    mine = [t for t in trees if t['mine'] and not t['prot']]
    V = V0.copy(); rem = np.zeros(V.shape, bool)
    for t in mine: rem |= OWN == t['id']
    if orphan.any():
        TL = K['LOG'][V0] | K['LF'][V0]
        clab, cn = nd.label(TL, structure=np.ones((3, 3, 3)))
        keepc = np.zeros(cn+1, bool); hasrem = np.zeros(cn+1, bool); haslog = np.zeros(cn+1, bool)
        protm = np.zeros(V0.shape, bool)
        for t in trees:
            if t['prot'] or not t['mine']:
                if t['prot']: protm |= OWN == t['id']
        keepc[np.unique(clab[protm | B3])] = True
        hasrem[np.unique(clab[rem])] = True; haslog[np.unique(clab[LG])] = True
        csz = np.bincount(clab.ravel(), minlength=cn+1)
        okc = (hasrem & ~keepc) | (~haslog & (csz < 300) & ~keepc); okc[0] = False
        orm = orphan & okc[clab] & ~B3 & (core & (MK > 0))[None]
        rem |= orm
    why = np.zeros(V.shape, np.int8)   # 1 옛나무 2 줄기없는잎 3 울타리 4 덩굴
    for t in mine: why[OWN == t['id']] = 1
    if orphan.any(): why[orm & (why == 0)] = 2
    if rem.any():
        FEN = K['FEN'][V] & ~B3
        if FEN.any():
            fl, fn = nd.label(FEN | rem, structure=np.ones((3, 3, 3)))
            hit = np.zeros(fn+1, bool); hit[np.unique(fl[rem])] = True; hit[0] = False
            add = FEN & hit[fl] & ~rem; rem |= add; why[add] = 3
        dil = nd.binary_dilation(rem, iterations=2)
        add = dil & K['EX'][V] & ~B3 & ~rem; rem |= add; why[add] = 4
    V[rem] = io.AIR
    # 줄기 박힌 구멍 메우기(이 창 나무 자리만, 길·건물 밖)
    Hg = ground(V, K); ROAD = road_box(X0, Z0, HZ, HX)
    remcol = rem.any(0); Hm = nd.median_filter(Hg, 5)
    holes = remcol & (Hm > Hg) & ~B2 & ~ROAD
    fx, fy, fz, fn_, fo_ = [], [], [], [], []
    if holes.any():
        topb = np.take_along_axis(V, Hm[None], 0)[0]
        dirt = io.REG.get('dirt'); gb_ = io.REG.get('grass_block', snowy='false')
        for zz, xx in zip(*np.nonzero(holes)):
            for yy in range(Hg[zz, xx]+1, Hm[zz, xx]+1):
                if yy < HY and K['A'][V[yy, zz, xx]]:
                    nb_ = gb_ if yy == Hm[zz, xx] and not K['G'][topb[zz, xx]] else (topb[zz, xx] if yy == Hm[zz, xx] else dirt)
                    fx.append(xx+X0); fy.append(yy-64); fz.append(zz+Z0); fn_.append(nb_); fo_.append(V0[yy, zz, xx])
    ry, rz, rx = np.nonzero(rem)
    WN = {1: '걷음 옛나무', 2: '걷음 줄기없는잎', 3: '걷음 옛나무 울타리가지', 4: '걷음 덩굴'}
    xs = list(rx+X0)+fx; ys = list(ry-64)+fy; zs = list(rz+Z0)+fz
    new = [io.AIR]*len(rx)+fn_; orig = list(V0[ry, rz, rx])+fo_
    whys = [WN[int(v)] for v in why[ry, rz, rx]]+['구멍메움(옛 줄기 자리)']*len(fx)
    ext = dict(trees=[dict(x=t['x'], z=t['z'], base=t['base'], h=t['h'], w=t['w'], cls=t['cls'], leaf=t['leaf'], trunk=t['trunk'], ground=t['ground'])
                      for t in mine], prot=len([t for t in trees if t['prot'] and core[t['lz'], t['lx']] and MK[t['lz'], t['lx']] > 0]))
    save_cells(WD/f'A_{nm}_{k:03d}.npz', xs, ys, zs, new, orig, whys, ext)
    log(nm, f'A {k:03d} 창({x0},{z0}) 나무 {len(mine)} 걷을칸 {len(rx)} 메움 {len(fx)}')

# ---------------- B: 심기 ----------------
USE = collections.Counter()
ALLPL = []   # 이번 실행에서 심은 것 전부(같은 설계 거리 재기)
def stage_B(nm, k, w, WS_):
    S = SITES[nm]; x0, z0 = w; M_ = 44; mode = S['mode']
    V0, (X0, Z0) = L.read_box(x0-M_, z0-M_, x0+WIN+M_-1, z0+WIN+M_-1)
    HY, HZ, HX = V0.shape
    apply_removal(V0, X0, Z0)
    V = V0.copy()
    nbs = nb(WS_, k)
    if mode == 'replace':
        for j in nbs: apply_cells(V, X0, Z0, load_cells(WD/f'A_{nm}_{j:03d}.npz'))
        myA = load_cells(WD/f'A_{nm}_{k:03d}.npz')
    prev = {}
    for j in nbs:
        if j < k and (WD/f'B_{nm}_{j:03d}.npz').exists():
            prev[j] = load_cells(WD/f'B_{nm}_{j:03d}.npz'); apply_cells(V, X0, Z0, prev[j])
    K = luts()
    B3, B2, blds = inst_box(V0, X0, Z0)
    MK = mask_box(S, X0, Z0, HZ, HX)
    Hg = ground(V, K)
    ROAD = road_box(X0, Z0, HZ, HX)
    pathid = [i for i, n in enumerate(io.REG.names) if n == 'dirt_path']
    ROAD |= np.isin(np.take_along_axis(V, Hg[None], 0)[0], pathid)
    gtop = np.take_along_axis(V, Hg[None], 0)[0]
    BUILT = ~K['NATL'][gtop] & (Hg > 0)
    B2 = B2 | BUILT
    topid = np.take_along_axis(V, (Hg+1)[None].clip(0, HY-1), 0)[0]
    water = K['WAT'][topid] | K['WAT'][gtop]
    wx0, wz0 = x0-X0, z0-Z0
    core = np.zeros((HZ, HX), bool); core[wz0:wz0+WIN, wx0:wx0+WIN] = True
    # 굴 입구·다리 밑(땅속 빈칸이 옆으로 트인 곳) 둘레 3칸
    A3 = K['A'][V]
    yy_ = np.arange(HY)[:, None, None]
    under = A3 & (yy_ < Hg[None]) & (yy_ > 0)
    expo = np.zeros_like(under)
    for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)):
        Hn = np.roll(Hg, sh, axis=ax-1)
        expo |= yy_ > Hn[None]
    OPEN = under & expo
    OPEN[:, :2] = False; OPEN[:, -2:] = False; OPEN[:, :, :2] = False; OPEN[:, :, -2:] = False
    OPEN = nd.binary_dilation(OPEN, iterations=3) if OPEN.any() else OPEN
    # 폭포 둘레: 물에서 4칸 안 금지
    FZ = np.zeros(V.shape, bool)
    fa, fb, fc, fd = FALLS
    if nm == '엘프' and not (fc+24 < X0 or fa-24 > X0+HX or fd+24 < Z0 or fb-24 > Z0+HZ):
        zone = np.zeros((HZ, HX), bool)
        zone[max(fb-24-Z0, 0):max(fd+25-Z0, 0), max(fa-24-X0, 0):max(fc+25-X0, 0)] = True
        Wm = K['WAT'][V] & zone[None]
        if Wm.any(): FZ = nd.binary_dilation(Wm, iterations=4)
    BAN = OPEN | FZ
    rnd = random.Random(zlib.crc32(f'{nm}{k}'.encode()))
    fammap = dict(FAM_DEFAULT); fammap.update(S.get('fam', {}))
    plan = []
    nsnow = 0
    if mode == 'replace':
        for t in myA['extra']['trees']:
            f = fammap.get(t['leaf'], 'oak')
            if S.get('snow_spruce') and t['leaf'] == 'spruce':
                gi = pkey(t['ground'])
                if K['SNOWY'][gi] if gi < len(K['SNOWY']) else False: f = 'spruce'; nsnow += 1
            plan.append([t['x']-X0, t['z']-Z0, f, t['cls'], t['h'], 'old'])
    # 이웃 창이 심은 밑동(간격 지키기)
    pts = []
    for j, c in prev.items():
        for p in c['extra']['placed']: pts.append((p['z']-Z0, p['x']-X0, p['cls']))
    keepn = 0
    if mode == 'clear':
        dens, dist_ = S['dflt']
        LGc = K['LOG'][V]; LFc = K['LF'][V]
        # 머리 위 잎·줄기가 땅에서 22칸 안이면 밑동 금지(거목 높은 수관 아래 작은 숲은 허용)
        TLc = (LGc | LFc) & (np.arange(HY)[:, None, None] > Hg[None])
        lowc = np.where(TLc.any(0), np.argmax(TLc, 0), 9999)
        can = (lowc-Hg) < 22
        trees0, _, _, _ = measure(V0, K, X0, Z0, B3)
        keep = np.zeros((HZ, HX), bool)
        for t in trees0: keep[t['lz'], t['lx']] = True
        keepn = sum(1 for t in trees0 if core[t['lz'], t['lx']] and MK[t['lz'], t['lx']] > 0)
        dR = nd.distance_transform_edt(~ROAD) if ROAD.any() else np.full((HZ, HX), 99.)
        dB = nd.distance_transform_edt(~B2) if B2.any() else np.full((HZ, HX), 99.)
        slope = nd.maximum_filter(Hg, 3)-nd.minimum_filter(Hg, 3)
        ok = ~water & (dR >= 4) & (slope <= 3) & (Hg > 0) & core & (MK > 0) & ~nd.binary_dilation(can, iterations=2) & ~BAN.any(0)
        if keep.any(): ok &= nd.distance_transform_edt(~keep) >= 7
        ramp = np.clip((dB-5)/20, 0, 1)*(MK.astype(np.float32)/255)
        target = dens/1000*(ok*ramp).sum()
        cz, cx = np.nonzero(ok); order = list(range(len(cz))); rnd.shuffle(order)
        mind = {'소': 4, '중': 6, '대': 8, '거대': 11, '초대형': 15}
        new_pts = []
        for kk in order:
            if len(new_pts) >= target: break
            zz, xx = cz[kk], cx[kk]
            if rnd.random() > ramp[zz, xx]: continue
            cls = rnd.choices(list(dist_), weights=list(dist_.values()))[0]
            md = mind[cls]
            if any((zz-a)**2+(xx-b_)**2 < max(md, mind[c_])**2 for a, b_, c_ in pts): continue
            pts.append((zz, xx, cls)); new_pts.append((zz, xx))
            f = rnd.choice(['oak', 'oak', 'darkmix'])
            plan.append([int(xx), int(zz), f, cls, None, 'fill'])
    shapes = S.get('shapes', DEFSHAPES)
    def pool(fam, cls):
        if S.get('lit') and rnd.random() < S['lit']:
            ci = CORDER.index(cls)
            for step in (0, -1, 1, -2, 2):
                if not (0 <= ci+step < len(CORDER)): continue
                out = [t for t in LIT if t in LIB and LIB[t]['cls'] == CORDER[ci+step] and USE[t] < LITCAP]
                if out: return out, False
        fams = {'oakmix': ['oak'], 'darkmix': ['dark', 'oak'] if rnd.random() < 0.6 else ['oak']}.get(fam, [fam])
        for f_ in fams:
            ci = CORDER.index(cls)
            for step in (0, -1, 1, -2, 2):
                if not (0 <= ci+step < len(CORDER)): continue
                c_ = CORDER[ci+step]
                out = [t for t, d in LIB.items() if d['fam'] == f_ and d['cls'] == c_ and (shapes is None or d['shape'] in shapes)
                       and (f_ != 'spruce' or shapes is None or d['shape'] == '원뿔형') and (S.get('special') or not d['special']) and t not in BANT and t not in LIT]
                if out:
                    if cls == '소' and S.get('small_mix') and step == 0 and rnd.random() < 0.45:
                        mid = [t for t, d in LIB.items() if d['fam'] == f_ and d['cls'] == '중' and d['h'] <= 10 and (shapes is None or d['shape'] in shapes)
                               and (f_ != 'spruce' or d['shape'] == '원뿔형') and (S.get('special') or not d['special'])]
                        if mid: return mid, True
                    return out, False
        return [], False
    Bd = nd.binary_dilation(B2, structure=np.ones((3, 3), bool), iterations=3) if B2.any() else B2
    Vn = V.copy()
    occ = K['LOG'][Vn].copy()
    PRE = K['LF'][V0] | K['LOG'][V0]
    placed = []; skipped = []
    out_x, out_y, out_z, out_n, out_w = [], [], [], [], []
    CORD = {c: i for i, c in enumerate(CORDER)}
    plan.sort(key=lambda p: -CORD[p[3]])
    for p in plan:
        lx, lz, fam, cls, th, src = p
        cands, mixed = pool(fam, cls)
        if not cands: skipped.append((lx+X0, lz+Z0, '후보 없음')); continue
        if mixed: rnd.shuffle(cands); cands.sort(key=lambda t: USE[t])
        elif th is not None: cands.sort(key=lambda t: (abs(LIB[t]['h']-th), USE[t]))
        else: rnd.shuffle(cands); cands.sort(key=lambda t: USE[t])
        cands = cands[:6]; rnd.shuffle(cands); cands.sort(key=lambda t: USE[t]//2)
        done = False
        for t in cands:
            if S.get('lit') and any(q['t'] == t and (q['x']-(lx+X0))**2+(q['z']-(lz+Z0))**2 < SAMED**2 for q in ALLPL): continue
            d = LIB[t]; rr = rnd.randrange(4); vx, vz, vb = variant(t, rr)
            islog_all = K['LOG'][vb]
            for dx, dz in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 1), (-2, -1), (1, -2), (-1, 2), (3, 0), (-3, 0), (0, 3), (0, -3)]:
                ax, az = lx+dx, lz+dz
                if not (2 <= ax < HX-2 and 2 <= az < HZ-2): continue
                gy = Hg[az, ax]
                if gy <= 0 or water[az, ax]: continue
                X = vx+ax; Z = vz+az; Y = d['y']+gy+1
                if (X < 0).any() or (X >= HX).any() or (Z < 0).any() or (Z >= HZ).any() or (Y >= HY).any(): continue
                if Bd[Z, X].any(): continue
                if (ROAD[Z, X] & (Y < Hg[Z, X]+7)).any(): continue
                if BAN[Y, Z, X].any(): continue
                cur = Vn[Y, Z, X]
                if K['WAT'][cur].any(): continue
                if mode == 'clear' and ((K['LF'][cur] | K['LOG'][cur]).sum() > 0.03*len(cur)): continue
                if S.get('strict'):
                    if (K['LF'][cur] | K['LOG'][cur]).any(): continue
                    # 고목·기존 나무(얹기 전 정본)와 한 칸 띄움, 위로는 3칸
                    gapbad = False
                    for dy, dz, dx in GAPN:
                        Y2, Z2, X2 = Y+dy, Z+dz, X+dx
                        okk = (Y2 >= 0) & (Y2 < HY) & (Z2 >= 0) & (Z2 < HZ) & (X2 >= 0) & (X2 < HX)
                        if PRE[Y2[okk], Z2[okk], X2[okk]].any(): gapbad = True; break
                    if gapbad: continue
                islog = islog_all
                if (occ[Y, Z, X] & islog).any(): continue
                if (islog & ~(K['A'][cur] | K['SOFT'][cur] | K['EX'][cur] | K['LF'][cur] | K['G'][cur])).any(): continue
                if (islog & K['G'][cur] & ~K['NATL'][cur]).any(): continue
                free = K['A'][cur] | K['SOFT'][cur] | K['EX'][cur] | (K['LF'][cur] & islog)
                # 밑동 받침: 맨 아래 줄기 칸 아래가 땅(6칸까지 줄기로 내려 이음)
                bl = (d['y'] == 0) & islog
                fill = []; floating = False
                for xx, zz, bb in zip(X[bl], Z[bl], vb[bl]):
                    yy = gy; n_ = 0
                    while yy > 0 and not K['G'][Vn[yy, zz, xx]] and n_ < 6:
                        if K['WAT'][Vn[yy, zz, xx]] or not (K['A'][Vn[yy, zz, xx]] or K['SOFT'][Vn[yy, zz, xx]]): floating = True; break
                        fill.append((yy, zz, xx, bb)); yy -= 1; n_ += 1
                    if floating or not K['G'][Vn[yy, zz, xx]]: floating = True; break
                if floating: continue
                Yi, Zi, Xi, Bi = Y[free], Z[free], X[free], vb[free]
                # 겹풀(키 큰 풀·꽃) 짝 칸도 걷기
                dbl = K['DBL'][cur[free]]
                pair = []
                for yy, zz, xx in zip(Yi[dbl], Zi[dbl], Xi[dbl]):
                    for oy in (-1, 1):
                        y2 = yy+oy
                        if 0 <= y2 < HY and K['DBL'][Vn[y2, zz, xx]] and io.REG.names[Vn[y2, zz, xx]] == io.REG.names[Vn[yy, zz, xx]]: pair.append((y2, zz, xx))
                Vn[Yi, Zi, Xi] = Bi; occ[Yi, Zi, Xi] |= K['LOG'][Bi]
                out_x += list(Xi+X0); out_y += list(Yi-64); out_z += list(Zi+Z0); out_n += list(Bi); out_w += [f'심음 {t} {rr*90}° ({ax+X0},{az+Z0})']*len(Xi)
                for (yy, zz, xx, bb) in fill:
                    Vn[yy, zz, xx] = bb; occ[yy, zz, xx] = True
                    out_x.append(xx+X0); out_y.append(yy-64); out_z.append(zz+Z0); out_n.append(bb); out_w.append(f'심음 {t} 밑동 이음 ({ax+X0},{az+Z0})')
                for (yy, zz, xx) in pair:
                    if K['DBL'][Vn[yy, zz, xx]]:
                        Vn[yy, zz, xx] = io.AIR; out_x.append(xx+X0); out_y.append(yy-64); out_z.append(zz+Z0); out_n.append(io.AIR); out_w.append('겹풀 짝 걷음')
                USE[t] += 1
                placed.append(dict(x=int(ax+X0), z=int(az+Z0), y=int(gy+1-64), t=t, rot=rr*90, fam=fam, cls=cls, tcls=d['cls'], src_h=th, src=src, h=d['h'], w=d['w'])); ALLPL.append(placed[-1])
                done = True; break
            if done: break
        if not done: skipped.append((lx+X0, lz+Z0, '길·건물·굴·물·겹침'))
    K = luts()
    # 원래 정본 상태(V0)를 전으로
    ox = np.array(out_x, np.int64)-X0; oy = np.array(out_y, np.int64)+64; oz = np.array(out_z, np.int64)-Z0
    orig = V0[oy, oz, ox] if len(ox) else np.zeros(0, np.int32)
    # 같은 칸이 여러 번 쓰이면 마지막 상태
    if len(ox):
        cc = enc(out_x, out_y, out_z); _, last = np.unique(cc[::-1], return_index=True); idx = np.sort(len(cc)-1-last)
    else: idx = np.zeros(0, int)
    ext = dict(placed=placed, skipped=skipped, keep=keepn, snow_spruce=nsnow, plan=len(plan))
    save_cells(WD/f'B_{nm}_{k:03d}.npz', [out_x[i] for i in idx], [out_y[i] for i in idx], [out_z[i] for i in idx],
               [Vn[oy[i], oz[i], ox[i]] for i in idx], [orig[i] for i in idx], [out_w[i] for i in idx], ext)
    log(nm, f'B {k:03d} 창({x0},{z0}) 계획 {len(plan)} 심음 {len(placed)} 못놓음 {len(skipped)} 칸 {len(idx)} 눈가문비 {nsnow}')

# ---------------- C: 합치기 → plan json ----------------
def stage_C(nm, WS_):
    allc = []
    for k in WS_:
        for st, pri in (('A', 0), ('B', 1)):
            f = WD/f'{st}_{nm}_{k:03d}.npz'
            if not f.exists(): continue
            c = load_cells(f)
            allc.append((k, pri, c))
    code = np.concatenate([enc(c['x'], c['y'], c['z']) for _, _, c in allc])
    win = np.concatenate([np.full(len(c['x']), k, np.int32) for k, _, c in allc])
    pri = np.concatenate([np.full(len(c['x']), p, np.int8) for _, p, c in allc])
    nn = np.concatenate([c['n'] for _, _, c in allc]); oo = np.concatenate([c['o'] for _, _, c in allc])
    ww = np.concatenate([c['w'] for _, _, c in allc])
    # 심기(B)가 걷기(A)보다 우선, 같은 단계는 뒤 번호(나중에 놓은 것)가 마지막 상태 → 칸마다 하나
    # 같은 창·같은 단계 안에서 같은 칸이 두 번(걷음 → 구멍메움) 나오면 나중 줄이 이김(-seq)
    seq = np.arange(len(code))
    od = np.lexsort((-seq, -win, -pri, code)); code, win, pri, nn, oo, ww = code[od], win[od], pri[od], nn[od], oo[od], ww[od]
    first = np.ones(len(code), bool); first[1:] = code[1:] != code[:-1]
    # 같은 칸에서 걷기(A)를 심기가 덮으면 '전'은 원래 그대로(A의 전 = 정본)
    code, win, nn, oo, ww = code[first], win[first], nn[first], oo[first], ww[first]
    keep = nn != oo
    code, win, nn, oo, ww = code[keep], win[keep], nn[keep], oo[keep], ww[keep]
    x, y, z = dec(code)
    idx = {}
    tot = 0
    for k, (wx, wz) in WS_.items():
        m = win == k
        cells = [dict(x=int(a), y=int(b), z=int(c), 전=io.REG.keys[int(o)], 후=io.REG.keys[int(n)], 왜=str(w_))
                 for a, b, c, o, n, w_ in zip(x[m], y[m], z[m], oo[m], nn[m], ww[m])]
        fb = WD/f'B_{nm}_{k:03d}.npz'
        ext = json.loads(str(np.load(fb)['extra'])) if fb.exists() else {}
        json.dump(dict(지역=nm, 번호=k, 창=[wx, wz, wx+WIN-1, wz+WIN-1], 그루=len(ext.get('placed', [])), 칸=cells),
                  open(HERE/f'plan_{nm}_{k:03d}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        idx[k] = dict(창=[wx, wz, wx+WIN-1, wz+WIN-1], 칸=len(cells), 그루=len(ext.get('placed', [])))
        tot += len(cells)
    json.dump(dict(지역=nm, 창수=len(WS_), 칸합=tot, 창=idx), open(HERE/f'plan_{nm}_목록.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    log(nm, f'C 합치기 창 {len(WS_)} 칸 {tot}')

# ---------------- D: 검사(plan 파일을 다시 읽어 얹음) ----------------
_PC = collections.OrderedDict()
def plan_cells(nm, k):
    if k in _PC: _PC.move_to_end(k); return _PC[k]
    d = json.load(open(HERE/f'plan_{nm}_{k:03d}.json', encoding='utf-8'))['칸']
    c = dict(x=np.array([e['x'] for e in d], np.int64), y=np.array([e['y'] for e in d], np.int64), z=np.array([e['z'] for e in d], np.int64),
             n=np.array([pkey(e['후']) for e in d], np.int64), o=np.array([pkey(e['전']) for e in d], np.int64))
    _PC[k] = c
    if len(_PC) > 14: _PC.popitem(last=False)
    return c
def orphan_leaves(V, K):
    """줄기 없는 잎 = 잎 덩어리(26이웃)가 원목에 닿지 않음(정보용, 옛 정의)."""
    TL = K['LOG'][V] | K['LF'][V]
    lab, n = nd.label(TL, structure=np.ones((3, 3, 3)))
    if n == 0: return np.zeros(V.shape, bool)
    hl = np.zeros(n+1, bool); hl[np.unique(lab[K['LOG'][V]])] = True; hl[0] = True
    return K['LF'][V] & ~hl[lab]
def floating_leaves(V, K):
    """공중에 뜬 잎 = 잎 덩어리(26이웃)가 원목·땅·울타리 등 어떤 단단한 블록에도 닿지 않음."""
    LF = K['LF'][V]; SOL = ~(K['A'][V] | LF | K['SOFT'][V] | K['WAT'][V])
    lab, n = nd.label(LF, structure=np.ones((3, 3, 3)))
    if n == 0: return np.zeros(V.shape, bool)
    touch = nd.binary_dilation(SOL, structure=np.ones((3, 3, 3)))
    hl = np.zeros(n+1, bool); hl[np.unique(lab[touch & LF])] = True; hl[0] = True
    return LF & ~hl[lab]
def stage_D(nm, k, w, WS_, iso=False):
    S = SITES[nm]; x0, z0 = w; M_ = 24
    V0, (X0, Z0) = L.read_box(x0-M_, z0-M_, x0+WIN+M_-1, z0+WIN+M_-1)
    HY, HZ, HX = V0.shape
    apply_removal(V0, X0, Z0)
    V1 = V0.copy(); mismatch = 0
    for j in nb(WS_, k):
        c = plan_cells(nm, j)
        lx = c['x']-X0; lz = c['z']-Z0; ly = c['y']+64
        ok = (lx >= 0) & (lx < HX) & (lz >= 0) & (lz < HZ)
        mismatch += int((V0[ly[ok], lz[ok], lx[ok]] != c['o'][ok]).sum())
        V1[ly[ok], lz[ok], lx[ok]] = c['n'][ok]
    K = luts()
    wx0, wz0 = x0-X0, z0-Z0
    sw = (slice(None), slice(wz0, wz0+WIN), slice(wx0, wx0+WIN))
    core = np.zeros((HZ, HX), bool); core[wz0:wz0+WIN, wx0:wx0+WIN] = True
    MK = mask_box(S, X0, Z0, HZ, HX)
    B3, B2, _ = inst_box(V0, X0, Z0)
    ch = V0 != V1
    Hg1 = ground(V1, K)
    ROAD = road_box(X0, Z0, HZ, HX)
    pathid = [i for i, n in enumerate(io.REG.names) if n == 'dirt_path']
    ROAD |= np.isin(np.take_along_axis(V0, ground(V0, K)[None], 0)[0], pathid)
    TL1 = K['LOG'][V1] | K['LF'][V1]
    newTL = ch & TL1
    yy_ = np.arange(HY)[:, None, None]
    r = {}
    r['plan_전_불일치'] = mismatch
    r['자작_후_새칸'] = int((ch & K['BIR'][V1])[sw].sum())
    r['자작_창안_후'] = int(K['BIR'][V1][sw].sum())
    r['길_땅6칸안_잎줄기'] = int((newTL & ROAD[None] & (yy_ < Hg1[None]+7) & core[None]).sum())
    Bd = nd.binary_dilation(B2, structure=np.ones((3, 3), bool), iterations=3) if B2.any() else B2
    r['상자둘레3칸_잎줄기'] = int((newTL & Bd[None] & core[None]).sum())
    r['물칸에_줄기'] = int((ch & K['LOG'][V1] & K['WAT'][V0] & core[None]).sum())
    # 뜬 나무: 새로 놓은 칸이 든 나무 덩어리(원목+잎, 26이웃)가 땅·단단한 블록에 전혀 닿지 않음
    TLb = K['LOG'][V1] | K['LF'][V1]; lab, n = nd.label(TLb, structure=np.ones((3, 3, 3)))
    SOLg = K['G'][V1]
    touch = nd.binary_dilation(SOLg, structure=np.ones((3, 3, 3)))
    fl = 0; flpos = []
    if n:
        newlab = np.unique(lab[ch & TLb]); newlab = newlab[newlab > 0]
        ht = np.zeros(n+1, bool); ht[np.unique(lab[touch & TLb])] = True
        for i in newlab:
            if ht[i]: continue
            ys, zs, xs = np.nonzero(lab == i)
            if not core[zs[0], xs[0]]: continue
            fl += 1; flpos.append((int(xs[0]+X0), int(ys.min()-64), int(zs[0]+Z0)))
    r['뜬나무'] = fl; r['뜬나무_자리'] = flpos[:5]
    # 밑동: B 기록의 심은 나무마다 도감 맨 아래 원목 층의 모든 원목 칸이 실제로 원목이고 그 아래가 땅·원목인지
    if not LIB: load_lib()
    K = luts()
    fb = WD/f'B_{nm}_{k:03d}.npz'; nb_ = 0; nbpos = []
    if fb.exists():
        for p in json.loads(str(np.load(fb)['extra']))['placed']:
            vx, vz, vb = variant(p['t'], p['rot']//90); d_ = LIB[p['t']]
            bl = (d_['y'] == 0) & K['LOG'][vb]
            X_ = vx[bl]+p['x']-X0; Z_ = vz[bl]+p['z']-Z0; Y_ = np.full(len(X_), p['y']+64)
            okb = (X_ >= 0) & (X_ < HX) & (Z_ >= 0) & (Z_ < HZ)
            X_, Z_, Y_ = X_[okb], Z_[okb], Y_[okb]
            if not len(X_): continue
            a_ = V1[Y_, Z_, X_]; b_ = V1[Y_-1, Z_, X_]
            good = K['G'][a_] | (K['LOG'][a_] & (K['G'][b_] | K['LOG'][b_]))   # 비탈에서 땅에 묻힌 뿌리 칸은 괜찮음
            if not good.all(): nb_ += 1; nbpos.append((p['x'], p['y'], p['z'], p['t'], int((~good).sum())))
    r['밑동안받침'] = nb_; r['밑동안받침_자리'] = nbpos[:5]
    f0 = floating_leaves(V0, K); f1 = floating_leaves(V1, K)
    r['뜬잎_전'] = int(f0[sw].sum()); r['뜬잎_후'] = int(f1[sw].sum()); r['뜬잎_새로'] = int((f1 & ~f0)[sw].sum())
    o0 = orphan_leaves(V0, K); o1 = orphan_leaves(V1, K)
    r['줄기없는잎_전'] = int(o0[sw].sum()); r['줄기없는잎_후'] = int(o1[sw].sum()); r['줄기없는잎_새로'] = int((o1 & ~o0)[sw].sum())
    # 나무 재기(전·후): 밑동이 창 안·범위 안
    t0, _, _, _ = measure(V0, K, X0, Z0, B3); t1, _, _, _ = measure(V1, K, X0, Z0, B3)
    def inn(t): return core[t['lz'], t['lx']] and MK[t['lz'], t['lx']] > 0 and t['leaves'] >= 8
    r['전'] = [[t['x'], t['z'], t['h'], t['w'], t['leaf']] for t in t0 if inn(t)]
    r['후'] = [[t['x'], t['z'], t['h'], t['w'], t['leaf']] for t in t1 if inn(t)]
    r['바뀐칸_창안'] = int(ch[sw].sum()); r['범위칸'] = int((MK[wz0:wz0+WIN, wx0:wx0+WIN] > 0).sum())
    inv = K['A'] | K['SOFT']; inv = inv & ~np.array([n == 'snow' for n in io.REG.names])
    np.savez_compressed(WD/f'D_{nm}_{k:03d}.npz', t0=top_arr(V0[sw], inv), t1=top_arr(V1[sw], inv), r=np.array(json.dumps(r, ensure_ascii=False)))
    if iso:
        W0, W1 = V0[sw], V1[sw]
        ys = np.nonzero((~K['A'][W0] | ~K['A'][W1]).any((1, 2)))[0]
        gmin = int(np.percentile(ground(W0, K), 2)); ya, yb = max(gmin-6, 0), ys.max()+2
        i0, i1 = iso_img(W0[ya:yb], inv), iso_img(W1[ya:yb], inv)
        return r, i0, i1
    log(nm, f'D {k:03d} 불일치 {mismatch} 자작 {r["자작_후_새칸"]} 길 {r["길_땅6칸안_잎줄기"]} 상자 {r["상자둘레3칸_잎줄기"]} 물 {r["물칸에_줄기"]} 뜬 {fl} 새줄기없는잎 {r["줄기없는잎_새로"]} 새뜬잎 {r["뜬잎_새로"]} 밑동 {r["밑동안받침"]} 그루 {len(r["전"])}→{len(r["후"])}')
    return r, None, None

if __name__ == '__main__':
    nm, st = sys.argv[1], sys.argv[2]
    WS_ = windows(SITES[nm])
    a = int(sys.argv[3]) if len(sys.argv) > 3 else 1; b = int(sys.argv[4]) if len(sys.argv) > 4 else max(WS_)
    log(nm, f'시작 {st} 창 {a}–{b} / 전체 {len(WS_)}')
    if st == 'A':
        for k in range(a, b+1):
            if not (WD/f'A_{nm}_{k:03d}.npz').exists(): stage_A(nm, k, WS_[k])
    elif st == 'B':
        load_lib(); log(nm, f'도감 나무 {len(LIB)}, 뜬 잎 조각 뺀 나무 {sum(1 for v in STRIP.values() if v)}그루 {sum(STRIP.values())}칸')
        for k in range(a, b+1):
            if 'force' in sys.argv or not (WD/f'B_{nm}_{k:03d}.npz').exists(): stage_B(nm, k, WS_[k], WS_)
    elif st == 'C':
        stage_C(nm, WS_)
    elif st == 'D':
        for k in range(a, b+1):
            if 'force' in sys.argv or not (WD/f'D_{nm}_{k:03d}.npz').exists(): stage_D(nm, k, WS_[k], WS_)
    log(nm, f'끝 {st}')
