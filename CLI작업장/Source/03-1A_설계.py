"""03-1A 설계: 판독 높이맵으로 설계 높이장·보존 마스크·미리보기 그림을 만든다. 월드는 열지 않는다.
입력: Editing/03-1A_{ground,top,fluid,cls,lava}.npy
출력: Editing/03-1A_현황.npz, Editing/03-1A_설계높이.npy (int16 [2048,6000]; 핵심+확장 전체),
      Editing/03-1A_설계높이_핵심.npy, Editing/03-1A_설계층.npz, Preview/03-1A_*.png, Editing/03-1A_설계수치.json
실행: python -I Source/03-1A_설계.py
"""
from pathlib import Path
import json
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont

WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; PV = WS/'Preview'
g0 = np.load(ED/'03-1A_ground.npy').astype(np.int32)
top = np.load(ED/'03-1A_top.npy').astype(np.int32)
fl = np.load(ED/'03-1A_fluid.npy').astype(np.int32)
cls = np.load(ED/'03-1A_cls.npy'); lava = np.load(ED/'03-1A_lava.npy')
H, W = g0.shape
ZZ, XX = np.mgrid[0:H, 0:W]
wet = fl > g0
OUT = {}

# ---------------- 바다·해안 ----------------
lab, _ = ndi.label(wet & ~lava)
sea = np.isin(lab, list(set(np.unique(lab[0, :])) - {0}))
land = ~sea
dsea = ndi.distance_transform_edt(land)          # 육지 칸 → 가장 가까운 바다까지 거리
coastZ = np.array([(np.nonzero(sea[:, x])[0].max()+1 if sea[:, x].any() else 0) for x in range(W)])
coastline = land & ndi.binary_dilation(sea)

# ---------------- 보존 마스크 ----------------
def dil(m, r):
    return ndi.distance_transform_edt(~m) <= r if r > 0 else m
P = {}
labv, _ = ndi.label(g0 >= 90); cone = labv == labv[1204, 1053]
P['화산 원뿔(Y≥90)+24'] = dil(cone, 24)
P['용암·미니화산+16'] = dil(lava & wet, 16)
inl = wet & ~lava & ~sea
labi, ni = ndi.label(inl)
lake = np.zeros_like(inl)
for i in range(1, ni+1):
    pass
lake = labi == labi[1480, 2880]
P['황혼 운석호(수면Y72)+32'] = dil(lake, 32)
P['기타 내륙수(하천·습지)+16'] = dil(inl & ~lake, 16)
shrine = (cls == 8) & (XX >= 2480) & (XX <= 2780) & (ZZ >= 1480)
P['황혼 사당·충돌구 인공부+32'] = dil(shrine, 32)
fort = (XX >= 4322) & (XX <= 4649) & (ZZ >= 459) & (ZZ <= 749)
P['툰드라 성채 부지+24'] = dil(fort, 24)
blade = (cls == 2) & (g0 >= 120) & ~wet
P['얼음 칼날(얼음, Y≥120)+12'] = dil(blade, 12)
plat = (XX >= 4500) & (XX <= 5700) & (ZZ >= 1330) & (g0 >= 222)
P['바람 고원 정상(Y≥222)+8'] = dil(plat, 8) & (g0 >= 200) | dil(plat, 2)   # 벽 밑동(낮은 칸)은 제외: 능선이 벽에 붙도록
R3 = [(4555, 370), (4660, 540), (4740, 700), (4790, 880), (4795, 1040), (4775, 1150), (4752, 1262), (4752, 1355)]
def segdist(pts, X, Z):
    d = np.full(X.shape, 1e9)
    for (x1, z1), (x2, z2) in zip(pts[:-1], pts[1:]):
        vx, vz = x2-x1, z2-z1; L2 = vx*vx+vz*vz
        t = np.clip(((X-x1)*vx+(Z-z1)*vz)/L2, 0, 1)
        d = np.minimum(d, np.hypot(X-(x1+t*vx), Z-(z1+t*vz)))
    return d
win = (slice(200, 1500), slice(4400, 4950))
r3d = np.full((H, W), 1e9); r3d[win] = segdist(R3, XX[win], ZZ[win])
P['3차 산맥 능선띠 ±60'] = r3d <= 60
P['인공 재질(길·다리·패드 등)+4'] = dil(cls == 8, 4)
pres = np.zeros((H, W), bool)
for m in P.values(): pres |= m
pres |= sea
PLAT = P['바람 고원 정상(Y≥222)+8']
pres_ramp = pres & ~PLAT                         # 고원은 벽에 능선이 직접 닿게: 경사 완충 없음
dpres = ndi.distance_transform_edt(~pres_ramp)
wpres = np.clip(dpres/24.0, 0, 1)                # 마스크 밖 24블록에 걸쳐 0→1
wpres = wpres*wpres*(3-2*wpres)*(~PLAT)

# ---------------- 노이즈 ----------------
rng = np.random.default_rng(31)
def vnoise(wl):
    gh, gw = H//wl+3, W//wl+3
    base = rng.standard_normal((gh, gw))
    z = ndi.zoom(base, wl, order=3)[:H, :W]
    return z/np.abs(z).max()
n48, n128, n320 = vnoise(48), vnoise(128), vnoise(320)
warp = vnoise(160)

# ---------------- 능선 높이장 ----------------
def ridge_field(ridges, box):
    zs, xs = box
    X, Z = XX[zs, xs].astype(float), ZZ[zs, xs].astype(float)
    Xw = X + 45*warp[zs, xs]; Zw = Z + 45*np.roll(warp, 700, 1)[zs, xs]   # 지맥·골짜기 굴곡
    out = np.full(X.shape, -1e9)
    k = 1.0 + 0.25*n320[zs, xs]                   # 구간별 사면 폭 변화
    for pts in ridges:
        for (x1, z1, y1), (x2, z2, y2) in zip(pts[:-1], pts[1:]):
            vx, vz = x2-x1, z2-z1; L2 = vx*vx+vz*vz
            t = np.clip(((Xw-x1)*vx+(Zw-z1)*vz)/L2, 0, 1)
            r = np.hypot(Xw-(x1+t*vx), Zw-(z1+t*vz))*1.0/k
            yc = y1+(y2-y1)*(t*t*(3-2*t))
            # 능선부(±50) 1:1.7, 상부 사면(50–200) 1:2.4, 하부(200+) 1:4
            drop = np.where(r < 50, r/1.7, np.where(r < 200, 29.4+(r-50)/2.4, 91.9+(r-200)/4.0))
            out = np.maximum(out, yc-drop)
    return out

def coast_cap(d, wb, whb, s_low, s_up):
    """설정집 2.7: 모래사장 wb (63→67), 해안 구릉대 whb (67→83), 북사면 하부 1:s_low (→Y150), 상부 1:s_up."""
    c = np.where(d < wb, 63+4*d/wb, 67+16*np.clip((d-wb)/whb, 0, 1))
    # 구릉대 위쪽은 거리장을 굴곡시키고 경사를 구간마다 바꿔 등고선이 해안과 평행한 직선 띠가 되지 않게 한다
    if np.ndim(d) == 2:
        t = np.clip((d-(wb+whb))/60, 0, 1)
        d = d + t*(34*n128+14*n48)
        s_low = s_low*(1+0.22*n320); s_up = s_up*(1+0.22*np.roll(n320, 900, 1))
    e = d-(wb+whb)
    lowlen = (150-83)*s_low
    c = np.where(e > 0, 83+np.minimum(e, lowlen)/s_low + np.maximum(e-lowlen, 0)/s_up, c)
    return c

# 핵심층 능선 (X,Z,Y)
E1 = [(4835, 1040, 232), (4960, 1085, 214), (5100, 1120, 236), (5245, 1160, 250), (5400, 1170, 214), (5530, 1185, 168)]
LINK = [(5245, 1160, 250), (5215, 1280, 224), (5170, 1395, 212)]
# C1은 NW 고원 동쪽 벽(Z≈1470)에서 출발 → 3차 다리(X4752, Z1270–1349) 아래 골짜기는 열어 둔다
# 끝점은 고원 벽 안쪽(마스크 안)까지 늘려, 굴곡(warp) 때문에 능선이 벽 앞에서 끊기지 않게 한다
C1A = [(4770, 1485, 224), (4818, 1470, 224), (4940, 1425, 212), (5050, 1392, 202), (5170, 1395, 212), (5292, 1452, 226), (5345, 1470, 226)]
C1B = [(4770, 1485, 236), (4818, 1470, 236), (4940, 1425, 222), (5050, 1392, 214), (5170, 1395, 222), (5292, 1452, 230), (5345, 1470, 230)]
# E1 북사면 지맥(해안 쪽으로 내려가는 돌출 능선, 간격 불규칙)
SPURS = [[(4960, 1085, 212), (5010, 930, 160), (5040, 820, 110)],
         [(5170, 1140, 225), (5290, 990, 165), (5350, 900, 115)],
         [(5400, 1170, 200), (5560, 1060, 130)],
         [(5100, 1120, 236), (5080, 1240, 180)]]
BRIDGE = [(4752, 1262), (4752, 1355)]
# 확장층 능선: 화산 북쪽 낮은 설산 구릉
S0W = [(380, 610, 82), (560, 560, 104), (760, 565, 86), (950, 515, 128), (1120, 548, 96), (1300, 568, 138), (1470, 522, 100), (1590, 450, 80)]

def smin(a, b, k=10.0):
    h = np.clip(0.5+0.5*(b-a)/k, 0, 1)
    return b*(1-h)+a*h-k*h*(1-h)

def build(c1, tcut=False):
    g = g0.astype(float)
    # --- 핵심층: 올리기만 ---
    boxc = (slice(700, 1700), slice(4650, 5800))
    rf = np.full((H, W), -1e9); rf[boxc] = ridge_field([E1, LINK, c1] + SPURS, boxc)
    amp = np.clip((rf-80)/100, 0, 1)
    rfn = rf + amp*(6*n48+12*n128+16*n320)
    # 다리 골짜기 보존: 다리에서 220블록에 걸쳐 올림량 0→1
    bd = np.full((H, W), 1e9); bd[boxc] = segdist(BRIDGE, XX[boxc], ZZ[boxc])
    wb_ = np.clip((bd-30)/220, 0, 1); wb_ = wb_*wb_*(3-2*wb_)
    zf = np.clip((1450-ZZ)/70, 0, 1)                 # 골짜기(Z≤1380) 쪽에만 적용, C1 어깨(Z≥1450)는 영향 없음
    wb_ = 1-(1-wb_)*zf
    capc = coast_cap(dsea, 25, 150, 3.0, 2.0)
    want = smin(rfn, capc, 14)
    want = want + np.clip((want-95)/60, 0, 1)*(4*np.roll(n48, 333, 0)+7*np.roll(n128, 555, 1))   # 상한면이 평면으로 남지 않게
    corez = (XX >= 4700) & (ZZ < 1700)
    corez = corez*np.clip((1620-ZZ)/100, 0, 1)        # 고원 사이 남쪽 골짜기(Z1540+)는 메우지 않는다
    dc = np.where(land, np.maximum(want-g, 0), 0)*corez*wpres*wb_
    # --- 확장층 ---
    boxw = (slice(250, 900), slice(250, 1800))
    rw = np.full((H, W), -1e9); rw[boxw] = ridge_field([S0W], boxw)
    rw = rw + np.clip((rw-70)/50, 0, 1)*(4*n48+7*n128+8*n320)
    wantw = smin(rw, coast_cap(dsea, 25, 150, 3.0, 2.0), 10)
    dvol = np.where((XX < 2000) & land, np.maximum(wantw-g, 0), 0)
    # 황혼 북쪽(만 안쪽 해안): 모래사장 20, 구릉대 100, 그 위 1:2 → 깎기만
    capt = coast_cap(dsea, 20, 100, 2.0, 2.0)
    # 툰드라 북면: 모래·암반 15, 구릉대 60, 그 위 1:1.5 → 깎기만 (확인 요청 2)
    capu = coast_cap(dsea, 15, 60, 1.5, 1.5)
    wx_t = np.clip((XX-2050)/80, 0, 1)*np.clip((3450-XX)/80, 0, 1)
    wx_u = np.clip((XX-3400)/80, 0, 1)*np.clip((4700-XX)/100, 0, 1)
    nz = np.clip((1000-ZZ)/150, 0, 1)*np.clip((320-dsea)/80, 0, 1)*land   # 남쪽·내륙 끝은 부드럽게 0으로
    nzu = nz*np.clip((160-dsea)/60, 0, 1)            # 툰드라: 해안 밑동(바다에서 160 안)만 깎는다. 칼날·능선 본체는 그대로
    dlow = np.minimum(capt-g, 0)*wx_t*nz + (np.minimum(capu-g, 0)*wx_u*nzu if tcut else 0)
    dexp = (dvol + dlow)*wpres
    return g, dc, dexp

def finish(g, d):
    h = g + d
    ch = np.abs(d) >= 0.5
    zone = ndi.binary_dilation(ch, iterations=4) & ~pres
    hr = np.round(h)
    for _ in range(25):                       # 단차 상한(인접 3)
        # 마스크 칸(고원 벽 등)은 이웃 계산에서 뺀다 → 벽 밑동 높이가 능선 쪽으로 번지지 않게
        lo = ndi.minimum_filter(np.where(pres, 1e4, hr), 3); hi = ndi.maximum_filter(np.where(pres, -1e4, hr), 3)
        hr = np.where(zone, np.clip(hr, hi-3, lo+3), hr)
        hr = np.clip(hr, np.floor(np.minimum(h, g)), np.ceil(np.maximum(h, g)))   # 현황과 설계값 사이에서만 (마스크 쪽으로 번지지 않게)
    raise_ok = d >= 0
    hr = np.where(zone & raise_ok, np.maximum(hr, g), hr)
    hr = np.where(zone & ~raise_ok, np.minimum(hr, g), hr)
    hr = np.where(pres, g, hr)
    return hr.astype(np.int16)

g, dc, dexp = build(C1A)
h_core = finish(g, dc)
h_all = finish(g, dc+dexp)
_, dcB, _ = build(C1B)
_, _, dexpA = build(C1A, tcut=True)
h_allA = finish(g, dc+dexpA)
np.save(ED/'03-1A_설계높이_툰드라축소안.npy', h_allA)
h_coreB = finish(g, dcB)
np.save(ED/'03-1A_설계높이.npy', h_all); np.save(ED/'03-1A_설계높이_핵심.npy', h_core)
np.save(ED/'03-1A_설계높이_핵심_C1정상안.npy', h_coreB)
np.savez_compressed(ED/'03-1A_현황.npz', ground=g0.astype(np.int16), top=top.astype(np.int16), fluid=fl.astype(np.int16),
                    cls=cls, lava=lava, sea=sea, coastZ=coastZ, dsea=dsea.astype(np.float32), preserve=pres,
                    **{f'mask_{i}': m for i, m in enumerate(P.values())})
OUT['마스크'] = {k: int(m.sum()) for k, m in P.items()}

# ---------------- 수치 ----------------
def regions(diff):
    zz, xx = np.nonzero(diff)
    return sorted({f'r.{x//512}.{z//512}.mca' for x, z in zip(xx[::7], zz[::7])} |
                  {f'r.{x//512}.{z//512}.mca' for x, z in zip(xx, zz)}, key=lambda s: (int(s.split('.')[2]), int(s.split('.')[1])))
dcore = h_core != g0
dall = h_all != g0
dexp_only = dall & ~dcore
OUT['핵심층 리전'] = regions(dcore); OUT['확장층 리전(핵심층 외 추가분)'] = sorted(set(regions(dexp_only)) - set(OUT['핵심층 리전']))
OUT['확장층 리전(전체)'] = regions(dexp_only)
OUT['C1정상안 리전'] = regions(h_coreB != g0)
def stat(m, h):
    dd = h.astype(int)-g0
    return dict(칸=int(m.sum()), 올림칸=int((dd > 0).sum() if m is None else (dd[m] > 0).sum()), 깎음칸=int((dd[m] < 0).sum()),
                최대올림=int(dd[m].max()) if m.any() else 0, 최대깎음=int(dd[m].min()) if m.any() else 0,
                마스크안변경=int((m & pres).sum()), 바다칸변경=int((m & sea).sum()))
OUT['핵심층'] = stat(dcore, h_core)
zw = dexp_only & (XX < 2050); zt = dexp_only & (XX >= 2050) & (XX < 3450); zu = dexp_only & (XX >= 3450)
OUT['확장-화산북'] = stat(zw, h_all); OUT['확장-황혼북'] = stat(zt, h_all); OUT['확장-툰드라북'] = stat(zu, h_all)
zuA = (h_allA != g0) & ~dcore & (XX >= 3450)
OUT['확장-툰드라북(축소안)'] = stat(zuA, h_allA)
OUT['툰드라축소안 추가 리전'] = sorted(set(regions(zuA)) - set(regions(dall)))
def slope_hist(h, m):
    hf = ndi.uniform_filter(h.astype(float), 3)
    gx = (np.roll(hf, -4, 1)-np.roll(hf, 4, 1))/8; gz = (np.roll(hf, -4, 0)-np.roll(hf, 4, 0))/8
    s = np.hypot(gx, gz)[m]
    b = [0, 1/6, 1/3, 1/2, 1/1.2, 1, 99]
    c, _ = np.histogram(s, b); c = c/c.sum()*100
    return {'<1:6': round(c[0], 1), '1:6–1:3': round(c[1], 1), '1:3–1:2': round(c[2], 1), '1:2–1:1.2': round(c[3], 1), '1:1.2–1:1': round(c[4], 1), '>1:1': round(c[5], 1)}
OUT['경사분포_핵심(변경칸)'] = slope_hist(h_core, dcore)
OUT['경사분포_확장(변경칸)'] = slope_hist(h_all, dexp_only)
OUT['경사분포_툰드라북_현황(축소안 범위)'] = slope_hist(g0, zuA)
OUT['경사분포_툰드라북_축소안'] = slope_hist(h_allA, zuA)
def peaks(h, pts):
    return [(x, z, int(h[z-6:z+7, x-6:x+7].max()), round(float(dsea[z, x]))) for x, z, _ in pts]
OUT['능선 실측(설계 후 최고Y, 바다거리)'] = {'E1': peaks(h_core, E1), 'LINK': peaks(h_core, LINK), 'C1(어깨안)': peaks(h_core, C1A),
                                         'C1(정상안)': peaks(h_coreB, C1B), 'S0-서': peaks(h_all, S0W)}
# 단차
def maxstep(h, m):
    hh = h.astype(int)
    ax = np.abs(np.diff(hh, axis=1)); a0 = np.abs(np.diff(g0, axis=1)); mx = (m[:, 1:] | m[:, :-1]) & ~(sea[:, 1:] | sea[:, :-1])
    az = np.abs(np.diff(hh, axis=0)); b0 = np.abs(np.diff(g0, axis=0)); mz = (m[1:, :] | m[:-1, :]) & ~(sea[1:, :] | sea[:-1, :])
    nx = (ax > np.maximum(a0, 3)) & mx; nz_ = (az > np.maximum(b0, 3)) & mz      # 설계로 새로 생기거나 커진 단차
    zz, xx = np.nonzero(nx)
    inc = ax-a0
    where = [(int(x), int(z), int(ax[z, x]), int(inc[z, x])) for z, x in zip(zz, xx) if inc[z, x] >= 5][:12]
    return dict(새단차_최대=int(max(ax[nx].max(initial=0), az[nz_].max(initial=0))), 새단차4이상_칸=int(nx.sum()+nz_.sum()),
                비율=round(float((nx.sum()+nz_.sum())/(mx.sum()+mz.sum())*100), 3), 큰단차예=where)
OUT['단차_핵심'] = maxstep(h_core, dcore); OUT['단차_전체'] = maxstep(h_all, dall)
OUT['해안선(X별 마지막 바다Z+1, 100간격)'] = {int(x): int(coastZ[x]) for x in range(300, 5900, 100)}
(ED/'03-1A_설계수치.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=int), encoding='utf8')
print(json.dumps(OUT, ensure_ascii=False, indent=1, default=int))

# ---------------- 그림 ----------------
try:
    FONT = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 16); FS = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 12)
except Exception:
    FONT = FS = ImageFont.load_default()
STOPS = np.array([[0, 70, 120, 90], [0.15, 110, 150, 90], [0.35, 150, 140, 100], [0.6, 170, 165, 160], [0.8, 225, 225, 230], [1, 255, 255, 255]])
def colorize(h, step=1):
    h = h[::step, ::step].astype(float)
    gz, gx = np.gradient(h)
    shade = np.clip(0.85-0.06*gx*step/1-0.08*gz*step/1, 0.45, 1.25)
    t = np.clip((h-40)/(320-40), 0, 1)
    rgb = np.stack([np.interp(t, STOPS[:, 0], STOPS[:, i]) for i in (1, 2, 3)], -1)*shade[..., None]
    s = sea[::step, ::step]; rgb[s] = np.stack([30+0*h[s], 70+0.8*np.clip(h[s]-20, 0, 45), 150+np.clip(h[s]-20, 0, 45)], -1)
    wt = (wet & ~sea)[::step, ::step]; rgb[wt & ~lava[::step, ::step]] = [60, 110, 200]; rgb[wt & lava[::step, ::step]] = [230, 90, 20]
    return rgb

def plan(h, name, title, overlay=True):
    st = 3
    rgb = colorize(h, st)
    hs = h[::st, ::st].astype(int)
    for lvl in range(80, 320, 20):
        e = hs >= lvl; edge = (e ^ np.roll(e, 1, 0)) | (e ^ np.roll(e, 1, 1)); edge[0] = edge[:, 0] = False
        rgb[edge] = rgb[edge]*0.55
    if overlay:
        pm = (pres & ~sea)[::st, ::st]
        pe = pm ^ ndi.binary_erosion(pm)
        rgb[pm] = rgb[pm]*0.75+np.array([120, 40, 160])*0.25
        rgb[pe] = [150, 30, 170]
        cl = ndi.binary_dilation(coastline[::st, ::st])
        rgb[cl] = [255, 220, 0]
    im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255)))
    pad = 34
    can = Image.new('RGB', (im.width, im.height+pad+26), (250, 250, 248)); can.paste(im, (0, pad))
    d = ImageDraw.Draw(can)
    d.text((6, 6), title, fill=(20, 20, 20), font=FONT)
    for x in range(0, W, 500):
        d.line([(x/st, pad), (x/st, pad+6)], fill=(0, 0, 0)); d.text((x/st+2, pad+im.height+4), f'X{x}', fill=(0, 0, 0), font=FS)
    for z in range(0, H, 500):
        d.line([(0, pad+z/st), (8, pad+z/st)], fill=(0, 0, 0)); d.text((10, pad+z/st-7), f'Z{z}', fill=(0, 0, 0), font=FS)
    if overlay:
        # 층 경계
        d.line([(4700/st, pad), (4700/st, pad+1700/st)], fill=(255, 60, 60), width=2)
        d.text((4710/st, pad+1550/st), '← 확장층 | 핵심층 →', fill=(200, 0, 0), font=FS)
        d.text((W/st-470, 6), '노랑=실제 해안선  보라=보존 마스크  빨강선=층 경계', fill=(60, 0, 80), font=FS)
    can.save(PV/name)

def diffmap(name):
    st = 3
    dd = (h_all.astype(int)-g0)[::st, ::st]
    base = colorize(g0, st)*0.35+170
    rgb = base.copy()
    up = dd > 0; dn = dd < 0
    t = np.clip(dd/120, 0, 1)[..., None]; rgb[up] = (base*(1-t)+np.array([200, 30, 30])*t)[up]
    t = np.clip(-dd/80, 0, 1)[..., None]; rgb[dn] = (base*(1-t)+np.array([30, 60, 210])*t)[dn]
    cm = (dcore)[::st, ::st]; ce = cm ^ ndi.binary_erosion(cm, iterations=2)
    rgb[ce] = [0, 0, 0]
    rgb[ndi.binary_dilation(coastline[::st, ::st])] = [230, 180, 0]
    im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255)))
    can = Image.new('RGB', (im.width, im.height+60), (250, 250, 248)); can.paste(im, (0, 34))
    d = ImageDraw.Draw(can)
    d.text((6, 6), '03-1A 설계 변화량 (빨강=올림 최대 +120, 파랑=깎음 최대 −80, 검은 윤곽=핵심층 변경 범위, 노랑=해안선, 회색 격자=리전 512)', fill=(20, 20, 20), font=FONT)
    for rx in range(0, 12):
        d.line([(rx*512/st, 34), (rx*512/st, 34+im.height)], fill=(150, 150, 150))
    for rz in range(0, 4):
        d.line([(0, 34+rz*512/st), (im.width, 34+rz*512/st)], fill=(150, 150, 150))
    for rx in range(12):
        for rz in range(4):
            d.text((rx*512/st+3, 34+rz*512/st+2), f'r.{rx}.{rz}', fill=(90, 90, 90), font=FS)
    can.save(PV/name)

plan(g0, '03-1A_현황_평면고도.png', '03-1A 현황 평면 고도도 (작업장 월드 판독, 등고선 20)')
plan(h_all, '03-1A_설계_평면고도.png', '03-1A 설계 평면 고도도 — 핵심층+확장층 (C1 어깨안, 툰드라 북면 암반 해안 유지)')
plan(h_core, '03-1A_설계_평면고도_핵심층.png', '03-1A 설계 평면 고도도 — 핵심층만 (툰드라 동쪽·바람 북쪽)')
diffmap('03-1A_설계_변화량.png')

# 단면
def section(name, title, axis, at, rng_, extra=None):
    Wp, Hp = 1400, 430; L, R, T, B = 60, 20, 40, 50
    can = Image.new('RGB', (Wp, Hp), (252, 252, 250)); d = ImageDraw.Draw(can)
    a0, a1 = rng_
    def px(a): return L+(a-a0)/(a1-a0)*(Wp-L-R)
    def py(y): return T+(330-y)/(330-0)*(Hp-T-B)
    for y in range(20, 330, 20):
        d.line([(L, py(y)), (Wp-R, py(y))], fill=(228, 228, 228)); d.text((8, py(y)-7), f'Y{y}', fill=(90, 90, 90), font=FS)
    for a in range((a0//100)*100, a1+1, 100):
        if a < a0: continue
        d.line([(px(a), T), (px(a), Hp-B)], fill=(238, 238, 238)); d.text((px(a)-14, Hp-B+4), f'{"Z" if axis=="x" else "X"}{a}', fill=(90, 90, 90), font=FS)
    d.line([(L, py(62)), (Wp-R, py(62))], fill=(80, 120, 220))
    idx = np.arange(a0, a1)
    def prof(h): return h[idx, at] if axis == 'x' else h[at, idx]
    sm = prof(sea); pm = prof(pres)
    for i, a in enumerate(idx):
        if sm[i]: d.line([(px(a), py(62)), (px(a), py(prof(g0)[i]))], fill=(170, 195, 240))
        elif pm[i]: d.line([(px(a), Hp-B-6), (px(a), Hp-B)], fill=(150, 30, 170))
    series = [(g0, (110, 110, 110), 2, '현황')]
    if extra: series += extra
    for h, col, wdt, lb in series:
        p = prof(h); d.line([(px(a), py(int(p[i]))) for i, a in enumerate(idx)], fill=col, width=wdt)
    # 해안 단면 기준선(2.7)
    dd = prof(dsea); cap = coast_cap(dd, 25, 150, 3.0, 2.0)
    pts = [(px(a), py(min(cap[i], 330))) for i, a in enumerate(idx) if not sm[i]]
    for i in range(0, len(pts)-1, 6): d.line([pts[i], pts[i+1]], fill=(230, 160, 0), width=1)
    d.text((L, 8), title, fill=(10, 10, 10), font=FONT)
    lx = Wp-560
    for k, (h, col, wdt, lb) in enumerate(series + [(None, (230, 160, 0), 1, '2.7 해안 단면 상한(표준)'), (None, (150, 30, 170), 3, '보존 마스크'), (None, (170, 195, 240), 3, '바다')]):
        d.line([(lx+k*0, 30+k*0), (lx, 30)], fill=col)
    yy = 26
    for h, col, wdt, lb in series + [(None, (230, 160, 0), 1, '2.7 해안 상한(표준)'), (None, (150, 30, 170), 3, '보존마스크'), (None, (170, 195, 240), 3, '바다')]:
        d.line([(lx, yy+8), (lx+24, yy+8)], fill=col, width=3); d.text((lx+28, yy), lb, fill=(30, 30, 30), font=FS); lx += 28+9*len(lb)+20
    can.save(PV/name)

section('03-1A_단면_X1200_화산북.png', '남북 단면 X=1200 (화산 북쪽, 확장층 S0-서 구릉)', 'x', 1200, (0, 1500), [(h_all, (200, 40, 40), 2, '설계(전체)')])
section('03-1A_단면_X2800_황혼북만.png', '남북 단면 X=2800 (황혼 북쪽 만, 확장층 — 해안 안쪽 다듬기만)', 'x', 2800, (300, 1700), [(h_all, (200, 40, 40), 2, '설계(전체)')])
section('03-1A_단면_X3750_툰드라북.png', '남북 단면 X=3750 (툰드라 북면, 확장층 — 확인 요청 2)', 'x', 3750, (0, 1300), [(h_allA, (40, 140, 60), 2, '축소 해안안(대안)'), (h_all, (200, 40, 40), 2, '권장: 암반 해안 유지(변경 없음)')])
section('03-1A_단면_X5150_E1.png', '남북 단면 X=5150 (핵심층 E1·연결 지맥·C1·CENTRAL)', 'x', 5150, (300, 1700), [(h_core, (200, 40, 40), 2, '설계(핵심층)')])
section('03-1A_단면_X5400_E1동.png', '남북 단면 X=5400 (핵심층 E1 동쪽·NE 고원)', 'x', 5400, (500, 1700), [(h_core, (200, 40, 40), 2, '설계(핵심층)')])
section('03-1A_단면_Z1300_다리골짜기.png', '동서 단면 Z=1300 (3차 NW 다리 골짜기 — 열어 둠)', 'z', 1300, (4550, 5600), [(h_core, (200, 40, 40), 2, '설계(핵심층)')])
section('03-1A_단면_Z1420_C1동서.png', '동서 단면 Z=1420 (C1 NW–NE 연결 능선)', 'z', 1420, (4550, 5600), [(h_coreB, (40, 140, 60), 1, 'C1 정상안'), (h_core, (200, 40, 40), 2, 'C1 어깨안(권장)')])
section('03-1A_단면_Z1130_E1동서.png', '동서 단면 Z=1130 (E1 동부 능선, 3차 산맥 접속)', 'z', 1130, (4500, 5800), [(h_core, (200, 40, 40), 2, '설계(핵심층)')])

# 조감
def oblique(h, view, st=4, vscale=1.6):
    hs = h[::st, ::st].astype(float); rgb = colorize(h, st)
    hh, ww = hs.shape
    zi, xi = np.mgrid[0:hh, 0:ww]
    if view == 'NW':      # 북서에서 남동을 봄: 먼 쪽 = x+z 큼
        u = (xi - zi); depth = xi + zi
    else:                 # 북동에서 남서를 봄: 먼 쪽 = (ww-x)+z 큼
        u = -(xi + zi) + ww; depth = (ww - xi) + zi
    sx = (u - u.min()).astype(int)
    sy = (depth*0.5 - hs/st*vscale)
    sy = (sy - sy.min()).astype(int) + 10
    img = np.full((sy.max()+40, sx.max()+3, 3), 235, np.uint8)
    order = np.argsort(-depth.ravel(), kind='stable')
    sxo, syo, co = sx.ravel()[order], sy.ravel()[order], np.uint8(np.clip(rgb.reshape(-1, 3)[order], 0, 255))
    for k in range(0, 9):
        dark = np.uint8(np.clip(co*(1-0.03*k), 0, 255))
        for ox in (0, 1):
            img[np.clip(syo+k, 0, img.shape[0]-1), sxo+ox] = dark
    return Image.fromarray(img)

for view, nm, ttl in (('NW', '03-1A_조감_북서에서.png', '조감: 북서→남동'), ('NE', '03-1A_조감_북동에서.png', '조감: 북동→남서')):
    a = oblique(g0, view); b = oblique(h_all, view)
    can = Image.new('RGB', (a.width, a.height+b.height+60), (250, 250, 248))
    can.paste(a, (0, 30)); can.paste(b, (0, a.height+60))
    d = ImageDraw.Draw(can)
    d.text((8, 6), f'03-1A {ttl} — 위: 현황', fill=(0, 0, 0), font=FONT)
    d.text((8, a.height+36), '아래: 설계(핵심층+확장층)', fill=(0, 0, 0), font=FONT)
    can.save(PV/nm)
# 핵심층 근접 조감
sub = (slice(0, 2048), slice(4300, 6000))
def crop_oblique(h, view):
    hh = h[sub]
    global sea, wet, lava
    s0, w0, l0 = sea, wet, lava
    sea, wet, lava = s0[sub], w0[sub], l0[sub]
    im = oblique(hh, view, st=2, vscale=1.4)
    sea, wet, lava = s0, w0, l0
    return im
a = crop_oblique(g0, 'NE'); b = crop_oblique(h_core, 'NE')
can = Image.new('RGB', (a.width+b.width+20, max(a.height, b.height)+40), (250, 250, 248))
can.paste(a, (0, 34)); can.paste(b, (a.width+20, 34))
d = ImageDraw.Draw(can); d.text((8, 6), '03-1A 핵심층 근접 조감 (북동→남서, X4300–6000) — 왼쪽 현황 / 오른쪽 핵심층 설계', fill=(0, 0, 0), font=FONT)
can.save(PV/'03-1A_조감_핵심층_북동에서.png')
print('그림 완료')
