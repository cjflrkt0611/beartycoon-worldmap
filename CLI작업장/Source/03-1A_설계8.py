"""03-1A 8차 설계: 7차 높이장(Editing/03-1A_설계높이_7차.npy)에서
 ① NE 경사로·옹벽·바깥 턱 벽을 없애고 NE 어깨를 완만한 자연 어깨로 되돌린다(경사로 칸은 원지반, 둘레는 조화 보간).
 ② 3차 툰드라 북부 산맥(최고 Y307)을 Y240 이하로 낮추고 넓혀 7차 몸체와 하나의 설산으로 합친다(m8 해제).
    새 산계 = 능선 원뿔(둥근 마루) 여러 개의 부드러운 최댓값. 서사면은 낮추기만(성채·칼날·길 쪽), 동사면은 낮추고 채워 몸체와 잇는다.
    지키는 것: 툰드라 성채(m5)·얼음 칼날 얼음+12(m6)·바람 고원(m7)·인공 재질(m9: 3차 산맥길·끝 패드)·NW 다리(m12)·바다.
    칼날 얼음 열에서 30 안은 낮추지 않음(60까지 점감). 산맥길·패드는 그대로 두고 둘레 지형을 길 높이 ±1(바깥으로 1:1.1)에 맞춘다.
    m10(거대 칼날 원판, 반지름 약 96)은 산맥 서사면·마루를 덮으므로 칼날 얼음 30 밖은 푼다(따로 보고).
 7차 파일은 그대로 둔다. 월드는 열지 않는다.
출력: Editing/03-1A_설계높이_8차.npy, 03-1A_설계8_보조.npz, 03-1A_설계수치_설계8.json, Preview/03-1B_8차설계_*.png
실행: python -I Source/03-1A_설계8.py"""
from pathlib import Path
import json, os
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.linalg import spsolve
from scipy.sparse.csgraph import breadth_first_order, connected_components
from PIL import Image, ImageDraw, ImageFont

WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; PV = WS/'Preview'
z = np.load(ED/'03-1A_현황.npz')
g0 = z['ground'].astype(np.int32); sea = z['sea']; dsea = z['dsea'].astype(np.float32)
h7 = np.load(ED/'03-1A_설계높이_7차.npy').astype(np.int32)
pm = np.load(ED/'03-1A_보존마스크3.npz'); pres = pm['preserve']; names = list(pm['names'])
M = [pm[f'm{i}'] for i in range(len(names))]
OTH = np.zeros_like(pres)
for i, m in enumerate(M):
    if i not in (8, 10): OTH |= m
EXTRA = pres & ~(OTH | M[8] | M[10])                    # 어느 이름 마스크에도 없는 보존 칸(작업 범위 밖 등)
AX6 = np.load(ED/'03-1A_설계6_보조.npz'); RAMP = AX6['ramp']
BL = np.load(ED/'03-1B_8차칼날.npz'); bx = BL['box']
ICE = np.zeros_like(pres); ICE[bx[2]:bx[3], bx[0]:bx[1]] = BL['imax'] > -999
RD = np.load(ED/'03-1B_8차산맥길.npz'); rb = RD['box']; RKEYS = json.loads((ED/'03-1B_8차산맥길_블록번호.json').read_text(encoding='utf8'))
rnm = np.array([k.split('[')[0].split(':')[-1] for k in RKEYS])
ROADc = np.zeros_like(pres); ROADY = np.zeros(g0.shape, np.int32)
sub = (rnm[RD['gid']] == 'dirt_path') | np.isin(rnm[RD['gid']], ['spruce_planks', 'spruce_slab']) | np.isin(rnm[RD['tid']], ['spruce_planks', 'spruce_slab', 'spruce_fence'])
ROADc[rb[2]:rb[3], rb[0]:rb[1]] = sub; ROADY[rb[2]:rb[3], rb[0]:rb[1]] = RD['gy']
H, W = g0.shape
ZZ, XX = np.mgrid[0:H, 0:W]
land = ~sea
OUT = {}
rng = np.random.default_rng(8108)
def vnoise(wl, shape):
    gh, gw = shape[0]//wl+3, shape[1]//wl+3
    a = ndi.zoom(rng.standard_normal((gh, gw)), wl, order=3)[:shape[0], :shape[1]]
    return (a/np.abs(a).max()).astype(np.float32)
h8 = h7.copy()

# ======================= ① NE 경사로 폐기 → 자연 어깨 =======================
NB = (slice(1430, 1610), slice(5220, 5350))
dR = ndi.distance_transform_edt(~RAMP[NB])
U = (dR <= 12) & ~pres[NB] & land[NB]
U |= RAMP[NB]
bnd = np.where(pres[NB], np.minimum(g0[NB], 138), h7[NB]).astype(np.float64)
def laplace_fill(unk, val):
    """unk 칸을 val 경계값으로 조화 보간(희소 직접 풀이)."""
    hh, ww = unk.shape; idx = -np.ones((hh, ww), np.int64); n = int(unk.sum()); idx[unk] = np.arange(n)
    rows, cols, dat = [], [], []; b = np.zeros(n)
    zz_, xx_ = np.nonzero(unk)
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        z2, x2 = zz_+dz, xx_+dx; ok = (z2 >= 0) & (z2 < hh) & (x2 >= 0) & (x2 < ww)
        i = idx[zz_[ok], xx_[ok]]; j = np.full(ok.sum(), -1); j = idx[z2[ok], x2[ok]]
        inn = j >= 0
        rows += [i[inn]]; cols += [j[inn]]; dat += [np.full(inn.sum(), -1.0)]
        b[i[~inn]] += val[z2[ok][~inn], x2[ok][~inn]]
    deg = np.zeros(n); np.add.at(deg, idx[zz_, xx_], 0)
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        z2, x2 = zz_+dz, xx_+dx; ok = (z2 >= 0) & (z2 < hh) & (x2 >= 0) & (x2 < ww); deg[idx[zz_, xx_]] += ok
    rows.append(np.arange(n)); cols.append(np.arange(n)); dat.append(deg)
    A = csr_matrix((np.concatenate(dat), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
    out = val.copy(); out[unk] = spsolve(A, b)
    return out
fillN = laplace_fill(U, bnd)
nN = vnoise(10, U.shape)*1.2
hN = np.round(fillN+nN*np.clip(dR/6, 0, 1)).astype(np.int32)
h8[NB] = np.where(U, hN, h8[NB])
_fp = np.hypot(*np.mgrid[-4:5, -4:5]) <= 4.0
for _ in range(6):                                                   # 고원 벽과 어깨 사이 좁은 홈(함정 골)은 메움
    sl = h8[NB]; c_ = ndi.grey_closing(sl, footprint=_fp); tm_ = (c_-sl > 6) & ~pres[NB] & land[NB] & (dR <= 24)
    if not tm_.any(): break
    h8[NB] = np.where(tm_, c_-5, sl)
NE_SHOULDER = np.zeros_like(pres); NE_SHOULDER[NB] = U
OUT['NE경사로폐기'] = dict(경사로칸=int(RAMP.sum()), 다시만든어깨칸=int(U.sum()), 어깨_Y범위=[int(hN[U].min()), int(hN[U].max())],
                        경사로칸_원지반으로=int((RAMP & (h8 == g0)).sum()), 설명='경사로+12칸(보존 마스크 밖)을 조화 보간. 경계: 바깥 7차 높이, 고원 벽(보존 칸)은 min(원지반,138)')

# ======================= ② 3차 산맥 하향 통합 =======================
RBX = (slice(250, 1300), slice(4440, 5080))
Z0, X0 = RBX[0].start, RBX[1].start
hh, ww = h7[RBX].shape
zr, xr = ZZ[RBX].astype(np.float32), XX[RBX].astype(np.float32)
old = h7[RBX].astype(np.float32)
FIX = (OTH | EXTRA)[RBX] | sea[RBX]
dice = ndi.distance_transform_edt(~ICE[RBX])
n1, n2, n3 = vnoise(90, (hh, ww)), vnoise(36, (hh, ww)), vnoise(14, (hh, ww))
N3 = 0.55*n1+0.3*n2+0.15*n3                                  # 3절 노이즈
def seg_feat(pts, X, Z):
    """폴리라인까지 거리, 그 지점 높이(선형), 옆(+1 동/−1 서: 진행 방향 기준 오른쪽이 +)."""
    best = np.full(X.shape, 1e9, np.float32); hgt = np.zeros(X.shape, np.float32); side = np.zeros(X.shape, np.float32)
    for (x1, z1, y1), (x2, z2, y2) in zip(pts[:-1], pts[1:]):
        vx, vz = x2-x1, z2-z1; L2 = vx*vx+vz*vz
        t = np.clip(((X-x1)*vx+(Z-z1)*vz)/L2, 0, 1)
        d = np.hypot(X-(x1+t*vx), Z-(z1+t*vz))
        cr = np.sign(vx*(Z-z1)-vz*(X-x1))
        m = d < best
        best = np.where(m, d, best); hgt = np.where(m, y1+t*(y2-y1), hgt); side = np.where(m, cr, side)
    return best, hgt, side
def profile(d, s, rc):
    return np.where(d < rc, s*d*d/(2*rc), s*(d-rc/2))
def smax(a, b, k=8.0):
    hq = np.clip(0.5+0.5*(a-b)/k, 0, 1)
    return b*(1-hq)+a*hq+k*hq*(1-hq)
CFG = json.loads(os.environ['S8_CFG']) if 'S8_CFG' in os.environ else {}
MAIN = CFG.get('main', [[4590, 300, 160], [4660, 450, 186], [4728, 585, 205], [4766, 682, 218], [4792, 790, 199], [4810, 870, 230], [4818, 945, 237],
                        [4812, 1030, 232], [4794, 1110, 221], [4772, 1180, 229], [4754, 1248, 235]])
SPURS = CFG.get('spurs', [
    dict(이름='동쪽 지릉(→서리 언덕)', pts=[[4826, 960, 228], [4860, 985, 211], [4895, 1000, 220], [4928, 1022, 196], [4962, 1040, 172]], s=0.62, rc=16),
    dict(이름='북동 지릉', pts=[[4800, 800, 205], [4850, 830, 184], [4895, 862, 160]], s=0.66, rc=14),
    dict(이름='북봉 서릉', pts=[[4766, 682, 218], [4735, 720, 205]], s=0.8, rc=12)])
DOME = CFG.get('dome', dict(c=[4818, 948], H=238.0, rc=60.0, s=0.5))
SW, SE = CFG.get('sw', 0.78), CFG.get('se', 0.58)
dM, hM, sdM = seg_feat(MAIN, xr, zr)
# 진행 방향이 남쪽(+Z)이므로 오른쪽(+) = 서쪽. 서사면 경사 SW, 동사면 SE, 능선 근처 섞음
wside = np.clip(0.5+0.5*sdM*np.clip(dM/25, 0, 1), 0, 1)        # 1=서, 0=동
sM = (SW*wside+SE*(1-wside))*(1+0.12*n2)
D = hM-profile(dM, sM, 22.0)
dd = np.hypot(xr-DOME['c'][0], zr-DOME['c'][1])
D = smax(D, DOME['H']-profile(dd, DOME['s']*(1+0.1*n2), DOME['rc']), 6)
D = D+2.2*N3/0.6*np.clip((D-150)/40, 0, 1)                      # 마루·사면 잔굴곡(높은 곳만)
D = np.minimum(D, 238.4)
DS = np.full((hh, ww), -1e9, np.float32)                       # 지릉(올림 대상)
for sp in SPURS:
    ds, hs_, _ = seg_feat(sp['pts'], xr, zr)
    DS = smax(DS, hs_-profile(ds, sp['s']*(1+0.12*n2), sp['rc']), 8) if DS.max() > -1e8 else hs_-profile(ds, sp['s']*(1+0.12*n2), sp['rc'])
DS = np.minimum(DS+1.5*N3/0.6, D)
oldi = h7[RBX]
# 바탕(능선 덩어리를 걷어 낸 땅): m8 띠+15를 둘레 7차 높이로 조화 보간
RID = ndi.binary_dilation(M[8][RBX], iterations=15) & ~FIX & land[RBX] & (zr < 1262)
Bf = laplace_fill(RID, old.astype(np.float64)).astype(np.float32)
Bf = np.minimum(Bf, old)
# 범위 무게(상자 가장자리에서 0)
ZBW = np.clip((xr-4462)/12, 0, 1)*np.clip((5075-xr)/12, 0, 1)*np.clip((zr-258)/8, 0, 1)*np.clip((1262-zr)/8, 0, 1)
ZONE = (ZBW > 0) & ~FIX & land[RBX]
# 3차 산맥길 서쪽(길과 툰드라 사이 옛 사면, Z900–1262)은 그대로 둔다: 높이 제한 대상이 아니고 길 아래 비탈이다
RCr = (ROADc & M[9])[RBX]
roadE = np.full(hh, -1)
for i_ in range(hh):
    xs_ = np.nonzero(RCr[i_])[0]
    if len(xs_) and 900 <= i_+Z0 <= 1262: roadE[i_] = xs_.max()
roadE = np.maximum.accumulate(roadE[::-1])[::-1] if False else roadE
WESTR = (np.arange(ww)[None, :] < roadE[:, None]) & (roadE[:, None] > 0)
ZONE &= ~WESTR
# 칼날: 얼음 16 안은 낮추지 않고, 34 안은 가장 가까운 얼음 밑동 Y+2 아래로 내려가지 않음
IMINF = np.full(g0.shape, 999, np.int32); IMINF[bx[2]:bx[3], bx[0]:bx[1]] = BL['imin']
_, (jz, jx) = ndi.distance_transform_edt(~ICE[RBX], return_indices=True)
ice_floor = np.where(dice <= 34, IMINF[RBX][jz, jx]+2, -999).astype(np.float32)
low_ok = np.clip((dice-16)/44, 0, 1)
floorB = np.maximum(old-95*low_ok**2, np.minimum(old, ice_floor))      # 칼날 둘레: 얼음에서 멀수록 더 낮출 수 있음(16 안 0 → 60에서 95)
floorB = np.maximum(floorB, old-200*np.clip((1258-zr)/45, 0, 1)**1.5)     # 남쪽 상자 끝(패드 동쪽 옛 절벽)으로 갈수록 낮추는 양 0
# 1) 낮추기: 능선을 설계면 D까지(바탕 아래로는 안 내림)
tgt = np.maximum(np.minimum(old, D), Bf)
h1 = np.maximum(tgt, floorB)
# 2) 지릉 올림(동쪽): 산계와 몸체를 잇는 지릉
dfort = ndi.distance_transform_edt(~M[5][RBX])
r_up = (np.clip((xr-(4745+20*n1))/40, 0, 1)*np.clip((dsea[RBX]-35)/50, 0, 1)*np.clip((dice-40)/30, 0, 1)*np.clip((dfort-25)/30, 0, 1)*
        np.clip((5070-xr)/10, 0, 1)*np.maximum(np.clip((1140-zr)/30, 0, 1), np.clip((4960-xr)/40, 0, 1)))
h1 = np.where(DS > h1, h1+r_up*(DS-h1), h1)
h1 = np.where(ZONE, h1, old)
# 3) 깎기(경사 ≤ SC, 낮추기 허용 칸): 낮은 칸에서 원뿔로 위를 깎는다. 원천: 바다·고원·성채·칼날 칸은 빼고
SC, SF = CFG.get('sc', 0.75), CFG.get('sf', 0.66)
SRC_C = ~(M[5] | M[6] | M[7] | sea | M[0] | M[1] | M[2] | M[3] | M[4])[RBX]
def cone(a, allow, src, s, up):
    a = a.copy(); a_in = a.copy(); d2 = s*1.41421
    big = 1e9 if not up else -1e9
    for it in range(600):
        sdyn = src | (np.abs(a-a_in) > 0.01)                        # 바뀐 칸도 원천이 된다(원뿔이 이어 퍼짐)
        p = np.pad(np.where(sdyn, a, big), 1, constant_values=big)
        if up:
            c = np.maximum.reduce([p[1:-1, :-2]-s, p[1:-1, 2:]-s, p[:-2, 1:-1]-s, p[2:, 1:-1]-s, p[:-2, :-2]-d2, p[:-2, 2:]-d2, p[2:, :-2]-d2, p[2:, 2:]-d2])
            m = allow & (c > a+1e-3)
        else:
            c = np.minimum.reduce([p[1:-1, :-2]+s, p[1:-1, 2:]+s, p[:-2, 1:-1]+s, p[2:, 1:-1]+s, p[:-2, :-2]+d2, p[:-2, 2:]+d2, p[2:, :-2]+d2, p[2:, 2:]+d2])
            m = allow & (c < a-1e-3)
        if not m.any(): break
        a = np.where(m, c, a)
    return a, it
carve_ok = ZONE
SCF = SC+(1.0-SC)*np.clip((zr-1120)/30, 0, 1)*np.clip((xr-4750)/15, 0, 1)        # 남쪽 끝(패드 쪽) 동사면은 1:1까지(분지·남쪽 절벽을 메우지 않음)
h2, itc = cone(h1, carve_ok, SRC_C, SCF, False)
h2 = np.maximum(h2, floorB)
# 4) 채우기(경사 ≤ SF, 올림 허용 칸): 동사면을 넓혀 몸체와 잇는다
fill_ok = ZONE & (r_up > 0.5)
SRC_F = (RID | (np.abs(h2-old) > 0.5)) & SRC_C & (h2 >= 150)            # 채움 원천: 산계(능선 띠·바뀐 칸)만. 몸체 언덕은 원천이 아님
SFF = SF+(1.0-SF)*np.clip((zr-1110)/40, 0, 1)                               # 남쪽으로 갈수록 채움 경사 1:1 → 사실상 채움 없음(끊긴 선이 생기지 않게)
h3, itf = cone(h2, fill_ok, SRC_F, SFF, True)
h3 = np.minimum(h3, 238.4)
# 산맥길·패드: 길 칸은 그대로, 둘레는 '가장 가까운 길 높이 ± (1 + 1.0·(거리−1))' 안으로
RC = ROADc[RBX] & M[9][RBX]
dr, (iz, ix) = ndi.distance_transform_edt(~RC, return_indices=True)
ry = ROADY[RBX][iz, ix].astype(np.float32)
lim = 1+1.0*np.maximum(dr-1, 0)
near = (dr <= 40) & ZONE
h3 = np.where(near & ((h3 != old) | (np.abs(old-ry) > lim)), np.clip(h3, ry-lim, ry+lim), h3)
hR = np.round(h3).astype(np.int32)
hR = np.where(ZONE, hR, oldi)
big_ = np.abs(hR-oldi) >= 2                                                     # 원뿔이 옛 땅과 만나는 곳의 ±1 잔점은 되돌림(큰 변화 3칸 밖)
hR = np.where((np.abs(hR-oldi) == 1) & ~ndi.binary_dilation(big_, iterations=3), oldi, hR)
OUT['산맥_단계'] = dict(깎기반복=itc, 채우기반복=itf, 바탕칸=int(RID.sum()))

# ---- 단차 1 맞추기(구역 칸만): 채움·깎음 번갈아 ----
SRC = ~(M[5] | M[6] | M[7] | M[0] | M[1] | M[2] | M[3] | M[4] | sea)[RBX]       # 제약원: 성채·칼날·고원·물 칸은 빼고(벽·얼음 높이로 원뿔을 만들지 않게)
LOW_FLOOR = np.ceil(floorB).astype(np.int32)                                         # 칼날 둘레 바닥
ZONE = ZONE & ((hR != oldi) | ndi.binary_dilation(hR != oldi, iterations=3))       # 단차 맞춤은 바뀐 칸과 그 둘레 3칸만
def nb_ext(a, src, fn, fillv):
    p = np.pad(np.where(src, a, fillv), 1, constant_values=fillv)
    return fn.reduce([p[1:-1, :-2], p[1:-1, 2:], p[:-2, 1:-1], p[2:, 1:-1]])
LIPLOG = []
for it in range(400):
    a0 = hR
    mx = nb_ext(hR, SRC, np.maximum, -10**6); hR = np.where(ZONE & (mx-1 > hR), mx-1, hR)
    mn = nb_ext(hR, SRC, np.minimum, 10**6); hR = np.where(ZONE & (mn+1 < hR), np.maximum(mn+1, LOW_FLOOR), hR)
    nch = int((hR != a0).sum())
    if it % 50 == 0: LIPLOG.append([it, nch])
    if nch == 0: break
LIPLOG.append([it, nch])
OUT['단차맞춤_반복'] = LIPLOG

# 함정 골 채움 + 못 나오는 칸(구역 칸만, 올림만)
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
FIN = []
for rd in range(10):
    c = ndi.grey_closing(hR, footprint=fp)
    tm = (c-hR > 6) & ZONE & (hR != oldi) & ~(ndi.grey_closing(oldi, footprint=fp)-oldi > 6)
    hR = np.where(tm, c-5, hR)
    ok = escape(hR, sea[RBX])
    bad = ~ok & ZONE & (hR != oldi)
    nb_ = int(bad.sum())
    if nb_:
        V = np.where(ok, hR, -10**6).astype(np.int32); reg = ndi.binary_dilation(bad, iterations=8) & ZONE
        for _ in range(80):
            p = np.pad(V, 1, constant_values=-10**6)
            m = np.maximum.reduce([p[1:-1, :-2], p[1:-1, 2:], p[:-2, 1:-1], p[2:, 1:-1]])-1
            nv = np.where(reg & ~ok, np.maximum(V, m), V)
            if (nv == V).all(): break
            V = nv
        hR = np.where(reg & ~ok & (V > hR), V, hR)
    FIN.append(dict(회=rd+1, 함정골=int(tm.sum()), 못나오는칸=nb_))
    if not tm.any() and nb_ == 0: break
OUT['마무리'] = FIN
hR = np.where(ZONE, hR, oldi)
h8[RBX] = hR
RANGE = np.zeros_like(pres); RANGE[RBX] = ZONE & (hR != oldi)

# ======================= 수치 =======================
NEW = h8 != h7
chg8 = (h8 != g0) & land
m10x = M[10] & NEW
OUT['범위'] = dict(산맥_바뀐칸=int(RANGE.sum()), NE어깨_바뀐칸=int((NEW & NE_SHOULDER).sum()), 칠차대비_바뀐칸=int(NEW.sum()),
                 올림칸=int((h8 > h7).sum()), 깎음칸=int((h8 < h7).sum()), 올림최대=int((h8-h7).max()), 깎음최대=int((h7-h8).max()))
OUT['보존마스크'] = {names[i]: int((NEW & M[i]).sum()) for i in range(len(names))}
OUT['보존마스크']['이름없는 보존칸'] = int((NEW & EXTRA).sum())
OUT['보존마스크_예외'] = dict(m8_능선띠_바뀐칸=int((NEW & M[8]).sum()), m10_칼날원판_바뀐칸=int(m10x.sum()),
                         m10_바뀐칸_칼날얼음까지_최소거리=float(ndi.distance_transform_edt(~ICE)[m10x].min()) if m10x.any() else None,
                         m8_m10_밖_다른마스크_바뀐칸=int((NEW & OTH).sum()))
OUT['바다_변경'] = int((NEW & sea).sum()); OUT['허용리전밖_변경'] = int((NEW & (ZZ >= 2048)).sum())
# 최고 높이
ch = chg8 & ~pres | (chg8 & (M[8] | M[10]))
OUT['변경범위_최고Y'] = int(h8[ch].max())
i = np.argmax(np.where(RANGE | (ch & (XX >= 4440) & (XX < 5080) & (ZZ < 1300)), h8, -1)); OUT['산계_최고점'] = dict(X=int(i % W), Z=int(i//W), Y=int(h8.flat[i]))
OUT['칠차_3차산맥_최고점'] = dict(X=4792, Z=885, Y=int(h7[885, 4792]), 팔차같은자리=int(h8[885, 4792]))
# 봉우리(국소 최고, 반경 40)·안부
mxf = ndi.maximum_filter(h8, 81)
pk = (h8 == mxf) & RANGE & (h8 >= 180)
lab, n = ndi.label(pk)
peaks = sorted([[int(XX[lab == k].mean()), int(ZZ[lab == k].mean()), int(h8[lab == k].max())] for k in range(1, n+1)], key=lambda t: -t[2])
OUT['봉우리(반경40 국소최고, Y≥180)'] = peaks[:10]
def crest_min(h, p, q, r=10):
    n_ = int(np.hypot(q[0]-p[0], q[1]-p[1])); best = (1e9, None)
    for t in np.linspace(0.1, 0.9, max(n_//3, 3)):
        x = int(p[0]+(q[0]-p[0])*t); zc = int(p[1]+(q[1]-p[1])*t)
        v = int(h[zc-r:zc+r+1, x-r:x+r+1].max())
        if v < best[0]: best = (v, (x, zc))
    return best
SAD = {}
for nm_, p, q in (('북봉–마루 안부', (4766, 682), (4818, 945)), ('마루–남쪽 어깨 안부', (4818, 945), (4772, 1180)), ('산계–서리 언덕 고개', (4870, 990), (4975, 1041)),
                  ('서리 언덕–백설 마루', (4975, 1041), (5079, 1045))):
    v, xz = crest_min(h8, p, q); SAD[nm_] = dict(X=xz[0], Z=xz[1], Y=v)
OUT['안부'] = SAD
OUT['백설마루'] = int(h8[1030:1060, 5065:5095].max())
# 경사(8블록)·단차
def slope8(h):
    hf = ndi.uniform_filter(h.astype(float), 3)
    gx = (np.roll(hf, -4, 1)-np.roll(hf, 4, 1))/8; gz = (np.roll(hf, -4, 0)-np.roll(hf, 4, 0))/8
    return np.hypot(gx, gz)
s8 = slope8(h8); s7 = slope8(h7)
nearfix = ndi.binary_dilation(pres & ~M[8] & ~M[10] | sea, iterations=5)
def one(s, mm):
    v = s[mm]; n_ = max(len(v), 1)
    return {'칸': int(len(v)), '1:3보다 완만(%)': round(float((v <= 1/3).sum()/n_*100), 1), '1:3–1:2(%)': round(float(((v > 1/3) & (v <= 1/2)).sum()/n_*100), 1),
            '1:2–1:1.2(%)': round(float(((v > 1/2) & (v <= 1/1.2)).sum()/n_*100), 1), '1:1.2보다 가파름(칸)': int((v > 1/1.2).sum())}
RA = np.zeros_like(pres); RA[RBX] = ZONE
OUT['경사_8블록_산맥구역(마스크 5칸 밖)'] = {'7차(같은 칸)': one(s7, RA & ~nearfix), '8차': one(s8, RA & ~nearfix)}
def steps(h, m):
    a0 = np.abs(np.diff(h, axis=0)); a1 = np.abs(np.diff(h, axis=1))
    m0 = (m[:-1] | m[1:]) & ~(FIXF[:-1] & FIXF[1:]); m1 = (m[:, :-1] | m[:, 1:]) & ~(FIXF[:, :-1] & FIXF[:, 1:])
    v = np.concatenate([a0[m0], a1[m1]]); n_ = max(len(v), 1)
    return {'쌍': int(len(v)), '0–1(%)': round(float((v <= 1).sum()/n_*100), 3), '2': int((v == 2).sum()), '3': int((v == 3).sum()), '4이상': int((v >= 4).sum())}
FIXF = np.zeros_like(pres); FIXF[RBX] = FIX
OUT['인접단차_산맥구역'] = {'7차': steps(h7, RA & ~FIXF), '8차': steps(h8, RA & ~FIXF)}
st2 = np.zeros_like(pres)
for sh in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    st2 |= (np.abs(h8-np.roll(h8, sh, (0, 1))) >= 2) & RA & ~FIXF & ~np.roll(FIXF | sea, sh, (0, 1)) & np.roll(RA, sh, (0, 1))
lb, nb2 = ndi.label(ndi.binary_dilation(st2, iterations=2))
OUT['단차2이상_구역안끼리_칸'] = int(st2.sum())
OUT['단차2이상_무리'] = sorted([[int(XX[lb == k].mean()), int(ZZ[lb == k].mean()), int((st2 & (lb == k)).sum())] for k in range(1, nb2+1)], key=lambda t: -t[2])[:12]
# 칼날
OUT['칼날'] = dict(얼음열=int(ICE.sum()), 얼음30안_바뀐칸=int((NEW & (ndi.distance_transform_edt(~ICE) <= 30)).sum()),
                 얼음30안_낮아진칸=int(((h8 < h7) & (ndi.distance_transform_edt(~ICE) <= 30)).sum()),
                 얼음12안_바뀐칸=int((NEW & (ndi.distance_transform_edt(~ICE) <= 12)).sum()),
                 얼음30_60_낮춘최대=int((h7-h8)[(ndi.distance_transform_edt(~ICE) > 30) & (ndi.distance_transform_edt(~ICE) <= 60)].max()))
# 길·패드
RCf = ROADc & M[9]
nbr = ndi.binary_dilation(RCf, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)) & ~RCf & land & ~M[12]
dmax = 0; bad_r = 0
for sh in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    ry_ = np.roll(np.where(RCf, ROADY, -999), sh, (0, 1)); mm = nbr & (ry_ > -999) & RA
    dv = np.abs(h8-ry_)[mm]
    if len(dv): dmax = max(dmax, int(dv.max())); bad_r += int((dv > 1).sum())
OUT['산맥길_옆칸'] = dict(길칸=int(RCf.sum()), 길칸_바뀜=int((NEW & RCf).sum()), 바뀐구역과닿은_옆칸단차최대=dmax, 단차2이상=bad_r)
OUT['함정골(산맥구역)'] = int(((ndi.grey_closing(h8, footprint=fp)-h8 > 6) & RA & NEW).sum())
ok = escape(h8[RBX], sea[RBX]); OUT['못나오는칸(산맥구역, 오르기1)'] = int((~ok & ZONE & (hR != oldi)).sum())
print(json.dumps(OUT, ensure_ascii=False, default=int))

# ======================= 저장 =======================
np.save(ED/'03-1A_설계높이_8차.npy', h8.astype(np.int16))
np.savez_compressed(ED/'03-1A_설계8_보조.npz', range=RANGE, range_zone=RA, ne_shoulder=NE_SHOULDER & NEW, ice=ICE, road=RCf)
(ED/'03-1A_설계수치_설계8.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=int), encoding='utf8')

# ======================= 평면도 =======================
FS = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 12); FT = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 16)
STOPS = np.array([[0, 70, 120, 90], [0.12, 105, 145, 88], [0.3, 140, 140, 105], [0.5, 165, 160, 150], [0.68, 215, 215, 222], [1, 252, 252, 255]])
def colorize(h, sl):
    hs = h[sl].astype(float); t = np.clip((hs-60)/(310-60), 0, 1)
    rgb = np.stack([np.interp(t, STOPS[:, 0], STOPS[:, i]) for i in (1, 2, 3)], -1)
    gz, gx = np.gradient(hs); rgb *= np.clip(0.9-0.07*gx-0.09*gz, 0.35, 1.3)[..., None]
    for l in range(70, 320, 10):
        e = hs >= l; ed = (e ^ np.roll(e, 1, 0)) | (e ^ np.roll(e, 1, 1)); rgb[ed] *= (0.5 if l % 50 == 0 else 0.8)
    rgb[sea[sl]] = [40, 80, 165]
    return rgb
PB = (slice(250, 1620), slice(4440, 5400))
for nm_, hh_ in (('7차', h7), ('8차', h8)):
    rgb = colorize(hh_, PB)
    for mi, col in ((5, (190, 60, 190)), (6, (0, 220, 255)), (9, (230, 200, 0)), (12, (0, 0, 0)), (7, (255, 128, 0))):
        m = M[mi][PB]; e = m ^ ndi.binary_erosion(m); rgb[e] = col
    if nm_ == '8차':
        m = RANGE[PB] | NE_SHOULDER[PB]; e = m ^ ndi.binary_erosion(m); rgb[e] = (220, 30, 30)
        rgb[st2[PB]] = (255, 0, 0)
    im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255))); d = ImageDraw.Draw(im)
    for x in range(4500, 5400, 100): d.text((x-4440+2, 2), str(x), fill=(0, 0, 0), font=FS)
    for zc in range(300, 1620, 100): d.text((2, zc-250-7), str(zc), fill=(0, 0, 0), font=FS)
    if nm_ == '8차':
        for x, zc, y in peaks[:6]: d.text((x-4440+4, zc-250-8), f'▲{y}', fill=(0, 0, 0), font=FS)
        for k, v in SAD.items(): d.text((v['X']-4440+4, v['Z']-250-8), f'∪{v["Y"]}', fill=(0, 0, 120), font=FS)
    can = Image.new('RGB', (im.width, im.height+40), (250, 250, 248)); can.paste(im, (0, 34)); dd_ = ImageDraw.Draw(can)
    dd_.text((6, 6), f'03-1B {nm_} 북부 설산 서쪽(3차 산맥) 평면 — 등고선 10/50, 보라=성채, 하늘=칼날 얼음+12, 노랑=인공(길·패드), 주황=고원, 빨강 테두리=8차 바뀐 범위', fill=(0, 0, 0), font=FS)
    can.save(PV/f'03-1B_8차설계_평면_{nm_}.png')
print('완료')
