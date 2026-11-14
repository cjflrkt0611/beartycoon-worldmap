"""03-1A 6차 마무리 설계 (03-1A_설계5.py 를 바탕으로 고침. 5차 파일·결과는 그대로 둔다).
6차 변경: ① NW 지그재그 제거(마스크 해제 0) ② 몸체–C1 줄기 안부 Y115–125 ③ 못 나오는 칸 0
          ④ 길목 간격 30–80(노이즈 파장 단축 + 정해진 간격 길목) ⑤ 3차 산맥 동사면·황혼 깎기 경계 완충 폭 확대.
(아래는 5차 설명)
'하나의 큰 설산 몸체 + 표면의 턱(단구)·낮은 언덕·얕은 골', 걸어서 탐험하는 구릉 원칙 유지.
  1) 몸체: E1 마루 하나(Y150–166) + 몸체 위 낮은 언덕 → 최고 마루 Y170–190. 북사면 1:5.5, 남사면 1:3.4(평균).
  2) 턱: 높이 퍼텐셜 q를 계단 사상(5단, 단 경계 높이는 자리마다 ±3.5)으로 바꾼다. 오름면 1:2.5, 턱 기울기 약 1:10.
     q에 좌표 굴곡·얕은 골·노이즈가 들어가 턱 가장자리가 등고선을 따라 굽이친다.
  3) 길목: 단마다 다른 노이즈의 0-등위선 띠(폭 약 10)에서 계단을 없애 1:3.4–1:5.5 사면으로 둔다.
  4) 낮은 언덕 12개(핵심) + 6개(화산북): 높이 7–24, 반경 35–105.
  5) C1: 몸체에서 남쪽으로 뻗은 낮은 줄기(안부 Y106) → C1(Y108–152). 고원 벽 앞은 바닥 Y78–90 분지로 남긴다.
  6) 고원 경사로: NW·NE 벽을 따라 지그재그(1:3, 폭 5, 되돌이마다 쉼터 턱 8). 고원 정상면(현황 Y≥222)은 그대로.
  7) 경사 상한은 안전용(1:1.5)만. 4차의 1:2.6 캡(원뿔면·평면 판의 원인)은 없앴다.
월드는 열지 않는다. 판독 자료만 읽는다.
출력: Editing/03-1A_설계높이_6차.npy, _핵심_6차.npy, 03-1A_설계수치_설계6.json, 03-1A_설계6_보조.npz
실행: python -I Source/03-1A_설계6.py
"""
from pathlib import Path
import json, heapq, shutil
import numpy as np
from scipy import ndimage as ndi

WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; RF = WS/'참고'
import os
SPUR_SADDLE = int(os.environ.get('S6_SADDLE', '124'))
SPUR_SLOPE = float(os.environ.get('S6_SPURSLOPE', '2.8'))   # 5차 3.2
SPUR_CREST = float(os.environ.get('S6_SPURCREST', '14'))     # 5차 18
RANGE_BUF = float(os.environ.get('S6_RANGEBUF', '48'))     # 3차 산맥 띠 완충 폭(5차 24)
TW_BUF = float(os.environ.get('S6_TWBUF', '170'))          # 황혼 깎기 동쪽 경계 감쇠 폭(5차 80)

z = np.load(ED/'03-1A_현황.npz')
g0 = z['ground'].astype(np.int32); sea = z['sea']; dsea = z['dsea'].astype(float)
H, W = g0.shape
ZZ, XX = np.mgrid[0:H, 0:W]
land = ~sea
OUT = {}
pm = np.load(ED/'03-1A_보존마스크3.npz'); pres = pm['preserve']; names = list(pm['names'])
PLAT = pm[f"m{names.index('바람 고원 정상(Y≥222)+8')}"]
CONTACT = ((XX >= 4774) & (XX <= 4836) & (ZZ >= 1434) & (ZZ <= 1520)) | ((XX >= 5274) & (XX <= 5336) & (ZZ >= 1404) & (ZZ <= 1490))

rng = np.random.default_rng(5105)
def vnoise(wl):
    gh, gw = H//wl+3, W//wl+3
    zz = ndi.zoom(rng.standard_normal((gh, gw)), wl, order=3)[:H, :W]
    return zz/np.abs(zz).max()
n24, n48, n96, n160, n320 = vnoise(24), vnoise(48), vnoise(96), vnoise(160), vnoise(320)
wx, wz = vnoise(140), vnoise(140)
LVN = [vnoise(200) for _ in range(8)]            # 턱 경계 높이 굴곡(단마다 다름)
WK_WL = 30
WKN = [vnoise(WK_WL) for _ in range(8)]         # 길목 노이즈(단마다 다름). 6차: 파장 56 → 30 (길목 간격 단축)

def segfield(pts, X, Z):
    """최근접 거리 r, 마루 높이 yc, 진행 방향 오른쪽(남쪽)이면 True."""
    rbest = np.full(X.shape, 1e9); yc = np.zeros(X.shape); side = np.zeros(X.shape, bool)
    for (x1, z1, y1), (x2, z2, y2) in zip(pts[:-1], pts[1:]):
        vx, vz = x2-x1, z2-z1; L2 = vx*vx+vz*vz
        t = np.clip(((X-x1)*vx+(Z-z1)*vz)/L2, 0, 1)
        r = np.hypot(X-(x1+t*vx), Z-(z1+t*vz))
        y = y1+(y2-y1)*(t*t*(3-2*t))
        sel = r < rbest
        rbest = np.where(sel, r, rbest); yc = np.where(sel, y, yc)
        side = np.where(sel, (vx*(Z-z1)-vz*(X-x1)) > 0, side)
    return rbest, yc, side

def smin(a, b, k=10.0):
    hh = np.clip(0.5+0.5*(b-a)/k, 0, 1)
    return b*(1-hh)+a*hh-k*hh*(1-hh)
def smax(a, b, k=8.0):
    return -smin(-a, -b, k)

def coast_band(d, wb=25, whb=150, env=2.6):
    t = np.clip((d-(wb+whb))/40, 0, 1)
    dw = d + t*(22*n96+10*n48)
    c = np.where(d < wb, 63+4*d/wb, 67+16*np.clip((d-wb)/whb, 0, 1))
    return np.where(dw > wb+whb, 83+(dw-(wb+whb))/env, c)

def ridge_pot(pts, box, crest=30, s_r=3.4, s_l=5.5, warp=14):
    """마루 퍼텐셜: 마루 둥글기 crest, 왼쪽(북) 1:s_l, 오른쪽(남) 1:s_r, 자리마다 ±15%."""
    zs, xs = box
    X, Z = XX[zs, xs].astype(float)+warp*wx[zs, xs], ZZ[zs, xs].astype(float)+warp*wz[zs, xs]
    r, yc, side = segfield(pts, X, Z)
    s = np.where(side, s_r, s_l)*(1+0.15*n160[zs, xs])
    drop = np.where(r < crest, r*r/(2*crest*s), crest/(2*s)+(r-crest)/s)
    return yc-drop

def valley_cut(h, valleys, box):
    zs, xs = box
    X, Z = XX[zs, xs].astype(float)+8*wx[zs, xs], ZZ[zs, xs].astype(float)+8*wz[zs, xs]
    for pts, wf_head, wf_mouth, sv, reach, maxcut in valleys:
        r, f, _ = segfield(pts, X, Z)
        fy = np.array([p[2] for p in pts]); pr = np.clip((fy.max()-f)/max(fy.max()-fy.min(), 1), 0, 1)
        wf = wf_head+(wf_mouth-wf_head)*pr
        u = np.where(r < wf, 1.5*(r/np.maximum(wf, 1))**2, 1.5+(r-wf)/sv)
        w = np.clip(1-(r-wf-reach*0.6)/(reach*0.4), 0, 1); w = w*w*(3-2*w)
        (x1, z1, _), (x2, z2, _) = pts[-2], pts[-1]
        vx, vz = x2-x1, z2-z1; L = np.hypot(vx, vz)
        over = ((X-x1)*vx+(Z-z1)*vz)/(L*L)-1.0
        w = w*np.clip(1-over*L/30.0, 0, 1)
        h = h-np.minimum(w*np.maximum(h-(f+u), 0), maxcut)
    return h

# ======================= 턱(단구) 사상 =======================
def terrace(q, box, levels, amp=3.5, tau=0.35, riser=2.5, wk_frac=0.22):
    """q(높이 퍼텐셜)를 계단으로. 단 [b_i, b_i+1) 안에서 앞쪽은 턱(기울기 tau·|∇q|), 끝쪽은 오름면(1:riser).
    길목(wk=1)에서는 계단 없이 q 그대로(= 1:s 사면). 반환: 높이, 단 번호(-1=턱 밖), 오름면 표시, 길목 무게."""
    zs, xs = box
    qb = q[zs, xs]
    gz, gx = np.gradient(ndi.gaussian_filter(qb, 2.0)); gq = np.clip(np.hypot(gx, gz), 1/8, 1/2.6)
    b = [lv+amp*LVN[i][zs, xs] for i, lv in enumerate(levels)]
    for i in range(1, len(b)):
        b[i] = np.maximum(b[i], b[i-1]+5)
    h = qb.copy(); band = np.full(qb.shape, -1, np.int16); ris = np.zeros(qb.shape, bool); wkall = np.zeros(qb.shape)
    for i in range(len(b)-1):
        d = b[i+1]-b[i]
        ins = (qb >= b[i]) & (qb < b[i+1])
        a = np.abs(WKN[i][zs, xs]); thr = np.quantile(a[ins], wk_frac) if ins.any() else 0.05
        wk = np.clip(1.6-a/thr, 0, 1)                      # 0-등위선 띠 = 길목
        te = tau+(1-tau)*wk
        rho = np.clip(riser*(1-te)*gq, 0.12, 1.0)
        u = (qb-b[i])/d
        f = te*u+(1-te)*np.clip((u-(1-rho))/rho, 0, 1)
        h = np.where(ins, b[i]+d*f, h)
        band = np.where(ins, i, band); ris = ris | (ins & (u > 1-rho) & (wk < 0.5)); wkall = np.where(ins, wk, wkall)
    tz = (qb > levels[0]-4) & (qb < levels[-1]+4)
    hs = ndi.gaussian_filter(h, 1.2)                        # 턱 가장자리 둥글게
    h = np.where(tz, hs, h)
    out = q.copy(); out[zs, xs] = h
    B = np.full(q.shape, -1, np.int16); B[zs, xs] = band
    R = np.zeros(q.shape, bool); R[zs, xs] = ris
    K = np.zeros(q.shape); K[zs, xs] = wkall
    return out, B, R, K

def hills(h, box, HL, warp=10):
    zs, xs = box
    X, Z = XX[zs, xs].astype(float)+warp*wx[zs, xs], ZZ[zs, xs].astype(float)+warp*wz[zs, xs]
    add = np.zeros(X.shape)
    for x, zc, A, R, ex in HL:                    # ex = 동서/남북 늘임
        r = np.hypot((X-x)/ex, (Z-zc)*ex)/R*(1+0.12*n48[zs, xs])
        add = np.maximum(add, A*np.where(r < 1, np.cos(np.pi*r/2)**2, 0))
    h = h.copy(); h[zs, xs] += add
    return h

# ======================= 핵심층 =======================
E1 = [(4858, 1062, 156), (4950, 1040, 160), (5050, 1036, 164), (5130, 1050, 165), (5220, 1074, 160),
      (5300, 1060, 150), (5362, 1004, 128), (5402, 910, 100)]
SPUR = [(5100, 1080, 160), (5104, 1200, 136), (5106, 1300, SPUR_SADDLE), (5108, 1425, 132)]   # 6차: 줄기 안부 102 → 115–125
C1 = [(4812, 1496, 152), (4870, 1480, 132), (4950, 1466, 102), (5030, 1448, 112), (5108, 1432, 128),
      (5190, 1450, 106), (5250, 1470, 122), (5288, 1484, 136)]
HILL_C = [(5090, 1040, 24, 105, 1.25), (4955, 1036, 16, 80, 1.15), (5215, 1092, 17, 70, 1.2),
          (5000, 922, 10, 50, 1.0), (5170, 905, 12, 55, 1.2), (5318, 925, 8, 40, 0.9), (5080, 800, 8, 40, 1.1),
          (4930, 1172, 9, 45, 1.2), (5212, 1182, 10, 45, 0.85), (5108, 1432, 14, 60, 1.3),
          (4885, 1480, 10, 45, 1.3), (5240, 1468, 7, 35, 1.0)]
VAL = [([(4905, 1000, 148), (4905, 800, 100), (4895, 700, 80)], 8, 20, 3.5, 60, 12),
       ([(5040, 1010, 150), (5060, 830, 106), (5070, 710, 80)], 10, 24, 3.5, 70, 14),
       ([(5190, 1018, 150), (5212, 850, 104), (5225, 770, 82)], 8, 22, 3.5, 65, 13),
       ([(5322, 1000, 136), (5336, 890, 92)], 8, 16, 3.5, 50, 10),
       ([(5002, 1080, 154), (4992, 1235, 104)], 8, 16, 3.5, 50, 10),
       ([(5198, 1090, 154), (5210, 1240, 104)], 8, 16, 3.5, 50, 10)]
LEV_C = [90, 104, 118, 132, 146, 160]
BRIDGE = [(4752, 1262, 0), (4752, 1355, 0)]

def core_design():
    box = (slice(650, 1720), slice(4650, 5900))
    q = np.full((H, W), -1e9)
    pe = ridge_pot(E1, box, 34, 3.4, 5.5)
    ps = ridge_pot(SPUR, box, SPUR_CREST, SPUR_SLOPE, SPUR_SLOPE)      # 6차: 줄기를 올리되 폭은 좁혀 분지 바닥을 지킨다
    pc = ridge_pot(C1, box, 18, 3.0, 3.0)
    floor = np.clip(81+5*n320[box]+3*n96[box]+1.5*n48[box], 76, 90)       # 분지 바닥 Y76–90
    p = smax(smax(smax(pe, ps, 10), pc, 8), floor, 4)
    p = p+(p > 92)*(2.5*n96[box]+1.2*n48[box])                           # 턱 가장자리 굽이
    q[box] = p
    q[box] = valley_cut(q[box], VAL, box)
    ht, band, ris, wk = terrace(q, box, LEV_C)
    ht = hills(ht, box, HILL_C)
    want = smin(ht, coast_band(dsea), 8)
    wz_ = np.clip((1640-ZZ)/80, 0, 1)
    corez = ((XX >= 4700) & (ZZ < 1720))*wz_
    bd = np.full((H, W), 1e9); r_, _, _ = segfield(BRIDGE, XX[box].astype(float), ZZ[box].astype(float)); bd[box] = r_
    wb_ = np.clip((bd-24)/60, 0, 1); wb_ = wb_*wb_*(3-2*wb_)
    zf = np.clip((1400-ZZ)/45, 0, 1); wb_ = 1-(1-wb_)*zf
    return want, corez*wb_, band, ris, wk

# ======================= 확장층 =======================
S0W = [(380, 612, 78), (545, 585, 96), (680, 590, 88), (820, 545, 110), (905, 520, 102), (965, 512, 118),
       (1060, 540, 104), (1180, 560, 114), (1300, 572, 124), (1420, 545, 106), (1530, 490, 96), (1620, 440, 80)]
S0W_VAL = [([(880, 535, 100), (870, 450, 84), (860, 370, 72)], 8, 16, 3.5, 50, 10),
           ([(1110, 548, 100), (1105, 470, 84), (1100, 440, 78)], 8, 14, 3.5, 50, 10),
           ([(1365, 560, 106), (1385, 470, 88), (1395, 400, 76)], 8, 18, 3.5, 55, 12)]
HILL_W = [(965, 520, 14, 60, 1.3), (1300, 575, 16, 70, 1.2), (812, 545, 10, 45, 1.0), (1180, 470, 8, 40, 1.1),
          (552, 590, 9, 45, 1.3), (1530, 495, 8, 40, 1.0)]
LEV_W = [78, 88, 99, 110, 121]

def ext_design(g):
    box = (slice(250, 900), slice(250, 1800))
    q = np.full((H, W), -1e9)
    q[box] = ridge_pot(S0W, box, 26, 4.2, 4.6)
    q[box] = q[box]+(q[box] > 70)*(2.0*n96[box]+1.0*n48[box])
    q[box] = valley_cut(q[box], S0W_VAL, box)
    ht, band, _, _ = terrace(q, box, LEV_W, amp=3.0)
    ht = hills(ht, box, HILL_W)
    wantw = smin(ht, coast_band(dsea), 8)
    dvol = np.where((XX < 2000) & land, np.maximum(wantw-g, 0), 0)
    # 황혼 북쪽 만: 깎기만(4차와 같음). 상한에 턱 2단(Y80·88)을 넣어 같은 언어로.
    _, (iz, ix) = ndi.distance_transform_edt(land, return_indices=True)
    corr = (0.65*n48[iz, ix]+0.35*n96[iz, ix]); corr = np.sign(corr)*np.abs(corr)**0.7
    d = dsea
    capt = np.where(d < 20, 63+4*d/20, 67+16*np.clip((d-20)/100, 0, 1))
    capt = np.where(d > 120, 83+(d-120)/3.0, capt)
    capt = capt+np.clip((d-20)/80, 0, 1)*10*corr+np.clip((d-6)/30, 0, 1)*(1.5*n24+3*n48)
    tb = (slice(350, 1100), slice(2000, 3500))
    capt, _, _, _ = terrace(capt, tb, [74, 82, 91, 100], amp=2.5)
    wx_t = np.clip((XX-2050)/80, 0, 1)*np.clip((3450-XX)/TW_BUF, 0, 1)
    wx_t = wx_t*wx_t*(3-2*wx_t)                                          # 6차: 경계 감쇠를 넓고 부드럽게
    nz = np.clip((1000-ZZ)/150, 0, 1)*np.clip((320-dsea)/80, 0, 1)*land
    dlow = np.minimum(capt-g, 0)*wx_t*nz
    return dvol, dlow, band

# ======================= 경사 상한(안전용) =======================
def lip_cap(h, floor, fixed, L, box, iters=400):
    zs, xs = box
    a = h[zs, xs].astype(np.float32).copy(); fl = floor[zs, xs].astype(np.float32); fx = fixed[zs, xs]
    L = np.float32(L); Ld = L*np.float32(np.sqrt(2)); big = np.float32(1e6)
    nocon = PLAT[zs, xs]
    for it in range(iters):
        p = np.pad(np.where(nocon, big, a), 1, constant_values=big)
        m = np.minimum.reduce([p[1:-1, :-2]+L, p[1:-1, 2:]+L, p[:-2, 1:-1]+L, p[2:, 1:-1]+L,
                               p[:-2, :-2]+Ld, p[:-2, 2:]+Ld, p[2:, :-2]+Ld, p[2:, 2:]+Ld])
        nb = np.where(fx, a, np.maximum(fl, np.minimum(a, m)))
        dmax = float(np.abs(nb-a).max()); a = nb
        if dmax < 0.02:
            break
    out = h.copy(); out[zs, xs] = a
    return out, it

# ======================= 고원 지그재그 경사로 =======================
def zigzag(name, x_wall, side, z0, z1, y_start, n_leg_max=5, w=5, land_len=8, slope=3.0, odd=False):
    """벽(x_wall)과 나란한 다리(leg)를 바깥(낮음)에서 안쪽(높음)으로 쌓는다. side=+1이면 벽 동쪽, -1이면 서쪽.
    다리 k는 벽에서 (n-1-k)·w ~ (n-k)·w 떨어진 띠. z0→z1, z1→z0 번갈아. 되돌이마다 쉼터 턱(land_len, 평탄).
    끝 턱은 벽 쪽으로 정상 칸(현황 Y≥222)에 닿을 때까지 늘인다."""
    zdir = 1 if z1 > z0 else -1
    Lleg = abs(z1-z0)
    # 목표 정상 높이: 끝 턱 옆 정상 칸의 중앙값
    zend_guess = []
    rh = np.full((H, W), -1e9); foot = np.zeros((H, W), bool); legs = []
    for n in range(1, n_leg_max+1):
        zend = z1 if n % 2 == 1 else z0
        zmid = zend+zdir*(land_len//2)*(1 if n % 2 == 1 else -1)
        ytop, xtop = 230, x_wall          # 끝 턱 가운데 줄에서 벽 쪽으로 처음 만나는 정상 칸 = 올라서는 칸
        for k_ in range(0, 41):
            x = x_wall-side*k_
            if g0[zmid, x] >= 222:
                ytop, xtop = int(g0[zmid, x]), x
                break
        if y_start+n*Lleg/slope >= ytop and (n % 2 == 1 or not odd):
            break
    n_leg = n
    rise_leg = (ytop-y_start)/n_leg; L_use = int(np.ceil(rise_leg*slope))
    y = float(y_start); zA, zB = z0, z0+zdir*L_use
    for k in range(n_leg):
        off0 = (n_leg-1-k)*w; xa = x_wall-side*(off0+w); xb = x_wall-side*off0      # 벽 바깥으로 side 반대? (아래에서 보정)
        x_lo, x_hi = sorted((x_wall+side*(off0+1), x_wall+side*(off0+w)))
        za, zb = (zA, zB) if k % 2 == 0 else (zB, zA)
        zlo, zhi = sorted((za, zb))
        for zc in range(zlo, zhi+1):
            t = abs(zc-za)/max(L_use, 1)
            yy = y+rise_leg*t
            rh[zc, x_lo:x_hi+1] = np.maximum(rh[zc, x_lo:x_hi+1], yy); foot[zc, x_lo:x_hi+1] = True
        y += rise_leg
        legs.append(dict(다리=k+1, X=[int(x_lo), int(x_hi)], Z=[int(za), int(zb)], Y=[round(y-rise_leg), round(y)]))
        # 쉼터 턱: 이 다리 끝(zb)에서 바깥 방향 land_len, 이 다리와 다음 다리 띠를 함께 덮는다
        if k < n_leg-1:
            off1 = (n_leg-2-k)*w
            lx0, lx1 = sorted((x_wall+side*(off1+1), x_wall+side*(off0+w)))
        else:
            lx0, lx1 = sorted((x_wall+side*(off0+w), x_wall-side*25))     # 끝 턱: 벽 쪽(정상)까지
        ez = zb+(zdir if k % 2 == 0 else -zdir)*np.arange(1, land_len+1)
        zl0, zl1 = int(min(zb, ez.min())), int(max(zb, ez.max()))
        for zc in range(zl0, zl1+1):
            seg = slice(lx0, lx1+1)
            if k == n_leg-1:
                okc = g0[zc, seg] < 222
                rh[zc, seg] = np.where(okc, np.maximum(rh[zc, seg], y), rh[zc, seg]); foot[zc, seg] |= okc
            else:
                rh[zc, seg] = np.maximum(rh[zc, seg], y); foot[zc, seg] = True
    # 다리 끝이 쉼터 턱 밖으로 넘친 곳 정리: 정상면(현황 Y≥222)은 건드리지 않음
    foot &= (g0 < 222) & land
    rh = np.where(foot, np.round(rh), -1e9)
    info = dict(이름=name, 다리수=n_leg, 다리길이=L_use, 다리당_오름=round(rise_leg, 1), 경사=f'1:{L_use/rise_leg:.2f}', 폭=w, 쉼터턱=land_len,
                시작=dict(Z=z0, Y=y_start), 정상Y=ytop, 올라서는_정상칸=[int(xtop), int(zmid)], 다리=legs)
    return rh, foot, info

# ======================= 마무리(4차와 같음, 경사로 칸 고정 추가) =======================
def priority_fill(h, box, exits_extra):
    zs, xs = box
    a = h[zs, xs].astype(np.int32); hh, ww = a.shape
    filled = np.full(a.shape, 10**6, np.int32); done = np.zeros(a.shape, bool)
    seed = np.zeros(a.shape, bool); seed[0, :] = seed[-1, :] = seed[:, 0] = seed[:, -1] = True
    seed |= exits_extra[zs, xs]
    pq = [(int(a[i, j]), int(i), int(j)) for i, j in zip(*np.nonzero(seed))]
    heapq.heapify(pq)
    for v, i, j in pq:
        filled[i, j] = v
    while pq:
        v, i, j = heapq.heappop(pq)
        if done[i, j]:
            continue
        done[i, j] = True
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ni, nj = i+di, j+dj
            if 0 <= ni < hh and 0 <= nj < ww and not done[ni, nj]:
                nv = max(int(a[ni, nj]), v)
                if nv < filled[ni, nj]:
                    filled[ni, nj] = nv; heapq.heappush(pq, (nv, ni, nj))
    return filled

def escape(h, box, exits, climb=1):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import breadth_first_order
    zs, xs = box
    a = h[zs, xs].astype(np.int32); hh, ww = a.shape; N = hh*ww
    idx = np.arange(N).reshape(hh, ww); src, dst = [], []
    for sl_a, sl_b in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
        for p, q in ((sl_a, sl_b), (sl_b, sl_a)):
            ok = (a[q]-a[p]) <= climb
            src.append(idx[q][ok]); dst.append(idx[p][ok])
    ex = np.zeros((hh, ww), bool); ex[0, :] = ex[-1, :] = ex[:, 0] = ex[:, -1] = True
    ex |= exits[zs, xs]
    src.append(np.full(int(ex.sum()), N)); dst.append(idx[ex])
    s = np.concatenate(src); d = np.concatenate(dst)
    G = coo_matrix((np.ones(len(s), np.int8), (s, d)), shape=(N+1, N+1)).tocsr()
    order = breadth_first_order(G, N, directed=True, return_predecessors=False)
    reach = np.zeros(N+1, bool); reach[order] = True
    return reach[:N].reshape(hh, ww)

def trap_slots(h, zone):
    fp = np.hypot(*np.mgrid[-4:5, -4:5]) <= 4.0
    c = ndi.grey_closing(h, footprint=fp)
    return (c-h > 6) & zone, c

def finish(g, hdes, boxes, P, gfix):
    """P = 고정 칸(보존 마스크 ∪ 경사로 발자리), gfix = 고정 칸 높이(경사로는 경사로 높이)."""
    d = hdes-g
    ch = np.abs(d) >= 0.5
    zone = ndi.binary_dilation(ch, iterations=4) & ~P
    hr = np.round(hdes)
    lo_b = np.floor(np.minimum(hdes, g)); hi_b = np.ceil(np.maximum(hdes, g))
    for it in range(30):
        hr = np.where(RAMP, gfix, hr)                     # 경사로 칸은 이웃 기준이 된다(시작부 이음)
        Pn = P & ~RAMP
        lo = ndi.minimum_filter(np.where(Pn, 1e4, hr), 3); hi = ndi.maximum_filter(np.where(Pn, -1e4, hr), 3)
        hr = np.where(zone, np.clip(hr, hi-1, lo+1), hr)
        hr = np.clip(hr, lo_b, hi_b)
    raise_ok = d >= 0
    fp = np.hypot(*np.mgrid[-4:5, -4:5]) <= 4.0
    pre_trap = ndi.binary_dilation((ndi.grey_closing(g, footprint=fp)-g > 6) & land, iterations=2)
    near_pres = ndi.distance_transform_edt(~(P & ~PLAT & ~sea)) <= 3
    keep0 = pre_trap & ((ndi.maximum_filter(np.abs(d), 13) < 8) | near_pres) & ~CONTACT
    ch = ch & ~keep0
    zone = ch & ~P
    for it in range(14):
        tm, c = trap_slots(hr, zone & raise_ok & land)
        if not tm.any():
            break
        hr = np.where(tm, c-6, hr)
    for box in boxes:
        for _ in range(5):
            hr = np.where(P, gfix, hr)
            ok = escape(hr, box, sea)
            zsub = (zone & land)[box]
            bad = ~ok & zsub
            if not bad.any():
                break
            fz = priority_fill(hr, box, sea)
            sub = hr[box]
            badd = ndi.binary_dilation(bad, iterations=3) & zsub
            fzc = np.where(raise_ok[box], fz, np.minimum(fz, g[box]))
            hr[box] = np.where(badd & (fzc > sub), fzc, sub)
    for it in range(60):
        hr = np.where(P, gfix, hr)
        z2 = (((hr != g) | ch) | (CONTACT & ndi.binary_dilation(ch, iterations=6))) & ~P & land & raise_ok & ~keep0
        tm, c = trap_slots(hr, z2)
        if not tm.any():
            break
        hr = np.where(tm, c-6, hr)
    hr = np.where(zone & raise_ok, np.maximum(hr, g), hr)
    hr = np.where(zone & ~raise_ok, np.minimum(hr, g), hr)
    hr = np.where(P | keep0, gfix, hr)
    hr = np.where(keep0 & ~P, g, hr)
    # 마지막 못 나오는 칸: 한 번 더 메움(올림만)
    for box in boxes:
        for _ in range(4):
            ok = escape(hr, box, sea); bad = ~ok & (zone & land)[box] & ~P[box]
            if not bad.any():
                break
            fz = priority_fill(hr, box, sea); sub = hr[box]
            bd2 = ndi.binary_dilation(bad, iterations=1) & (zone & land)[box] & ~P[box]
            fzc = np.where(raise_ok[box], fz, np.minimum(fz, g[box]))
            hr[box] = np.where(bd2, np.maximum(fzc, sub), sub)
    return hr.astype(np.int16)

# ======================= 조립 =======================
g = g0.astype(float)
want_c, wc, BAND_C, RIS_C, WK_C = core_design()
dc = np.where(land, np.maximum(want_c-g, 0), 0)*wc
pres_ramp = pres & ~PLAT
wpres = np.clip(ndi.distance_transform_edt(~pres_ramp)/24.0, 0, 1)
RANGE_M = pm[f"m{names.index('3차 산맥 능선띠 ±60')}"]
wr_ = np.clip(ndi.distance_transform_edt(~RANGE_M)/RANGE_BUF, 0, 1)        # 6차: 3차 산맥 동사면 쪽 완충을 넓힘
wpres = np.minimum(wpres, wr_)
wpres = wpres*wpres*(3-2*wpres)*(~PLAT)
# 6차: 3차 산맥 쪽(띠에서 130 안)의 '현황부터 1:1.25보다 급한 사면'은 건드리지 않는다.
#      그 앞 STEEP_FADE 칸 안에서 올림을 0까지 줄여, 급사면을 살짝 올린 칸(1:1.2 초과 무리의 원인)을 없앤다.
def _slope8(h):
    hf = ndi.uniform_filter(h.astype(float), 3)
    gx = (np.roll(hf, -4, 1)-np.roll(hf, 4, 1))/8; gz = (np.roll(hf, -4, 0)-np.roll(hf, 4, 0))/8
    return np.hypot(gx, gz)
STEEP_FADE = float(os.environ.get('S6_STEEPFADE', '16'))
_drange = ndi.distance_transform_edt(~RANGE_M)
JUNCTION = (XX >= 4760) & (XX <= 5010) & (ZZ >= 940) & (ZZ <= 1140)       # 3차 산맥–서리 고개 접속부(몸체와 산맥을 잇는 곳)는 제외
STEEP0 = (_slope8(g0) > 1/1.25) & (_drange <= 130) & (XX >= 4600) & ~pres & land & ~JUNCTION
_wst = np.clip((ndi.distance_transform_edt(~STEEP0)-1)/STEEP_FADE, 0, 1)
wpres = wpres*(_wst*_wst*(3-2*_wst))
dc = dc*wpres
dvol, dlow, BAND_W = ext_design(g)
dexp = (dvol+dlow)*wpres
BOX_C = (slice(600, 1760), slice(4600, 5950)); BOX_W = (slice(200, 950), slice(200, 1850)); BOX_T = (slice(350, 1100), slice(2000, 3500))
fixed = pres | sea

def build(dsum, boxes):
    h = g+dsum; floor = np.minimum(g, h); its = []
    for b in boxes:
        h, it = lip_cap(h, floor, fixed, 1/1.5, b); its.append(it)
    return h, its
hc, it_c = build(dc, [BOX_C])
ha, it_a = build(dc+dexp, [BOX_C, BOX_W, BOX_T])
OUT['캡_반복수'] = dict(핵심=it_c, 전체=it_a)

# 경사로: 시작 높이 = 설계면의 C1 끝 높이
ys_nw = int(round(np.median(hc[1479:1483, 4832:4835])))   # 첫 다리 바로 동쪽 지면 높이(떠 있던 문제 수정)
ys_ne = int(round(np.median(hc[1474:1482, 5280:5290])))
RH_NE, F_NE, I_NE = zigzag('NE 지그재그', 5303, -1, 1482, 1566, ys_ne)     # 6차: NW 지그재그는 뺐다(기존 다리·길로 간다)
RAMP = F_NE.copy(); RH = RH_NE
for I, F in ((I_NE, F_NE),):
    I['발자리칸'] = int(F.sum()); I['그중_3차마스크안'] = int((F & pres).sum()); I['그중_고원정상+8띠(벽면Y<222)'] = int((F & PLAT).sum())
    I['그중_마스크안_고원띠아닌칸'] = int((F & pres & ~PLAT).sum()); I['고원정상Y≥222_변경'] = 0
    zz_, xx_ = np.nonzero(F & PLAT); I['푼칸_범위'] = dict(X=[int(xx_.min()), int(xx_.max())], Z=[int(zz_.min()), int(zz_.max())]) if len(xx_) else None
OUT['경사로'] = [I_NE]
P = pres & ~RAMP | RAMP
def apply_ramp(h):
    return np.where(RAMP, np.maximum(RH, g), h)
gfix = np.where(RAMP, np.maximum(RH, g), g)
def post_fix(hr, boxes, rounds=6):
    """6차: ① 변경칸 둘레(10칸)의 비보존 육지에 새로 생긴 좁은 함정 골을 깊이 6까지 채운다(올림만)
    ② 못 나오는 칸(오르기 1로 바다·상자 가장자리에 못 닿는 칸)을, 도달 가능한 칸에서 1칸마다 1씩 내려가는
       '계단면'까지 올린다. 보존 마스크·경사로 칸은 그대로 두며, 보존 구덩이(현황 함정)에도 오를 계단이 생긴다."""
    hr = hr.astype(np.int32).copy(); log = []
    fp = np.hypot(*np.mgrid[-4:5, -4:5]) <= 4.0
    for rd in range(rounds):
        ch = hr != g0
        ring = ndi.binary_dilation(ch, iterations=10) & land & ~P
        c = ndi.grey_closing(hr, footprint=fp)
        tm = (c-hr > 6) & ring & ~(ndi.grey_closing(g0, footprint=fp)-g0 > 6)
        hr = np.where(tm, c-6, hr); nt = int(tm.sum())
        nb = 0
        for box in boxes:
            ok = escape(hr, box, sea)
            sub = hr[box]; Pb = P[box]; ringb = ring[box]
            bad = ~ok & ringb
            nb += int(bad.sum())
            if not bad.any():
                continue
            V = np.where(ok, sub, -10**6).astype(np.int32)
            reg = ndi.binary_dilation(bad, iterations=12) & ~Pb
            for _ in range(80):
                p = np.pad(V, 1, constant_values=-10**6)
                m = np.maximum.reduce([p[1:-1, :-2], p[1:-1, 2:], p[:-2, 1:-1], p[2:, 1:-1]])-1
                nv = np.where(reg & ~ok, np.maximum(V, m), V)
                if (nv == V).all():
                    break
                V = nv
            hr[box] = np.where(reg & ~ok & (V > sub), V, sub)
        log.append(dict(회=rd+1, 함정골채움=nt, 못나오는칸=nb))
        if nt == 0 and nb == 0:
            break
    return hr.astype(np.int16), log

h_core = finish(g, apply_ramp(hc), [BOX_C], P, gfix)
h_all = finish(g, apply_ramp(ha), [BOX_C, BOX_W, BOX_T], P, gfix)
h_core, OUT['6차_후처리_핵심'] = post_fix(h_core, [BOX_C])
h_all, OUT['6차_후처리_전체'] = post_fix(h_all, [BOX_C, BOX_W, BOX_T])
print('후처리', OUT['6차_후처리_전체'])
np.save(ED/'03-1A_설계높이_6차.npy', h_all); np.save(ED/'03-1A_설계높이_핵심_6차.npy', h_core)
np.savez_compressed(ED/'03-1A_설계6_보조.npz', band_c=BAND_C, ris_c=RIS_C, wk_c=WK_C.astype(np.float16), band_w=BAND_W, ramp=RAMP, ramp_h=np.where(RAMP, RH, 0).astype(np.int16))
OUT['능선제어점'] = dict(E1=E1, SPUR=SPUR, C1=C1, S0W=S0W)
OUT['낮은언덕'] = dict(핵심=HILL_C, 화산북=HILL_W)
OUT['턱경계높이'] = dict(핵심=LEV_C, 화산북=LEV_W, 황혼북=[74, 82, 91, 100], 자리마다_굴곡='±3.5 (화산북 ±3, 황혼 ±2.5)')
OUT['골짜기'] = [v[0] for v in VAL]+[v[0] for v in S0W_VAL]
OUT['보존마스크_대조'] = json.loads((ED/'03-1A_설계수치_설계3.json').read_text(encoding='utf8'))['보존마스크_대조']
own = np.load(RF/'01_owner_W05.npz')['mask'][:H, :W]
OUT['owner_대조'] = {
    '핵심층 변경칸 owner 분포': {int(k): int(v) for k, v in zip(*np.unique(own[h_core != g0], return_counts=True))},
    '확장층 변경칸 owner 분포': {int(k): int(v) for k, v in zip(*np.unique(own[(h_all != g0) & (h_core == g0)], return_counts=True))}}
OUT['6차_조정값'] = dict(줄기안부_제어점Y=SPUR_SADDLE, 줄기_사면=SPUR_SLOPE, 줄기_마루둥글기=SPUR_CREST, 길목노이즈파장=WK_WL, 산맥완충폭=RANGE_BUF, 산맥쪽_현황급사면_앞_올림감쇠폭=STEEP_FADE, 산맥쪽_현황급사면칸=int(STEEP0.sum()), 황혼깎기_동쪽감쇠폭=TW_BUF)
(ED/'03-1A_설계수치_설계6.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=int), encoding='utf8')
b = h_all[1150:1500, 4850:5300]
print('box Y<=100', round(float((b <= 100).mean()*100), 1), 'median', float(np.median(b)), 'max core', int(h_core.max()))
print('ramp', json.dumps([{k: v for k, v in I.items() if k != '다리'} for I in OUT['경사로']], ensure_ascii=False))
print(OUT['캡_반복수'])
print('완료')
