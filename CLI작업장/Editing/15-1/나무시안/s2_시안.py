"""15-1 나무 시안(정본 밖 그림만). 정본·도감 원본은 읽기만 한다.
 - replace: 시안 창 안 지금 나무를 재고(그루·크기·밀도) 걷은 뒤, 같은 줄기 자리에 같은 크기 등급 도감 나무를 놓는다.
 - clear  : 걷은 빈터. 둘레 띠의 나무 밀도·크기 분포를 재서(없으면 기본값) 빈터 가장자리로 갈수록 차게 놓는다.
출력: 그림 Preview/15-1/나무시안_<지역>.png, 배정표 Editing/15-1/나무시안/배정_<지역>.json
실행: python -I -X utf8 s2_시안.py <지역> [<지역> ...]"""
import sys, json, csv, math, random, re, zipfile, io as pyio, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵')
sys.path.insert(0, str(ROOT/'CLI작업장/Source'))
import b94_lib as L, b31_io as io
HERE = Path(__file__).resolve().parent
PREV = ROOT/'CLI작업장/Preview/15-1'; PREV.mkdir(parents=True, exist_ok=True)
TDIR = ROOT/'review/claude/나무분류/나무'
CSVR = {r['번호']: r for r in csv.DictReader(open(ROOT/'review/claude/나무분류/나무분류.csv', encoding='utf-8-sig'))}
INST = json.load(open(HERE/'설치상자.json', encoding='utf-8'))
RD = np.load(ROOT/'CLI작업장/Editing/15-0/길/길칸.npz'); RX0, RZ0 = [int(v) for v in RD['origin']]; ROADG = RD['ROAD']

# ---------------- 지역 설정 ----------------
# box = (x0, z0, w, h) 시안 창. fam = 잎 종류 → 계열 바꿈(지역 규칙). shapes = 쓸 모양. special = 색유리 나무 허용
SITES = {
    '엘프숲': dict(box=(712, 2800, 128, 128), mode='clear', title='엘프 숲(마을 서쪽 가장자리, 지금 비어 있음)', special=True, shapes=None,
                 base='elf', keep_giant=True, fam={'dark_oak': 'darkmix'}, dflt=(5.0, {'중': .3, '대': .45, '거대': .2, '초대형': .05})),
    '황혼숲': dict(box=(2136, 890, 128, 128), mode='replace', title='황혼의 숲(분화구 북서 둘레)', fam={'spruce': 'oakmix', 'dark_oak': 'darkmix'}),
    '가운데들': dict(box=(2776, 1696, 128, 128), mode='replace', title='가운데 들(분화구 바닥 숲)', fam={'spruce': 'oakmix', 'dark_oak': 'darkmix'}),
    '툰드라': dict(box=(4146, 572, 128, 128), mode='replace', title='북부 툰드라(가문비)', fam={'oak': 'spruce', 'none': 'spruce'}),
    '로비둘레': dict(box=(3082, 3338, 128, 128), mode='replace', title='로비 둘레(로비 고원 남쪽)'),
    '쌍둥이늪': dict(box=(2068, 4478, 128, 128), mode='clear', title='쌍둥이산·늪(늪 동쪽 물가, 레아 상자 밖)', base='swamp', dflt=(3.0, {'소': .3, '중': .55, '대': .15})),
    '화산둘레': dict(box=(968, 1884, 128, 128), mode='replace', title='화산 둘레(남쪽 기슭 고사목)', fam={'oak': 'dead'}, dead_replace=True),
    '사막오아시스': dict(box=(5106, 3008, 128, 128), mode='replace', title='사막 오아시스(호수 야자)', ignore_bld=['b030'], shapes=None),
    '아칼라': dict(box=(3660, 4400, 128, 128), mode='clear', title='바다 섬 아칼라(지금 나무 없음)', base='tropic', dflt=(2.5, {'소': .2, '중': .55, '대': .25})),
    '버려진섬': dict(box=(3176, 4492, 128, 128), mode='replace', title='바다 섬(버려진 섬)', dead_replace=True),
    # 빈터
    '빈터_샘': dict(box=(2434, 1346, 128, 128), mode='clear', title='가운데 들 꽃봉오리 샘(2498,1410) 둘레', base='twilight', band=12, clear_r=22, fam={'spruce': 'oakmix', 'dark_oak': 'darkmix'}),
    '빈터_뼈발': dict(box=(2626, 1816, 128, 128), mode='clear', title='거인 뼈 북쪽 발(2690,1880) 둘레', base='twilight', band=12, clear_r=10, fam={'spruce': 'oakmix', 'dark_oak': 'darkmix'}),
    '빈터_툰드라성': dict(box=(4362, 534, 128, 128), mode='clear', title='옛 툰드라 성 자리(4426,598)', base='spruce', fam={'oak': 'spruce'}, dflt=(6.0, {'중': .4, '대': .45, '거대': .15})),
    '빈터_평야성터': dict(box=(3166, 2260, 128, 128), mode='clear', title='옛 평야 성터(3230,2324)', base='oak', dflt=(2.5, {'소': .2, '중': .5, '대': .3})),
    '빈터_D1둑': dict(box=(3924, 2716, 192, 64), mode='clear', title='D1 다리 북쪽 둑 잔디 띠(z2754–2758)', base='oak', dflt=(3.0, {'소': .35, '중': .55, '대': .1}),
                   strip=[(3930, 2750, 3968, 2762), (4068, 2750, 4110, 2762)]),
}
CLS = [('소', 0, 8), ('중', 9, 15), ('대', 16, 25), ('거대', 26, 40), ('초대형', 41, 999)]
CORDER = [c[0] for c in CLS]
def cls_of(h): return next(c for c, a, b in CLS if a <= h <= b)
FAM_DEFAULT = {'oak': 'oak', 'azalea': 'oak', 'flowering_azalea': 'oak', 'birch': 'oak', 'dark_oak': 'dark', 'spruce': 'spruce',
               'jungle': 'jungle', 'mangrove': 'jungle', 'acacia': 'jungle', 'cherry': 'oak', 'pale_oak': 'oak', 'none': 'dead'}
FAMNAME = {'oak': '참나무 잎', 'dark': '짙은참나무 잎', 'spruce': '가문비 잎', 'jungle': '정글 잎', 'dead': '고사목'}

# ---------------- 도감 나무 ----------------
def pkey(s):
    m = re.match(r'([^\[]+)(?:\[(.*)\])?$', s); name = m.group(1); props = {}
    if m.group(2):
        for kv in m.group(2).split(','): k, v = kv.split('='); props[k] = v
    return io.REG.get(name, **props)
LIB = {}
DIRS = ['north', 'east', 'south', 'west']
ROTC = {}
def rot_id(i, r):
    """블록 상태를 시계 방향 90°×r 돌림(축·방향·연결 속성)."""
    if r == 0: return i
    k = (i, r)
    if k in ROTC: return ROTC[k]
    nm = io.REG.keys[i].split('[')[0]; pr = dict(io.REG.props[i])
    np_ = dict(pr)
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
def load_lib():
    for f in sorted(TDIR.glob('t*.npz')):
        t = f.stem; r = CSVR.get(t)
        if r is None or r['계열'].startswith('자작'): continue
        d = np.load(f, allow_pickle=True); pal = [str(s) for s in d['pal']]
        if any('birch' in s for s in pal): continue
        v = d['v'][75:]   # Y11 위
        ids = np.array([pkey(s) for s in pal]); air = np.array([s.split('[')[0].endswith(':air') for s in pal])
        y, z, x = np.nonzero(~air[v])
        if len(y) == 0: continue
        b = ids[v[y, z, x]]
        base = y == y.min(); nm = [pal[v[a, c, e]] for a, c, e in zip(y[base], z[base], x[base])]
        cz, cx = z[base].mean(), x[base].mean()
        LIB[t] = dict(y=y.astype(np.int32), z=(z-round(cz)).astype(np.int32), x=(x-round(cx)).astype(np.int32), b=b,
                      h=int(y.max()+1), w=int(max(x.max()-x.min(), z.max()-z.min())+1), fam=famof(r), shape=r['모양'],
                      special=bool(r['특수블록'] or r['장식']) or r['계열'].startswith(('분홍', '색')), cls=cls_of(int(y.max()+1)))
def famof(r):
    g = r['계열']
    if g.startswith('참나무'): return 'oak'
    if g.startswith('침엽수'): return 'spruce'
    if g.startswith('정글'): return 'jungle'
    if g.startswith('짙은'): return 'dark' if r['잎종류'] == '짙은참나무' else 'acacia'
    if g.startswith('고사목'): return 'dead'
    return 'other'

# ---------------- 블록 분류 ----------------
SOFTN = {'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'bush', 'firefly_bush', 'leaf_litter', 'sweet_berry_bush', 'snow',
         'dandelion', 'poppy', 'blue_orchid', 'allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'sunflower', 'lilac',
         'rose_bush', 'peony', 'torchflower', 'pitcher_plant', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'pale_moss_carpet', 'pink_petals',
         'wildflowers', 'short_dry_grass', 'tall_dry_grass', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'sugar_cane', 'lily_pad', 'cactus_flower',
         'open_eyeblossom', 'closed_eyeblossom', 'glow_lichen', 'hanging_roots', 'pale_hanging_moss', 'spore_blossom', 'big_dripleaf', 'big_dripleaf_stem', 'small_dripleaf'}
def luts():
    N = io.REG.names
    A = np.array([n in ('air', 'cave_air', 'void_air') for n in N])
    LOG = np.array([(n.endswith(('_log', '_wood')) and 'stripped' not in n) or n in ('mangrove_roots', 'muddy_mangrove_roots') for n in N])
    LF = np.array([n.endswith('_leaves') for n in N])
    EX = np.array([n in ('vine', 'cocoa', 'bee_nest') for n in N])
    SOFT = np.array([n in SOFTN or n.endswith(('_tulip', '_sapling')) for n in N])
    WAT = np.array([n in ('water', 'bubble_column') for n in N])
    G = ~(A | LOG | LF | EX | SOFT | WAT)
    return dict(A=A, LOG=LOG, LF=LF, EX=EX, SOFT=SOFT, WAT=WAT, G=G)
def leafkind(n):
    n = n.replace('_leaves', '')
    return n
# ---------------- 색 ----------------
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

# ---------------- 그림 ----------------
def top_img(V, invis, sc=4):
    col = palette(); s = ~invis[V]
    t = V.shape[0]-1-np.argmax(s[::-1], 0); t[~s.any(0)] = 0
    ids = np.take_along_axis(V, t[None], 0)[0]
    c = col[ids]
    gx = np.gradient(t.astype(np.float32), axis=1); gz = np.gradient(t.astype(np.float32), axis=0)
    sh = np.clip(1+(-gx-gz)*0.07, 0.55, 1.3)
    im = Image.fromarray(np.clip(c*sh[..., None], 0, 255).astype(np.uint8))
    return im.resize((im.width*sc, im.height*sc), Image.NEAREST)
def _tmpl(s=2):
    T = []
    for py in range(0, 8*s//2*1):
        pass
    S = 4*s//2  # 반폭(픽셀) = 2*s
    out = []
    for py in range(0, 4*S//1):
        for px in range(-S, S):
            X, Y = px+0.5, py+0.5
            if abs(X)/S+abs(Y-S/2)/(S/2) <= 1: out.append((px, py, 1.0))
            elif X < 0 and (S/2+(X+S)/2) <= Y < (S/2+(X+S)/2)+S: out.append((px, py, 0.82))
            elif X >= 0 and (S-X/2) <= Y < (S-X/2)+S: out.append((px, py, 0.64))
    return out
TM = _tmpl(2)
def iso_img(V, invis, s=2):
    """남동쪽 위에서 본 45° 등각 그림. V[y, z, x]."""
    col = palette(); S = 2*s
    vis = ~invis[V]
    op = np.ones_like(vis); op[:-1] = ~vis[1:]
    ox = np.ones_like(vis); ox[:, :, :-1] = ~vis[:, :, 1:]
    oz = np.ones_like(vis); oz[:, :-1, :] = ~vis[:, 1:, :]
    ex = vis & (op | ox | oz)
    y, z, x = np.nonzero(ex); ids = V[y, z, x]
    Hy, Z, X = V.shape
    PX = (x-z)*S; PY = (x+z)*(S//2)-y*S
    PX = PX-PX.min()+S if len(PX) else PX; PY = PY-PY.min() if len(PY) else PY
    Wd = int(PX.max())+2*S+2; Ht = int(PY.max())+2*S+2
    img = np.zeros((Ht*Wd, 3), np.float32); img[:] = (236, 240, 245)
    dep = (x+y+z).astype(np.int64)
    order = np.argsort(dep, kind='stable'); PX, PY, ids = PX[order], PY[order], ids[order]
    c = col[ids]
    for (dx, dy, f) in TM:
        idx = (PY+dy)*Wd+(PX+dx)
        img[idx] = c*f
    return Image.fromarray(np.clip(img.reshape(Ht, Wd, 3), 0, 255).astype(np.uint8))

FT = None
def font(sz):
    try: return ImageFont.truetype('malgun.ttf', sz)
    except Exception: return ImageFont.load_default()

# ---------------- 나무 재기 ----------------
def measure(V, K, X0, Z0, B3):
    LG = K['LOG'][V]; LF = K['LF'][V]
    ys = np.nonzero((LG | LF).any((1, 2)))[0]
    if len(ys) == 0: return [], np.zeros_like(LG), LG, LF
    ya, yb = max(ys.min()-1, 0), ys.max()+2
    lab, n = nd.label(LG[ya:yb], structure=np.ones((3, 3, 3)))
    if n == 0: return [], np.zeros_like(LG), LG, LF
    dist, ind = nd.distance_transform_edt(lab == 0, return_indices=True)
    own = lab[ind[0], ind[1], ind[2]]; own[dist > 10] = 0
    LFs = LF[ya:yb]; lown = np.where(LFs, own, 0)
    trees = []
    G = K['G']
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
        if nl < 8 and (h < 4 or len(yy) < 4): continue   # 나무가 아닌 원목 조각
        lk = 'none'
        if nl:
            bb_ = V[wy+ya, wz, wx]; lk = leafkind(io.REG.names[np.bincount(bb_).argmax()])
        trunk = io.REG.names[np.bincount(V[yy, zz, xx]).argmax()]
        trees.append(dict(id=i+1, x=bx+X0, z=bz+Z0, lx=bx, lz=bz, base=int(base-64), h=h, w=w, cls=cls_of(h), leaf=lk, trunk=trunk,
                          logs=int(len(yy)), leaves=nl, prot=prot, ground=io.REG.names[below]))
    OWN = np.zeros(LG.shape, np.int32); OWN[ya:yb] = np.where(LG[ya:yb], lab, lown)
    # 줄기 없는 잎(10칸 안에 줄기 없음)
    orphan = np.zeros(LG.shape, bool); orphan[ya:yb] = LFs & (dist > 10)
    return trees, OWN, LG, orphan

# ---------------- 본체 ----------------
def run(name):
    S = SITES[name]; x0, z0, w, h = S['box']; mode = S['mode']
    M = 40 if mode == 'replace' else 96
    rx0, rz0, rx1, rz1 = x0-M, z0-M, x0+w+M-1, z0+h+M-1
    V0, (X0, Z0) = L.read_box(rx0, rz0, rx1, rz1)
    K = luts()
    HY, HZ, HX = V0.shape
    # 설치 상자
    B3 = np.zeros(V0.shape, bool); B2 = np.zeros((HZ, HX), bool); blds = []
    for b in INST:
        bx1, bz1, bx2, bz2, by1, by2 = b['box']
        if bx2 < X0 or bx1 >= X0+HX or bz2 < Z0 or bz1 >= Z0+HZ: continue
        if b['n'] in S.get('ignore_bld', []): blds.append(b['label']+'(상자 안 나무도 시안에서 바꿈)'); continue
        a, c = max(bx1-X0, 0), min(bx2-X0+1, HX); d, e = max(bz1-Z0, 0), min(bz2-Z0+1, HZ)
        B3[max(by1+64, 0):by2+65, d:e, a:c] = True; B2[d:e, a:c] = True; blds.append(b['label'])
    trees, OWN, LG, orphan = measure(V0, K, X0, Z0, B3)
    for t in trees:
        if S.get('keep_giant'):
            if t['h'] > 40 or t['leaves'] > 3000: t['prot'] = True
    for t in trees:   # 잎 없는 원목(쓰러진 통나무·그루터기·고사목 장식)은 고사목 지역 말고는 그대로 둠
        if t['leaves'] < 8 and not S.get('dead_replace'): t['prot'] = True
    wx0, wz0 = x0-X0, z0-Z0
    inwin = lambda t: wx0 <= t['lx'] < wx0+w and wz0 <= t['lz'] < wz0+h
    # 길
    ROAD = np.zeros((HZ, HX), bool)
    ga, gb = max(X0, RX0), min(X0+HX, RX0+ROADG.shape[1]); gc, gd = max(Z0, RZ0), min(Z0+HZ, RZ0+ROADG.shape[0])
    if ga < gb and gc < gd: ROAD[gc-Z0:gd-Z0, ga-X0:gb-X0] = ROADG[gc-RZ0:gd-RZ0, ga-RX0:gb-RX0]
    # 걷기
    V = V0.copy()
    rem = np.zeros(V.shape, bool)
    for t in trees:
        if t['prot']: continue
        rem |= OWN == t['id']
    # 줄기 없는 잎: 잎·줄기 덩어리째 보고, 걷는 나무만 든 덩어리 또는 줄기가 하나도 없는 작은 덩어리(<300칸)만 걷음
    if orphan.any():
        TL = K['LOG'][V0] | K['LF'][V0]
        clab, cn = nd.label(TL, structure=np.ones((3, 3, 3)))
        keepc = np.zeros(cn+1, bool); hasrem = np.zeros(cn+1, bool); haslog = np.zeros(cn+1, bool)
        protm = np.zeros(V0.shape, bool)
        for t in trees:
            if t['prot']: protm |= OWN == t['id']
        keepc[np.unique(clab[protm | B3])] = True
        hasrem[np.unique(clab[rem])] = True; haslog[np.unique(clab[LG])] = True
        csz = np.bincount(clab.ravel(), minlength=cn+1)
        okc = (hasrem & ~keepc) | (~haslog & (csz < 300) & ~keepc); okc[0] = False
        rem |= orphan & okc[clab] & ~B3
    if rem.any():   # 나무에 붙은 울타리 가지(옛 나무 장식)도 같이 걷음
        FEN = np.array([n.endswith('_fence') for n in io.REG.names])[V] & ~B3
        if FEN.any():
            fl, fn = nd.label(FEN | rem, structure=np.ones((3, 3, 3)))
            hit = np.zeros(fn+1, bool); hit[np.unique(fl[rem])] = True; hit[0] = False
            rem |= FEN & hit[fl]
        dil = nd.binary_dilation(rem, iterations=2)
        rem |= dil & K['EX'][V] & ~B3
    V[rem] = io.AIR
    # 땅 높이(걷은 뒤)
    G = K['G'][V]
    Hg = HY-1-np.argmax(G[::-1], 0); Hg[~G.any(0)] = 0
    pathtop = np.take_along_axis(V, Hg[None], 0)[0]
    ROAD |= np.isin(pathtop, [i for i, n in enumerate(io.REG.names) if n == 'dirt_path'])
    # 줄기 박힌 구멍 메우기
    remcol = rem.any(0)
    Hm = nd.median_filter(Hg, 5)
    holes = remcol & (Hm > Hg) & ~B2
    if holes.any():
        topb = np.take_along_axis(V, Hm[None], 0)[0]
        dirt = io.REG.get('dirt'); gb_ = io.REG.get('grass_block', snowy='false')
        for zz, xx in zip(*np.nonzero(holes)):
            for yy in range(Hg[zz, xx]+1, Hm[zz, xx]+1):
                if K['A'][V[yy, zz, xx]] if yy < HY else False: V[yy, zz, xx] = dirt
            V[Hm[zz, xx], zz, xx] = gb_ if not K['G'][topb[zz, xx]] else topb[zz, xx]
        K = luts(); G = K['G'][V]; Hg = HY-1-np.argmax(G[::-1], 0); Hg[~G.any(0)] = 0
    Vclear = V.copy()
    # 사람이 놓은 것(뼈·돌길·폐허 등): 맨 위 땅 블록이 자연 재질이 아니면 '지은 칸'
    NAT = ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'rooted_dirt', 'mycelium', 'moss_block', 'pale_moss_block', 'mud', 'muddy_mangrove_roots', 'clay',
           'gravel', 'sand', 'red_sand', 'sandstone', 'red_sandstone', 'stone', 'deepslate', 'andesite', 'granite', 'diorite', 'tuff', 'calcite',
           'snow_block', 'powder_snow', 'ice', 'packed_ice', 'blue_ice', 'basalt', 'smooth_basalt', 'blackstone', 'magma_block', 'obsidian',
           'dripstone_block', 'suspicious_sand', 'suspicious_gravel', 'dirt_path', 'farmland', 'cobblestone', 'mossy_cobblestone', 'lava', 'water', 'netherrack')
    natl = np.array([n in NAT or n.endswith('terracotta') or n.endswith('_ore') for n in io.REG.names])
    gtop = np.take_along_axis(V, Hg[None], 0)[0]
    BUILT = ~natl[gtop] & (Hg > 0)
    S['_built'] = int(BUILT[wz0:wz0+h, wx0:wx0+w].sum())
    B2 = B2 | BUILT
    topid = np.take_along_axis(V, (Hg+1)[None].clip(0, HY-1), 0)[0]
    water = K['WAT'][topid]
    # 계획 목록
    rnd = random.Random(hash(name) & 0xffff)
    fammap = dict(FAM_DEFAULT); fammap.update(S.get('fam', {}))
    plan = []   # (lx, lz, fam, cls, 목표높이)
    ref = []
    for t in trees:   # 지금 나무는 어느 모드든 같은 줄기 자리에 같은 크기로 바꿈
        if t['prot']: continue
        plan.append([t['lx'], t['lz'], fammap.get(t['leaf'], 'oak'), t['cls'], t['h'], t])
    ref = [t for t in trees if inwin(t)]
    if mode == 'clear':
        ring = [t for t in trees if not inwin(t) and not t['prot']]
        ref = ring
        # 둘레 띠 땅 넓이(물·건물 뺌)
        land = ~water & ~B2; ringm = np.ones((HZ, HX), bool); ringm[wz0:wz0+h, wx0:wx0+w] = False
        area = (land & ringm).sum()
        dens = len(ring)/max(area, 1)*1000
        if 'dflt' in S and len(ring) < 10:
            dens, dist_ = S['dflt']; src = '기본값(둘레 나무 10그루 미만)'
        else:
            cc = collections.Counter(t['cls'] for t in ring); dist_ = {k: v/len(ring) for k, v in cc.items()}; src = f'둘레 띠 {len(ring)}그루 실측'
        S['_ref'] = dict(밀도=round(dens, 2), 분포={k: round(v, 2) for k, v in dist_.items()}, 근거=src)
        base = S['base']
        def pickfam():
            if base == 'twilight': return rnd.choice(['oakmix', 'oakmix', 'darkmix'])
            if base == 'swamp': return rnd.choice(['oak', 'oak', 'oak', 'jungle'])
            if base == 'elf': return rnd.choice(['oak', 'oak', 'darkmix'])
            if base == 'tropic': return rnd.choice(['jungle', 'jungle', 'oak'])
            return base
        # 자리 후보: 땅, 길 4칸 밖, 비탈 완만
        dR = nd.distance_transform_edt(~ROAD) if ROAD.any() else np.full((HZ, HX), 99.)
        dB = nd.distance_transform_edt(~B2) if B2.any() else np.full((HZ, HX), 99.)
        slope = nd.maximum_filter(Hg, 3)-nd.minimum_filter(Hg, 3)
        ok = ~water & (dR >= 4) & (slope <= 3) & (Hg > 0)
        ramp = np.clip((dB-5)/20, 0, 1)
        if 'band' in S:   # 빈터 가장자리 다듬기: 지금 수관에서 band칸 안쪽 띠만, 지은 것에서 clear_r칸은 비움
            can = K['LF'][V0].any(0)
            dcan = nd.distance_transform_edt(~can)
            ok &= (dcan <= S['band'])
            ramp = np.clip((dB-S['clear_r'])/10, 0, 1)*np.clip(1.2-dcan/S['band'], 0, 1)
        if 'strip' in S:
            sm = np.zeros((HZ, HX), bool)
            for a, b_, c, d in S['strip']: sm[b_-Z0:d-Z0+1, a-X0:c-X0+1] = True
            ok &= sm; ramp = np.ones_like(ramp)
        win = np.zeros((HZ, HX), bool); win[wz0:wz0+h, wx0:wx0+w] = True
        ok &= win
        # 빈터 밖 기존 나무가 있는 칸은 빼기: 남은 나무와 5칸 안이면 안 됨
        keep = np.zeros((HZ, HX), bool)
        for t in trees: keep[t['lz'], t['lx']] = True
        if keep.any(): ok &= nd.distance_transform_edt(~keep) >= 7
        target = dens/1000*(ok*ramp).sum() if not 'strip' in S else dens/1000*ok.sum()*3
        S['_ref']['더심을_목표'] = round(float(target), 1)
        cz, cx = np.nonzero(ok); order = list(range(len(cz))); rnd.shuffle(order)
        pts = []
        for k in order:
            if len(pts) >= target*1.0: break
            zz, xx = cz[k], cx[k]
            if rnd.random() > ramp[zz, xx]: continue
            cls = rnd.choices(list(dist_), weights=list(dist_.values()))[0]
            mind = {'소': 4, '중': 6, '대': 8, '거대': 11, '초대형': 15}[cls]
            if any((zz-a)**2+(xx-b_)**2 < mind**2 for a, b_ in pts): continue
            pts.append((zz, xx)); plan.append([int(xx), int(zz), pickfam(), cls, None, 'fill'])
    # 도감 나무 고르기
    shapes = S.get('shapes', {'둥근형', '우산형(넓게 퍼짐)', '원뿔형', '잎 없음(고사목)', '앙상함(가지 위주)'})
    use = collections.Counter()
    def pool(fam, cls):
        fams = {'oakmix': ['oak'], 'darkmix': ['dark', 'oak'] if rnd.random() < 0.6 else ['oak']}.get(fam, [fam])
        for f_ in fams:
            out = []
            ci = CORDER.index(cls)
            for step in (0, -1, 1, -2, 2):
                if not (0 <= ci+step < len(CORDER)): continue
                c_ = CORDER[ci+step]
                out = [t for t, d in LIB.items() if d['fam'] == f_ and d['cls'] == c_ and (shapes is None or d['shape'] in shapes)
                       and (f_ != 'spruce' or shapes is None or d['shape'] == '원뿔형')
                       and (S.get('special') or not d['special'])]
                if out: return out
        return []
    placed = []; occ = np.zeros(V.shape, bool); skipped = []
    Bd = nd.binary_dilation(B2, iterations=3) if B2.any() else B2
    Vn = V.copy()
    CORD = {c: i for i, c in enumerate(CORDER)}
    plan.sort(key=lambda p: -CORD[p[3]])
    for p in plan:
        lx, lz, fam, cls, th, src = p
        cands = pool(fam, cls)
        if not cands: skipped.append((lx+X0, lz+Z0, '후보 없음')); continue
        if th is not None: cands.sort(key=lambda t: (abs(LIB[t]['h']-th), use[t]))
        else: rnd.shuffle(cands); cands.sort(key=lambda t: use[t])
        cands = cands[:6]; rnd.shuffle(cands); cands.sort(key=lambda t: use[t] // 2)
        done = False
        for t in cands:
            d = LIB[t]; rr = rnd.randrange(4); vx, vz, vb = variant(t, rr)
            for dx, dz in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 1), (-2, -1), (1, -2), (-1, 2), (3, 0), (-3, 0), (0, 3), (0, -3)]:
                ax, az = lx+dx, lz+dz
                if not (0 <= ax < HX and 0 <= az < HZ): continue
                gy = Hg[az, ax]
                if gy <= 0: continue
                if water[az, ax] and fam not in ('jungle',): continue
                X = vx+ax; Z = vz+az; Y = d['y']+gy+1
                ins = (X >= 0) & (X < HX) & (Z >= 0) & (Z < HZ) & (Y < HY)
                Xi, Zi, Yi, Bi = X[ins], Z[ins], Y[ins], vb[ins]
                if Bd[Zi, Xi].any(): continue
                low = ROAD[Zi, Xi] & (Yi < Hg[Zi, Xi]+6)
                if low.any(): continue
                islog = K['LOG'][Bi]
                if (occ[Yi, Zi, Xi] & islog).any(): continue
                # 놓기
                cur = Vn[Yi, Zi, Xi]
                free = K['A'][cur] | K['SOFT'][cur] | K['EX'][cur] | (K['WAT'][cur] & K['LOG'][Bi]) | (K['LF'][cur] & K['LOG'][Bi])
                Vn[Yi[free], Zi[free], Xi[free]] = Bi[free]; occ[Yi[free], Zi[free], Xi[free]] = True
                # 줄기 아래 메우기
                bl = (d['y'][ins] == 0) & K['LOG'][Bi]
                for xx, zz, bb in zip(Xi[bl], Zi[bl], Bi[bl]):
                    yy = gy
                    while yy > 0 and not K['G'][Vn[yy, zz, xx]] and gy-yy < 6:
                        Vn[yy, zz, xx] = bb; yy -= 1
                use[t] += 1
                placed.append(dict(x=int(ax+X0), z=int(az+Z0), y=int(gy+1-64), t=t, rot=rr*90, fam=fam, cls=cls, src_h=th, new=(src == 'fill'), h=d['h'], w=d['w'], inwin=bool(wx0 <= ax < wx0+w and wz0 <= az < wz0+h)))
                done = True; break
            if done: break
        if not done: skipped.append((lx+X0, lz+Z0, '길·건물·겹침'))
    K = luts()
    # 창 자르기
    sw = (slice(None), slice(wz0, wz0+h), slice(wx0, wx0+w))
    W0, W1, Wc = V0[sw], Vn[sw], Vclear[sw]
    changed = int((W0 != W1).sum()); removed = int(((W0 != W1) & K['A'][W1]).sum()); added = int(((W0 != W1) & ~K['A'][W1]).sum())
    birch = [i for i, n in enumerate(io.REG.names) if 'birch' in n]
    birch_after = int(np.isin(W1, birch).sum()); birch_before = int(np.isin(W0, birch).sum())
    # 통계
    win_trees = [t for t in trees if inwin(t) and (t['leaves'] >= 8 or S.get('dead_replace'))]
    decor = len([t for t in trees if inwin(t)])-len(win_trees)
    def dist_of(ts, key='cls'):
        c = collections.Counter(t[key] for t in ts); return {k: c.get(k, 0) for k in CORDER if c.get(k, 0)}
    pw = [p for p in placed if p['inwin']]
    stat = dict(지역=name, 이름=S['title'], 창=[x0, z0, x0+w-1, z0+h-1], 모드=mode, 창넓이=w*h,
                지금=dict(그루=len(win_trees), 보호=sum(t['prot'] for t in win_trees), 밀도_그루per1000칸=round(len(win_trees)/(w*h)*1000, 2),
                         크기=dist_of(win_trees), 잎=dict(collections.Counter(t['leaf'] for t in win_trees)), 줄기=dict(collections.Counter(t['trunk'] for t in win_trees)),
                         높이_중앙=float(np.median([t['h'] for t in win_trees])) if win_trees else None, 높이_최대=max([t['h'] for t in win_trees], default=None),
                         수관폭_중앙=float(np.median([t['w'] for t in win_trees])) if win_trees else None, 줄기없는잎칸=int(orphan[sw].sum()), 잎없는원목_그대로=decor),
                후=dict(그루=len(pw), 그중_새로더심음=sum(p['new'] for p in pw), 밀도_그루per1000칸=round(len(pw)/(w*h)*1000, 2), 크기=dist_of([dict(cls=LIB[p['t']]['cls']) for p in pw]),
                       번호=dict(collections.Counter(p['t'] for p in pw).most_common()), 계열=dict(collections.Counter(p['fam'] for p in pw))),
                바뀔칸=dict(창안_합=changed, 걷음=removed, 놓음=added), 자작칸=dict(전=birch_before, 후=birch_after),
                건드리지않은건물=sorted(set(blds)), 지은칸_창안=S.get('_built'), 못놓음=len([s for s in skipped if wx0 <= s[0]-X0 < wx0+w and wz0 <= s[1]-Z0 < wz0+h]),
                못놓음_자리=[s for s in skipped][:20])
    if '_ref' in S: stat['둘레기준'] = S['_ref']
    tot = len(pw)
    stat['배정'] = [dict(번호=t, 그루=c, 비율=round(c/tot, 3), 계열=CSVR[t]['계열'], 크기=CSVR[t]['크기'], 모양=CSVR[t]['모양'], 높이=LIB[t]['h'], 수관폭=LIB[t]['w'])
                  for t, c in collections.Counter(p['t'] for p in pw).most_common()]
    stat['자리_형식'] = '[x, z, 번호, 밑동Y, 돌림(도, 시계)]'
    stat['자리'] = [[p['x'], p['z'], p['t'], p['y'], p['rot']] for p in placed if p['inwin']]
    stat['자리_창밖여유'] = len(placed)-len(pw)
    json.dump(stat, open(HERE/f'배정_{name}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # 그림
    ys = np.nonzero((~(K['A'][W0]) | ~(K['A'][W1])).any((1, 2)))[0]
    gmin = int(np.percentile(Hg[wz0:wz0+h, wx0:wx0+w], 2))
    ya, yb = max(gmin-6, 0), ys.max()+2
    inv = K['A'] | K['SOFT']; inv = inv & ~np.array([n == 'snow' for n in io.REG.names])
    lab0 = '지금 모습' if mode == 'replace' else '지금(걷은 빈터)'
    t0, t1 = top_img(W0, inv), top_img(W1, inv)
    i0, i1 = iso_img(W0[ya:yb], inv), iso_img(W1[ya:yb], inv)
    # 자리 표시(위 그림 위 번호 점)
    PADX = 20; colw = max(t0.width, i0.width)
    Wc_ = 2*colw+3*PADX; Hc = 70+t0.height+40+max(i0.height, i1.height)+40+230
    C = Image.new('RGB', (Wc_, Hc), (250, 250, 248)); D = ImageDraw.Draw(C)
    D.text((PADX, 12), f"15-1 나무 시안 · {S['title']} · 창 x{x0}–{x0+w-1}, z{z0}–{z0+h-1}", fill=(0, 0, 0), font=font(26))
    for k, (a, b_, lb) in enumerate([(t0, i0, lab0), (t1, i1, '도감 나무로 바꾼 모습(시안)')]):
        ox = PADX+k*(colw+PADX)
        D.text((ox, 50), lb+' — 위에서', fill=(40, 40, 40), font=font(20))
        C.paste(a, (ox+(colw-a.width)//2, 76))
        D.text((ox, 76+t0.height+8), lb+' — 남동쪽 위 45°', fill=(40, 40, 40), font=font(20))
        C.paste(b_, (ox+(colw-b_.width)//2, 76+t0.height+36))
    y_ = Hc-224; st = stat
    lines = [f"지금: {st['지금']['그루']}그루 · {st['지금']['밀도_그루per1000칸']}그루/1000칸 · 크기 {st['지금']['크기']} · 잎 {st['지금']['잎']}",
 f"시안: {st['후']['그루']}그루(그중 빈 땅에 새로 {st['후']['그중_새로더심음']}) · {st['후']['밀도_그루per1000칸']}그루/1000칸 · 크기 {st['후']['크기']}",
             "쓴 번호: "+', '.join(f"{t}×{c}" for t, c in list(st['후']['번호'].items())[:18])+(' …' if len(st['후']['번호']) > 18 else ''),
             f"바뀔 칸(창 안): {changed:,} (걷음 {removed:,} · 놓음 {added:,}) · 자작 칸 전 {birch_before} → 후 {birch_after}",
             "※ 참나무·짙은참나무·정글·아카시아·맹그로브 잎은 게임에서 바이옴 색을 받는다. 이 그림의 잎 색은 바이옴 색이 아님(고정색).",
             "   가문비 잎은 고정색. 지형·건물은 블록 평균색. 건물 상자 안 나무는 건드리지 않음."]
    if '_ref' in S: lines.insert(2, f"빈터 기준: {S['_ref']['근거']} · 밀도 {S['_ref']['밀도']} · 크기 비율 {S['_ref']['분포']}")
    if name in ('황혼숲', '가운데들', '빈터_샘', '빈터_뼈발'): lines.append("   황혼: 단풍 바이옴(잎 색 노랑·주황·빨강) 칠은 별도 단계. 여기 잎 초록은 바이옴 칠 전 색")
    for ln in lines:
        D.text((PADX, y_), ln, fill=(20, 20, 20), font=font(17)); y_ += 26
    C.save(PREV/f'나무시안_{name}.png')
    print(name, json.dumps({k: stat[k] for k in ('지금', '후', '바뀔칸', '자작칸', '못놓음')}, ensure_ascii=False), flush=True)

if __name__ == '__main__':
    load_lib()
    for t in LIB:
        LIB[t]['var'] = {r: variant(t, r) for r in (1, 2, 3)}
    print('도감 나무', len(LIB), flush=True)
    for nm in sys.argv[1:]: run(nm)
