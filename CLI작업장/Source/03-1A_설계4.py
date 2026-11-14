"""03-1A 4차 수정 설계: '설산'이 아니라 '눈 덮인 완만한 구릉지대(걸어서 탐험)'.
3차 구성(E1 능선 → 지릉 → 골짜기, 고원 사이 분지, C1 어깨안, 만 유지, 툰드라 북면 변경 0)은 그대로 두고
높이·경사·봉우리 모양만 바꾼다.
  1) 마루 둥글기 30, 위쪽 1:4.2 → 1:3.4 → 1:3.0 (정상에서 40 내려가는 데 수평 약 170)
  2) 언덕 위계 낮춤: 백설 언덕 ~212, 그 밖 186–200, C1 168–206 (모두 바람 고원 정상 230–248 아래)
  3) 골짜기: 얕은 U(바닥 폭 10–40, 옆 1:3.5, 깎는 깊이 상한)
  4) 경사 상한(립시츠 캡): 바뀌는 칸은 이웃(고정 칸 포함)보다 거리×L 이상 높을 수 없다. L ≈ 1/2.6(±15% 굴곡) → 마무리 1/2.3
  5) NE 어깨 → NE 고원 정상 경사로(C1 접촉 상자 안, 3차 마스크 기준 안 바뀜)
월드는 열지 않는다. 판독 자료(Editing/03-1A_*.npy, 03-1A_현황.npz)와 참고/ 사본만 읽는다.
출력: Editing/03-1A_설계높이.npy, _핵심.npy, 03-1A_설계수치_설계4.json (3차 결과는 _3차.npy 로 먼저 복사)
실행: python -I Source/03-1A_설계4.py
"""
from pathlib import Path
import json, heapq, shutil, sys
import numpy as np
from scipy import ndimage as ndi

WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; RF = WS/'참고'
# 3차 결과 보존(한 번만)
for a, b in [('03-1A_설계높이.npy', '03-1A_설계높이_3차.npy'), ('03-1A_설계높이_핵심.npy', '03-1A_설계높이_핵심_3차.npy'),
             ('03-1A_동선.json', '03-1A_동선_3차.json'), ('03-1A_설계수치.json', '03-1A_설계수치_3차.json')]:
    if not (ED/b).exists():
        shutil.copy(ED/a, ED/b)
if not (ED/'03-1A_설계_3차보고.md').exists():
    shutil.copy(WS/'산출물'/'03-1A_설계.md', ED/'03-1A_설계_3차보고.md')

z = np.load(ED/'03-1A_현황.npz')
g0 = z['ground'].astype(np.int32); sea = z['sea']; lava = z['lava']
dsea = z['dsea'].astype(float)
H, W = g0.shape
ZZ, XX = np.mgrid[0:H, 0:W]
land = ~sea
OUT = {}

# ======================= 보존 마스크: 3차 그대로 =======================
pm = np.load(ED/'03-1A_보존마스크3.npz'); pres = pm['preserve']; names = list(pm['names'])
PLAT = pm[f"m{names.index('바람 고원 정상(Y≥222)+8')}"]
CONTACT = ((XX >= 4774) & (XX <= 4836) & (ZZ >= 1434) & (ZZ <= 1520)) | ((XX >= 5274) & (XX <= 5336) & (ZZ >= 1404) & (ZZ <= 1490))

# ======================= 노이즈 =======================
rng = np.random.default_rng(4104)
def vnoise(wl):
    gh, gw = H//wl+3, W//wl+3
    base = rng.standard_normal((gh, gw))
    zz = ndi.zoom(base, wl, order=3)[:H, :W]
    return zz/np.abs(zz).max()
n24, n48, n96, n160, n320 = vnoise(24), vnoise(48), vnoise(96), vnoise(160), vnoise(320)
wx, wz = vnoise(140), vnoise(140)

# ======================= 마루 단면 =======================
def make_prof(cw, segs):
    """마루 둥글기 cw + 구간별 (길이, 경사 1:s). 반환 drop(r)."""
    s0 = segs[0][1]
    def f(r):
        out = np.where(r < cw, r*r/(2*cw*s0), cw/(2*s0))
        acc_r = cw
        rr = np.maximum(r-cw, 0)
        for L, s in segs:
            take = np.clip(rr-(acc_r-cw), 0, L)
            out = out + take/s
            acc_r += L
        return out
    return f
PROF_HILL = make_prof(30, [(90, 4.2), (110, 3.6), (1e9, 3.4)])    # 언덕 마루: 넓고 평탄, 40 내려가는 데 수평 ~170
PROF_SPUR = make_prof(18, [(80, 4.0), (1e9, 3.5)])                # 지릉(완만한 등)
PROF_EXT = make_prof(26, [(80, 4.2), (1e9, 3.6)])                 # 확장층 구릉
_d = PROF_HILL(np.arange(0, 400.0))
OUT['언덕단면_40내려가는수평'] = int(np.argmax(_d >= 40))

def segfield(pts, X, Z):
    rbest = np.full(X.shape, 1e9); yc = np.zeros(X.shape)
    for (x1, z1, y1), (x2, z2, y2) in zip(pts[:-1], pts[1:]):
        vx, vz = x2-x1, z2-z1; L2 = vx*vx+vz*vz
        t = np.clip(((X-x1)*vx+(Z-z1)*vz)/L2, 0, 1)
        r = np.hypot(X-(x1+t*vx), Z-(z1+t*vz))
        y = y1+(y2-y1)*(t*t*(3-2*t))
        sel = r < rbest
        rbest = np.where(sel, r, rbest); yc = np.where(sel, y, yc)
    return rbest, yc

def ridge_field(ridges, box, warp=16):
    zs, xs = box
    X, Z = XX[zs, xs].astype(float), ZZ[zs, xs].astype(float)
    Xw = X + warp*wx[zs, xs]; Zw = Z + warp*wz[zs, xs]
    kvar = 1.0 + 0.18*n160[zs, xs]
    out = np.full(X.shape, -1e9)
    for pts, prof in ridges:
        r, yc = segfield(pts, Xw, Zw)
        out = np.maximum(out, yc-prof(r/kvar))
    return out

def valley_cut(h, valleys, box):
    """얕은 U 골: 바닥 폭 wf(머리→어귀), 옆 1:sv, 깎는 깊이 상한 maxcut."""
    zs, xs = box
    X, Z = XX[zs, xs].astype(float), ZZ[zs, xs].astype(float)
    Xw = X + 8*wx[zs, xs]; Zw = Z + 8*wz[zs, xs]
    for v in valleys:
        pts, wf_head, wf_mouth, sv, reach, maxcut = v
        r, f = segfield(pts, Xw, Zw)
        fy = np.array([p[2] for p in pts]); pr = np.clip((fy.max()-f)/max(fy.max()-fy.min(), 1), 0, 1)
        wf = wf_head + (wf_mouth-wf_head)*pr
        u = np.where(r < wf, 1.5*(r/np.maximum(wf, 1))**2, 1.5+(r-wf)/sv)
        w = np.clip(1-(r-wf-reach*0.6)/(reach*0.4), 0, 1); w = w*w*(3-2*w)
        (x1, z1, _), (x2, z2, _) = pts[-2], pts[-1]
        vx, vz = x2-x1, z2-z1; L = np.hypot(vx, vz)
        over = ((Xw-x1)*vx+(Zw-z1)*vz)/(L*L) - 1.0
        w = w*np.clip(1-over*L/30.0, 0, 1)
        h = h - np.minimum(w*np.maximum(h-(f+u), 0), maxcut)
    return h

def smin(a, b, k=10.0):
    hh = np.clip(0.5+0.5*(b-a)/k, 0, 1)
    return b*(1-hh)+a*hh-k*hh*(1-hh)

def coast_band(d, wb=25, whb=150, env=2.6):
    """2.7: 모래 25(63→67) + 구릉대 150(67→83). 그 안쪽은 1:2.6 포락선(굴곡 ±)."""
    t = np.clip((d-(wb+whb))/40, 0, 1)
    dw = d + t*(22*n96+10*n48)
    c = np.where(d < wb, 63+4*d/wb, 67+16*np.clip((d-wb)/whb, 0, 1))
    return np.where(dw > wb+whb, 83+(dw-(wb+whb))/env, c)

# ======================= 핵심층 =======================
# E1: 3차 산맥 동사면 고개 → 서리 언덕 → 안부 → 백설 언덕(최고) → 안부 → 빙등 언덕 → 북동 꼬리 (봉우리를 3차보다 20–30 남쪽으로: 해안 띠에서 멀게)
E1 = [(4846, 1072, 186), (4900, 1076, 188), (4955, 1082, 197), (5022, 1098, 177), (5095, 1118, 212),
      (5165, 1128, 181), (5235, 1138, 200), (5298, 1108, 182), (5345, 1040, 152), (5380, 965, 118), (5402, 895, 92)]
SPN = [[(4955, 1082, 192), (4972, 990, 160), (4988, 900, 124), (4996, 830, 98)],
       [(5095, 1118, 206), (5112, 1020, 172), (5130, 930, 136), (5148, 860, 104)],
       [(5235, 1138, 194), (5250, 1060, 166), (5266, 990, 130)]]
SPS = [[(5095, 1118, 206), (5088, 1190, 182), (5080, 1250, 160)],
       [(4955, 1082, 192), (4940, 1160, 166), (4925, 1225, 140)],
       [(5235, 1138, 194), (5252, 1200, 172), (5262, 1250, 156)]]
# C1: NW 어깨(낮음: 다리 골짜기가 가깝다) → C1 서 언덕 → 안부 → C1 동 언덕 → 오목 → NE 어깨(정상 228보다 낮게) → 벽 안쪽
C1 = [(4790, 1490, 150), (4840, 1478, 156), (4900, 1452, 170), (4990, 1422, 158), (5108, 1405, 190),
      (5190, 1428, 178), (5268, 1462, 204), (5330, 1468, 204)]
SPC = [[(4900, 1452, 166), (4910, 1380, 146)],
       [(5108, 1405, 186), (5118, 1335, 166), (5124, 1290, 150)],
       [(5268, 1462, 200), (5250, 1380, 176)]]
EH = [(5578, 1345, 140), (5610, 1270, 128), (5635, 1200, 108), (5655, 1140, 90)]
# NE 경사로: NE 어깨(Y204) → 벽을 따라 북쪽으로 1:3.6 → NE 정상 가장자리 (5306,1410) Y228
RAMP_NE = [(5292, 1490, 204), (5294, 1446, 216), (5298, 1404, 228)]
# 골짜기: (바닥선, 머리 바닥폭, 어귀 바닥폭, 옆 1:sv, 영향반경, 깎는 깊이 상한)
VAL = [([(4905, 1020, 168), (4910, 910, 128), (4905, 800, 96), (4895, 700, 76)], 10, 24, 3.5, 70, 22),       # 서골
       ([(5030, 1040, 166), (5048, 940, 132), (5065, 830, 98), (5070, 710, 74)], 12, 30, 3.5, 80, 26),       # 중골
       ([(5172, 1065, 170), (5190, 970, 136), (5210, 870, 102), (5225, 770, 76)], 10, 26, 3.5, 75, 24),     # 동골
       ([(5305, 1060, 156), (5320, 970, 116), (5332, 890, 86)], 8, 18, 3.5, 60, 18),                        # 빙등 동골
       # 분지 바닥 골: 서쪽(다리 골짜기)으로, 동쪽(북동 해안)으로 갈라진다. 넓은 U
       ([(5120, 1272, 146), (5040, 1280, 136), (4960, 1290, 118), (4880, 1302, 98), (4840, 1310, 88)], 30, 40, 3.5, 100, 28),
       ([(5130, 1272, 146), (5220, 1262, 138), (5310, 1245, 128), (5385, 1195, 114), (5465, 1088, 96),
         (5530, 980, 80), (5585, 905, 64)], 30, 44, 3.5, 100, 30),
       # 고원 사이 남쪽 띠(C1 남쪽 ↔ CENTRAL 북벽)
       ([(5020, 1556, 150), (4910, 1552, 136), (4830, 1545, 124)], 16, 20, 3.5, 60, 18),
       ([(5030, 1556, 150), (5160, 1560, 140), (5276, 1556, 128)], 16, 20, 3.5, 60, 18),
       # C1 북사면·E1 남사면의 얕은 골(분지로)
       ([(4990, 1410, 156), (4995, 1340, 138), (4998, 1300, 130)], 8, 16, 3.5, 50, 14),
       ([(5190, 1420, 172), (5195, 1340, 150), (5200, 1285, 140)], 8, 16, 3.5, 50, 14),
       ([(5022, 1105, 172), (5015, 1180, 156), (5010, 1255, 140)], 8, 18, 3.5, 55, 16),
       ([(5165, 1135, 176), (5170, 1200, 158), (5180, 1255, 144)], 8, 18, 3.5, 55, 16)]
BRIDGE = [(4752, 1262, 0), (4752, 1355, 0)]

def ramp_field(pts, box, half=3, side=2.6):
    zs, xs = box
    X, Z = XX[zs, xs].astype(float), ZZ[zs, xs].astype(float)
    rbest = np.full(X.shape, 1e9); yc = np.zeros(X.shape)
    for (x1, z1, y1), (x2, z2, y2) in zip(pts[:-1], pts[1:]):
        vx, vz = x2-x1, z2-z1; L2 = vx*vx+vz*vz
        t = np.clip(((X-x1)*vx+(Z-z1)*vz)/L2, 0, 1)
        r = np.hypot(X-(x1+t*vx), Z-(z1+t*vz)); y = y1+(y2-y1)*t
        sel = r < rbest; rbest = np.where(sel, r, rbest); yc = np.where(sel, y, yc)
    return yc-np.maximum(rbest-half, 0)/side

def core_design():
    box = (slice(650, 1720), slice(4650, 5900))
    rid = [(E1, PROF_HILL), (C1, PROF_HILL), (EH, PROF_EXT)] + [(s, PROF_SPUR) for s in SPN+SPS+SPC]
    f = np.full((H, W), -1e9)
    f[box] = ridge_field(rid, box, warp=14)
    amp = np.where(f > 72, 0.6+0.4*np.clip((f-90)/80, 0, 1), 0)
    rid_t = 1-2*np.abs(n96)
    f = f + amp*(2.0*rid_t + 0.6*n24 + 2.2*n48 + 4.5*n96 + 5*n320)
    f[box] = valley_cut(f[box], VAL, box)
    f[box] = np.maximum(f[box], np.where(CONTACT[box], ramp_field(RAMP_NE, box), -1e9))
    want = smin(f, coast_band(dsea), 8)
    wz_ = np.clip((1640-ZZ)/80, 0, 1)
    corez = ((XX >= 4700) & (ZZ < 1720))*wz_
    bd = np.full((H, W), 1e9); r_, _ = segfield(BRIDGE, XX[box].astype(float), ZZ[box].astype(float)); bd[box] = r_
    wb_ = np.clip((bd-24)/60, 0, 1); wb_ = wb_*wb_*(3-2*wb_)          # 다리 바로 옆(24)만 고정, 나머지는 경사 캡이 다듬는다
    zf = np.clip((1400-ZZ)/45, 0, 1)
    wb_ = 1-(1-wb_)*zf
    return want, corez*wb_

# ======================= 확장층 =======================
S0W = [(380, 612, 80), (545, 585, 100), (680, 590, 90), (820, 545, 118), (905, 520, 108), (965, 512, 132),
       (1060, 540, 108), (1180, 560, 122), (1300, 572, 140), (1420, 545, 112), (1530, 490, 100), (1620, 440, 82)]
S0W_SP = [[(965, 512, 128), (950, 430, 106), (930, 360, 86)], [(1300, 572, 134), (1290, 470, 108), (1282, 380, 88)],
          [(820, 545, 114), (800, 470, 94), (780, 410, 80)], [(1180, 560, 118), (1205, 470, 96)]]
S0W_VAL = [([(880, 535, 102), (870, 450, 86), (860, 370, 72)], 8, 16, 3.5, 50, 14),
           ([(1110, 548, 102), (1105, 470, 86), (1100, 440, 78)], 8, 14, 3.5, 50, 14),
           ([(1365, 560, 110), (1385, 470, 90), (1395, 400, 76)], 8, 18, 3.5, 55, 16),
           ([(740, 575, 86), (735, 500, 76)], 8, 14, 3.5, 45, 10)]

def ext_design(g):
    box = (slice(250, 900), slice(250, 1800))
    f = np.full((H, W), -1e9)
    f[box] = ridge_field([(S0W, PROF_EXT)] + [(s, PROF_SPUR) for s in S0W_SP], box, warp=14)
    amp = np.where(f > 66, 0.8, 0)
    f = f + amp*(1.5*(1-2*np.abs(n96)) + 0.6*n24 + 2.0*n48 + 4*n96)
    f[box] = valley_cut(f[box], S0W_VAL, box)
    wantw = smin(f, coast_band(dsea), 8)
    dvol = np.where((XX < 2000) & land, np.maximum(wantw-g, 0), 0)
    # 황혼 북쪽 만: 깎기만. 상한 = 2.7 축소 단면 + 1:3 (3차 1:2) + 해안 직각 지릉·골 굴곡
    _, (iz, ix) = ndi.distance_transform_edt(land, return_indices=True)
    corr = (0.65*n48[iz, ix] + 0.35*n96[iz, ix]); corr = np.sign(corr)*np.abs(corr)**0.7
    d = dsea
    capt = np.where(d < 20, 63+4*d/20, 67+16*np.clip((d-20)/100, 0, 1))
    capt = np.where(d > 120, 83+(d-120)/3.0, capt)
    capt = capt + np.clip((d-20)/80, 0, 1)*10*corr + np.clip((d-6)/30, 0, 1)*(1.5*n24+3*n48)
    wx_t = np.clip((XX-2050)/80, 0, 1)*np.clip((3450-XX)/80, 0, 1)
    nz = np.clip((1000-ZZ)/150, 0, 1)*np.clip((320-dsea)/80, 0, 1)*land
    dlow = np.minimum(capt-g, 0)*wx_t*nz
    return dvol, dlow

# ======================= 경사 상한(립시츠 캡) =======================
def lip_cap(h, floor, fixed, Lm, box, iters=900):
    """h ≤ 이웃 h + L·거리(8방향 챔퍼). fixed 칸은 고정(현황), 바뀌는 칸은 floor 아래로 내려가지 않는다(올림 칸은 현황까지만)."""
    zs, xs = box
    a = h[zs, xs].astype(np.float32).copy(); fl = floor[zs, xs].astype(np.float32); fx = fixed[zs, xs]
    L = Lm[zs, xs].astype(np.float32); Ld = L*np.float32(np.sqrt(2))
    big = np.float32(1e6)
    nocon = PLAT[zs, xs]                       # 고원 정상 마스크(+8 띠, 벽 밑 포함)는 기준이 되지 않는다: 벽에 기대는 어깨를 허용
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

# ======================= 마무리(3차와 같은 함정 골·구덩이 처리, 단차 상한 1) =======================
def priority_fill(h, box, exits_extra):
    zs, xs = box
    a = h[zs, xs].astype(np.int32)
    hh, ww = a.shape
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
                    filled[ni, nj] = nv
                    heapq.heappush(pq, (nv, ni, nj))
    return filled

def escape(h, box, exits, climb=1):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import breadth_first_order
    zs, xs = box
    a = h[zs, xs].astype(np.int32); hh, ww = a.shape; N = hh*ww
    idx = np.arange(N).reshape(hh, ww)
    src, dst = [], []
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

def finish(g, hdes, boxes):
    d = hdes-g
    ch = np.abs(d) >= 0.5
    zone = ndi.binary_dilation(ch, iterations=4) & ~pres
    hr = np.round(hdes)
    lo_b = np.floor(np.minimum(hdes, g)); hi_b = np.ceil(np.maximum(hdes, g))
    for it in range(30):                                # 단차 상한 1 (현황과 설계 사이에서만)
        lo = ndi.minimum_filter(np.where(pres, 1e4, hr), 3); hi = ndi.maximum_filter(np.where(pres, -1e4, hr), 3)
        hr = np.where(zone, np.clip(hr, hi-1, lo+1), hr)
        hr = np.clip(hr, lo_b, hi_b)
    raise_ok = d >= 0
    fp = np.hypot(*np.mgrid[-4:5, -4:5]) <= 4.0
    pre_trap = ndi.binary_dilation((ndi.grey_closing(g, footprint=fp)-g > 6) & land, iterations=2)
    near_pres = ndi.distance_transform_edt(~(pres & ~PLAT & ~sea)) <= 3
    keep0 = pre_trap & ((ndi.maximum_filter(np.abs(d), 13) < 8) | near_pres) & ~CONTACT
    ch = ch & ~keep0
    zone = ch & ~pres
    for it in range(14):
        tm, c = trap_slots(hr, zone & raise_ok & land)
        if not tm.any():
            break
        hr = np.where(tm, c-6, hr)
    for box in boxes:
        for _ in range(3):
            ok = escape(hr, box, sea)
            zsub = (zone & land)[box]
            bad = ~ok & zsub
            if not bad.any():
                break
            fz = priority_fill(hr, box, sea)
            sub = hr[box]
            badd = ndi.binary_dilation(bad, iterations=2) & zsub
            fzc = np.where(raise_ok[box], fz, np.minimum(fz, g[box]))
            hr[box] = np.where(badd & (fzc > sub), fzc, sub)
    for it in range(60):
        hr = np.where(pres, g, hr)
        z2 = (((hr != g) | ch) | (CONTACT & ndi.binary_dilation(ch, iterations=6))) & ~pres & land & raise_ok & ~keep0
        tm, c = trap_slots(hr, z2)
        if not tm.any():
            break
        hr = np.where(tm, c-6, hr)
    hr = np.where(zone & raise_ok, np.maximum(hr, g), hr)
    hr = np.where(zone & ~raise_ok, np.minimum(hr, g), hr)
    hr = np.where(pres | keep0, g, hr)
    return hr.astype(np.int16)

# ======================= 조립 =======================
g = g0.astype(float)
want_c, wc = core_design()
dc = np.where(land, np.maximum(want_c-g, 0), 0)*wc
pres_ramp = pres & ~PLAT
wpres = np.clip(ndi.distance_transform_edt(~pres_ramp)/24.0, 0, 1)
wpres = wpres*wpres*(3-2*wpres)*(~PLAT)
dc = dc*wpres
dvol, dlow = ext_design(g)
dexp = (dvol+dlow)*wpres
BOX_C = (slice(600, 1760), slice(4600, 5950)); BOX_W = (slice(200, 950), slice(200, 1850)); BOX_T = (slice(350, 1100), slice(2000, 3500))
fixed = pres | sea
Lm1 = 1/(2.6*(1+0.15*n96))                       # 1:2.2–1:3.0, 자리마다 다르게 → 캡이 걸린 곳도 평면 판이 되지 않게
Lm2 = np.full((H, W), 1/2.3)
def build(dsum, boxes):
    h = g + dsum
    floor = np.minimum(g, h)
    its = []
    for b in boxes:
        h, it = lip_cap(h, floor, fixed, Lm1, b); its.append(it)
    # 캡 뒤 잔기복(올린 칸만): 평면 판 방지
    up = h > g+0.5
    amp = np.clip((h-g)/6, 0, 1)*up
    h = h + amp*(2.0*n48 + 0.8*n24)
    h = np.maximum(h, floor)
    for b in boxes:
        h, it = lip_cap(h, floor, fixed, Lm2, b); its.append(it)
    return h, its
hc, it_c = build(dc, [BOX_C])
ha, it_a = build(dc+dexp, [BOX_C, BOX_W, BOX_T])
OUT['캡_반복수'] = dict(핵심=it_c, 전체=it_a)
h_core = finish(g, hc, [BOX_C])
h_all = finish(g, ha, [BOX_C, BOX_W, BOX_T])
np.save(ED/'03-1A_설계높이.npy', h_all); np.save(ED/'03-1A_설계높이_핵심.npy', h_core)
OUT['능선제어점'] = dict(E1=E1, SPN=SPN, SPS=SPS, C1=C1, SPC=SPC, EH=EH, S0W=S0W, S0W_SP=S0W_SP, RAMP_NE=RAMP_NE)
OUT['골짜기'] = [v[0] for v in VAL] + [v[0] for v in S0W_VAL]
OUT['보존마스크_대조'] = json.loads((ED/'03-1A_설계수치_설계3.json').read_text(encoding='utf8'))['보존마스크_대조']
own = np.load(RF/'01_owner_W05.npz')['mask'][:H, :W]
OUT['owner_대조'] = {
    '핵심층 변경칸 owner 분포': {int(k): int(v) for k, v in zip(*np.unique(own[h_core != g0], return_counts=True))},
    '확장층 변경칸 owner 분포': {int(k): int(v) for k, v in zip(*np.unique(own[(h_all != g0) & (h_core == g0)], return_counts=True))}}
(ED/'03-1A_설계수치_설계4.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=int), encoding='utf8')
print(OUT['언덕단면_40내려가는수평'], OUT['캡_반복수'], OUT['owner_대조'])
print('완료')
