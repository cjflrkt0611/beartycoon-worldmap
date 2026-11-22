"""09-2b 엘프 협곡: 사용자가 건축배치 세계에 돌·모래로 그린 협곡 뼈대(11/22)를 읽어 대략적인 협곡 지형을 세운다.
뼈대 읽기(정리 전 백업과 비교해 새로 생긴 stone·sand):
 - 능선 = 가장 큰 덩어리(북쪽 넓은 판 + 고목을 감싼 공중 선). 칸마다 꼭대기 높이 = 능선 높이
 - 발치 = 땅 높이(꼭대기 Y<100)의 작은 공 덩어리들. 능선보다 고목 쪽이면 안쪽 발치, 아니면 바깥 발치
지형: 칸마다 가장 가까운 능선 칸까지 거리 d, 그 능선 칸에서 같은 쪽 발치까지 거리 w
  높이 = 땅 + (능선 - 땅) × (1 - s(d/w)),  안쪽(협곡 쪽) s=t^2.4 (발치에서 급한 절벽), 바깥 s=t^1.4
  발치 표시가 없는 쪽은 w = 0.6×(능선-땅), 뼈대가 땅까지 꽉 찬 열(절벽 표시) 옆은 w = 8
  거리·폭·높이에 낮은 주파수 잡음(고리·나란한 띠가 안 생기게)
재질: 경사 1 미만 = 잔디+흙 3, 그 밖 = 돌(안산암·응회암 무리 섞음). 뼈대 칸 중 새 지형 밖에 남는 것은 원래 블록(나무·풀이던 칸은 공기)으로.
지키는 것: 엘프 고목 원목(Editing/09-2/elder_wood.npy)·그 둘레 잎은 덮지 않음, 물 있는 열은 건드리지 않음
실행: python -I Source/09-2b_엘프협곡.py [plan|write]   → Preview/09-2b/, QA/09-2b/"""
import sys, os, json, collections, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io
AR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region'))
BR = WS/'백업/09-2/건축배치_정리전/overworld/region'
QA = WS/'QA/09-2b'; QA.mkdir(parents=True, exist_ok=True); PV = WS/'Preview/09-2b'; PV.mkdir(parents=True, exist_ok=True)
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
X0, Z0, SX, SZ = 512, 2304, 1024, 1104          # 작업 창(청크 정렬) x 512–1535, z 2304–3407
O = (1015, 2850)                                 # 고목 가운데(분지 중심)
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
# ---------------------------------------------------------------- 읽기
def load(base):
    V = np.full((384, SZ, SX), io.AIR, np.int16); cache = {}
    for cz in range(SZ//16):
        for cx in range(SX//16):
            X, Z = X0+cx*16, Z0+cz*16; f = base/f'r.{X//512}.{Z//512}.mca'
            if f not in cache: cache[f] = f.read_bytes()
            p = io.payload(cache[f], (Z % 512//16)*32+X % 512//16)
            if p: V[:, cz*16:cz*16+16, cx*16:cx*16+16] = io.chunk_volume(io.parse(p)[1])
    return V
V = load(AR); log('지금 세계 읽음')
B = load(BR); log('정리 전 백업 읽음')
N = io.REG.names; P = io.REG.props
lut = lambda c: np.array([c(i, n) for i, n in enumerate(N)], bool)
isstone, issand = lut(lambda i, n: n == 'stone'), lut(lambda i, n: n == 'sand')
SK = (isstone[V] | issand[V]) & ~(isstone[B] | issand[B])        # 뼈대 칸
del B
log('뼈대 칸', int(SK.sum()))
ys, zs, xs = np.nonzero(SK); np.save(WS/'Editing/09-2/협곡뼈대.npy', np.stack([xs+X0, ys-64, zs+Z0], 1).astype(np.int16))
# ---------------------------------------------------------------- 땅 높이(뼈대·나무·풀 빼고)
OPENN = {'air', 'cave_air', 'void_air', 'snow', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'firefly_bush', 'leaf_litter', 'vine', 'moss_carpet',
         'sweet_berry_bush', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'sugar_cane', 'glow_lichen', 'brown_mushroom', 'red_mushroom', 'cave_vines', 'cave_vines_plant', 'fire', 'pink_petals', 'wildflowers'}
FLOWER = ('dandelion', 'poppy', 'allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'blue_orchid', 'tulip', 'sunflower', 'lilac', 'rose_bush', 'peony')
openl = lut(lambda i, n: n in OPENN or n.endswith(('_leaves', '_log', '_wood', '_mushroom_block', 'mushroom_stem')) or any(f in n for f in FLOWER))
fluid = lut(lambda i, n: n in ('water', 'lava') or P[i].get('waterlogged') == 'true')
solid = ~openl[V] & ~SK & ~fluid[V]
G = (383 - np.argmax(solid[::-1], 0)).astype(np.int32)          # y 번호(0=-64)
wet = fluid[V].any(0) & (np.argmax(fluid[V][::-1], 0) < np.argmax(solid[::-1], 0))   # 땅 위에 물
log('땅 높이 계산')
# ---------------------------------------------------------------- 뼈대 나누기
cols = SK.any(0)
top = np.where(cols, 383 - np.argmax(SK[::-1], 0), -1)
bot = np.where(cols, np.argmax(SK, 0), -1)
lab, n = nd.label(cols, np.ones((3, 3)))
sz = nd.sum(cols, lab, range(1, n+1))
main = int(np.argmax(sz)) + 1
CREST = lab == main
med = nd.median(top, lab, range(1, n+1))
FOOT = np.isin(lab, [i+1 for i in range(n) if i+1 != main and med[i] < 100+64])
other = cols & ~CREST & ~FOOT
log('능선 칸', int(CREST.sum()), '발치 칸', int(FOOT.sum()), '그 밖', int(other.sum()))
# 11/22 사용자 "두꺼운 면을 기준으로, 다 두껍게": 얇은 공중 선 부분을 북쪽 넓은 판 두께(약 90칸)만큼 넓힌다
edt_in = nd.distance_transform_edt(CREST)
thin = CREST & (nd.maximum_filter(edt_in, 31) < 8)
d_thin, (tz, tx) = nd.distance_transform_edt(~thin, return_indices=True)
GROW = 41
_e = nd.gaussian_filter(np.random.default_rng(5).standard_normal(thin.shape).astype(np.float32), 16); _e /= _e.std()
grown = (d_thin <= GROW + 7 * _e) & ~CREST            # 가장자리가 곧은 띠가 되지 않게 ±7칸 굽이
top = np.where(grown, top[tz, tx], top)
CREST = CREST | grown
holes = nd.binary_fill_holes(nd.binary_closing(CREST, np.ones((7, 7)))) & ~CREST   # 판 안 빈 웅덩이 메움(서쪽 입구는 열려 있어 분지는 안 메워짐)
top = np.where(holes, nd.maximum_filter(np.where(CREST, top, 0), 15), top); CREST |= holes
log('두껍게: 얇은 선 칸', int(thin.sum()), '→ 능선 칸', int(CREST.sum()))
# 능선 높이(따라가며 부드럽게)
Hc = np.where(CREST, top, 0).astype(np.float32)
w_ = nd.gaussian_filter(CREST.astype(np.float32), 14); Hs = nd.gaussian_filter(Hc, 14)   # 윗면을 넓게 부드럽게(판 안 작은 절벽 없이)
Hc_s = np.where(w_ > 1e-3, Hs / np.maximum(w_, 1e-3), 0)
# 절벽 표시: 뼈대가 땅까지 꽉 찬 능선 열
cnt = SK.sum(0)
fullcol = CREST & (bot <= G + 6) & (cnt >= 0.8 * (top - G))
# 발치 안/밖
zz, xx = np.mgrid[0:SZ, 0:SX]; R = np.hypot(xx + X0 - O[0], zz + Z0 - O[1])
dC, (iz, ix) = nd.distance_transform_edt(~CREST, return_indices=True)
Rc = R[iz, ix]                                      # 가장 가까운 능선 칸의 반지름
inner_side = R < Rc
FI = FOOT & inner_side; FO = FOOT & ~inner_side
dFI = nd.distance_transform_edt(~FI); dFO = nd.distance_transform_edt(~FO)
# 능선 칸마다 폭(같은 쪽 발치까지 거리), 능선 따라 부드럽게
def crest_width(dF, cap):
    w = np.where(CREST, np.clip(dF, 8, cap), 0).astype(np.float32)
    nodot = CREST & (dF > cap)
    ws = nd.gaussian_filter(np.where(CREST & ~nodot, w, 0), 10); cw = nd.gaussian_filter((CREST & ~nodot).astype(np.float32), 10)
    out = np.where(cw > 0.02, ws / np.maximum(cw, 1e-3), 0)
    return out, nodot
WI, ndI = crest_width(dFI, 110); WO, ndO = crest_width(dFO, 110)
rng = np.random.default_rng(922)
def noise(sig, amp):
    a = nd.gaussian_filter(rng.standard_normal((SZ, SX)).astype(np.float32), sig); return a / (a.std() + 1e-6) * amp
N1, N2, N3, N4 = noise(28, 1.0), noise(9, 1.0), noise(4, 1.0), noise(14, 1.0)
# ---------------------------------------------------------------- 높이장
c_iz, c_ix = iz, ix
Hcrest = Hc_s[c_iz, c_ix]
Gc = G.astype(np.float32)
rise = np.maximum(Hcrest - Gc, 0)
w_in = WI[c_iz, c_ix]; w_out = WO[c_iz, c_ix]
noI, noO = ndI[c_iz, c_ix], ndO[c_iz, c_ix]
full_near = fullcol[c_iz, c_ix]
w_def = 0.6 * rise
w = np.where(inner_side, np.where(noI | (w_in <= 0), w_def, w_in), np.where(noO | (w_out <= 0), w_def, w_out))
w = np.where(full_near, 8.0, w)
w = np.clip(0.22 * rise, 10, 28)             # 두꺼운 판처럼 모든 둘레가 가파른 절벽(발치 점은 판 안에 들어감)
# 가장 가까운 능선 칸이 바뀌는 경계에서 생기는 바큇살 줄무늬를 없애려고 폭·능선 높이를 공간에서 부드럽게
near = dC < 140
def blur(a, sg):
    m_ = near.astype(np.float32); return nd.gaussian_filter(np.where(near, a, 0).astype(np.float32), sg) / np.maximum(nd.gaussian_filter(m_, sg), 1e-3)
w = blur(w, 7); Hcrest = np.maximum(blur(Hcrest, 8), Gc); rise = np.maximum(Hcrest - Gc, 0)
w = np.maximum(w * (1 + 0.18 * N1), 5)
d = np.maximum(dC + 3.0 * N2, 0)
t = np.clip(d / w, 0, 1)
s = np.where(inner_side, t ** 2.4, t ** 1.4)
H = Gc + rise * (1 - s)
H += (1.2 * N3 + 1.8 * N4) * (1 - t) * (rise > 8)          # 꼭대기·면 거칠게
H = np.minimum(H, Hcrest + 3)
H = np.where(t >= 1, Gc, H)
dH = nd.gaussian_filter(np.maximum(H - Gc, 0), 1.5)       # 계단 모서리 다듬기
H = Gc + np.where(dH > 0.5, dH, 0)
Hn = np.round(H).astype(np.int32)
build = (Hn > G) & ~wet
log('올릴 열', int(build.sum()), '물 있어 건너뜀', int(((Hn > G) & wet).sum()), '최고 Y', int(Hn[build].max()) - 64 if build.any() else None)
# ---------------------------------------------------------------- 재질
gy, gx = np.gradient(nd.gaussian_filter(Hn.astype(np.float32), 2)); slope = np.hypot(gx, gy)
S_ = lambda n_, **p: io.REG.get(n_, **p)
STONE, AND, TUFF, DIRT, GRASS = S_('stone'), S_('andesite'), S_('tuff'), S_('dirt'), S_('grass_block', snowy='false')
M1, M2 = noise(6, 1.0), noise(10, 1.0)
EL = np.load(WS/'Editing/09-2/elder_wood.npy').astype(np.int32)
ELM = np.zeros((384, SZ, SX), bool)
k = (EL[:, 0] >= X0) & (EL[:, 0] < X0+SX) & (EL[:, 2] >= Z0) & (EL[:, 2] < Z0+SZ)
ELM[EL[k, 1]+64, EL[k, 2]-Z0, EL[k, 0]-X0] = True
leaf = lut(lambda i, n: n.endswith('_leaves'))
EB = (EL[:, 0].min()-X0, EL[:, 0].max()-X0, EL[:, 2].min()-Z0, EL[:, 2].max()-Z0)
protect = ELM.copy(); protect[:, EB[2]:EB[3]+1, EB[0]:EB[1]+1] |= leaf[V][:, EB[2]:EB[3]+1, EB[0]:EB[1]+1]
V0 = V.copy()
st = collections.Counter()
# 1) 뼈대 칸: 원래 블록으로(나무·풀이던 칸은 공기) — 정리 전 백업 기준
Bk = load(BR)
olds = Bk[SK]; oldopen = openl[olds] | lut(lambda i, n: n in ('stone', 'sand'))[olds]
V[SK] = np.where(oldopen, io.AIR, olds); del Bk
st['뼈대_되돌린칸'] = int(SK.sum())
# 2) 높이장 세우기
bz, bx = np.nonzero(build)
Y = np.arange(384)[:, None]
for z_, x_ in zip(bz.tolist(), bx.tolist()):
    g, h = G[z_, x_], Hn[z_, x_]
    if h <= g: continue
    sl = slice(g+1, h+1)
    col = V[sl, z_, x_]
    pr = protect[sl, z_, x_]
    if slope[z_, x_] < 1.0:
        fill = np.full(h-g, DIRT, np.int16); fill[:max(0, h-g-4)] = STONE; fill[-1] = GRASS
    else:
        m = M1[z_, x_] + 0.35*np.sin((np.arange(g+1, h+1) + 7*M2[z_, x_]) / 5.0)
        fill = np.where(m > 0.55, AND, np.where(m < -0.75, TUFF, STONE)).astype(np.int16)
    col[~pr] = fill[~pr]; V[sl, z_, x_] = col
    st['올린칸'] += int((~pr).sum()); st['고목때문에_건너뜀'] += int(pr.sum())
# 새 땅 아래 묻힌 풀·꽃은 공기로 두지 않음(이미 땅으로 덮임). 새 땅 바로 위 열린 칸은 그대로.
D = V != V0
st['바뀐칸'] = int(D.sum())
st['최고Y'] = int(Hn[build].max()) - 64 if build.any() else 0
st['고목원목_바뀐칸'] = int((D & ELM).sum())
st['물_바뀐칸'] = int((fluid[V0] != fluid[V])[D].sum()) if D.any() else 0
log(dict(st))
# ---------------------------------------------------------------- 그림
def topimg(VV, Hmap=None):
    col = np.zeros((len(io.REG.names), 3), np.float32) + 150
    for i, nn in enumerate(io.REG.names):
        col[i] = {'grass_block': (95, 159, 53), 'stone': (125, 125, 125), 'andesite': (136, 136, 137), 'tuff': (108, 109, 102), 'dirt': (134, 96, 67), 'water': (50, 90, 200),
                  'podzol': (91, 63, 24), 'moss_block': (89, 109, 45), 'sand': (219, 207, 163), 'coarse_dirt': (119, 85, 59)}.get(nn, (55, 110, 35) if nn.endswith('_leaves') else (95, 60, 40) if nn.endswith(('_wood', '_log')) else (120, 150, 80) if nn in OPENN and nn != 'air' else (150, 150, 150))
    s_ = VV != io.AIR
    tp = 383 - np.argmax(s_[::-1], 0); ids = np.take_along_axis(VV, tp[None].astype(np.int64), 0)[0]
    c = col[ids]; gy_, gx_ = np.gradient(tp.astype(np.float32)); sh = np.clip(1 + (-gx_ - gy_)*0.06, 0.55, 1.35)
    return Image.fromarray(np.clip(c*sh[..., None], 0, 255).astype(np.uint8))
a, b = topimg(V0), topimg(V)
c = Image.new('RGB', (a.width*2+10, a.height), (255, 255, 255)); c.paste(a, (0, 0)); c.paste(b, (a.width+10, 0))
c = c.resize((c.width//2, c.height//2)); c.save(PV/'위_전후.png')
# 높이 지도(등고 색)
hm = np.where(build, Hn, G) - 64
im = np.clip((hm - 60) / 160 * 255, 0, 255).astype(np.uint8)
Image.fromarray(np.stack([im, im, im], -1)).resize((SX//2, SZ//2)).save(PV/'높이.png')
json.dump(dict(합계=dict(st), 창=[X0, Z0, SX, SZ]), open(QA/f'통계{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
if MODE != 'write':
    np.save(WS/'Editing/09-2/협곡_V.npy', V) if 'keepV' in sys.argv else None
    log('시험 끝(쓰지 않음)'); sys.exit()
# ---------------------------------------------------------------- 쓰기
BK = WS/'백업/09-2/협곡_전'; BK.mkdir(parents=True, exist_ok=True)
import shutil
regs = sorted({(x//512, z//512) for x in range(X0, X0+SX, 16) for z in range(Z0, Z0+SZ, 16)})
for rx, rz in regs:
    f = AR/f'r.{rx}.{rz}.mca'
    if not (BK/f.name).exists(): shutil.copy2(f, BK/f.name)
air = lut(lambda i, n: n in ('air', 'cave_air', 'void_air'))
for rx, rz in regs:
    f = AR/f'r.{rx}.{rz}.mca'; raw = f.read_bytes(); patches = {}
    for i in range(1024):
        cz, cx = divmod(i, 32); X, Z = rx*512+cx*16, rz*512+cz*16
        if not (X0 <= X < X0+SX and Z0 <= Z < Z0+SZ): continue
        sl = (slice(None), slice(Z-Z0, Z-Z0+16), slice(X-X0, X-X0+16))
        d_ = D[sl]
        if not d_.any(): continue
        name, root = io.parse(io.payload(raw, i)); v = io.chunk_volume(root)
        assert (v == V0[sl]).all()
        new = V[sl].astype(np.int32)
        for tag in ('fluid_ticks', 'block_ticks'):
            if tag in root:
                et, arr = root[tag][1]; root[tag] = (9, (et, [e for e in arr if not d_[io.gint(e, 'y')+64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16]]))
        if 'block_entities' in root:
            et, arr = root['block_entities'][1]; root['block_entities'] = (9, (et, [e for e in arr if not d_[io.gint(e, 'y')+64, io.gint(e, 'z') % 16, io.gint(e, 'x') % 16]]))
        io.store_volume(root, new, v)
        na = ~air[new]; t_ = 384-np.argmax(na[::-1], axis=0); t_[~na.any(0)] = 0
        hms = root['Heightmaps'][1]; hms['WORLD_SURFACE'] = (12, io.pack_heightmap(t_))
        for kk in ('MOTION_BLOCKING', 'MOTION_BLOCKING_NO_LEAVES', 'OCEAN_FLOOR'): hms.pop(kk, None)
        for s in root['sections'][1][1]:
            for kk in ('BlockLight', 'SkyLight'): s.pop(kk, None)
        root['isLightOn'] = (1, b'\x00')
        patches[i] = io.serialize(name, root)
    if patches: io.write_region(f, raw, patches); log('씀', f.name, len(patches))
log('끝')
