"""03-3E 설계(월드 쓰기 없음): 엘프 숲 수계 재구성 2D 설계.
- 수면 WL=66 한 높이(늪·해자 수면과 같음) → 흐르는 물·계단 낙차 없음
- 호수 하나(옛 A·B 사이, 거대 버섯 M1을 곶에 둠), 북쪽 샘·습지, 강(호수 남동 → 낮은 골 → 북쪽 고리길 아래 굴 → 분기 여울)
- ① 분기 → 협곡 북쪽 입구(기존 협곡 물길·해자에 이음) / ② 분기 → 늪 북쪽(길 굽이 아래 굴)
- 옛 물길·옛 호수 메움(엘프 통나무 다리 둘 아래 구간은 남김), 옛 남서 물길 하구는 해안선으로
- T5 늪 서·북 곧은 둑 → 굽은 물가(갈대밭·얕은 물·둔덕)
출력: Editing/03-3E_설계.npz, QA/03-3E_설계.json, Preview/03-3E_설계_*.png
실행: python -I Source/03-3E_설계.py"""
import sys, json, math, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import noise2, shape_metrics
ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
SEED = 33300
WL = 66
A = np.load(ED/'03-3E_전판독.npz'); NM = json.loads((ED/'03-3E_전이름.json').read_text(encoding='utf8'))
L = np.load(ED/'03-3E_잠금.npz')
X0, Z0, X1, Z1 = [int(v) for v in A['창']]
H, W = Z1-Z0, X1-X0
XS = np.arange(X0, X1); ZS = np.arange(Z0, Z1)
XX, ZZ = np.meshgrid(XS, ZS)
g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32)
names = np.array(NM['블록'])
gname = names[A['gid']]
water0 = (fl > g) & ~A['flv']
OUT = {}
def wi(x, z): return int(z)-Z0, int(x)-X0
def disk(r):
    y, x = np.ogrid[-r:r+1, -r:r+1]; return x*x+y*y <= r*r
def N2(scale, seed):
    return noise2(XS.astype(float), ZS.astype(float), scale, seed).astype(np.float32)

# ------------------------------------------------------------------ 잠금
road = gname == 'dirt_path'
feat = L['art'] | L['hlog'] | L['mush']
B1 = np.load(ED/'05-0B1_경계.npz'); bx0, bz0 = 0, 1968
TZ = np.zeros((H, W), bool)
tz = B1['시험구역']; TZ[:, :2128-X0] = tz[Z0-bz0:Z1-bz0, X0-bx0:2128-bx0]
LMK = np.zeros((H, W), bool)
lm = np.load(ED/'05-0B1_설계.npz')['LMK']; LMK[:, :2128-X0] = lm[Z0-bz0:Z1-bz0, X0-bx0:2128-bx0]
OLDTREE = np.hypot(XX-1125, ZZ-2745) <= 30
SUMMIT = (np.abs(XX-1748) <= 8) & (np.abs(ZZ-3792) <= 8)
PROTN = nd.binary_dilation(feat & ~road, iterations=2) | nd.binary_dilation(TZ, iterations=3) | LMK | OLDTREE | SUMMIT   # 길 아닌 잠금
ROADP = nd.binary_dilation(road, iterations=2)
PROT = PROTN | ROADP
dPROT = nd.distance_transform_edt(~PROT).astype(np.float32)
OUT['잠금열'] = int(PROT.sum())

# ------------------------------------------------------------------ 옛 엘프 물
SEA = nd.binary_opening(water0 & (fl <= 62), structure=disk(36))
SEA = nd.binary_dilation(SEA, iterations=4) & water0
lab, n = nd.label(water0)
elf_id = lab[wi(1450, 2520)]
OLD = (lab == elf_id) & ~SEA & (ZZ < 4520) & (XX >= 900)
OUT['옛엘프물칸'] = int(OLD.sum())
# 다리 아래 남길 구간(엘프 통나무 다리 2) — 가로 통나무 덩어리 상자에 닿는 옛 물 + 둘레 9
BR = {'다리1': (1530, 2715, 1560, 2726), '다리2': (1355, 3315, 1388, 3326)}
KEEP = np.zeros((H, W), bool); keep_lv = {}
for k, (a, b, c, d) in BR.items():
    m = np.zeros((H, W), bool); m[b-Z0-9:d-Z0+10, a-X0-9:c-X0+10] = True
    kk = OLD & m
    KEEP |= kk; keep_lv[k] = int(np.median(fl[kk])) if kk.any() else None
    keep_m = globals().setdefault('keep_m', {}); keep_m[k] = kk
OUT['다리아래남김'] = dict(칸=int(KEEP.sum()), 수면=keep_lv)

# ------------------------------------------------------------------ 호수
def blob_mask(cx, cz, rx, rz, rot, harm, seed):
    dx, dz = XX-cx, ZZ-cz
    c, s = math.cos(rot), math.sin(rot)
    u = (dx*c+dz*s)/rx; v = (-dx*s+dz*c)/rz
    rho = np.hypot(u, v); th = np.arctan2(v, u)
    rng = np.random.default_rng(seed)
    r = np.ones_like(rho)
    for k, a in harm: r = r+a*np.cos(k*th+rng.uniform(0, 2*math.pi))
    return rho/r
bbox = (slice(2680-Z0, 3160-Z0), slice(1330-X0, 1680-X0))
n48 = N2(48, SEED+1); n16 = N2(16, SEED+2); n7 = N2(7, SEED+3)
f1 = blob_mask(1505, 2850, 82, 70, 0.5, [(2, 0.10), (3, 0.07), (5, 0.04)], SEED+10)
f2 = blob_mask(1480, 2965, 105, 72, -0.35, [(2, 0.08), (3, 0.09), (4, 0.05)], SEED+11)
f3 = blob_mask(1545, 3045, 62, 48, 0.9, [(2, 0.12), (3, 0.06)], SEED+12)
F = np.minimum(np.minimum(f1, f2), f3)+0.10*n48+0.06*n16+0.025*n7
LAKE = F < 1.0
# 곶: M1(거대 버섯) 둘레와 서쪽 물가까지 목 — 땅으로 남김
cape = (np.hypot(XX-1415, ZZ-2884) <= 26+6*n16) | ((np.abs(ZZ-2884-0.25*(XX-1415)) <= 14+5*n16) & (XX <= 1418))
LAKE &= ~cape
LAKE &= ~nd.binary_dilation(PROT | road, iterations=6)
LAKE &= ~nd.binary_dilation(KEEP, iterations=14)
lb, nl = nd.label(LAKE)
if nl > 1:
    sz = nd.sum(LAKE, lb, range(1, nl+1)); LAKE = lb == 1+int(np.argmax(sz))
LAKE = nd.binary_fill_holes(LAKE)
LAKE = nd.binary_opening(LAKE, structure=disk(3))
lb, nl = nd.label(LAKE); sz = nd.sum(LAKE, lb, range(1, nl+1)); LAKE = lb == 1+int(np.argmax(sz))
areaAB = int(OLD[2460-Z0:2620-Z0, 1370-X0:1530-X0].sum()+OLD[3020-Z0:3220-Z0, 1280-X0:1550-X0].sum())
OUT['호수'] = dict(면적=int(LAKE.sum()), 옛AB합=areaAB, 배율=round(float(LAKE.sum()/max(1, areaAB)), 3))
sl = nd.find_objects(LAKE.astype(int))[0]
OUT['호수']['모양'] = shape_metrics(LAKE[sl])
# 만·곶(볼록 껍질 결손 300칸↑)
from scipy.spatial import ConvexHull
zz_, xx_ = np.nonzero(LAKE[sl]); hull = ConvexHull(np.stack([xx_, zz_], 1))
from PIL import Image as _I, ImageDraw as _D
_im = _I.new('L', (LAKE[sl].shape[1], LAKE[sl].shape[0]), 0)
_D.Draw(_im).polygon([(float(xx_[k]), float(zz_[k])) for k in hull.vertices], fill=1)
inh = np.array(_im).astype(bool)
defect = inh & ~LAKE[sl]
dl, dn = nd.label(nd.binary_opening(defect, iterations=2)); dsz = nd.sum(defect, dl, range(1, dn+1))
OUT['호수']['볼록결손(만·곶)300칸이상'] = int((np.array(dsz) >= 300).sum())
log('호수', OUT['호수'])
# 호수 깊이
dl_ = nd.distance_transform_edt(LAKE)
dep_l = np.clip(np.round(1+10.5*(1-np.exp(-(dl_-1)/16))+0.8*n16), 1, 12)
dep_l[LAKE & (dl_ <= 1.5)] = 1
OUT['호수']['최대수심'] = int(dep_l[LAKE].max())

# 샘·습지(호수 북쪽, 같은 수면)
sp = blob_mask(1478, 2752, 30, 17, 0.3, [(2, 0.18), (3, 0.12)], SEED+20)+0.16*n16+0.08*n7
SPR = (sp < 1.0)
sp2 = blob_mask(1446, 2730, 15, 10, -0.6, [(2, 0.2), (3, 0.1)], SEED+21)+0.18*n16+0.1*n7
SPR |= sp2 < 1.0
SPR &= ~nd.binary_dilation(PROT | road | KEEP, iterations=5)
# 샘 → 호수 실개울(폭 2–3)
def polyline_mask(pts, half):
    P = np.array(pts, float)
    dense = []
    for a, b in zip(P[:-1], P[1:]):
        m = max(2, int(np.hypot(*(b-a))))
        for t in np.linspace(0, 1, m, endpoint=False): dense.append(a+(b-a)*t)
    dense.append(P[-1]); D = np.array(dense)
    tr = cKDTree(D); d, _ = tr.query(np.stack([XX.ravel(), ZZ.ravel()], 1), distance_upper_bound=12)
    return (d.reshape(H, W) <= half)
lk_n = np.argwhere(LAKE)
# 호수 북쪽 끝 점
iz = lk_n[:, 0].min(); north_pt = (int(np.median(lk_n[lk_n[:, 0] < iz+3][:, 1]))+X0, int(iz)+Z0)
SPR |= polyline_mask([(1478, 2760), (1486, 2775), (north_pt[0], north_pt[1]+4)], 1.4)
SPR &= ~nd.binary_dilation(PROT | road | KEEP, iterations=4)
OUT['샘습지'] = dict(면적=int(SPR.sum()), 호수북쪽끝=north_pt)
dep_s = np.where(nd.distance_transform_edt(SPR) >= 3.5, 2, 1)

# ------------------------------------------------------------------ 강
def spline(pts, step=1.0):
    P = np.array(pts, float); P = np.vstack([P[0]*2-P[1], P, P[-1]*2-P[-2]])
    out = []
    for i in range(1, len(P)-2):
        p0, p1, p2, p3 = P[i-1], P[i], P[i+1], P[i+2]
        m = max(2, int(np.hypot(*(p2-p1))/step))
        for t in np.linspace(0, 1, m, endpoint=False):
            t2, t3 = t*t, t*t*t
            out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t2+(-p0+3*p1-3*p2+p3)*t3))
    out.append(P[-2]); return np.array(out)
def meander(C, seed, amp=(4, 13), lam=(70, 170), fix=()):
    """C: 촘촘한 중심선. 진폭·파장이 바뀌는 사인 + 노이즈 옆 흔들림. fix: 진폭 0으로 둘 (s 위치, 반폭) 목록"""
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]
    d = np.gradient(C, axis=0); d /= np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-6)[:, None]
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    rng = np.random.default_rng(seed)
    a_ = noise2(s, [0.0], 140, seed)[0]; l_ = noise2(s, [0.0], 210, seed+1)[0]
    A_ = amp[0]+(amp[1]-amp[0])*(0.5+0.5*np.clip(a_*1.4, -1, 1))
    Lm = lam[0]+(lam[1]-lam[0])*(0.5+0.5*np.clip(l_*1.4, -1, 1))
    ph = np.cumsum(np.r_[0, np.diff(s)]/Lm)*2*math.pi+rng.uniform(0, 6.28)
    off = A_*np.sin(ph)+2.0*noise2(s, [0.0], 23, seed+2)[0]
    env = np.minimum(1, np.minimum(s/40, (s[-1]-s)/40))
    for (sf, hw) in fix: env = np.minimum(env, np.clip((np.abs(s-sf)-hw)/30, 0, 1))
    off *= np.clip(env, 0, 1)
    P = C+nrm*off[:, None]
    P = spline(P[::4].tolist()+[P[-1].tolist()], 1.0)
    return P
def sfind(C, pt):
    return float(np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))][np.argmin(np.hypot(C[:, 0]-pt[0], C[:, 1]-pt[1]))])
def river_raster(C, wmin, wmax, dmin, dmax, seed):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]
    wv = wmin+(wmax-wmin)*(0.5+0.5*np.clip(1.7*noise2(s, [0.0], 75, seed+5)[0]+1.3*noise2(s, [0.0], 19, seed+6)[0]+0.7*noise2(s, [0.0], 8, seed+8)[0], -1, 1))
    dv = dmin+(dmax-dmin)*(0.5+0.5*np.clip(1.5*noise2(s, [0.0], 90, seed+7)[0], -1, 1))
    d1 = np.gradient(C, axis=0); d2 = np.gradient(d1, axis=0)
    curv = (d1[:, 0]*d2[:, 1]-d1[:, 1]*d2[:, 0])/np.maximum(np.hypot(d1[:, 0], d1[:, 1])**3, 1e-6)
    curv = nd.gaussian_filter1d(curv, 6)
    tr = cKDTree(C)
    x0, x1 = int(C[:, 0].min())-40, int(C[:, 0].max())+41; z0, z1 = int(C[:, 1].min())-40, int(C[:, 1].max())+41
    sub = (slice(max(0, z0-Z0), min(H, z1-Z0)), slice(max(0, x0-X0), min(W, x1-X0)))
    px = XX[sub].ravel(); pz = ZZ[sub].ravel()
    dd, ii = tr.query(np.stack([px, pz], 1))
    dd = dd.reshape(XX[sub].shape); ii = ii.reshape(XX[sub].shape)
    # 어느 쪽인가(중심선 기준 왼쪽 +)
    tx, tz = d1[ii, 0], d1[ii, 1]
    side = np.sign(tx*(ZZ[sub]-C[ii, 1])-tz*(XX[sub]-C[ii, 0]))
    out = dict(sub=sub, d=dd, i=ii, w=wv[ii], dep=dv[ii], outer=(side*curv[ii] < 0) & (np.abs(curv[ii]) > 0.004), s=s[ii], C=C, wv=wv)
    return out
# 경로 점
lk = np.argwhere(LAKE)
# 호수 남동 끝(출구): (1580,3090) 쪽으로 가장 가까운 호수 칸
dd = np.hypot(lk[:, 1]+X0-1600, lk[:, 0]+Z0-3110); j = np.argmin(dd); outlet = (int(lk[j, 1]+X0), int(lk[j, 0]+Z0))
FORK = (1690, 3418)
C1 = (1680, 3360)
trunk_pts = [(outlet[0]-12, outlet[1]-14), outlet, (1602, 3135), (1636, 3200), (1668, 3268), (1678, 3318), C1, (1686, 3396), FORK]
b1_pts = [FORK, (1718, 3430), (1752, 3436), (1774, 3456), (1782, 3495), (1780, 3540), (1784, 3585), (1782, 3632), (1789, 3650), (1784, 3668), (1792, 3688), (1797, 3706)]   # 끝을 기존 협곡 물길(X1796–1802, Z3697~) 안으로
b2_pts = [FORK, (1655, 3432), (1617, 3456), (1598, 3492), (1594, 3540), (1584, 3598), (1560, 3648), (1530, 3700), (1494, 3740), (1472, 3782), (1486, 3826),
          (1510, 3870), (1530, 3912), (1544, 3952), (1552, 3992), (1560, 4018)]
CT = meander(spline(trunk_pts), SEED+30, amp=(9, 20), lam=(80, 170), fix=[(sfind(spline(trunk_pts), C1), 7), (sfind(spline(trunk_pts), FORK), 25)])
CB1 = meander(spline(b1_pts), SEED+31, amp=(3, 8), lam=(60, 120), fix=[(0, 30)])
CB2 = meander(spline(b2_pts), SEED+32, amp=(6, 16), lam=(60, 150), fix=[(0, 30), (sfind(spline(b2_pts), (1544, 3952)), 20)])
RT = river_raster(CT, 6, 12, 2, 4, SEED+40)
RB1 = river_raster(CB1, 6, 9, 2, 3, SEED+41)
RB2 = river_raster(CB2, 6, 10, 2, 3, SEED+42)
RIV = np.zeros((H, W), bool); DEP = np.zeros((H, W), np.int32); OUTER = np.zeros((H, W), bool); RIVW = np.zeros((H, W), np.float32)
for R in (RT, RB1, RB2):
    sub = R['sub']; half = R['w']/2
    m = R['d'] <= half
    dep = np.maximum(1, np.round(R['dep']*(1-(R['d']/np.maximum(half, 1))**2)+0.35)).astype(np.int32)
    RIV[sub] |= m; DEP[sub] = np.where(m, np.maximum(DEP[sub], dep), DEP[sub])
    OUTER[sub] |= (R['d'] <= half+24) & R['outer']
    RIVW[sub] = np.where(m, np.maximum(RIVW[sub], R['w']), RIVW[sub])
OUT['강'] = dict(출구=outlet, 분기점=FORK, 본류길이=round(float(RT['s'].max()), 1), 갈래1길이=round(float(RB1['s'].max()), 1), 갈래2길이=round(float(RB2['s'].max()), 1),
                본류폭=[round(float(RT['wv'].min()), 1), round(float(RT['wv'].max()), 1)], 갈래1폭=[round(float(RB1['wv'].min()), 1), round(float(RB1['wv'].max()), 1)],
                갈래2폭=[round(float(RB2['wv'].min()), 1), round(float(RB2['wv'].max()), 1)])
# 여울(분기점 바로 위 본류): 수심 1, 돌·자갈 바닥
sF = sfind(CT, FORK)
FORD = np.zeros((H, W), bool)
fz = (np.abs(RT['s']-(sF-9)) <= 5) & (RT['d'] <= RT['w']/2)
FORD[RT['sub']] |= fz
FORD |= RIV & (np.hypot(XX-FORK[0], ZZ-FORK[1]) <= 7)
DEP[FORD] = 1
OUT['여울'] = dict(칸=int(FORD.sum()), 중심=[int(XX[FORD].mean()), int(ZZ[FORD].mean())])
# 협곡 물길 북쪽 끝까지 이음(기존 물과 만나면 그 칸은 기존 그대로)
canyon_w = water0 & (XX >= 1770) & (XX <= 1800) & (ZZ >= 3560) & (ZZ <= 3800)
OUT['협곡기존물_북끝Z'] = int(ZZ[canyon_w].min()) if canyon_w.any() else None

# ------------------------------------------------------------------ 새 물 합치기
NEWW = ((LAKE | SPR) & ~PROT) | (RIV & ~PROTN)
BED = np.full((H, W), -999, np.int32)
BED[LAKE] = WL-dep_l[LAKE].astype(np.int32)
BED[SPR] = WL-dep_s[SPR]
BED[RIV] = np.where(LAKE[RIV], np.minimum(BED[RIV], WL-DEP[RIV]), WL-DEP[RIV])
# 길 아래 굴(길 노면 칸 + 1칸) — 물은 지나가되 길 블록·바로 밑 칸은 그대로
ROADB = nd.binary_dilation(road, iterations=1)
ARCH = NEWW & ROADB
NEWW_noarch = NEWW & ~ROADB
OUT['길아래굴'] = int(ARCH.sum())
# 기존 물(늪·해자·협곡)과 겹치는 새 물 칸: 바닥만 더 깊게 하지 않고 그대로 둠
EXIST = water0 & ~OLD
NEWW &= ~EXIST
BED[EXIST] = -999
# 이음목: 강 끝이 기존 물(협곡 물길·늪)과 4칸 안으로 만나는 곳은 둑을 세우지 않고 물로 잇는다(수심 2)
dEX_ = nd.distance_transform_edt(~EXIST); dNW_ = nd.distance_transform_edt(~NEWW)
JOIN = (dNW_ <= 4.5) & (dEX_ <= 4.5) & ~EXIST & ~NEWW & ~PROTN & ~ROADB & nd.binary_dilation(RIV, iterations=6)
JOIN = (nd.binary_closing(JOIN | NEWW | EXIST, structure=disk(2)) & ~NEWW & ~EXIST & ~PROTN & ~ROADB & nd.binary_dilation(RIV, iterations=6)) | JOIN
NEWW |= JOIN; RIV |= JOIN
BED[JOIN] = WL-2
OUT['이음목'] = int(JOIN.sum())

# ------------------------------------------------------------------ 메움(옛 물)
FILL = OLD & ~KEEP & ~NEWW
# 둘레 땅 높이로 라플라스 메움: 옛 물 + 옛 둑 띠(14칸)를 함께 풀어 옛 호수 테두리(원형 둑)가 남지 않게
dFILL = nd.distance_transform_edt(~FILL).astype(np.float32)
BAND = (dFILL <= 14) & ~FILL & ~water0 & ~PROT
region = FILL | BAND
known_v = np.where(SEA, 61.0, np.where(water0, fl, g)).astype(np.float64)
fz_, fx_ = np.nonzero(region)
zs0, zs1, xs0, xs1 = max(0, fz_.min()-2), min(H, fz_.max()+3), max(0, fx_.min()-2), min(W, fx_.max()+3)
sub = (slice(zs0, zs1), slice(xs0, xs1))
R_ = region[sub]; est = known_v[sub].copy()
est[R_] = np.where(FILL[sub], np.nan, g[sub])[R_]
est[np.isnan(est)] = np.nanmean(est[R_ & ~np.isnan(est)]) if (R_ & ~np.isnan(est)).any() else 66
for it in range(2500):
    avg = (np.roll(est, 1, 0)+np.roll(est, -1, 0)+np.roll(est, 1, 1)+np.roll(est, -1, 1))/4
    new = np.where(R_, avg, est)
    if it % 100 == 0 and np.abs(new-est).max() < 0.01: break
    est = new
LAP = np.full((H, W), np.nan); LAP[sub] = np.where(R_, est, np.nan)
# 옛 물길 골짜기 흔적: 좁은 물길 가운데 1–2칸 낮게
dfill = nd.distance_transform_edt(FILL)
trace = np.clip(dfill/6, 0, 1)*(1.0+0.6*n48)
amp_f = np.clip(0.35+dfill/8, 0, 1)       # 넓게 메운 곳(옛 호수 B 등) 평탄 판 방지: 64·22블록 굴곡
GF = np.where(FILL, LAP-trace+1.0*n48+0.45*n16+0.15*n7+amp_f*(2.4*N2(64, SEED+70)+1.1*N2(22, SEED+71)), np.nan)
wb = np.clip(1-dFILL/14, 0, 1)
GB = np.where(BAND, g+wb*np.maximum(0, np.nan_to_num(LAP, nan=-999)-g)+wb*(1.3*N2(24, SEED+72)+0.6*N2(9, SEED+73)), np.nan)   # 옛 둑 띠 굴곡(곧은 등고선 방지)
OUT['메움'] = dict(칸=int(FILL.sum()))

# ------------------------------------------------------------------ 둑(물가) 높이
WATER_ALL = NEWW | EXIST | KEEP | (water0 & ~OLD) | SEA
dW = nd.distance_transform_edt(~(NEWW)).astype(np.float32)        # 새 물까지 거리
s1 = 0.30+0.18*(0.5+0.5*n16)                                      # 첫 1–3칸 완만
s2 = 0.55+0.35*(0.5+0.5*N2(37, SEED+50))
s2 = np.where(OUTER, s2*1.6, s2)
BASE = np.where(FILL, np.nan_to_num(GF, nan=66), np.where(BAND, np.nan_to_num(GB, nan=0), g)).astype(np.float32)
exc = nd.maximum_filter(np.where(dW <= 24, BASE-WL, 0), size=9)
s2 = np.maximum(s2, nd.uniform_filter(exc, 15)/20.0)
prof = WL+s1*np.minimum(dW-1, 3)+s2*np.maximum(dW-4, 0)
BANK = (dW >= 1) & (dW <= 24) & ~NEWW
GT = BASE.copy()
GT = np.where(BANK, np.minimum(GT, prof), GT)
# 물 바로 옆 2칸은 수면 높이 이상(물가 지반 = 수면, 넘침 방지)
EXW = water0 & ~FILL                     # 그대로 두는 기존 물(협곡 물길·해자·늪·바다·다리 아래 남긴 물): 둑 규칙에서 뺀다(바닥을 올려 막지 않게)
near = (dW <= 2.5) & ~NEWW & ~EXW
GT = np.where(near, np.maximum(GT, WL), GT)
GT = np.where((dW <= 1.5) & ~NEWW & ~EXW, np.clip(GT, WL, WL+1), GT)
GT = np.where(EXW, g, GT)
# 잠금 둘레는 원래 높이로 이어 붙임(경사 1)
lim = np.where(PROT, 0, dPROT*1.0)
GT = np.clip(GT, g-lim, g+lim)
GT = np.where(PROT, g, GT)
GT = np.round(GT).astype(np.int32)
# 메움 칸은 최소 62(하구), 내륙은 둘레보다 크게 낮지 않게
GT = np.where(FILL, np.maximum(GT, 62), GT)
# 다리 아래 남긴 물 둘레: 수면 이상
for k, lv in keep_lv.items():
    if lv is None: continue
    kk = keep_m[k]                                  # 다리마다 따로(다리 1 수면 73, 다리 2 수면 65)
    m = nd.binary_dilation(kk, iterations=2) & ~KEEP & ~water0
    GT = np.where(m, np.maximum(GT, lv), GT)
    m2 = nd.binary_dilation(kk, iterations=2) & FILL
    GT = np.where(m2, np.maximum(GT, lv), GT)

# ------------------------------------------------------------------ T5 늪 둑
_bx = (XX >= 1350) & (XX <= 2200) & (ZZ >= 4000) & (ZZ <= 4800) & water0 & (fl == WL)
_ids, _cn = np.unique(lab[_bx], return_counts=True)
SW = water0 & (fl == WL) & (XX >= 1180) & (XX <= 2290) & (ZZ >= 3940) & (ZZ <= 4900) & ~nd.binary_dilation(canyon_w | ((XX >= 1700) & (XX <= 1850) & (ZZ <= 3960)), iterations=3)
OUT['늪물칸'] = int(SW.sum())
T5 = dict()
offW = 17+30*N2(105, SEED+60)+22*N2(33, SEED+61)+3.5*N2(12, SEED+66)
offN = 15+30*N2(110, SEED+62)+22*N2(36, SEED+63)+3.5*N2(12, SEED+67)
dROAD = nd.distance_transform_edt(~road).astype(np.float32)
dSWo = nd.distance_transform_edt(~SW).astype(np.float32)   # 늪 밖 → 늪까지
dSWi = nd.distance_transform_edt(SW).astype(np.float32)    # 늪 안 → 물가까지
# 둑 출발 칸: 서쪽 둑(X1290–1352 Z3975–4470), 북쪽 둑(Z3940–4006 X1330–2270)의 늪에 닿은 땅 칸
adjSW = nd.binary_dilation(SW, iterations=1) & ~water0
srcW = adjSW & (XX >= 1290) & (XX <= 1352) & (ZZ >= 3975) & (ZZ <= 4470)
srcN = (adjSW & (ZZ >= 3940) & (ZZ <= 4006) & (XX >= 1330) & (XX <= 2270)) | (adjSW & (XX >= 2212) & (XX <= 2262) & (ZZ >= 3950) & (ZZ <= 4300))
dSW_ = nd.distance_transform_edt(~srcW).astype(np.float32); dSN_ = nd.distance_transform_edt(~srcN).astype(np.float32)
zoneW = dSW_ <= 60; zoneN = dSN_ <= 60
keepout = nd.binary_dilation(RIV | LAKE | SPR, iterations=7) | nd.binary_dilation(canyon_w | (water0 & (XX >= 1765) & (XX <= 1805) & (ZZ >= 3890) & (ZZ <= 4060)), iterations=6)
grow = SW & (((dSW_ <= offW) & (dSW_ <= dSN_)) | ((dSN_ <= offN) & (dSN_ < dSW_))) & ~keepout
cut = ~water0 & (dSWo <= np.maximum(-np.where(dSW_ <= dSN_, offW, offN), 0)) & (np.minimum(dSW_, dSN_) <= 4+np.maximum(-np.where(dSW_ <= dSN_, offW, offN), 0))     & (dROAD > 6) & ~PROT & ~keepout
grow = nd.binary_opening(grow, structure=disk(2))
grow = nd.binary_closing(grow, structure=disk(2)) & SW & ~keepout
cut = nd.binary_opening(cut, structure=disk(1))
# 새 땅 안 얕은 웅덩이(얕은 물, 수심 1)
pocket = grow & (N2(23, SEED+64) > 0.62) & (dSWi > 4)
pocket = nd.binary_opening(pocket, structure=disk(2))
grow &= ~pocket
T5['땅으로'] = int(grow.sum()); T5['물로'] = int(cut.sum()); T5['얕은웅덩이'] = int(pocket.sum())
# 새 땅 높이: 66(갈대 물가) – 68(둔덕)
mound = np.clip(np.round(WL+0.2+1.8*(0.5+0.5*N2(19, SEED+65))*np.clip(dSWi/5, 0, 1)+0.9*N2(7, SEED+68)*np.clip(dSWi/3, 0, 1)), WL, WL+3).astype(np.int32)
GT = np.where(grow, mound, GT)
# 옛 곧은 둑 땅 쪽 다듬기: 둑 가장자리(곧은 단)를 폭이 4–19칸으로 바뀌는 비탈로 낮춰 곧은 선이 남지 않게
dS_ = np.minimum(dSW_, dSN_)
wsoft = 4+12*(0.5+0.5*N2(40, SEED+90))+3*N2(13, SEED+91)
soft = ~water0 & (dS_ <= 20) & ~PROT & ~keepout & (dROAD > 4) & ~grow & ~cut & (zoneW | zoneN)
tsoft = np.clip(dS_/np.maximum(wsoft, 1), 0, 1)
target = WL+1+tsoft*(g-(WL+1))+0.7*N2(9, SEED+92)
GT = np.where(soft & (g > WL+1), np.minimum(GT, np.round(target)).astype(np.int32), GT)
T5['둑땅다듬기열'] = int((soft & (g > WL+1) & (GT < g)).sum())
NEWW |= cut
BED = np.where(cut, WL-np.where(dSWo <= 2, 1, 2), BED)
SWAMPNEW = grow | pocket | cut | (soft & (GT < g))
BED = np.where(pocket, WL-1, BED)
OUT['T5'] = T5

# ------------------------------------------------------------------ 경사 제한(새로 생긴 급한 단 없애기)
NEWW &= ~PROTN
LANDA = ~(NEWW | pocket) & ~(water0 & ~FILL)
def _lstep(Hh, land):
    o = np.zeros(Hh.shape, np.int32)
    d = np.abs(np.diff(Hh, axis=0))*(land[:-1] & land[1:]); o[:-1] = np.maximum(o[:-1], d); o[1:] = np.maximum(o[1:], d)
    d = np.abs(np.diff(Hh, axis=1))*(land[:, :-1] & land[:, 1:]); o[:, :-1] = np.maximum(o[:, :-1], d); o[:, 1:] = np.maximum(o[:, 1:], d)
    return o
SLIM = np.maximum(3, nd.maximum_filter(_lstep(g, ~water0), 5))
EDIT = LANDA & ~PROT & ((dW <= 24) | FILL | BAND | SWAMPNEW)
FLOOR = np.where((dW <= 2.5) & LANDA, WL, -999)
GT = GT.astype(np.int32)
for rnd in range(6):
    ch_ = 0
    for it in range(300):
        Gm = np.where(LANDA, GT, -9999)
        up = np.full_like(GT, -9999)
        for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)): up = np.maximum(up, np.roll(Gm, sh, ax))
        new = np.where(EDIT, np.maximum(GT, up-SLIM), GT)
        if (new == GT).all(): break
        ch_ += int((new != GT).sum()); GT = new
    for it in range(300):
        Gm = np.where(LANDA, GT, 9999)
        lo = np.full_like(GT, 9999)
        for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)): lo = np.minimum(lo, np.roll(Gm, sh, ax))
        new = np.where(EDIT, np.maximum(np.minimum(GT, lo+SLIM), FLOOR), GT)
        if (new == GT).all(): break
        ch_ += int((new != GT).sum()); GT = new
    if ch_ == 0: break
OUT['경사제한'] = dict(라운드=rnd+1)
SA_ = _lstep(np.where(LANDA, GT, g), LANDA)
OUT['경사제한']['새급단(4칸이상·원래+2초과)'] = int((nd.binary_dilation(EDIT, iterations=1) & (SA_ >= 4) & (SA_ > SLIM)).sum())
log('경사제한', OUT['경사제한'])

# ------------------------------------------------------------------ 바뀌는 열
ARCH = NEWW & ROADB
FILLW = FILL & ~NEWW
MODLAND = (GT != g) & ~NEWW & ~PROT
BANDCH = BAND & MODLAND
MOD = NEWW | FILLW | MODLAND | pocket
# 물 열은 GT=BED
GT = np.where(NEWW | pocket, BED, GT)
WTR = NEWW | pocket
# 길 노면 칸은 블록 그대로(굴만 아래)
OUT['바뀐열'] = dict(전체=int(MOD.sum()), 새물=int(WTR.sum()), 메움=int(FILLW.sum()), 높이만=int(MODLAND.sum()), 굴=int(ARCH.sum()))
OUT['잠금열변경'] = int((MOD & PROTN).sum())
# 넘침 정리: 새 물 4이웃 땅(잠금 아님)은 수면 이상으로
for _ in range(3):
    landN0 = ~WTR & ~(water0 & ~FILLW)
    nbw = np.zeros((H, W), bool)
    for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)): nbw |= np.roll(WTR, sh, ax)
    fix_ = landN0 & nbw & (np.where(MOD, GT, g) < WL) & ~PROTN & ~road
    GT = np.where(fix_, WL, GT); MOD |= fix_
# 물 담김 검사: 새 물 칸의 4이웃 중 땅이면 GT ≥ WL
landN = ~WTR & ~(water0 & ~FILLW)
leak = np.zeros((H, W), bool)
for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)):
    nb_land = np.roll(landN, sh, ax); nb_gt = np.roll(np.where(MOD, GT, g), sh, ax)
    leak |= WTR & nb_land & (nb_gt < WL) & ~np.roll(ARCH, sh, ax)
OUT['넘침열'] = int(leak.sum())
# 길에서 높이 바뀐 열
OUT['길노면열변경'] = int((MOD & road & ~ARCH).sum())
OUT['시험구역변경'] = int((MOD & TZ).sum())
OUT['고목24변경'] = int((MOD & (np.hypot(XX-1125, ZZ-2745) <= 24)).sum())
OUT['높이변경_물24칸밖'] = int((MODLAND & (dW > 24) & ~FILLW & ~SWAMPNEW & ~BAND).sum()); OUT['옛둑띠변경'] = int(BANDCH.sum())
# 리전
regs = sorted({f'r.{x//512}.{z//512}' for x, z in zip(XX[MOD][::7], ZZ[MOD][::7])} | {f'r.{x//512}.{z//512}' for x, z in zip(XX[MOD][:7], ZZ[MOD][:7])})
OUT['리전'] = regs
# 곧은 물가·같은 폭 띠 검사(설계 단계)
from b33e import straight_runs, width_profile
Wafter_ = (water0 & ~FILLW & ~(MOD & ~WTR)) | WTR
selN = nd.binary_dilation(WTR | SWAMPNEW, iterations=3)
def runs_box(Wm, sel):
    zz, xx = np.nonzero(sel); s_ = (slice(zz.min(), zz.max()+1), slice(xx.min(), xx.max()+1))
    r = straight_runs(Wm[s_], sel[s_])
    return [(l, d_, (int(x_+s_[1].start+X0), int(z_+s_[0].start+Z0))) for l, d_, (z_, x_) in r]
OUT['곧은물가24_후'] = runs_box(Wafter_, selN)[:20]
selT5 = nd.binary_dilation(SW, iterations=3) & (zoneW | zoneN)
OUT['늪둑곧은물가24_전'] = runs_box(water0, selT5)[:20]
OUT['늪둑곧은물가24_후'] = runs_box(Wafter_, selT5)[:20]
for nm_, C_ in (('본류', CT), ('갈래1', CB1), ('갈래2', CB2)):
    wp = width_profile(Wafter_, C_, X0, Z0)
    OUT[f'폭_{nm_}'] = dict(최소=int(wp.min()), 최대=int(wp.max()), 표준편차=round(float(wp.std()), 2), 같은폭최장연속=int(max(len(list(gr)) for _, gr in __import__('itertools').groupby(wp)))*4)
log(OUT)
np.savez_compressed(ED/'03-3E_설계.npz', 창=np.array([X0, Z0, X1, Z1]), MOD=MOD, WTR=WTR, GT=GT, ARCH=ARCH, FORD=FORD, FILL=FILLW, KEEP=KEEP, LAKE=LAKE & WTR,
                    SPR=SPR & WTR, RIV=RIV & WTR, SWAMPNEW=SWAMPNEW, GROW=grow, POCKET=pocket, CUT=cut, PROT=PROT, OLD=OLD, SEA=SEA, dW=dW, road=road,
                    CT=CT, CB1=CB1, CB2=CB2)
(QA/'03-3E_설계.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=str), encoding='utf8')
# 그림: 설계 위에서
from PIL import Image, ImageDraw, ImageFont
def render(Gv, Wm, x0, z0, x1, z1, S, path, lines=()):
    sl = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
    gg = Gv[sl].astype(float)
    gx = np.gradient(gg, axis=1); gz = np.gradient(gg, axis=0)
    sh = np.clip(0.8+0.25*(-gx-gz), 0.3, 1.3)
    hn = np.clip((gg-55)/60, 0, 1)
    rgb = np.stack([0.3+0.55*hn, 0.5+0.4*hn, 0.25+0.55*hn], -1)*sh[..., None]
    rgb[Wm[sl]] = (0.15, 0.35, 0.85)
    rgb[road[sl]] = (0.95, 0.85, 0.2)
    rgb[feat[sl] & ~road[sl]] = (1, 0.3, 0.3)
    im = Image.fromarray((np.clip(rgb, 0, 1)*255).astype(np.uint8))
    if S != 1: im = im.resize(((x1-x0)//S, (z1-z0)//S), Image.BOX)
    dr = ImageDraw.Draw(im); ft = ImageFont.truetype('malgun.ttf', 11)
    for x in range((x0//100+1)*100, x1, 100):
        dr.line([((x-x0)//S, 0), ((x-x0)//S, im.height)], fill=(60, 60, 60)); dr.text(((x-x0)//S+2, 2), str(x), fill=(255, 255, 255), font=ft)
    for z in range((z0//100+1)*100, z1, 100):
        dr.line([(0, (z-z0)//S), (im.width, (z-z0)//S)], fill=(60, 60, 60)); dr.text((2, (z-z0)//S+2), str(z), fill=(255, 255, 255), font=ft)
    im.save(path)
Gafter = np.where(MOD, GT, g); Wafter = (water0 & ~FILLW & ~(MOD & ~WTR)) | WTR
render(g, water0, 900, 2250, 2300, 4600, 2, PV/'03-3E_설계_전.png')
render(Gafter, Wafter, 900, 2250, 2300, 4600, 2, PV/'03-3E_설계_후.png')
log('끝')
