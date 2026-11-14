"""03-1A 7차 설계: 6차 높이장(Editing/03-1A_설계높이_6차.npy)에 ① 핵심층 해안 부분 절벽 ② 몸체 남쪽 분지 쪽 낮은 절벽을 더한다.
6차 파일은 그대로 둔다. 월드는 열지 않는다.
 ① 해안: 해안선·바다 칸 그대로. 발치에 폭 4–12 조간대(자갈·암반) → 절벽(높이 20–40) → 위는 몸체 가장 낮은 턱(Y85–105)으로 이어지는 대지.
    절벽 면은 굴곡(대지 가장자리 위치가 해안에서 4–50, 돌출·후퇴), 탈루스 띠, 둥근 위 가장자리, 해식동 2곳(3D, 적용 단계에서 판다).
    길목 3곳: P1 협곡형 경사로(폭 18, 1:3), P2 작은 만(절벽 끊김), P3 북동 분지 배수 골(절벽 끊김).
    서쪽(X<4850)·툰드라는 6차 그대로.
 ② 남쪽: 몸체 남쪽 가장자리(분지를 내려다보는 쪽)에서 '분지 바닥 + 15–30' 등고선 아래 쐐기를 깎아 분지 바닥으로 → 높이 15–30 절벽.
    분지는 넓어지기만 한다. C1 줄기·접촉부·몸체–C1 안부·NE 경사로는 제외. 절벽 띠 200블록마다 길목(폭 ≥12, 원래 6차 사면) 하나 이상.
출력: Editing/03-1A_설계높이_7차.npy, 03-1A_설계7_보조.npz, 03-1A_설계수치_설계7.json, Preview/03-1B_7차설계_*.png
실행: python -I Source/03-1A_설계7.py
"""
from pathlib import Path
import json, os
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import breadth_first_order, connected_components
from PIL import Image, ImageDraw, ImageFont

WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; PV = WS/'Preview'
z = np.load(ED/'03-1A_현황.npz')
g0f = z['ground'].astype(np.int32); seaf = z['sea']; dseaf = z['dsea'].astype(np.float32); fluidf = z['fluid'].astype(np.int32)
h6f = np.load(ED/'03-1A_설계높이_6차.npy').astype(np.int32)
pm = np.load(ED/'03-1A_보존마스크3.npz'); presf = pm['preserve']; names = list(pm['names'])
PLATf = pm[f"m{names.index('바람 고원 정상(Y≥222)+8')}"]
AX = np.load(ED/'03-1A_설계6_보조.npz'); RAMPf = AX['ramp']
H, W = g0f.shape
# ---- 작업 상자(핵심층 북·동) ----
BZ0, BZ1, BX0, BX1 = 380, 1780, 4640, 6000
B = (slice(BZ0, BZ1), slice(BX0, BX1))
g0 = g0f[B]; sea = seaf[B]; dsea = dseaf[B]; h6 = h6f[B].astype(np.float32); pres = presf[B]; RAMP = RAMPf[B]; PLAT = PLATf[B]
wet = (fluidf[B] > g0f[B]) & ~sea
hh, ww = g0.shape
ZZ, XX = np.mgrid[BZ0:BZ1, BX0:BX1]
land = ~sea
OUT = {}
rng = np.random.default_rng(7107)
def vnoise(wl):
    gh, gw = hh//wl+3, ww//wl+3
    a = ndi.zoom(rng.standard_normal((gh, gw)), wl, order=3)[:hh, :ww]
    return (a/np.abs(a).max()).astype(np.float32)
n_wb, n_R, n_A, n_H, n_tal, n_tw, n_s, n_hs, n_8 = (vnoise(w_) for w_ in (36, 70, 160, 180, 22, 30, 24, 90, 8))
def u01(n): return np.clip(0.5+0.5*n/0.6, 0, 1)            # 노이즈 → 0..1 (대부분 고르게)
CX, CZ = 5150, 1150
TH = np.degrees(np.arctan2(ZZ-CZ, XX-CX)).astype(np.float32)
CONTACT = ((XX >= 4774) & (XX <= 4836) & (ZZ >= 1434) & (ZZ <= 1520)) | ((XX >= 5274) & (XX <= 5336) & (ZZ >= 1404) & (ZZ <= 1490))

def seg_dist(pts, X, Z):
    r = np.full(X.shape, 1e9, np.float32)
    for (x1, z1), (x2, z2) in zip(pts[:-1], pts[1:]):
        vx, vz = x2-x1, z2-z1; L2 = vx*vx+vz*vz
        t = np.clip(((X-x1)*vx+(Z-z1)*vz)/L2, 0, 1)
        r = np.minimum(r, np.hypot(X-(x1+t*vx), Z-(z1+t*vz)))
    return r
def smax(a, b, k=5.0):
    hq = np.clip(0.5+0.5*(a-b)/k, 0, 1)
    return b*(1-hq)+a*hq+k*hq*(1-hq)

# ======================= ① 해안 절벽 =======================
SEG = [(-95, -55, 5, 4), (-32, -10, 4, 4)]      # (θ 시작, θ 끝, 앞 점감°, 뒤 점감°)  1° ≈ 11블록
SEG = json.loads(os.environ['S7_SEG']) if 'S7_SEG' in os.environ else SEG
def wtheta(th):
    w = np.zeros(th.shape, np.float32)
    for a, b, ta, tb in SEG:
        up = np.clip((th-(a-ta))/ta, 0, 1); dn = np.clip(((b+tb)-th)/tb, 0, 1)
        v = np.minimum(up, dn); v = v*v*(3-2*v); w = np.maximum(w, v)
    return w
COASTZ = land & (XX >= 4850) & (ZZ <= 1475) & ~ndi.binary_dilation(pres, iterations=6) & ~wet
wX = np.clip((XX-4860)/60, 0, 1)                                     # X4850 쪽으로 사라짐
THw = TH+2.5*n_A/0.6                                                 # 점감 경계가 반지름 직선이 되지 않게 굽힘
wC = wtheta(THw)*wX*np.clip((1475-ZZ)/25, 0, 1)
# P2 작은 만: 해안 쪽만 끊고(만 깊이 약 80–140) 안쪽은 대지를 잇는다(반지름 방향 긴 골이 생기지 않게)
inP2 = np.clip((THw-SEG[0][1])/3, 0, 1)*np.clip((SEG[1][0]-THw)/3, 0, 1)      # 부드러운 θ 띠
w_in = np.clip((dsea-75)/90, 0, 1); w_in = w_in*w_in*(3-2*w_in)
wP2b = np.clip((0.6-wC)/0.4, 0, 1)*inP2                               # 만 바닥 섞음 무게(가장자리에서 0 → 벽 대신 비탈)
wC = wC+inP2*np.maximum(w_in*wX-wC, 0)
wC = ndi.gaussian_filter(wC, 16)*(land | ndi.binary_dilation(land, iterations=2))   # 점감부(구간 끝) 안쪽 비탈이 1:1.2보다 급하지 않게 넓게 매끈히
wP2b = ndi.gaussian_filter(wP2b, 16)
wb = 4+8*u01(n_wb)                                                   # 조간대(평평한 자갈·암반 띠) 폭 4–12
Aamp = 10+15*u01(n_A)                                                # 굴곡 진폭 10–25
R = np.clip(12+Aamp*n_R/0.6, 0, 34)*wC                               # 절벽 면 후퇴 = 그 앞 탈루스 비탈 폭
dF = wb+R                                                            # 절벽 면 위치(해안에서)
Hc = 22+16*u01(n_H)                                                  # 절벽 높이 목표 22–38(해변 위)
# 몸체 사면을 바다 쪽으로 당긴다: 해안거리 dF → dT(6차에서 그 높이가 나오는 거리), D_JOIN에서 0.
# 6차 해안 띠: d>175에서 83+(d-175)/2.6  →  높이 T가 나오는 거리 ≈ 175+2.6·(T-83)
foot = np.where(dsea < 25, 63+4*np.minimum(dF, 25)/25, 67+16*np.clip((dF-25)/150, 0, 1))
Tt = foot+Hc+3                                                        # 위 가장자리 둥글림(−3)만큼 더함
dT = dF+wC*np.maximum(175+2.6*(Tt-83)-dF, 0)
D_JOIN = np.maximum(dT+110, 340.0)
s = dsea-dF
dprime = np.where(s >= 0, dT+s*(D_JOIN-dT)/np.maximum(D_JOIN-dF, 1), dsea)
shift = np.where((s >= 0) & (dsea < D_JOIN), np.maximum(dprime-dsea, 0), 0)
gzs, gxs = (CZ-ZZ).astype(np.float32), (CX-XX).astype(np.float32); gn = np.hypot(gzs, gxs)+1e-6; nx_, nz_ = gxs/gn, gzs/gn   # 안쪽 = 몸체 중심 방향(매끈한 장)
zi, xi = np.mgrid[0:hh, 0:ww].astype(np.float32)
hr = ndi.map_coordinates(h6, [np.clip(zi+shift*nz_, 0, hh-1), np.clip(xi+shift*nx_, 0, ww-1)], order=1, mode='nearest')
hr = np.minimum(hr, foot+wC*(Hc+3)+np.maximum(s, 0)/2.5)              # 당겨 온 높이 상한: 절벽 위 = 해변+20–40, 그 뒤 1:2.5 이하
lip = 3.0*np.clip(1-np.maximum(s, 0)/4, 0, 1)**2*wC                   # 위 가장자리 둥글게
hr = hr-lip
hi = (s >= 0) & COASTZ & (wC > 0.01)
h_c = np.where(hi, np.maximum(h6, hr), h6)
# 탈루스(무너진 바위 비탈): 조간대(wb) 뒤에서 절벽 면까지, 기울기 1:1.3 이하(오를 수 있음), 높이 ≤ 절벽의 45%
fh = np.clip(np.where(hi, h_c, 0), 0, None)
fh_line = ndi.maximum_filter(np.where(hi & (s < 3), h_c, 0), 9)-foot
dd_ = dF-dsea                                                         # 면까지 남은 거리(>0 = 면 앞)
tal = (dd_ > 0) & (dsea > wb) & COASTZ & (wC > 0.3) & (R >= 1)
ta = np.minimum((dsea-wb)/1.3, 0.45*np.maximum(fh_line, 0))*(0.75+0.25*u01(n_tal))
h_c = np.where(tal, np.maximum(h_c, h6+np.floor(np.maximum(ta, 0))), h_c)
tal &= h_c > h6
# ---- P1 협곡형 경사로 ----
def coast_point(th0):
    cz_, cx_ = np.nonzero(ndi.binary_dilation(sea) & land & (np.abs(TH-th0) < 0.6) & (XX >= 4850))
    i = np.argmin(np.hypot(XX[cz_, cx_]-CX, ZZ[cz_, cx_]-CZ))
    return int(XX[cz_[i], cx_[i]]), int(ZZ[cz_[i], cx_[i]])
P1_TH = float(os.environ.get('S7_P1', '-72'))
p1 = coast_point(P1_TH)
# 축: 해안 거리 기울기 방향(내륙)
gzd, gxd = np.gradient(ndi.gaussian_filter(dsea, 6))
i1 = (p1[1]-BZ0, p1[0]-BX0)
ax_ = np.array([gxd[i1[0]+12, i1[1]], gzd[i1[0]+12, i1[1]]]); ax_ = ax_/np.hypot(*ax_)
tt = (XX-p1[0])*ax_[0]+(ZZ-p1[1])*ax_[1]; lat = np.abs(-(XX-p1[0])*ax_[1]+(ZZ-p1[1])*ax_[0])
hw = 9+7*np.clip(1-tt/45, 0, 1)+0.8*n_8                              # 만 입구 16 → 협곡 폭 18
fl = 65+np.maximum(dsea-8, 0)/3.0
CANY = (lat <= hw) & (tt >= -15) & (tt <= 200) & land
h_c = np.where(CANY, np.minimum(h_c, np.maximum(h6, np.round(fl))), h_c)
CANY &= (h_c > h6+0.5) | (dsea < 40)
# P2 만 바닥: 해변에서 1:3.2로 대지까지 오르는 넓은 바닥
COVE = (wP2b > 0.02) & (dsea < 190) & land
cove_fl = np.minimum(h_c, np.maximum(h6, np.round(65+np.maximum(dsea-10, 0)/3.2)))
h_c = np.where(COVE, h_c-wP2b*(h_c-cove_fl), h_c)
# ---- 해식동 2곳 ----
CAVE_TH = [float(v) for v in os.environ.get('S7_CAVES', '-90,-28').split(',')]

# ======================= ② 남쪽 절벽 =======================
SPUR = [(5100, 1080), (5104, 1200), (5106, 1300), (5108, 1425)]
C1 = [(4812, 1496), (4870, 1480), (4950, 1466), (5030, 1448), (5108, 1432), (5190, 1450), (5250, 1470), (5288, 1484)]
dsp = seg_dist(SPUR, XX, ZZ); dc1 = seg_dist(C1, XX, ZZ)
dramp = ndi.distance_transform_edt(~RAMP)
def ramp_(v, a, wdt):
    return np.clip((v-a)/wdt, 0, 1)
dpres = ndi.distance_transform_edt(~pres); dcon = ndi.distance_transform_edt(~CONTACT)
wS = (ramp_(dsp, 58, 45)*ramp_(dc1, 72, 45)*ramp_(dramp, 30, 40)*ramp_(dcon, 20, 40)*ramp_(dpres, 8, 30)*
      ramp_(XX, 4880, 45)*ramp_(-XX, -5400, 40)*ramp_(ZZ, 1080, 30)*ramp_(-ZZ, -1410, 30)*ramp_(dsea, 150, 50)*
      np.maximum(ramp_(XX, 5010, 45), ramp_(ZZ, 1150, 45)))
wS = (wS*wS*(3-2*wS)).astype(np.float32)
SZ = land & (wS > 0.02)
FL = (h6 <= 93) & land & (XX >= 4840) & (XX <= 5560) & (ZZ >= 1080) & (ZZ <= 1500) & ~pres
dfl, (iz, ix) = ndi.distance_transform_edt(~FL, return_indices=True)
Fnn = ndi.gaussian_filter(h6[iz, ix], 14)                             # 최근접 바닥 높이(보로노이 경계 단차가 생기지 않게 넓게 매끈히)
rel = h6-Fnn
Hs = 23+6*np.clip(n_hs/0.6, -1, 1)                                   # 17–29 (위 가장자리 둥글림·탈루스 → 실측 15–30)
BODY = rel >= Hs
K = SZ & ~BODY & (rel > 0.8) & (ndi.distance_transform_edt(~BODY) <= 140)
# 길목: 절벽 선 위 점에서 분지 바닥 쪽으로 폭 16 띠(원래 6차 사면을 남김)
GAPS = json.loads(os.environ['S7_GAPS']) if 'S7_GAPS' in os.environ else [[4935, 1225], [5005, 1215], [5215, 1215], [5300, 1180], [5390, 1175]]
GAPM = np.zeros((hh, ww), bool); GINFO = []; DG = np.full((hh, ww), 1e9, np.float32)
edge0 = BODY & ndi.binary_dilation(K, iterations=2)
for gx_, gz_ in GAPS:
    ez, ex = np.nonzero(edge0 & (np.hypot(XX-gx_, ZZ-gz_) < 60))
    if not len(ez):
        GINFO.append(dict(점=[gx_, gz_], 결과='절벽선 없음')); continue
    j = np.argmin(np.hypot(XX[ez, ex]-gx_, ZZ[ez, ex]-gz_)); pz, px = ez[j], ex[j]
    tz, tx = iz[pz, px], ix[pz, px]                                   # 가장 가까운 분지 바닥 칸
    v = np.array([tx-px, tz-pz], float); L = np.hypot(*v)+1e-6; v /= L
    a0 = np.array([px, pz], float)-v*14; a1 = np.array([tx, tz], float)+v*12
    d_ = seg_dist([(a0[0]+BX0, a0[1]+BZ0), (a1[0]+BX0, a1[1]+BZ0)], XX, ZZ)
    GAPM |= d_ <= 9
    DG = np.minimum(DG, d_)
    GINFO.append(dict(점=[int(px+BX0), int(pz+BZ0)], 바닥칸=[int(tx+BX0), int(tz+BZ0)], 길이=int(L+26), 폭='바닥 18, 옆은 22칸에 걸쳐 비탈로 점감'))
K &= ~GAPM
wG = np.clip((DG-9)/22, 0, 1); wG = wG*wG*(3-2*wG)                     # 길목 혀 옆면: 수직 벽 대신 비탈
hK = np.maximum(g0, Fnn+np.clip(dfl/25, 0, 3))
hK = h6-wS*wG*(h6-np.minimum(h6, hK))                                  # 구역 가장자리·길목 옆에서 깎는 깊이를 0까지 점감
h_s = np.where(K, np.minimum(h6, hK), h6)
dK = ndi.distance_transform_edt(~K)
lipS = (~K) & SZ & (dK <= 3) & (wG > 0.9) & (wS > 0.5)
h_s = np.where(lipS, np.maximum(np.maximum(g0, Fnn), h_s-np.round(2*wS*np.clip(1-(dK-1)/3, 0, 1)**2)), h_s)
dB = ndi.distance_transform_edt(~(SZ & ~K & ~GAPM & (rel > 4)))
taS = np.clip((h6-hK)*0.3, 0, 6)                                      # 탈루스 높이 ≤ 6, 기울기 1:1
talS = K & (dB > 0) & (dB <= taS) & (wS > 0.5) & (wG > 0.9)
h_s = np.where(talS, np.maximum(h_s, hK+np.floor(taS-dB+1)), h_s)

# ======================= 합치기 =======================
h7 = np.where(np.abs(h_c-h6) > 0.01, h_c, h6)
h7 = np.where(np.abs(h_s-h6) > 0.01, h_s, h7)
h7 = np.round(h7)
h7 = np.where(pres | sea | PLAT | (XX < 4850), h6, h7)
h7 = np.where(np.round(h7) < g0, np.maximum(h7, g0), h7)             # 원지반 아래로는 깎지 않음(남쪽 분지도 원지반이 바닥)
h7 = h7.astype(np.int32); h6i = h6.astype(np.int32)

# ---- 마무리: 함정 골 채움(절벽·협곡·탈루스 칸 제외) + 못 나오는 칸(올림만) ----
CLIFFZ0 = (hi | tal | CANY | K | lipS | talS)
def escape(a, exits, climb=1):
    hh_, ww_ = a.shape; N = hh_*ww_; idx = np.arange(N).reshape(hh_, ww_); src, dst = [], []
    for sa, sb in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
        for p, q in ((sa, sb), (sb, sa)):
            ok = (a[q]-a[p]) <= climb; src.append(idx[q][ok]); dst.append(idx[p][ok])
    ex = np.zeros((hh_, ww_), bool); ex[0, :] = ex[-1, :] = ex[:, 0] = ex[:, -1] = True; ex |= exits
    src.append(np.full(int(ex.sum()), N)); dst.append(idx[ex])
    G = coo_matrix((np.ones(sum(len(v) for v in src), np.int8), (np.concatenate(src), np.concatenate(dst))), shape=(N+1, N+1)).tocsr()
    r = np.zeros(N+1, bool); r[breadth_first_order(G, N, directed=True, return_predecessors=False)] = True
    return r[:N].reshape(hh_, ww_)
fp = np.hypot(*np.mgrid[-4:5, -4:5]) <= 4.0
CBAND = ndi.binary_dilation(hi & (s < 10), iterations=2) | (SZ & ~K)
def finish7(h7, rounds=8):
    log = []
    for rd in range(rounds):
        ring = ndi.binary_dilation(h7 != h6i, iterations=6) & land & ~pres & ~PLAT & (XX >= 4850)
        c = ndi.grey_closing(h7, footprint=fp)
        tm = (c-h7 > 6) & ring & ~(ndi.grey_closing(h6i, footprint=fp)-h6i > 6) & ~CANY
        h7 = np.where(tm & CBAND, c, np.where(tm, c-6, h7))              # 절벽 면에 생긴 홈은 면 높이까지 채움
        ok = escape(h7, sea)
        bad = ~ok & ring
        nb = int(bad.sum())
        if nb:
            V = np.where(ok, h7, -10**6).astype(np.int32); reg = ndi.binary_dilation(bad, iterations=10) & ring
            for _ in range(60):
                p = np.pad(V, 1, constant_values=-10**6)
                m = np.maximum.reduce([p[1:-1, :-2], p[1:-1, 2:], p[:-2, 1:-1], p[2:, 1:-1]])-1
                nv = np.where(reg & ~ok, np.maximum(V, m), V)
                if (nv == V).all(): break
                V = nv
            h7 = np.where(reg & ~ok & (V > h7), V, h7)
        log.append(dict(회=rd+1, 함정골채움=int(tm.sum()), 못나오는칸=nb))
        if not tm.any() and nb == 0: break
    return h7, log
h7, OUT['마무리'] = finish7(h7)
h7 = np.where(pres | sea | PLAT | (XX < 4850), h6i, h7)
NEW = h7 != h6i

# ======================= 마스크·해식동 =======================
dhn = np.zeros((hh, ww), np.int32)
for sh in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    dhn = np.maximum(dhn, h7-np.roll(h7, sh, (0, 1)))
CWALL = ndi.binary_dilation(CANY, iterations=3) & ~CANY & hi
FACE_C = (dhn >= 4) & ((hi & (s < 8)) | CWALL) & (XX >= 4850)       # 해안 절벽 면 열(높은 쪽), 협곡 벽 포함
FACE_S = (dhn >= 4) & ndi.binary_dilation(K | talS, iterations=2) & ~K & ndi.binary_dilation(SZ, iterations=3)
seahi = np.where(sea, 999, h7)
TOPF = ndi.maximum_filter(h7, 7)
HF_C = TOPF-ndi.minimum_filter(seahi, 41)                            # 해안 절벽 높이 = 위 가장자리 − 발치 해변
HF_S = TOPF-ndi.minimum_filter(seahi, 15)
CLIFF = FACE_C | FACE_S
LIPC = ndi.binary_dilation(FACE_C, iterations=4) & hi & (h7 > 70)        # 해안 절벽 위 가장자리(잔설)
LIPSm = ndi.binary_dilation(FACE_S, iterations=3) & ~K & SZ               # 남쪽 절벽 위 가장자리
BEACH_R = COASTZ & ~hi & (dsea >= 0.5) & (wC > 0.25) & ~CANY & ~wet & (h7 <= 70)    # 조간대(자갈·암반)
BEACH_S = land & ~wet & (dsea <= 18) & (h7 <= 70) & (((wC <= 0.25) & (XX >= 4900) & (ZZ <= 1470) & ndi.binary_dilation(wC > 0.02, iterations=60)) | ndi.binary_dilation(CANY, iterations=4))
BEACH_S |= land & ~wet & (dsea <= 16) & (h7 <= 70) & (XX >= 5650) & (ZZ >= 1240) & (ZZ <= 1370)     # P3 배수 골 앞 해변
BEACH_S &= ~BEACH_R
TALUS = (tal | talS) & (h7 > h6i)
# 해식동: 지정 θ 근처 절벽 면(높이 ≥22) 중 길목에서 먼 곳
CAVES = []
for th0 in CAVE_TH:
    cand = FACE_C & (np.abs(TH-th0) < 6) & (dhn >= 14) & ~ndi.binary_dilation(CANY, iterations=40) & ~CWALL
    cz_, cx_ = np.nonzero(cand)
    if not len(cz_): CAVES.append(dict(θ=th0, 결과='자리 없음')); continue
    j = int(np.argmax(dhn[cz_, cx_])); fz, fx = cz_[j], cx_[j]
    foot = int(h7[fz, fx]-dhn[fz, fx])
    if not (64 <= foot <= 80): CAVES.append(dict(θ=th0, 결과=f'발치 높이 {foot}')); continue
    v = np.array([gxd[fz, fx], gzd[fz, fx]]); v /= np.hypot(*v)                       # 안쪽(해안에서 먼 쪽)
    vox = []
    for t in range(0, 8):
        for l in range(-2, 3):
            if t >= 6 and abs(l) == 2: continue
            x = int(round(fx+v[0]*t-v[1]*l)); zc = int(round(fz+v[1]*t+v[0]*l))
            top = 4 if abs(l) < 2 else 3
            if t >= 6: top -= 1
            if h7[zc, x] >= foot+top+6 and land[zc, x] and not pres[zc, x]:
                vox.append([x+BX0, zc+BZ0, foot+1, foot+top])
    CAVES.append(dict(θ=th0, 입구=[int(fx+BX0), int(fz+BZ0)], 바닥Y=foot, 절벽높이=int(dhn[fz, fx]), 깊이=8, 폭=5, 높이=4, 칸=vox))
    # 동굴 앞은 탈루스를 걷어 낸다
    near = np.hypot(XX-(fx+BX0), ZZ-(fz+BZ0)) <= 6
    h7 = np.where(near & TALUS, h6i, h7); TALUS &= ~near

def comp(a, blocked, up=1, dn=3):
    hh_, ww_ = a.shape; N = hh_*ww_; idx = np.arange(N).reshape(hh_, ww_); S_, D_ = [], []
    for sa, sb in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
        for p, q in ((sa, sb), (sb, sa)):
            dd = a[q]-a[p]; okk = (dd <= up) & (dd >= -dn) & ~blocked[p] & ~blocked[q]
            S_.append(idx[p][okk]); D_.append(idx[q][okk])
    G = coo_matrix((np.ones(sum(len(v) for v in S_), np.int8), (np.concatenate(S_), np.concatenate(D_))), shape=(N, N))
    _, lb = connected_components(G, directed=True, connection='strong')
    return lb.reshape(hh_, ww_)
# 조간대: 원래 해변의 단차 2 이상(작은 둔덕)은 낮은 쪽을 올려 걸을 수 있게(바다 칸·탈루스·절벽 면은 그대로)
BEACH_FIX = 0
srcm = BEACH_R | TALUS
for _ in range(12):
    p = np.pad(np.where(srcm, h7, -999), 1, constant_values=-999)
    m = np.maximum.reduce([p[1:-1, :-2], p[1:-1, 2:], p[:-2, 1:-1], p[2:, 1:-1]])-1
    up_ = BEACH_R & ~TALUS & (m > h7)
    if not up_.any(): break
    BEACH_FIX += int(up_.sum()); h7 = np.where(up_, m, h7)
TAL_FIX = 0
for _ in range(4):                                                    # 걸어서 못 닿는 탈루스 칸은 걷어 낸다
    LB = comp(h7, sea | (pres & ~RAMP)); bigl = LB[1045-BZ0, 5079-BX0]
    badt = (TALUS | BEACH_R) & (LB != bigl) & land
    rm = ndi.binary_dilation(badt, iterations=1) & TALUS
    if not rm.any(): break
    h7 = np.where(rm, h6i, h7); TALUS &= ~rm; TAL_FIX += int(rm.sum())
def reach_to(a, target, blocked, up=1, dn=3):
    """target에 (오르기 up, 내리기 dn으로) 걸어서 닿을 수 있는 칸."""
    hh_, ww_ = a.shape; N = hh_*ww_; idx = np.arange(N).reshape(hh_, ww_); S_, D_ = [], []
    for sa, sb in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
        for p, q in ((sa, sb), (sb, sa)):
            dd = a[q]-a[p]; okk = (dd <= up) & (dd >= -dn) & ~blocked[p] & ~blocked[q]
            S_.append(idx[q][okk]); D_.append(idx[p][okk])                 # 거꾸로 간선
    S_.append(np.full(int(target.sum()), N)); D_.append(idx[target])
    G = coo_matrix((np.ones(sum(len(v) for v in S_), np.int8), (np.concatenate(S_), np.concatenate(D_))), shape=(N+1, N+1)).tocsr()
    r = np.zeros(N+1, bool); r[breadth_first_order(G, N, directed=True, return_predecessors=False)] = True
    return r[:N].reshape(hh_, ww_)
PIT_FIX = 0
for _ in range(8):                                                    # 바다 없이 걸어 나올 수 없는 조간대 칸: 나갈 수 있는 이웃 −1까지 올림
    LB = comp(h7, sea | (pres & ~RAMP)); bigl = LB[1045-BZ0, 5079-BX0]
    okc = reach_to(h7, (LB == bigl) & land, sea) & land
    p = np.pad(np.where(okc, h7, 10**6), 1, constant_values=10**6)
    m = np.minimum.reduce([p[1:-1, :-2], p[1:-1, 2:], p[:-2, 1:-1], p[2:, 1:-1]])
    tgt = (BEACH_R | TALUS) & ~okc & land & (m < 10**6) & (m-1 > h7)
    spike = (BEACH_R | TALUS) & ~okc & land & ~tgt & (h7 > h6i)          # 올린 칸인데 못 나가면 원래 높이로
    if not tgt.any() and not spike.any(): break
    PIT_FIX += int(tgt.sum()+spike.sum()); h7 = np.where(tgt, m-1, np.where(spike, h6i, h7)); TALUS &= ~spike
h7, OUT['마무리2'] = finish7(h7)
h7 = np.where(pres | sea | PLAT | (XX < 4850), h6i, h7)
chg_all = (h7 != g0) & land

# ======================= 수치 =======================
NEW = h7 != h6i
coast = ndi.binary_dilation(sea) & land
TZ = (XX >= 4850) & (ZZ <= 1475) & (ZZ >= 380)
coastT = coast & TZ
fcm = FACE_C & ~CWALL & (HF_C >= 15)                                  # 해안을 따라 선 절벽 면(협곡 벽 제외)
fdist, (fz_i, fx_i) = ndi.distance_transform_edt(~fcm, return_indices=True)
cliffcoast = coastT & (fdist <= 50)
OUT['해안'] = dict(대상해안칸=int(coastT.sum()), 절벽해안칸=int(cliffcoast.sum()), 절벽비율=round(float(cliffcoast.sum()/max(coastT.sum(), 1)*100), 1),
                  θ구간=SEG, 판정='해안 칸에서 50 안에 높이 15 이상 절벽 면이 있으면 절벽 해안')
fc = fcm
hts = HF_C[fc]
OUT['해안절벽면'] = dict(면열=int(fc.sum()), 높이_p10=int(np.percentile(hts, 10)), 중앙=int(np.median(hts)), p90=int(np.percentile(hts, 90)), 최대=int(hts.max()),
                    높이20이상_비율=round(float((hts >= 20).mean()*100), 1), 높이40초과_비율=round(float((hts > 40).mean()*100), 1),
                    면위치_해안에서_p10_중앙_p90=[round(float(np.percentile(dsea[fc], q)), 1) for q in (10, 50, 90)])
# 굴곡: θ 0.5° 칸마다 면 위치 중앙값의 흔들림(이동평균 대비)
bins = np.round(TH[fc]*2)/2; dv = dsea[fc]; ub = np.unique(bins)
med = np.array([np.median(dv[bins == b]) for b in ub]); smooth = ndi.uniform_filter1d(med, 41)
OUT['해안절벽면']['굴곡(면 위치 − 이동평균 20°, p5/p95)'] = [round(float(np.percentile(med-smooth, 5)), 1), round(float(np.percentile(med-smooth, 95)), 1)]
# 조간대 폭: 절벽 해안칸에서 바다 쪽 평평한 띠(탈루스 전) = wb
OUT['조간대'] = dict(칸=int(BEACH_R.sum()), 평평한띠폭_p10_중앙_p90=[round(float(np.percentile(wb[cliffcoast], q)), 1) for q in (10, 50, 90)],
                   해안에서_면까지_p10_중앙_p90=[round(float(np.percentile(fdist[cliffcoast], q)), 1) for q in (10, 50, 90)])
OUT['탈루스'] = dict(칸=int(TALUS.sum()))
OUT['해식동'] = [{k: v for k, v in c_.items() if k != '칸'} | dict(공기칸열=len(c_.get('칸', []))) for c_ in CAVES]
# 길목
def pinfo(name, mask):
    zz_, xx_ = np.nonzero(mask)
    return dict(이름=name, 중심=[int(XX[zz_, xx_].mean()), int(ZZ[zz_, xx_].mean())], 칸=int(mask.sum()))
P2m = coastT & (wC < 0.05) & (TH > SEG[0][1]) & (TH < SEG[1][0])
P3m = coastT & (wC < 0.05) & (TH > SEG[1][1])
hb = np.histogram(TH[coastT], bins=np.arange(-120, 35, 5))
OUT['해안칸_θ5도'] = {int(a): int(n) for a, n in zip(hb[1][:-1], hb[0])}
OUT['해안길목'] = [dict(pinfo('P1 협곡형 경사로(1:3)', CANY & (dsea < 30)), 해안점=list(p1), 축=[round(float(ax_[0]), 3), round(float(ax_[1]), 3)], 폭='입구 16 → 18', θ=P1_TH),
                  dict(pinfo('P2 작은 만(절벽 끊김)', P2m), 해안폭_블록=int(P2m.sum())),
                  dict(pinfo('P3 북동 분지 배수 골(절벽 끊김)', P3m), 해안폭_블록=int(P3m.sum()))]
# 남쪽 절벽
from scipy.sparse.csgraph import dijkstra
def run_lengths(edge):
    """8-연결 성분마다 지름(가장 먼 두 점 사이 걸음 길이)."""
    lab, n = ndi.label(edge, structure=np.ones((3, 3)))
    out = []
    for i in range(1, n+1):
        zz_, xx_ = np.nonzero(lab == i); m = len(zz_)
        if m < 3: out.append([m, int(XX[zz_[0], xx_[0]]), int(ZZ[zz_[0], xx_[0]])]); continue
        key = {(a, b_): k for k, (a, b_) in enumerate(zip(zz_, xx_))}; S_, D_, C_ = [], [], []
        for k, (a, b_) in enumerate(zip(zz_, xx_)):
            for da in (-1, 0, 1):
                for db in (-1, 0, 1):
                    j = key.get((a+da, b_+db))
                    if j is not None and j != k: S_.append(k); D_.append(j); C_.append(1.4142 if da and db else 1.0)
        G = coo_matrix((C_, (S_, D_)), shape=(m, m)).tocsr()
        d0 = dijkstra(G, indices=0); a_ = int(np.argmax(np.where(np.isfinite(d0), d0, -1)))
        d1 = dijkstra(G, indices=a_); L = float(np.max(np.where(np.isfinite(d1), d1, 0)))
        out.append([int(round(L)), int(XX[zz_, xx_].mean()), int(ZZ[zz_, xx_].mean())])
    return sorted(out, key=lambda t: -t[0])
fs = FACE_S & (HF_S >= 8)
hs_ = HF_S[FACE_S & (HF_S >= 15)]
# 못 걷는 절벽 띠: 깎은 칸(K)과 맞닿고 단차 ≥2 인 위쪽 칸
edgeS = ~K & SZ & (dhn >= 2) & ndi.binary_dilation(K, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)) & (DG > 20)
RUNS = run_lengths(edgeS)
RC = run_lengths(ndi.binary_dilation(fcm, iterations=1) & fcm | fcm)
OUT['해안절벽면']['띠_길이_큰순'] = RC[:8]; OUT['해안절벽면']['띠_총길이'] = int(sum(r[0] for r in RC if r[0] >= 10))
OUT['남쪽절벽'] = dict(면열_높이8이상=int(fs.sum()), 면열_높이15이상=int(len(hs_)), 높이_p10=int(np.percentile(hs_, 10)) if len(hs_) else 0, 중앙=int(np.median(hs_)) if len(hs_) else 0,
                   p90=int(np.percentile(hs_, 90)) if len(hs_) else 0, 최대=int(hs_.max()) if len(hs_) else 0, 높이30초과_비율=round(float((hs_ > 30).mean()*100), 1) if len(hs_) else 0,
                   못걷는띠_길이_큰순=RUNS[:12], 못걷는띠_총길이=int(sum(r[0] for r in RUNS)),
                   깎은칸=int((K & (h7 < h6i)).sum()), 깎음최대=int((h6i-h7)[K].max()) if K.any() else 0, 길목=GINFO)
b = np.zeros((H, W), np.int32); b[:] = h6f; b[B] = h7
bb = b[1150:1500, 4850:5300]
OUT['분지_X4850-5300_Z1150-1500'] = dict(Y100이하_비율=round(float((bb <= 100).mean()*100), 1), 중앙값=float(np.median(bb)),
                                       차6=dict(Y100이하_비율=round(float((h6f[1150:1500, 4850:5300] <= 100).mean()*100), 1)))
OUT['검수'] = dict(보존마스크_변경=int((NEW & pres).sum()), 바다_변경=int((NEW & sea).sum()), 고원정상_변경=int((NEW & PLAT).sum()),
                 X4850미만_변경=int((NEW & (XX < 4850)).sum()), 허용리전밖=int((NEW & (ZZ >= 2048)).sum()),
                 변경칸_6차대비=int(NEW.sum()), 올림칸=int((h7 > h6i).sum()), 깎음칸=int((h7 < h6i).sum()), 올림최대=int((h7-h6i).max()), 깎음최대=int((h6i-h7).max()),
                 원지반아래=int((h7 < g0).sum()))
ok = escape(h7, sea)
chg_all = (h7 != g0) & land
OUT['검수']['못나오는칸(바다 포함 출구, 6차와 같은 방식)'] = int((~ok & chg_all & ~pres).sum())
# 바다 없이(육로만): 조간대·탈루스·협곡 칸이 내륙 큰 성분에 걸어서 닿는가 (오르기1·내리기3, 강한 연결)
OUT['탈루스']['못닿아_걷어낸칸'] = TAL_FIX
OUT['조간대']['단차2이상_메운칸(올림)'] = BEACH_FIX
LB = comp(h7, sea | (pres & ~RAMP))
bigl = LB[1045-BZ0, 5079-BX0]                                         # 백설 마루
under = (BEACH_R | TALUS | CANY) & land
RCH = reach_to(h7, LB == bigl, sea)
OUT['절벽밑_육로'] = dict(조간대·탈루스·협곡칸=int(under.sum()), 내륙큰성분과_이어짐=int((LB[under] == bigl).sum()),
                       못이어진칸=int((LB[under] != bigl).sum()), 걸어서_내륙으로_못나가는칸=int((under & ~RCH).sum()))
OUT['못나오는칸_육로(바다 출구 없이)'] = dict(변경칸전체=int((chg_all & ~RCH & ~pres & land).sum()), 그중_7차에서바뀐칸=int((NEW & ~RCH & land).sum()), 조간대_올려맞춘칸=PIT_FIX)
lq, nq = ndi.label(NEW & ~RCH & land)
OUT['못나오는칸_육로(바다 출구 없이)']['7차칸_무리'] = sorted([[int(XX[lq == i].mean()), int(ZZ[lq == i].mean()), int((lq == i).sum())] for i in range(1, nq+1)], key=lambda t: -t[2])[:8]
hm = HF_C[fcm & (wC >= 0.9)]
OUT['해안절벽면']['본구간(점감 제외, w≥0.9)_높이_p10_중앙_p90_최대'] = [int(np.percentile(hm, q)) for q in (10, 50, 90, 100)] if len(hm) else None
OUT['해안절벽면']['본구간_높이20–40_비율'] = round(float(((hm >= 20) & (hm <= 40)).mean()*100), 1) if len(hm) else None
lu, nu = ndi.label(under & (LB != bigl))
OUT['절벽밑_육로']['못이어진_무리'] = sorted([[int(XX[lu == i].mean()), int(ZZ[lu == i].mean()), int((lu == i).sum())] for i in range(1, nu+1)], key=lambda t: -t[2])[:10]
mch = chg_all & ~(pres & ~RAMP) & ~CLIFF
OUT['연결성_변경칸(절벽 면 열 제외, 오르기1·내리기3 강연결)'] = dict(칸=int(mch.sum()), 큰성분비율=round(float((LB[mch] == bigl).mean()*100), 3))
lo_, no_ = ndi.label(mch & (LB != bigl))
if no_:
    sz_ = ndi.sum(np.ones_like(lo_), lo_, range(1, no_+1)); top_ = np.argsort(-sz_)[:10]+1
    OUT['연결성_변경칸(절벽 면 열 제외, 오르기1·내리기3 강연결)']['밖_무리'] = [[int(XX[lo_ == i].mean()), int(ZZ[lo_ == i].mean()), int(sz_[i-1])] for i in top_]
    OUT['연결성_변경칸(절벽 면 열 제외, 오르기1·내리기3 강연결)']['밖_7차변경칸'] = int((mch & (LB != bigl) & NEW).sum())
nc = ~(pres & ~RAMP) & chg_all
OUT['연결성_변경칸(절벽 포함)'] = round(float((LB[nc] == bigl).mean()*100), 3)
c = ndi.grey_closing(h7, footprint=fp)
OUT['함정골(변경칸, 경사로2칸밖, 협곡 제외)'] = int(((c-h7 > 6) & chg_all & ~ndi.binary_dilation(RAMP, iterations=2) & ~CANY).sum())
print(json.dumps(OUT, ensure_ascii=False, default=int))

# ======================= 저장 =======================
H7 = h6f.copy().astype(np.int16); H7[B] = h7
np.save(ED/'03-1A_설계높이_7차.npy', H7)
def full(m):
    a = np.zeros((H, W), bool); a[B] = m; return a
np.savez_compressed(ED/'03-1A_설계7_보조.npz', face_c=full(FACE_C), face_s=full(FACE_S), cliff=full(CLIFF), lip_c=full(LIPC), lip_s=full(LIPSm),
                    beach_r=full(BEACH_R), beach_s=full(BEACH_S), talus=full(TALUS), canyon=full(CANY), cut_s=full(K), gaps=full(GAPM),
                    coast_hi=full(hi & (h7 > h6i)))
OUT['해식동_칸'] = [c_.get('칸', []) for c_ in CAVES]
(ED/'03-1A_설계수치_설계7.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=int), encoding='utf8')

# ======================= 평면도 =======================
FS = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 12); FT = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 16)
STOPS = np.array([[0, 70, 120, 90], [0.12, 105, 145, 88], [0.3, 140, 140, 105], [0.5, 165, 160, 150], [0.68, 215, 215, 222], [1, 252, 252, 255]])
def colorize(h):
    hs = h.astype(float); t = np.clip((hs-60)/(250-60), 0, 1)
    rgb = np.stack([np.interp(t, STOPS[:, 0], STOPS[:, i]) for i in (1, 2, 3)], -1)
    gz, gx = np.gradient(hs); rgb *= np.clip(0.9-0.07*gx-0.09*gz, 0.35, 1.3)[..., None]
    for l in range(70, 300, 10):
        e = hs >= l; ed = (e ^ np.roll(e, 1, 0)) | (e ^ np.roll(e, 1, 1)); rgb[ed] *= (0.55 if l % 50 == 0 else 0.8)
    rgb[sea] = [40, 80, 165]
    return rgb
def ticks(d):
    for x in range(BX0, BX1, 50):
        d.line([(x-BX0, 0), (x-BX0, 6 if x % 100 else 14)], fill=(0, 0, 0))
        if x % 100 == 0: d.text((x-BX0+2, 2), str(x), fill=(0, 0, 0), font=FS)
    for zc in range(400, BZ1, 50):
        d.line([(0, zc-BZ0), (6 if zc % 100 else 14, zc-BZ0)], fill=(0, 0, 0))
        if zc % 100 == 0: d.text((16, zc-BZ0-7), str(zc), fill=(0, 0, 0), font=FS)
for nm, hgt, marks in (('6차', h6i, False), ('7차', h7, True)):
    rgb = colorize(hgt)
    rgb[pres & ~sea] = rgb[pres & ~sea]*0.65+np.array([150, 60, 190])*0.35
    if marks:
        rgb[BEACH_R] = [205, 190, 160]; rgb[BEACH_S] = [235, 220, 150]; rgb[TALUS] = [120, 110, 100]
        rgb[FACE_C] = [200, 40, 40]; rgb[FACE_S] = [230, 120, 20]; rgb[GAPM & SZ] = rgb[GAPM & SZ]*0.6+np.array([0, 200, 255])*0.4
        rgb[CANY] = rgb[CANY]*0.6+np.array([0, 200, 255])*0.4
    im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255))); d = ImageDraw.Draw(im); ticks(d)
    if marks:
        for c_ in CAVES:
            if '입구' in c_: x, zc = c_['입구']; d.ellipse([x-BX0-6, zc-BZ0-6, x-BX0+6, zc-BZ0+6], outline=(0, 0, 0), width=2); d.text((x-BX0+8, zc-BZ0-8), '해식동', fill=(0, 0, 0), font=FS)
        for t_, (x, zc) in (('P1', p1), ('P2', OUT['해안길목'][1]['중심']), ('P3', OUT['해안길목'][2]['중심'])):
            d.text((x-BX0-30, zc-BZ0-20), t_, fill=(0, 0, 0), font=FT, stroke_width=2, stroke_fill=(255, 255, 255))
    can = Image.new('RGB', (im.width, im.height+60), (250, 250, 248)); can.paste(im, (0, 34)); dd = ImageDraw.Draw(can)
    dd.text((6, 6), f'03-1B {nm} 설계 평면도 (등고선 10, 굵은 선 50)' + (' — 빨강=해안 절벽 면, 주황=남쪽 절벽 면, 하늘=길목(협곡·남쪽), 베이지=조간대, 노랑=길목 앞 모래·자갈, 회갈=탈루스' if marks else ''), fill=(0, 0, 0), font=FT)
    can.save(PV/f'03-1B_7차설계_평면_{nm}.png')
print('완료')
