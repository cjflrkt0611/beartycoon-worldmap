"""14-0 게임 확인 3차(12/03 사용자):
 A 박공집·탑 집 길: 박공집 벽을 따라 꺾여 돌던 길 → Y자(남서에서 오는 큰길이 한 점에서 박공집 남쪽 문 / 탑 집 쪽 두 갈래로 나뉨)
 B 고원(로비 길 범위, 지면 y160↑) 꽃 줄이기(약 1/4만 남김) + 키 작은 풀·키 큰 풀 덩어리 배치
 C 고원 거친 흙 → 잔디(맨 위)·흙(그 아래)
 D 경유 건축물(거석 고리·여행자 야영지·폐허 아치 문·길가 우물) 둘레 25칸: 이웃 높이 차 2↑ → 1칸 단차로, 한 칸 구덩이·혹 정리
지키는 것: 설치 건물 상자(+1칸), 물, 밭(밀·농지), 계단밭 상자, 나무 줄기·잎이 선 열(D), 남은 길(B·C·D)
실행: python -I CLI작업장/Source/14-0_3차.py [plan|write]"""
import sys, json, gzip, math, subprocess, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
S = lambda n, **p: io.REG.get(n, **p)
st = collections.Counter()
FLOWERS = {'dandelion', 'poppy', 'allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'wildflowers', 'pink_petals', 'torchflower', 'open_eyeblossom', 'closed_eyeblossom'}
PLANT = FLOWERS | {'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'sweet_berry_bush', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'sunflower', 'lilac', 'rose_bush', 'peony'}
isflower = lambda n: n in FLOWERS or n.endswith('tulip')
isplant = lambda n: n in PLANT or n.endswith(('tulip', '_sapling'))
class lut:
    def __init__(self, f): self.f = f; self.a = np.zeros(0, bool)
    def __getitem__(self, v):
        if len(self.a) < len(io.REG.names): self.a = np.array([bool(self.f(n)) for n in io.REG.names])
        return self.a[v]
SKIP = lut(lambda n: n in ('air', 'cave_air', 'water') or isplant(n) or n.endswith(('_leaves', '_log', '_wood', '_fence', '_sapling')))
AIRL = lut(lambda n: n in ('air', 'cave_air'))
PLL = lut(isplant); FLL = lut(isflower)
NAT = lut(lambda n: n in ('stone', 'andesite', 'diorite', 'granite', 'tuff', 'dirt', 'grass_block', 'coarse_dirt', 'gravel', 'rooted_dirt', 'podzol', 'moss_block', 'clay', 'sand', 'cobblestone', 'mossy_cobblestone') or n.endswith('_ore'))
TREEL = lut(lambda n: n.endswith(('_leaves', '_log', '_wood')))
WATL = lut(lambda n: n == 'water')
GR, DI, SB, CA = S('grass_block', snowy='false'), S('dirt'), S('stone_bricks'), S('cave_air')
SG = S('short_grass')
TGL, TGU = S('tall_grass', half='lower'), S('tall_grass', half='upper')
STAIR = lambda f: S('stone_brick_stairs', facing=f, half='bottom', shape='straight', waterlogged='false')
DIRS = {'east': (0, 1), 'west': (0, -1), 'south': (1, 0), 'north': (-1, 0)}
R = np.load(WS/'Editing/14-0/길.npz'); RX0, RZ0 = [int(v) for v in R['origin']]
ROAD, RH, VZ = R['ROAD'].copy(), R['RH'].astype(np.int32).copy(), R['VZ']
BOXM, wet, farm = R['BOXM'], R['wet'], R['farm']; SZ, SX = ROAD.shape
_, root = io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
BOXES = [(e['label'][1], {k: io.gint(e['box'][1], k) for k in ('x1', 'y1', 'z1', 'x2', 'y2', 'z2')}) for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1] if 'box' in e]
def boxmask(X0, Z0, shape, grow=0):
    m = np.zeros(shape, bool)
    for _, b in BOXES:
        x1, x2, z1, z2 = b['x1']-grow-X0, b['x2']+grow-X0, b['z1']-grow-Z0, b['z2']+grow-Z0
        if x2 < 0 or z2 < 0 or x1 >= shape[1] or z1 >= shape[0]: continue
        m[max(z1, 0):z2+1, max(x1, 0):x2+1] = True
    return m
def ground(V):
    s = ~SKIP[V]; return V.shape[0] - 1 - np.argmax(s[::-1], 0)
def write(V, V0, org):
    if MODE == 'write' and (V != V0).any(): L.write_box(V, V0, org, log=lambda *a: None)
# =============================================================== A) Y자 길
AX0, AZ0, AX1, AZ1 = 3080, 3030, 3170, 3120
V, (X0, Z0) = L.read_box(AX0, AZ0, AX1, AZ1); V0 = V.copy(); N = io.REG.names
oz, ox = Z0 - RZ0, X0 - RX0; hz, wx = V.shape[1], V.shape[2]
road = ROAD[oz:oz+hz, ox:ox+wx]; rh = RH[oz:oz+hz, ox:ox+wx]
G = ground(V) - 64
F = (3109, 3100)
ARMS = {'trunk_join': ([(3101, 3110), (3105, 3105), F], 2.0),
        'A_박공집문': ([F, (3117, 3096), (3124, 3092), (3129, 3088), (3130, 3084)], 1.5),
        'B_탑집': ([F, (3119, 3101), (3131, 3099), (3140, 3093), (3145, 3083), (3145, 3070), (3143, 3058), (3140, 3049)], 1.5)}
def spline(pts, n=12):
    p = np.array(pts, float); out = []
    P = np.vstack([p[0], p, p[-1]])
    for i in range(1, len(P)-2):
        p0, p1, p2, p3 = P[i-1], P[i], P[i+1], P[i+2]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t*t, t*t*t
            out.append(0.5*((2*p1) + (-p0+p2)*t + (2*p0-5*p1+4*p2-p3)*t2 + (-p0+3*p1-3*p2+p3)*t3))
    out.append(p[-1]); return np.array(out)
NEW = np.zeros((hz, wx), bool)
zz, xx = np.mgrid[0:hz, 0:wx]
nz_ = nd.gaussian_filter(np.random.default_rng(1409).standard_normal((hz, wx)), 2.0); nz_ /= nz_.std()
for nm, (pts, r) in ARMS.items():
    for cx, cz in spline(pts):
        NEW |= np.hypot(xx + X0 - cx, zz + Z0 - cz) <= r + 0.35 * nz_
bx1 = boxmask(X0, Z0, (hz, wx), 1)
NEW &= ~bx1
# 지울 옛 길: 박공집을 끼고 돌던 구간
OLDZ = (xx + X0 >= 3103) & (xx + X0 <= 3146) & (zz + Z0 >= 3047) & (zz + Z0 <= 3104) & ~((zz + Z0 >= 3101) & (xx + X0 <= 3104))
REM = road & OLDZ & ~NEW
st['A_지운옛길'] = int(REM.sum()); st['A_새길'] = int((NEW & ~road).sum())
# 새 길 높이 = 지금 땅, 이웃 차 2↑는 낮은 쪽 올림, 한 칸 구덩이 메움
K2 = (road & ~REM) | NEW
H2 = np.where(NEW & ~road, G, rh).astype(np.int32)
for it in range(40):
    ch = 0
    for dz, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        nb = np.roll(np.roll(H2, -dz, 0), -dx, 1); nk = np.roll(np.roll(K2, -dz, 0), -dx, 1)
        low = K2 & nk & (nb - H2 >= 2) & NEW
        H2[low] += 1; ch += int(low.sum())
    if not ch: break
for it in range(5):
    cnt = np.zeros((hz, wx), int); mn = np.full((hz, wx), 10**6)
    nkc = np.zeros((hz, wx), int)
    for dz, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        nb = np.roll(np.roll(H2, -dz, 0), -dx, 1); nk = np.roll(np.roll(K2, -dz, 0), -dx, 1)
        cnt += nk & (nb > H2); nkc += nk; mn = np.where(nk, np.minimum(mn, nb), mn)
    pit = K2 & NEW & (cnt == nkc) & (nkc >= 2)
    if not pit.any(): break
    H2[pit] = mn[pit]
gapn = 0.75 * nd.gaussian_filter(np.random.default_rng(1410).standard_normal((hz, wx)), 1.6) / 0.17 + 0.66 * np.random.default_rng(1411).standard_normal((hz, wx))
from scipy.stats import norm as _norm
edge = nd.distance_transform_edt(K2) <= 1
pg = np.where(edge, 0.36, 0.08)
GAPN = NEW & (gapn / gapn.std() > _norm.ppf(1 - pg))
rr = np.random.default_rng(1412).random((hz, wx))
PL3 = ['short_grass'] * 6 + ['tall_grass', 'fern']
# 1) 지울 옛 길 → 잔디(위 계단·반블록 걷음)
for z, x in zip(*np.nonzero(REM)):
    col = V[:, z, x]; y = int(rh[z, x]) + 64
    for k in range(1, 4):
        n = N[col[y+k]]
        if n.endswith(('_stairs', '_slab')): col[y+k] = io.AIR
    col[y] = GR
    if AIRL[col[y+1]] and rr[z, x] < 0.4:
        p_ = PL3[int(rr[z, x] * 1000) % len(PL3)]
        if p_ == 'tall_grass' and AIRL[col[y+2]]: col[y+1], col[y+2] = TGL, TGU
        else: col[y+1] = S('short_grass' if p_ == 'tall_grass' else p_)
    V[:, z, x] = col
# 2) 새 길 칠하기
for z, x in zip(*np.nonzero(NEW & ~road)):
    col = V[:, z, x]; y = int(H2[z, x]) + 64; g = int(G[z, x]) + 64
    for k in range(g + 1, y): col[k] = DI
    for k in range(1, 6):
        n = N[col[y+k]]
        if isplant(n) or n.endswith(('_stairs', '_slab', '_leaves', '_fence')) or n in ('dirt', 'grass_block', 'coarse_dirt', 'stone_bricks', 'dirt_path'): col[y+k] = io.AIR
        else: break
    if y < g:
        for k in range(y + 1, g + 1): col[k] = io.AIR
    col[y] = GR if GAPN[z, x] else SB
    V[:, z, x] = col; st['A_새길칠함'] += 1
# 3) 계단 다시: 길 칸 위 계단을 모두 걷고 한 칸 오르는 곳에 다시 놓음(마을 안)
for z, x in zip(*np.nonzero(K2)):
    y = int(H2[z, x]) + 65
    if N[V[y, z, x]] == 'stone_brick_stairs': V[y, z, x] = io.AIR
for z, x in zip(*np.nonzero(K2)):
    if not VZ[oz+z, ox+x]: continue
    for f, (dz, dx) in DIRS.items():
        z2, x2 = z+dz, x+dx
        if 0 <= z2 < hz and 0 <= x2 < wx and K2[z2, x2] and H2[z2, x2] == H2[z, x] + 1:
            V[int(H2[z, x]) + 65, z, x] = STAIR(f); st['A_계단'] += 1; break
ROAD[oz:oz+hz, ox:ox+wx] = K2; RH[oz:oz+hz, ox:ox+wx] = H2
st['A_바뀐칸'] = int((V != V0).sum())
write(V, V0, (X0, Z0)); VA = V.copy(); A_org = (X0, Z0)
if 'pic' in sys.argv:
    import importlib.util
    from PIL import Image, ImageDraw, ImageFont
    spec = importlib.util.spec_from_file_location('g', WS/'Source/09-2_그림.py'); gg = importlib.util.module_from_spec(spec); spec.loader.exec_module(gg)
    ft = ImageFont.truetype('malgun.ttf', 18)
    ims = []
    for W_ in (V0, V):
        W2 = W_[150+64:230+64].copy(); W2[PLL[W2]] = io.AIR
        im = gg.top_img(W2); ims.append(im.resize((im.width*5, im.height*5), Image.NEAREST))
    cv = Image.new('RGB', (ims[0].width*2+20, ims[0].height+34), (250, 250, 250)); d = ImageDraw.Draw(cv)
    for k, (tt, im) in enumerate(zip(('지금(박공집을 끼고 꺾임)', 'Y자(갈림점에서 두 갈래)'), ims)): cv.paste(im, (k*(im.width+20), 34)); d.text((k*(im.width+20)+6, 6), tt, fill=0, font=ft)
    cv.save(WS/'Preview/14-0/3차_Y길_위.png')
    row = []
    for W_ in (V0, V):
        W2 = W_[64+60:64+320].copy(); W2[PLL[W2]] = io.AIR
        row.append(gg.eye_img(W2, X0, 60, Z0, (3099.5, 196, 3120.5), 222, 26, W=640, H=400, fov=75, far=200))
    cv = Image.new('RGB', (1300, 440), (250, 250, 250)); d = ImageDraw.Draw(cv)
    for k, (tt, im) in enumerate(zip(('지금', 'Y자'), row)): cv.paste(im, (k*660, 36)); d.text((k*660+6, 6), tt, fill=0, font=ft)
    cv.save(WS/'Preview/14-0/3차_Y길_눈높이.png'); print('그림')
del V, V0
# =============================================================== D) 경유 건축물 둘레 단차
WAYP = ('거석 고리', '여행자 야영지', '폐허 아치 문', '길가 우물')
for lab, b in BOXES:
    if lab not in WAYP or not (2500 < b['x1'] < 3700 and 2800 < b['z1'] < 3500) or (b['x1'], b['z1']) == (3223, 3227): continue
    M = 25
    V, (X0, Z0) = L.read_box(b['x1']-M-4, b['z1']-M-4, b['x2']+M+4, b['z2']+M+4); V0 = V.copy(); N = io.REG.names
    hz, wx = V.shape[1:]
    H = (ground(V) - 64).astype(np.int32)
    box = np.zeros((hz, wx), bool); box[b['z1']-Z0:b['z2']-Z0+1, b['x1']-X0:b['x2']-X0+1] = True
    oz, ox = Z0 - RZ0, X0 - RX0
    rd_ = np.zeros((hz, wx), bool); z0_, x0_ = max(oz, 0), max(ox, 0)
    rd_[z0_-oz:min(oz+hz, SZ)-oz, x0_-ox:min(ox+wx, SX)-ox] = ROAD[z0_:oz+hz, x0_:ox+wx]
    tcol = TREEL[V].any(0) & (TREEL[V] & (np.arange(V.shape[0])[:, None, None] > (H + 64)[None])).any(0)
    wcol = WATL[V].any(0)
    FIX = nd.binary_dilation(box, iterations=1) | ~(nd.distance_transform_edt(~box) <= M) | rd_ | nd.binary_dilation(tcol, iterations=1) | wcol | boxmask(X0, Z0, (hz, wx), 1)
    T = H.astype(float).copy()
    for it in range(60):
        nb = [np.roll(T, s_, a) for a in (0, 1) for s_ in (1, -1)]
        mx, mn = np.maximum.reduce(nb), np.minimum.reduce(nb)
        lo, hi = mx - 1, mn + 1
        T2 = np.where(lo <= hi, np.clip(T, lo, hi), np.round((lo + hi) / 2))
        if it % 3 == 2:                                                 # 한 칸 구덩이·혹
            T2 = np.where(mn - T2 >= 1, mn, T2); T2 = np.where(T2 - mx >= 1, mx, T2)
        T2[FIX] = H[FIX]; T2[[0, -1], :] = H[[0, -1], :]; T2[:, [0, -1]] = H[:, [0, -1]]
        if np.array_equal(T2, T): break
        T = T2
    T = np.clip(np.round(T).astype(np.int32), H - 4, H + 4)
    ch = 0
    for z, x in zip(*np.nonzero(T != H)):
        col = V[:, z, x]; g, t = int(H[z, x]) + 64, int(T[z, x]) + 64
        top_plant = col[g+1] if PLL[col[g+1]] and N[col[g+1]] != 'tall_grass' else io.AIR
        if t > g:
            for k in range(g, t): col[k] = DI
            col[t] = GR
        else:
            if not all(NAT[col[k]] or PLL[col[k]] or AIRL[col[k]] for k in range(t + 1, g + 3)): continue
            for k in range(t + 1, g + 3):
                if not AIRL[col[k]]: col[k] = io.AIR
            col[t] = GR; col[t-1] = DI if NAT[col[t-1]] else col[t-1]
        if AIRL[col[t+1]]: col[t+1] = top_plant
        V[:, z, x] = col; ch += 1
    # 다시 재기
    H3 = ground(V) - 64
    zone = ~nd.binary_dilation(box, iterations=1) & (nd.distance_transform_edt(~box) <= M)
    d2 = sum(int(((np.abs(np.diff(H3, axis=a)) >= 2) & (zone[:-1] & zone[1:] if a == 0 else zone[:, :-1] & zone[:, 1:])).sum()) for a in (0, 1))
    d2b = sum(int(((np.abs(np.diff(H, axis=a)) >= 2) & (zone[:-1] & zone[1:] if a == 0 else zone[:, :-1] & zone[:, 1:])).sum()) for a in (0, 1))
    st[f'D_{lab}_{b["x1"]}'] = dict(바꾼열=ch, 차2이상_전=d2b, 차2이상_후=d2)
    write(V, V0, (X0, Z0))
    del V, V0
# =============================================================== B·C) 고원 꽃·풀·거친 흙 (타일)
rngB = np.random.default_rng(1413)
for tz in range(RZ0, RZ0+SZ, 512):
    for tx in range(RX0, RX0+SX, 512):
        x1, z1 = min(tx+511, RX0+SX-1), min(tz+511, RZ0+SZ-1)
        V, (X0, Z0) = L.read_box(tx, tz, x1, z1); V0 = V.copy(); N = io.REG.names
        if MODE != 'write':                                             # 시험: A에서 바꾼 상자를 겹쳐 봄
            ax0, az0 = A_org
            sx0, sz0 = max(ax0, X0), max(az0, Z0); sx1, sz1 = min(ax0+VA.shape[2], X0+V.shape[2]), min(az0+VA.shape[1], Z0+V.shape[1])
            if sx0 < sx1 and sz0 < sz1: V[:, sz0-Z0:sz1-Z0, sx0-X0:sx1-X0] = VA[:, sz0-az0:sz1-az0, sx0-ax0:sx1-ax0]; V0 = V.copy()
        hz, wx = V.shape[1:]; oz, ox = Z0 - RZ0, X0 - RX0; hh, ww = min(hz, SZ-oz), min(wx, SX-ox)
        def gl(a): o = np.zeros((hz, wx), a.dtype); o[:hh, :ww] = a[oz:oz+hh, ox:ox+ww]; return o
        inside = gl(np.ones((SZ, SX), bool))
        g = ground(V)
        keep = gl(ROAD); fm = gl(farm); wt = gl(wet)
        bx = boxmask(X0, Z0, (hz, wx), 2)
        terr = np.zeros((hz, wx), bool)
        for ax_, az_, bx_, bz_ in ((3220, 2769, 3458, 2994), (3207, 2990, 3228, 3012)):
            a1, a2, c1, c2 = max(ax_-X0, 0), min(bx_-X0, wx-1), max(az_-Z0, 0), min(bz_-Z0, hz-1)
            if a1 <= a2 and c1 <= c2: terr[c1:c2+1, a1:a2+1] = True
        ZONE = inside & (g >= 160 + 64) & ~keep & ~fm & ~wt & ~bx & ~terr
        gi = g[None].astype(np.int64)
        topb = np.take_along_axis(V, gi, 0)[0]; up1 = np.take_along_axis(V, gi + 1, 0)[0]; up2 = np.take_along_axis(V, gi + 2, 0)[0]
        # C) 거친 흙: 맨 위 4칸
        CD = lut(lambda n: n == 'coarse_dirt')
        ZC = inside & (g >= 150 + 64) & ~keep & ~fm & ~wt & ~boxmask(X0, Z0, (hz, wx), 0) & ~terr
        for k in range(0, 9):
            lay = np.take_along_axis(V, gi - k, 0)[0]
            m = ZC & CD[lay]
            if m.any():
                zs, xs = np.nonzero(m); V[g[zs, xs] - k, zs, xs] = GR if k == 0 else DI
                st['C_거친흙_정리'] += int(m.sum())
        topb = np.take_along_axis(V, gi, 0)[0]
        isgrass = topb == GR
        # B) 꽃 줄이기: 덩어리 잡음 위쪽 25%만 남김, 나머지 → 짧은 풀 60% / 빈칸
        nB = nd.gaussian_filter(rngB.standard_normal((hz, wx)), 3.0); nB /= nB.std() + 1e-6
        fl = ZONE & FLL[up1]
        drop = fl & (nB < 0.67)
        zs, xs = np.nonzero(drop); r_ = rngB.random(len(zs))
        V[g[zs, xs] + 1, zs, xs] = np.where(r_ < 0.6, SG, io.AIR); st['B_꽃_줄임'] += int(drop.sum()); st['B_꽃_남김'] += int((fl & ~drop).sum())
        up1 = np.take_along_axis(V, gi + 1, 0)[0]
        # 풀: 덩어리 잡음으로 짧은 풀 ~28%, 큰 풀 ~7%(빈 잔디 칸에만)
        nG = nd.gaussian_filter(rngB.standard_normal((hz, wx)), 2.5); nG /= nG.std() + 1e-6
        rnd = rngB.random((hz, wx))
        bare = ZONE & isgrass & AIRL[up1]
        tall = bare & AIRL[up2] & (nG > 1.0) & (rnd < 0.45)
        short = bare & ~tall & (((nG > 0.1) & (rnd < 0.55)) | (rnd < 0.10))
        zs, xs = np.nonzero(tall); V[g[zs, xs] + 1, zs, xs] = TGL; V[g[zs, xs] + 2, zs, xs] = TGU
        zs, xs = np.nonzero(short); V[g[zs, xs] + 1, zs, xs] = SG
        st['B_큰풀_새로'] += int(tall.sum()); st['B_짧은풀_새로'] += int(short.sum())
        up1 = np.take_along_axis(V, gi + 1, 0)[0]
        st['B_고원칸'] += int(ZONE.sum()); st['B_후_꽃'] += int((ZONE & FLL[up1]).sum())
        st['B_후_짧은풀'] += int((ZONE & (up1 == SG)).sum()); st['B_후_큰풀'] += int((ZONE & (up1 == TGL)).sum())
        st['BC_바뀐칸'] += int((V != V0).sum())
        write(V, V0, (X0, Z0))
        del V, V0
for k in ('B_후_꽃', 'B_후_짧은풀', 'B_후_큰풀'): st[k + '_비율%'] = round(100 * st[k] / max(st['B_고원칸'], 1), 1)
print(json.dumps(st, ensure_ascii=False, default=int))
json.dump(st, open(WS/f'QA/14-0/3차{"" if MODE == "write" else "_시험"}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=int)
if MODE == 'write':
    out = dict(R); out['ROAD'] = ROAD; out['RH'] = RH
    np.savez_compressed(WS/'Editing/14-0/길.npz', **out)
