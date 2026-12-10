"""15-2 가운데 들 빈1·빈2 칸 설계(체크리스트 11·12 권장안, 12/11).
빈1 "꺼진 땅"(큰 구멍 동쪽, x3030–3920 z1810–2700): 마른 골 3갈래(+곁골)가 큰 구멍(3230,2324)으로 모임, 구멍 쪽으로 10–13칸 내려앉은 굽은 벼랑 1줄, 작은 못, 바위 무더기.
빈2 "밀려난 흙"(망루~거인 뼈, x1940–2640 z1810–2570): 거인 뼈 쪽으로 길게 누운 낮은 구릉 5개(+7~+17, 크기·간격 다름), 바위 무더기 4곳.
python -I -X utf8 f1_가운데들설계.py 판독|plan|write 빈1|빈2 [--다시] [--얹기]
나무 옮기기·뜬 잎 걷기·쓰기 안전장치(게임 꺼짐·세계잠금·백업·다시 읽어 대조)는 e6(엘프 가지)과 같음. 못 칸은 물을 채우고, 바위 칸은 돌로 채움."""
import sys, os, json, shutil, time, subprocess, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
REGN = next((a for a in sys.argv[2:] if a in ('빈1', '빈2')), '빈1')
FOLD = sys.argv[sys.argv.index('--폴더')+1] if '--폴더' in sys.argv else REGN        # 판 폴더(예: 빈1_2판). 판독은 구역 폴더 것을 복사해 씀
OUT = WS/'Editing/15-2/지형2'/FOLD; OUT.mkdir(parents=True, exist_ok=True); PV = WS/'Preview/15-2'
if FOLD != REGN and not (OUT/'판독.npz').exists() and (WS/'Editing/15-2/지형2'/REGN/'판독.npz').exists(): shutil.copy2(WS/'Editing/15-2/지형2'/REGN/'판독.npz', OUT/'판독.npz')
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
BOXES = {'빈1': (3000, 1780, 3960, 2730), '빈2': (1900, 1780, 2680, 2600)}
BX0, BZ0, BX1, BZ1 = BOXES[REGN]
T = 128
NAT = {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'stone', 'andesite', 'granite', 'tuff', 'gravel', 'sand', 'clay', 'moss_block', 'mud',
       'deepslate', 'coal_ore', 'iron_ore', 'copper_ore', 'snow_block', 'pale_moss_block', 'dirt_path', 'red_sand', 'cobblestone', 'mossy_cobblestone', 'bedrock', 'diorite', 'calcite', 'sandstone'}      # 빈1: 본류 둑 모래 밑 사암(자연)이 인공으로 잡혔음
SOFT = {'air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'dead_bush', 'pink_petals', 'leaf_litter', 'firefly_bush', 'bush', 'short_dry_grass', 'tall_dry_grass',
        'wildflowers', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'blue_orchid', 'lily_of_the_valley', 'red_tulip', 'white_tulip', 'pink_tulip',
        'orange_tulip', 'brown_mushroom', 'red_mushroom', 'moss_carpet', 'snow', 'sweet_berry_bush', 'pale_moss_carpet', 'pale_hanging_moss', 'closed_eyeblossom', 'open_eyeblossom',
        'torchflower', 'peony', 'rose_bush', 'lilac', 'sunflower', 'lily_pad'}
WOODFENCE = {'oak_fence', 'dark_oak_fence', 'spruce_fence', 'jungle_fence', 'acacia_fence', 'mangrove_fence', 'cherry_fence', 'pale_oak_fence'}
def luts():
    nm = io.REG.names
    soft = np.array([n in SOFT or n.endswith('_sapling') for n in nm])
    leaf = np.array([n.endswith('_leaves') for n in nm]); log = np.array([(n.endswith(('_log', '_wood')) and 'stripped' not in n) or n == 'mushroom_stem' for n in nm])
    # 나무 부품: 잎·원목·나무 울타리(가지)·덩굴, 엘프 조명 나무의 색유리·발광석(12/10 고목 둘레 나무 도감)
    tp = leaf | log | np.array([n in WOODFENCE or n in ('vine', 'cocoa', 'bee_nest', 'glowstone', 'red_mushroom_block', 'brown_mushroom_block', 'mushroom_stem') or n.endswith(('_stained_glass', '_planks')) for n in nm])   # 2판: 판자(엘프 나무 도감 부품)
    nat = np.array([n in NAT or n.endswith('_ore') for n in nm]); wat = np.array([n in ('water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'bubble_column') for n in nm])
    art = ~(soft | tp | nat | wat | np.array([n in ('lava', 'glow_lichen', 'hanging_roots', 'mud_brick_slab', 'cave_vines', 'cave_vines_plant') for n in nm]))
    return nm, soft, leaf, log, tp, nat, wat, art
def tiles(): return [(x, z) for z in range(BZ0, BZ1, T) for x in range(BX0, BX1, T)]
def sstep(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
SX, SZ = BX1-BX0, BZ1-BZ0
# ---------------------------------------------------------------- 1. 판독
gp = OUT/'판독.npz'
if gp.exists() and '--다시' not in sys.argv:
    d = np.load(gp); G, ART, TREE, WAT, WTOP, TOPN = d['G'], d['ART'], d['TREE'], d['WAT'], d['WTOP'], d['TOPN']
else:
    G = np.zeros((SZ, SX), int); ART = np.zeros((SZ, SX), bool); TREE = np.zeros((SZ, SX), bool); WAT = np.zeros((SZ, SX), bool)
    WTOP = np.full((SZ, SX), -999, int); TOPN = np.zeros((SZ, SX), np.int16)
    for (x0, z0) in tiles():
        x1, z1 = min(x0+T, BX1)-1, min(z0+T, BZ1)-1
        V, (X0, Z0) = L.read_box(x0, z0, x1, z1)
        nm, soft, leaf, log, tp, nat, wat, art = luts()
        sx, sz = x1-x0+1, z1-z0+1
        v = V[:, z0-Z0:z0-Z0+sz, x0-X0:x0-X0+sx]
        gy = 383-np.argmax(nat[v][::-1], 0)
        sl = (slice(z0-BZ0, z0-BZ0+sz), slice(x0-BX0, x0-BX0+sx))
        G[sl] = gy-64; TOPN[sl] = np.take_along_axis(v, gy[None], 0)[0]
        yy = np.arange(384)[:, None, None]
        plank = np.array([q.endswith('_planks') for q in nm]); near = nd.binary_dilation((leaf | log)[v], np.ones((3, 3, 3), bool), iterations=2)
        ART[sl] = ((art[v] | (plank[v] & ~near)) & (yy > gy[None]-12)).any(0)      # 나무에서 2칸 넘게 떨어진 판자는 인공(건물)
        TREE[sl] = (tp[v] & (yy > gy[None])).any(0)
        wv = wat[v] & (yy >= gy[None]-1); WAT[sl] = wv.any(0)
        WTOP[sl] = np.where(wv.any(0), 383-np.argmax(wv[::-1], 0)-64, -999)
        print('판독', x0, z0, flush=True)
    np.savez_compressed(gp, G=G, ART=ART, TREE=TREE, WAT=WAT, WTOP=WTOP, TOPN=TOPN, names=np.array(io.REG.names))
ZZ, XX = np.mgrid[BZ0:BZ1, BX0:BX1]
def fbm(seed, scales, amps):
    g = np.random.default_rng(seed); o = np.zeros(G.shape)
    for s, a in zip(scales, amps):
        n = nd.gaussian_filter(g.standard_normal(G.shape), s); o += a*n/(n.std()+1e-9)
    return o/sum(amps)
if MODE == '판독': sys.exit(0)
# ---------------------------------------------------------------- 2. 지킬 곳 (f1_가운데들설계.py 에 이어 붙임)
ROAD = np.load(WS/'Editing/15-2/길지도.npz')['SRC'][BZ0:BZ1, BX0:BX1] > 0
BOX = np.zeros(G.shape, bool); boxes = json.load(open(WS/'Editing/15-2/나무2/설치상자_지금.json', encoding='utf8')); nbox = 0
for b in boxes:
    x1, z1, x2, z2 = b['box'][:4]
    if max(x1, x2) < BX0-4 or min(x1, x2) > BX1+4 or max(z1, z2) < BZ0-4 or min(z1, z2) > BZ1+4: continue
    BOX |= (XX >= min(x1, x2)-4) & (XX <= max(x1, x2)+4) & (ZZ >= min(z1, z2)-4) & (ZZ <= max(z1, z2)+4); nbox += 1
HOLE = np.zeros(G.shape, bool)
if REGN == '빈1':        # 큰 구멍(3230,2324): 둘레보다 20칸 넘게 낮은 칸 덩어리. 구멍 안은 손대지 않음
    near_ = np.hypot(XX-3230, ZZ-2324) < 70
    hl_, nh_ = nd.label(near_ & (G < nd.median_filter(G, 61)-20))
    if nh_:
        hid = hl_[2324-BZ0, 3230-BX0] or int(np.argmax(nd.sum(np.ones(G.shape), hl_, range(1, nh_+1))))+1
        HOLE = hl_ == hid          # 구멍 속(테두리에는 계단 난간 고리 Y84가 있어 인공 9×9로 지킴)
PROT_SOFT = (nd.binary_dilation(WAT, np.ones((13, 13), bool)) | nd.binary_dilation(ART, np.ones((9, 9), bool)) | nd.binary_dilation(ROAD, np.ones((9, 9), bool)) | BOX)
PROT = PROT_SOFT | HOLE
EF = sstep(np.minimum.reduce([XX-BX0, BX1-1-XX, ZZ-BZ0, BZ1-1-ZZ])/40)
Gs = nd.median_filter(G, 5).astype(float)
dP = nd.distance_transform_edt(~PROT_SOFT)
def fbm(seed, scales, amps):
    g = np.random.default_rng(seed); o = np.zeros(G.shape)
    for s_, a in zip(scales, amps):
        n_ = nd.gaussian_filter(g.standard_normal(G.shape), s_); o += a*n_/(n_.std()+1e-9)
    return o/sum(amps)
def n1(seed, n, sig):
    o = nd.gaussian_filter1d(np.random.default_rng(seed).standard_normal(n), sig, mode='wrap'); return o/(o.std()+1e-9)
def at(M, x, z): return M[int(np.clip(round(z)-BZ0, 0, SZ-1)), int(np.clip(round(x)-BX0, 0, SX-1))]
def path(ctrl, seed, amp, sig=30.0, step=2.0):
    """조절점을 2칸 간격으로 잇고 모서리를 둥글게 한 뒤, 옆으로 느리게(+작게) 굽이치게 함. 양 끝은 제자리."""
    P = np.array(ctrl, float); seg = []
    for a, b in zip(P[:-1], P[1:]):
        k = max(int(np.hypot(*(b-a))/step), 1); seg.append(a+(b-a)*np.linspace(0, 1, k, endpoint=False)[:, None])
    seg.append(P[-1:]); Q = np.vstack(seg); Q = nd.gaussian_filter1d(Q, 10, axis=0, mode='nearest')
    dv = np.gradient(Q, axis=0); dv /= np.linalg.norm(dv, axis=1, keepdims=True)+1e-9; nrm = np.c_[-dv[:, 1], dv[:, 0]]
    m = len(Q); g = np.random.default_rng(seed)
    o = nd.gaussian_filter1d(g.standard_normal(m), sig/step, mode='nearest'); o = o/(o.std()+1e-9)*amp
    o2 = nd.gaussian_filter1d(g.standard_normal(m), 4/step, mode='nearest'); o2 = o2/(o2.std()+1e-9)*amp*0.15
    i_ = np.arange(m); tp_ = sstep(i_/12)*sstep((m-1-i_)/12)
    return Q+nrm*((o+o2)*tp_)[:, None]
KS = 0.75*(1+0.3*fbm(41, (18, 6), (1, .5)))
WXg, WZg = 4*fbm(42, (10, 4), (1, .5)), 4*fbm(43, (10, 4), (1, .5))
def carve(H, Q, D0, D1, wb0, wb1, floor_min=None, stop=None, taper=0):
    """마른 골: 바닥은 물 흐르는 쪽(경로 끝)으로 늘 내려감(닫힌 웅덩이 없음). 옆은 오목한 V자(바닥 폭 wb, 비탈 0.5–1)."""
    if stop is not None:
        k = next((i for i, (x, z) in enumerate(Q) if stop(x, z)), len(Q)); Q = Q[:max(k, 5)]
    m = len(Q); s_ = np.linspace(0, 1, m)
    Gp = nd.gaussian_filter1d(np.array([at(H, x, z) for x, z in Q]), 3, mode='nearest')
    dep = D0+(D1-D0)*s_**0.9
    if taper: dep = dep*(0.15+0.85*sstep((m-1-np.arange(m))/taper))      # 구멍 테두리 앞에서 얕아짐
    F = np.minimum.accumulate(Gp-dep)
    if floor_min is not None: F = np.maximum(F, floor_min)
    wb = wb0+(wb1-wb0)*s_
    x0w, x1w = int(max(Q[:, 0].min()-40, BX0)), int(min(Q[:, 0].max()+40, BX1))
    z0w, z1w = int(max(Q[:, 1].min()-40, BZ0)), int(min(Q[:, 1].max()+40, BZ1))
    sl = (slice(z0w-BZ0, z1w-BZ0), slice(x0w-BX0, x1w-BX0)); xx, zz = XX[sl]+WXg[sl], ZZ[sl]+WZg[sl]; ks = KS[sl]
    Hg = np.full(xx.shape, 1e4); Dm = np.full(xx.shape, 1e4)
    for (x, z), f_, w_ in zip(Q, F, wb):
        dd = np.hypot(xx-x, zz-z); Hg = np.minimum(Hg, f_+ks*np.maximum(dd-w_, 0)**1.25); Dm = np.minimum(Dm, dd-w_)
    BED[sl] |= (Dm <= 0.0) & (Hg < H[sl]-2.5)      # 마른 골 바닥 후보: 2.5칸 넘게 깎인 좁은 바닥만(검토: 점선 길처럼 보임)
    H[sl] = np.minimum(H[sl], Hg)
    return Q, F
BED = np.zeros(G.shape, bool); ROCKM = np.zeros(G.shape, bool); WLV = np.full(G.shape, -999, int); INFO = {}
def rocks(NEW, centers, seed):
    """바위 무더기: 큰 바위 3–6개(타원 덩이, 높이 3–9), 서로 다른 크기·간격. 돌로 채움."""
    g = np.random.default_rng(seed); out = []
    for (cx, cz) in centers:
        nb = int(g.integers(3, 7)); base = at(NEW, cx, cz)
        for _ in range(nb):
            bx, bz = cx+g.normal(0, 7), cz+g.normal(0, 7); a, b = g.uniform(2.5, 6.5), g.uniform(2, 4.5); hb = min(g.uniform(2.5, 6)*(a/6)**0.5, 0.8*b+0.6); an = g.uniform(0, np.pi)      # 2판: 기둥처럼 보여 낮춤(최대 9→6)
            x0r, z0r = int(bx-8)-BX0, int(bz-8)-BZ0
            if x0r < 0 or z0r < 0 or x0r+17 > SX or z0r+17 > SZ: continue
            sl = (slice(z0r, z0r+17), slice(x0r, x0r+17)); xx, zz = XX[sl]-bx, ZZ[sl]-bz
            u = (xx*np.cos(an)+zz*np.sin(an))/a; v = (-xx*np.sin(an)+zz*np.cos(an))/b
            h = hb*np.clip(1-u*u-v*v, 0, None)**0.5*(1+0.12*nd.gaussian_filter(g.standard_normal(u.shape), 1.2).clip(-2, 2))
            top = np.where(h >= 0.6, np.maximum(NEW[sl], np.round(np.minimum.reduce([NEW[sl]+h, np.full(h.shape, base+hb)]))), NEW[sl])
            ok = ~PROT[sl] & (WLV[sl] == -999)
            prev = NEW[sl].copy(); NEW[sl] = np.where(ok, top, NEW[sl]); ROCKM[sl] |= ok & (top > prev)
        out.append((int(cx), int(cz), nb))
    return out
def pond(NEW, cx, cz, a, b, ang, seed, depth=3, search=60, mask=None):
    """작은 못: 찾는 범위에서 가장 낮은 곳에 비틀린 타원. 물 높이 = 둘레 테 최저 - 1(새지 않음), 바닥 1→depth."""
    Hs = nd.gaussian_filter(NEW.astype(float), 10)
    cand = (dP > a+25) & (EF > 0.99) & ~ROCKM & (WLV == -999)
    if cx is not None: cand &= (np.abs(XX-cx) < search) & (np.abs(ZZ-cz) < search)
    if mask is not None: cand &= mask
    if (WLV > -999).any(): cand &= nd.distance_transform_edt(WLV == -999) > 60      # 다른 못과 60칸 넘게 떨어짐
    if not cand.any(): return dict(칸=0, 건너뜀='자리 없음')
    iz, ix = np.unravel_index(np.argmin(np.where(cand, Hs, 1e4)), Hs.shape); cx, cz = BX0+ix, BZ0+iz
    w1, w2 = 0.3*fbm(seed, (8, 3), (1, .4)), 0.3*fbm(seed+1, (8, 3), (1, .4))      # 2판: 못 둑이 곧은 대각선이 되지 않게 더 비틂
    u = ((XX-cx)*np.cos(ang)+(ZZ-cz)*np.sin(ang))/a+w1; v = (-(XX-cx)*np.sin(ang)+(ZZ-cz)*np.cos(ang))/b+w2
    rr = np.sqrt(u*u+v*v); PM = nd.binary_opening(rr < 1, np.ones((3, 3), bool)); PM &= ~PROT
    lb_, nl_ = nd.label(PM); PM = lb_ == (np.argmax(nd.sum(PM, lb_, range(1, nl_+1)))+1) if nl_ else PM
    rim = nd.binary_dilation(PM, np.ones((3, 3), bool)) & ~PM
    lvl = int(NEW[rim].min())-1
    bot = np.round(lvl-(1+(depth-1)*sstep(1-rr))).astype(int)
    NEW[PM] = np.minimum(NEW[PM], np.minimum(bot[PM], lvl-1)); WLV[PM] = lvl
    return dict(x=int(cx), z=int(cz), 칸=int(PM.sum()), 물높이=lvl, 깊이최대=int(lvl-NEW[PM].min()))
# ---------------------------------------------------------------- 3. 설계
def flood(H, seeds):
    """물 빠지는 높이: 상자 가장자리·물·구멍 속에서 채워 들어감(닫힌 웅덩이 깊이 = flood-H)."""
    S_ = seeds.copy(); S_[0, :] = S_[-1, :] = S_[:, 0] = S_[:, -1] = True
    mk = np.where(S_, H, 1e4)
    for _ in range(8000):
        m2 = np.where(S_, H, np.maximum(H, nd.minimum_filter(mk, 3)))
        if np.array_equal(m2, mk): break
        mk = m2
    return mk
SEED = WAT | HOLE
H1 = Gs.copy()
if REGN == '빈1':
    HX, HZ = 3230, 2324; RH = np.hypot(XX-HX, ZZ-HZ)
    WXf, WZf = 22*fbm(56, (60, 18, 6), (1, .45, .15)), 22*fbm(57, (60, 18, 6), (1, .45, .15))      # 벼랑 줄을 비틀어 둥근 호가 되지 않게
    THh = np.degrees(np.arctan2(ZZ+WZf-HZ, XX+WXf-HX)); RHw = np.hypot(XX+WXf-HX, ZZ+WZf-HZ)
    # 굽은 벼랑(구멍 동쪽 비탈, 지금 Y83→Y64로 내려가는 곳): 각도 -35°(북동)~+95°(남), 반지름 150–215.
    # 바깥(동쪽) 땅이 내려앉음: 벼랑 높이 10–13 = 위쪽 +60%(구멍 쪽으로 70칸에 걸쳐 0) + 아래쪽 -40%(동쪽 150칸에 걸쳐 0). 구멍 테두리(반지름 90 안)는 그대로.
    A_c, R_c = [-60, -35, -12, 8, 30, 52, 78, 100, 120], [180, 138, 178, 196, 150, 172, 214, 176, 220]
    thf = np.arange(-180, 180.5, 0.5); rsf = np.interp(thf, A_c, R_c)+14*n1(51, len(thf), 12)+3*n1(52, len(thf), 3)
    drf = np.clip(10.5+2.6*n1(53, len(thf), 9), 6, 13.5)*sstep((thf+35)/22)*sstep((95-thf)/22)     # 높이 6–13.5로 들쭉날쭉
    wf = 2+12*sstep(0.45+0.7*n1(54, len(thf), 6))**1.3      # 벼랑 폭 2칸(곧추선 곳)~14칸(무너진 풀 비탈)
    RS, DR, WW = np.interp(THh, thf, rsf), np.interp(THh, thf, drf), np.interp(THh, thf, wf)
    s_ = RHw-RS
    Lup = 110+25*fbm(58, (25, 8), (1, .5)); Ldn = 170+35*fbm(59, (25, 8), (1, .5))      # 2판(검토): 마루 뒤 오목 줄임
    stp = 1-2*sstep((s_+WW/2)/WW)
    up = 0.35*DR*sstep(1-np.maximum(-s_, 0)/Lup); dn = -0.65*DR*sstep(1-np.maximum(s_, 0)/Ldn)
    D1 = up*(1+stp)/2+dn*(1-stp)/2
    talus = 0.3*DR*sstep(1-np.maximum(s_, 0)/(10+WW))*(s_ > 0)*np.clip(fbm(55, (5, 2), (1, .5))+0.5, 0, 1.3)*(WW < 5)   # 곧추선 곳 밑 무너진 흙
    D1 = (D1+talus)*sstep((RH-60)/30)
    H1 = Gs+D1
    act = (thf >= -35) & (thf <= 95)
    INFO['벼랑'] = dict(각도=[-35, 95], 반지름=[int(rsf[act].min()), int(rsf[act].max())], 높이최대=round(float(drf.max()), 1))
    H2 = H1.copy(); INFO['골'] = []
    GULLY = [('북', [(3292, 1985), (3302, 2080), (3276, 2180), (3252, 2262), (3238, 2292)], 61, 14),
             ('북동', [(3482, 1995), (3415, 2088), (3350, 2172), (3292, 2242), (3254, 2294)], 62, 16),
             ('남서', [(3042, 2492), (3108, 2452), (3172, 2420), (3210, 2386), (3228, 2356)], 63, 7)]      # 구멍 남서쪽 작은 구조물(3186,2364) 동쪽으로 비켜 감
    stopP = lambda x, z: at(dP, x, z) < 2 or at(HOLE, x, z)
    for nm_, ctrl, sd, amp in GULLY:
        Q = path(ctrl, sd, amp)
        Q, F = carve(H2, Q, 1.5, 5.0, 1.0, 2.5, stop=stopP, taper=18)
        g = np.random.default_rng(sd+100); trib = []
        for tb in range(int(g.integers(1, 3))):       # 곁골 1–2: 본골 25–60% 자리로 오르막 쪽에서 들어옴, 바닥은 본골보다 0.5 높게 끝남
            j = int(len(Q)*g.uniform(0.25, 0.6)); dv = Q[min(j+5, len(Q)-1)]-Q[max(j-5, 0)]; dv /= np.linalg.norm(dv)+1e-9
            L_ = g.uniform(70, 130); best = None
            for side in (-1, 1):
                off = np.array([-dv[1], dv[0]])*side; st_ = Q[j]-dv*L_*0.55+off*L_*0.8
                if not (BX0+5 < st_[0] < BX1-5 and BZ0+5 < st_[1] < BZ1-5) or at(dP, *st_) < 20: continue
                h_ = at(H2, *st_)
                if best is None or h_ > best[0]: best = (h_, st_, off)
            if best is None or best[0] < F[j]+4: continue
            h_, st_, off = best; md = Q[j]-dv*L_*0.2+off*L_*0.35
            Qt = path([tuple(st_), tuple(md), tuple(Q[j])], sd+200+tb, 8, 20)
            Qt, Ft = carve(H2, Qt, 1.0, 2.5, 0.6, 1.2, floor_min=float(F[j])+0.5)
            trib.append(dict(시작=[int(st_[0]), int(st_[1])], 길이=int(len(Qt)*2)))
        INFO['골'].append(dict(이름=nm_, 길이=int(len(Q)*2), 시작=[int(Q[0][0]), int(Q[0][1])], 끝=[int(Q[-1][0]), int(Q[-1][1])], 바닥=[int(F[0]), int(F[-1])], 곁골=trib))
else:
    BXc, BZc = 2730, 2120        # 거인 뼈 가운데(밋밋함 지도 판독). 구릉은 뼈 쪽으로 길게 누움, 뼈 반대쪽 끝이 더 가파름(밀려 쌓인 흙)
    # 2판: 길이:폭 2.5–3(길쭉하게), 뼈 반대쪽 앞머리를 가파르게. '가운데'는 작은 바위(2402,2301, 이끼 조약돌 반블록) 남쪽으로 옮김
    HILLS = [('북서', 2150, 2060, 260, 48, 12), ('가운데서', 2185, 2252, 170, 30, 9), ('가운데', 2395, 2388, 300, 52, 17), ('동', 2480, 2180, 130, 26, 7), ('남서', 2190, 2432, 220, 42, 14)]
    D_h = np.zeros(G.shape); INFO['구릉'] = []
    for i, (nm_, cx, cz, Lh, Wh, Hh) in enumerate(HILLS):
        g = np.random.default_rng(80+i); an = np.arctan2(BZc-cz, BXc-cx)+g.normal(0, 0.12)
        wx, wz = 0.14*Wh*fbm(90+i, (Wh/2.5, Wh/7), (1, .5)), 0.14*Wh*fbm(95+i, (Wh/2.5, Wh/7), (1, .5))
        xx, zz = XX-cx+wx, ZZ-cz+wz
        u = (xx*np.cos(an)+zz*np.sin(an))/(Lh/2); v = (-xx*np.sin(an)+zz*np.cos(an))
        v = v-g.uniform(-0.25, 0.25)*Wh*u*u       # 살짝 굽은 바나나 꼴
        t = -u                                     # t=1: 뼈 반대쪽 끝
        pk = g.uniform(0.45, 0.68)
        a_ = np.where(t < pk, sstep((t+1)/(1+pk))**1.2, sstep((1-t)/(1-pk))**0.7)
        w_ = Wh*(0.55+0.45*sstep(1-np.abs(u)))*(1+0.12*fbm(100+i, (30, 10), (1, .5)))
        b_ = sstep(1-np.abs(v)/w_)
        hh = Hh*a_*b_*(1+0.12*fbm(105+i, (20, 7), (1, .5)))
        if Lh > 180: hh *= 1-0.18*np.exp(-((t+0.1)/0.18)**2)*(b_ > 0.5)          # 긴 구릉은 등에 얕은 안부
        D_h = np.maximum(D_h, hh*(np.abs(u) < 1.05))
        INFO['구릉'].append(dict(이름=nm_, x=cx, z=cz, 길이=Lh, 폭=2*Wh, 높이=Hh, 방향=round(float(np.degrees(an)), 1), 지킬곳까지=round(float(at(dP, cx, cz)), 1)))
    H2 = Gs+D_h
# ---------------------------------------------------------------- 4. 지킬 곳 둘레 줄임 → 새 지면
DPW = np.where(PROT_SOFT, 0, np.maximum(dP+10*fbm(990, (20, 8), (1, .5)), 0.5))
LF = 14+1.2*nd.gaussian_filter(np.abs(H2-Gs), 6)
FADE = sstep(np.minimum(DPW, dP*1.6)/LF)*EF
DEL = nd.gaussian_filter((H2-Gs)*FADE, 1.0); DEL = np.where(np.abs(DEL) < 0.5, 0, DEL)
NEW = np.where(PROT, G, G+np.round(DEL)).astype(int)
NEW = np.minimum(NEW, np.maximum(G, 235))
# 바위·못(마지막에 칸 단위로)
def near_scarp(th, off):
    i = np.argmin(np.abs(THh-th)*3+np.abs(s_-off)+1e4*PROT); iz, ix = np.unravel_index(i, THh.shape); return (BX0+ix, BZ0+iz)
if REGN == '빈1':
    g = np.random.default_rng(301)
    rc_ = [near_scarp(th_+g.uniform(-5, 5), off_) for th_, off_ in ((-18, -12), (10, 8), (52, 6))]     # 벼랑 위 가장자리 1, 벼랑 밑 무너진 돌 2
    rc_ += [(3640, 2130), (3400, 2575)]
    INFO['바위'] = rocks(NEW, rc_, 302)
    sagm = (s_ > 4) & (s_ < 40) & (THh > -15) & (THh < 70)
    INFO['못'] = [pond(NEW, 3500, 2410, 26, 16, 0.4, 310, 3, 90), pond(NEW, None, None, 12, 8, 1.1, 312, 2, mask=sagm)]
else:
    INFO['바위'] = rocks(NEW, [(2380, 2295), (2160, 2050), (2470, 2140), (2300, 2470)], 402)
NEW = np.where(PROT, G, NEW)
# 바꾼 탓에 새로 생긴 닫힌 웅덩이는 물 빠지는 높이까지 메움(원래 웅덩이였던 칸·못·바위는 그대로)
PW = WLV > -999
GF = flood(G.astype(float), SEED)
def newfill(NEW):
    Hp = np.where(PW, WLV, NEW).astype(float); NF = flood(Hp, SEED | PW)
    AREA = nd.binary_dilation(NEW != G, np.ones((15, 15), bool)) & ~PROT & ~PW & ~ROCKM
    add = np.where(AREA, NF-np.clip(GF-G, 0, None)-NEW, 0).clip(0, None); return np.round(add)      # 원래 웅덩이 깊이까지만 남김(검토: 1→2칸 깊어진 곳)
add = newfill(NEW); NEW = (NEW+add).astype(int)
INFO['메운웅덩이'] = dict(칸=int((add > 0).sum()), 최대=int(add.max()), 둘이상=int((add >= 2).sum()))
CHG = (NEW != G) | (WLV > -999)
OUTCROP = np.zeros(G.shape, bool)
BEDN = fbm(81, (9, 3), (1, .3)); BED = BED & (G-NEW >= 2) & (BEDN > 0.5)      # 끊긴 무리로만(검토: 80–110칸 이어진 줄 → 무리 최장 27칸)
PONDN = fbm(82, (7, 2.5), (1, .3))
MATN = fbm(77, (3, 1.2), (1, .5)); CDN = fbm(78, (4, 1.5), (1, .5))
# ---------------------------------------------------------------- 5. 검사
st = dict(구역=REGN, 설치상자=nbox, 바뀐열=int(CHG.sum()), 올림열=int((NEW > G).sum()), 깎음열=int((NEW < G).sum()), 올림최대=int((NEW-G).max()), 깎음최대=int((G-NEW).max()),
          새최고Y=int(NEW.max()), 옛최고Y=int(G.max()), 구멍칸=int(HOLE.sum()))
st['지킬곳_바뀐열'] = dict(물=int((CHG & WAT).sum()), 길=int((CHG & ROAD).sum()), 인공=int((CHG & ART).sum()), 건물상자=int((CHG & BOX).sum()), 구멍=int((CHG & HOLE).sum()))
leak = 0
for dz_, dx_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    wl = np.roll(np.roll(np.where(WAT, WTOP, -999), dz_, 0), dx_, 1)
    leak += int((~WAT & (wl > -999) & (NEW < wl) & (G >= wl)).sum())
    pl = np.roll(np.roll(WLV, dz_, 0), dx_, 1)
    leak += int(((WLV == -999) & (pl > -999) & (NEW < pl)).sum())
st['물샘'] = leak
def pits(H, extra=None):
    Hp = np.where(PW, WLV, H).astype(float); return flood(Hp, SEED | PW)-Hp
pt0, pt1 = GF-G, pits(NEW); CHd = nd.binary_dilation(CHG, np.ones((5, 5), bool))
st['새닫힌웅덩이_2칸이상'] = int(((pt1 >= 2) & (pt0 < 2) & CHd & (WLV == -999) & ~HOLE).sum())
stp_ = lambda H: np.pad(np.abs(np.diff(H, axis=0)) >= 3, ((0, 1), (0, 0))) | np.pad(np.abs(np.diff(H, axis=1)) >= 3, ((0, 0), (0, 1)))
CH9 = nd.binary_dilation(CHG, np.ones((9, 9), bool))
def straight(M): return sum(int((nd.binary_erosion(M, k) & CH9).sum()) for k in [np.ones((1, 16), bool), np.ones((16, 1), bool), np.eye(16, dtype=bool), np.eye(16, dtype=bool)[::-1]])
st['곧은턱16칸'] = dict(전=straight(stp_(G) & CH9), 후=straight(stp_(NEW) & CH9), 새로=straight(stp_(NEW) & ~stp_(G) & CH9))
dz = np.abs(np.diff(NEW, axis=0)); dx = np.abs(np.diff(NEW, axis=1)); cz2 = CHG[1:] | CHG[:-1]; cx2 = CHG[:, 1:] | CHG[:, :-1]
st['바뀐곳_이웃높이차'] = dict(sorted(collections.Counter(np.r_[dz[cz2], dx[cx2]].clip(0, 8).tolist()).items()))
st['나무열_바뀜'] = int((TREE & CHG).sum()); st['골바닥칸'] = int((BED & (NEW < G)).sum()); st['바위칸'] = int(ROCKM.sum()); st['못칸'] = int((WLV > -999).sum())
st.update(INFO)
print(json.dumps(st, ensure_ascii=False))
np.savez_compressed(OUT/'설계.npz', G=G, NEW=NEW, PROT=PROT, WLV=WLV, ROCKM=ROCKM, BED=BED & (NEW < G), CDN=CDN, origin=np.array([BX0, BZ0]))
json.dump(st, open(OUT/'설계_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
# ---------------------------------------------------------------- 8. 블록 얹기
def build(V, X0, Z0, x0, z0, sx, sz):
    V0b = V.copy()
    S = lambda s_, **k: io.REG.get('minecraft:'+s_, **k)        # 2판: 새 블록을 먼저 등록하고 성질표를 만든다(검토 E)
    GR = S('grass_block', snowy='false'); DI = S('dirt'); ST = S('stone'); AN = S('andesite'); CD = S('coarse_dirt'); TU = S('tuff'); SG = S('short_grass'); AIR = io.AIR
    CB = S('cobblestone'); MC = S('mossy_cobblestone'); WA = S('water', level='0'); CL = S('clay'); GV = S('gravel'); MU = S('mud')
    nm, soft, leaf, log, tp, nat, wat, art = luts()
    n = collections.Counter(); H_, Zn, Xn = V.shape
    gyV = 383-np.argmax(nat[V][::-1], 0)
    dlt = np.zeros((Zn, Xn), int)
    zs, xs = np.arange(Z0, Z0+Zn), np.arange(X0, X0+Xn); inz = (zs >= BZ0) & (zs < BZ1); inx = (xs >= BX0) & (xs < BX1)
    zi_, xi_ = np.ix_(np.nonzero(inz)[0], np.nonzero(inx)[0])
    dlt[zi_, xi_] = (NEW-G)[np.ix_(zs[inz]-BZ0, xs[inx]-BX0)]
    protv = np.ones((Zn, Xn), bool); protv[zi_, xi_] = PROT[np.ix_(zs[inz]-BZ0, xs[inx]-BX0)]   # 상자 밖도 지킴
    pondv = np.zeros((Zn, Xn), bool); pondv[zi_, xi_] = (WLV > -999)[np.ix_(zs[inz]-BZ0, xs[inx]-BX0)]
    # 나무 옮기기(2판): 나무 부품을 3차원으로 이은 덩어리 단위. 덩어리의 밑동(땅 바로 위 원목)이 모두 같은 만큼 움직이면 통째로,
    # 밑동마다 다르면(수관이 맞닿은 나무들) 칸마다 같은 덩어리 안 가장 가까운 밑동을 따른다. 덩어리는 첫 밑동이 이 타일 안일 때만 맡는다.
    tpV = tp[V]; logV = log[V]
    above = np.arange(384)[:, None, None] > gyV[None]
    lab_t, kt = nd.label(tpV & above, np.ones((3, 3, 3), bool))
    bz_, bx_ = np.nonzero(np.take_along_axis(logV, np.clip(gyV+1, 0, 383)[None], 0)[0])
    by_ = gyV[bz_, bx_]+1; bl = lab_t[by_, bz_, bx_]; keep_ = bl > 0; bz_, bx_, by_, bl = bz_[keep_], bx_[keep_], by_[keep_], bl[keep_]
    bdel = dlt[bz_, bx_]
    core = np.zeros((Zn, Xn), bool); core[z0-Z0:z0-Z0+sz, x0-X0:x0-X0+sx] = True
    order = np.lexsort((bx_, bz_, bl)); first = np.ones(len(order), bool); first[1:] = bl[order][1:] != bl[order][:-1]
    owner = np.zeros(kt+1, bool); owner[bl[order][first]] = core[bz_[order][first], bx_[order][first]]
    dmin = np.full(kt+1, 10**6); dmax = np.full(kt+1, -10**6)
    np.minimum.at(dmin, bl, bdel); np.maximum.at(dmax, bl, bdel)
    uni = owner & (dmin == dmax) & (dmin != 0)
    mixc = np.zeros(kt+1, bool); mixc[1:] = (dmin[1:] != dmax[1:]) & (dmin[1:] < 10**6)
    cells = np.nonzero(lab_t > 0); cl = lab_t[cells]
    mv_d = np.zeros(len(cl), int); sel = uni[cl].copy(); mv_d[sel] = dmin[cl[sel]]
    if mixc.any():          # 수관이 맞닿은 숲 덩어리: 칸마다 가장 가까운 밑동을 따르고, 그 밑동이 이 타일 안이면 맡는다
        bmask = np.zeros((Zn, Xn), bool); bmask[bz_[mixc[bl]], bx_[mixc[bl]]] = True
        _, (oz, ox) = nd.distance_transform_edt(~bmask, return_indices=True)
        mm = mixc[cl]; oz_, ox_ = oz[cells[1][mm], cells[2][mm]], ox[cells[1][mm], cells[2][mm]]
        mv_d[mm] = dlt[oz_, ox_]; sel[mm] = core[oz_, ox_]
        n['나무덩어리_밑동여럿다름'] += int(mixc.sum())
    sel &= ~protv[cells[1], cells[2]]          # 2판: 지킬 곳 열의 나무 칸은 옮기지 않음
    mv_cells = tuple(c[sel] for c in cells); mv_d = mv_d[sel]
    nz_ = mv_d != 0; mv_cells = tuple(c[nz_] for c in mv_cells); mv_d = mv_d[nz_]
    mv_ids = V[mv_cells]
    V[mv_cells] = AIR; n['나무칸옮김대상'] += len(mv_ids); n['옮긴나무덩어리_한그루'] += int(uni.sum())
    for zi in range(sz):
        for xi in range(sx):
            gz, gx = z0-BZ0+zi, x0-BX0+xi; X, Z = x0+xi, z0+zi
            g, nw = int(G[gz, gx]), int(NEW[gz, gx])
            if nw == g and WLV[gz, gx] == -999: continue
            col = V[:, Z-Z0, X-X0]
            if int(gyV[Z-Z0, X-X0])-64 != g: n['판독과다른열_건너뜀'] += 1; continue
            mt = MATN[gz, gx]; ROCK = ST if mt < 0.35 else AN if mt < 1.0 else TU; cdq = CDN[gz, gx] > 0.6
            steep = max(abs(int(NEW[min(gz+1, SZ-1), gx])-int(NEW[max(gz-1, 0), gx])), abs(int(NEW[gz, min(gx+1, SX-1)])-int(NEW[gz, max(gx-1, 0)])))
            topwas = nm[col[g+64]]
            cover = []          # 원래 땅 위 풀·고사리·꽃·낙엽(검토: 걷히고 격자 풀이 심어짐) → 새 땅 위로 그대로 옮김
            for y in range(g+65, min(g+68, 384)):
                if col[y] != AIR and soft[col[y]] and not wat[col[y]]: cover.append(col[y])
                else: break
            if nw > g:
                for y in range(g+1, nw+1):
                    c_ = col[y+64]
                    if tp[c_] and not log[c_]: n['메움_잎묻음'] += 1          # 옆 나무 잎이 올라온 땅에 묻힘(덮어씀)
                    elif not (soft[c_] or c_ == AIR): n['메움_막힘_'+nm[c_]] += 1; continue
                    d_ = nw-y
                    if ROCKM[gz, gx]: b = MC if mt > 1.1 else CB if mt > 0.5 else AN if mt > -0.2 else ST      # 바위 무더기
                    elif d_ <= 1 and OUTCROP[gz, gx]: b = ROCK
                    elif d_ == 0: b = (GR if topwas in ('grass_block', 'dirt', 'podzol', 'moss_block') else ROCK) if steep <= 2 else ROCK if steep >= 4 else (CD if cdq else GR)
                    elif d_ <= 3: b = DI if steep < 4 else ROCK
                    else: b = ROCK if mt > 1.0 else ST
                    col[y+64] = b
                if nm[col[g+64]] == 'grass_block': col[g+64] = DI
                n['메움칸'] += nw-g
            else:
                for y in range(nw+1, g+3):
                    if col[y+64] != AIR and (soft[col[y+64]] or nat[col[y+64]]): col[y+64] = AIR; n['깎음칸'] += 1
                b = GR if steep <= 2 else (CD if cdq else GR) if steep <= 3 else ROCK
                if ROCKM[gz, gx]: b = MC if mt > 1.1 else CB if mt > 0.5 else AN if mt > -0.2 else ST      # 깎은 땅 위 바위
                elif WLV[gz, gx] > -999: b = CL if PONDN[gz, gx] > 1.1 else MU      # 못 바닥: 진흙 한 재질, 점토는 굽은 무리로만(검토: 85%)
                elif BED[gz, gx] and steep <= 3: b = GV if BEDN[gz, gx] > 1.15 else CD      # 마른 골 바닥: 거친 흙 무리, 한가운데만 자갈
                col[nw+64] = b
                if b in (GR, CD):
                    for k in (1, 2):
                        if not nat[col[nw-k+64]]: break
                        if nm[col[nw-k+64]] in ('stone', 'andesite', 'tuff', 'deepslate', 'granite', 'diorite', 'calcite'): col[nw-k+64] = DI
            if cover and nm[col[nw+64]] in ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'moss_block') and WLV[gz, gx] == -999 and not ROCKM[gz, gx]:
                for k_, c_ in enumerate(cover):
                    if nw+65+k_ < 384 and col[nw+65+k_] == AIR: col[nw+65+k_] = c_
                    else: break
                n['덮개옮김열'] += 1
            V[:, Z-Z0, X-X0] = col
    # 나무 한 그루 = 가장 가까운 밑동이 같은 칸들. 놓을 자리가 막힌 칸이 8% 넘는 나무는 구멍 난 채 두지 않고 통째로 걷는다.
    ny = mv_cells[0]+mv_d; ok = (ny >= 0) & (ny < 384)
    put = np.zeros(len(ny), bool); put[ok] = soft[V[ny[ok], mv_cells[1][ok], mv_cells[2][ok]]]
    if len(ny):
        bm = np.zeros((Zn, Xn), bool); bm[bz_, bx_] = True
        _, (oz2, ox2) = nd.distance_transform_edt(~bm, return_indices=True)
        gid = oz2[mv_cells[1], mv_cells[2]]*Xn+ox2[mv_cells[1], mv_cells[2]]
        u_, inv = np.unique(gid, return_inverse=True)
        tot_ = np.bincount(inv); bad_ = np.bincount(inv, weights=~put)
        drop = (bad_/tot_ > 0.08)[inv] | pondv[oz2[mv_cells[1], mv_cells[2]], ox2[mv_cells[1], mv_cells[2]]]      # 밑동이 못 자리면 걷음
        n['나무걷음_자리막힘_그루'] += int((bad_/tot_ > 0.08).sum()); n['나무걷음_자리막힘_칸'] += int(drop.sum())
        n['옮긴나무_그루'] += len(u_)
        put &= ~drop
    V[ny[put], mv_cells[1][put], mv_cells[2][put]] = mv_ids[put]
    MOVEDV = np.zeros(V.shape, bool); MOVEDV[ny[put], mv_cells[1][put], mv_cells[2][put]] = True
    n['나무칸놓음'] += int(put.sum()); n['나무칸못놓음_구멍'] += int((~put).sum()-n.get('_d', 0)) if False else 0
    # 드러난 옆면 흙 → 돌(이웃보다 3칸↑)
    nm, soft, leaf, log, tp, nat, wat, art = luts()
    dirtish = np.array([q in ('dirt', 'coarse_dirt', 'rooted_dirt', 'grass_block', 'podzol') for q in nm])
    topV = 383-np.argmax(nat[V][::-1], 0)
    Tfin = topV.copy(); Tfin[zi_, xi_] = NEW[np.ix_(zs[inz]-BZ0, xs[inx]-BX0)]+64      # 이웃 높이는 설계 높이로(옆 타일은 아직 얹기 전이라 경계 칸이 가파르게 잘못 보였음)
    FZ = CHG      # 바꾼 칸만(검토: 옆 안 바꾼 칸까지 돌로 바뀜)
    for zi in range(sz):
        for xi in range(sx):
            gz, gx = z0-BZ0+zi, x0-BX0+xi
            if not FZ[gz, gx]: continue
            Zv, Xv = z0+zi-Z0, x0+xi-X0; t_ = topV[Zv, Xv]
            lowest = min(Tfin[Zv+a, Xv+b] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if t_-lowest < 3: continue
            mt = MATN[gz, gx]; RK = ST if mt < 0.35 else AN if mt < 1.0 else TU
            for y in range(lowest+1, t_):
                if dirtish[V[y, Zv, Xv]]: V[y, Zv, Xv] = RK; n['옆면돌'] += 1
    # 못 물 채우기(물 높이까지, 그 칸의 풀·나무 줄기는 물로 바뀜 → 줄기 잃은 나무는 아래에서 걷힘)
    for zi in range(sz):
        for xi in range(sx):
            gz, gx = z0-BZ0+zi, x0-BX0+xi; lv = WLV[gz, gx]
            if lv == -999: continue
            Zv, Xv = z0+zi-Z0, x0+xi-X0
            for y in range(int(NEW[gz, gx])+1, lv+1):
                if not art[V[y+64, Zv, Xv]] or V[y+64, Zv, Xv] == AIR: V[y+64, Zv, Xv] = WA; n['못물칸'] += 1
    nm, soft, leaf, log, tp, nat, wat, art = luts()
    # 땅에 선 줄기를 잃은 나무 덩어리 걷기
    lf = tp[V] & ~log[V]; lg = log[V]; lf0 = tp[V0b] & ~log[V0b]; lg0 = log[V0b]
    lab_, k = nd.label(lf | lg, np.ones((3, 3, 3), bool)); lab0, k0 = nd.label(lf0 | lg0, np.ones((3, 3, 3), bool))
    if k:
        sup = ~(tp | soft | wat)
        def grounded(L_, K_, LG_, VV):
            gy_, gz_, gx_ = np.nonzero(LG_); okb = gy_ > 0; b_ = sup[VV[gy_[okb]-1, gz_[okb], gx_[okb]]]
            g_ = np.zeros(K_+1, bool); g_[np.unique(L_[gy_[okb][b_], gz_[okb][b_], gx_[okb][b_]])] = True; g_[0] = False; return g_
        anym = np.zeros(k+1, bool); anym[lab_[MOVEDV & (lab_ > 0)]] = True; anym[0] = False   # 2판(검토 A): 옮긴 칸이 든 덩어리도 봄
        S6 = nd.generate_binary_structure(3, 1)
        def leaning(L_, K_, VV, LG_):      # 원목 없는 잎 조각이 땅·벽에 기대 있나(12/10 정본 검토: 밑 땅을 깎으면 공중에 남음)
            t_ = np.zeros(K_+1, bool); t_[np.unique(L_[nd.binary_dilation(sup[VV], S6) & (L_ > 0)])] = True
            hl = np.zeros(K_+1, bool); hl[np.unique(L_[LG_ & (L_ > 0)])] = True; t_[0] = False; return t_ & ~hl
        okn = grounded(lab_, k, lg, V) | leaning(lab_, k, V, lg); ok0 = grounded(lab0, k0, lg0, V0b) | leaning(lab0, k0, V0b, lg0)
        fl_ = (lf | lg) & ~okn[lab_] & (ok0[lab0] | anym[lab_]) & ~protv[None]
        n['뜬나무걷음'] += int(fl_.sum()); V[fl_] = AIR
    return n
def chg_tiles():
    out = []
    for (x0, z0) in tiles():
        sx, sz = min(x0+T, BX1)-x0, min(z0+T, BZ1)-z0
        if CHG[z0-BZ0:z0-BZ0+sz, x0-BX0:x0-BX0+sx].any(): out.append((x0, z0, sx, sz))
    return out
if MODE == 'plan':
    if '--얹기' in sys.argv:
        tot = collections.Counter(); NT = G.copy()
        for (x0, z0, sx, sz) in chg_tiles():
            V, (X0, Z0) = L.read_box(x0-24, z0-24, x0+sx+23, z0+sz+23)
            tot += build(V, X0, Z0, x0, z0, sx, sz)
            nm, soft, leaf, log, tp, nat, wat, art = luts()
            v = V[:, z0-Z0:z0-Z0+sz, x0-X0:x0-X0+sx]; NT[z0-BZ0:z0-BZ0+sz, x0-BX0:x0-BX0+sx] = 383-np.argmax(nat[v][::-1], 0)-64
            print('얹기', x0, z0, dict(tot), flush=True)
        st['얹기'] = dict(tot); st['얹은뒤_설계높이와다른열'] = int((NT != NEW).sum())
        json.dump(st, open(OUT/'설계_수치.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
        print(json.dumps(st['얹기'], ensure_ascii=False), st['얹은뒤_설계높이와다른열'])
    sys.exit(0)
# ---------------------------------------------------------------- write
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 쓰지 않음')
LOCK = ROOT/'handoff/교신/세계잠금.md'; tag = '가운데'+REGN
if any('BearTycoon_W07_건축배치' in l for l in LOCK.read_text(encoding='utf8').splitlines() if l.startswith('| ') and '세계 |' not in l): sys.exit('다른 잠금 줄이 있어 쓰지 않음')
CT = chg_tiles()
regs = sorted({(x >> 9, z >> 9) for (x0, z0, sx, sz) in CT for x in (x0-24, x0+sx+24) for z in (z0-24, z0+sz+24)})
bk = WS/f'백업/15-2/{tag}_전/region'; bk.mkdir(parents=True, exist_ok=True)
for a, b in regs:
    f_ = L.AR/f'r.{a}.{b}.mca'
    if f_.exists() and not (bk/f_.name).exists(): shutil.copy2(f_, bk/f_.name)
if len(list(bk.glob('*.mca'))) < sum((L.AR/f'r.{a}.{b}.mca').exists() for a, b in regs): sys.exit('백업 개수 부족')
LOCK.write_text(LOCK.read_text(encoding='utf8').rstrip('\n')+f'\n| BearTycoon_W07_건축배치 | Max 15-2 | {time.strftime("%m-%d %H:%M")} | {tag} |\n', encoding='utf8')
tot = collections.Counter(); bad = 0
try:
    for (x0, z0, sx, sz) in CT:
        V, (X0, Z0) = L.read_box(x0-24, z0-24, x0+sx+23, z0+sz+23); V0 = V.copy()
        tot += build(V, X0, Z0, x0, z0, sx, sz)
        L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
        V2, _ = L.read_box(x0-24, z0-24, x0+sx+23, z0+sz+23)
        bad += int((V2 != V).sum()); print('씀', x0, z0, dict(tot), bad, flush=True)
        if bad: raise SystemExit(f'다시 읽기 불일치 {bad} — 멈춤(백업 {bk})')
finally:
    LOCK.write_text('\n'.join(l for l in LOCK.read_text(encoding='utf8').splitlines() if f'| {tag} |' not in l)+'\n', encoding='utf8')
res = dict(st, 쓴칸=dict(tot), 다시읽기불일치=bad, 백업=str(bk), 리전=[f'r.{a}.{b}.mca' for a, b in regs])
(WS/'QA/15-2').mkdir(parents=True, exist_ok=True)
json.dump(res, open(WS/'QA/15-2'/(tag+'_write.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False))
