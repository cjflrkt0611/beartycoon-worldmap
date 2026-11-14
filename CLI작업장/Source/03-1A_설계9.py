"""03-1A 9차 설계: 8차 높이장(Editing/03-1A_설계높이_8차.npy)에서 출발해
 ① 산계(8차 X4463–5074·Z259–1261)와 산맥길 서쪽·패드 남동쪽·NE 어깨를 완만하게 다시 만든다.
    - 8차 능선 배치(마루 Y238·북봉·동릉 봉·고개)를 그대로 쓰되 사면 경사를 1:2.6으로 넓힌 산체 T를 만들고(8차보다 낮은 칸은 올림),
      고정 칸(성채·칼날·고원·길·패드·다리·바다·해안 절벽·남쪽 절벽·협곡)에서 경사 SM(1:1.4) 원뿔로 위아래를 묶어 G를 얻는다.
    - G가 1:2.4보다 가파른 곳은 계단식 턱으로 나눈다: h = G − q·Δ·frac((G+off)/Δ), Δ=10. 턱 위는 1:3 안팎, 턱 면(오름면)은 3–8블록.
      q에 끊김 노이즈를 곱해 턱 면을 20–80블록 조각으로 끊는다(고리 금지). 동선·길 둘레·고정 칸 둘레는 q=0(걷는 길목).
 ② 탐험 요소: 주 등산로(남쪽 분지 → 골짜기 → 동쪽 지릉 고개 → 동릉 봉 → 마루 아래 남쪽 전망 턱), 샛길 ①(끝 패드 → 남쪽 어깨 → 등산로 삼거리)
    ②(서리 언덕 → 은신 동굴 → 얼음 호수), 전망 턱 2(남·서), 은신 동굴 1, 돌무더기 2, 빙벽 2–5, 얼음 호수 1.
 다리·고원 연결은 만들지 않는다. 월드는 열지 않는다. 8차 파일은 그대로 둔다.
출력: Editing/03-1A_설계높이_9차.npy, 03-1A_설계9_보조.npz, 03-1A_탐험_9차.json, 03-1A_설계수치_설계9.json, Preview/03-1B_9차설계_평면.png
실행: python -I Source/03-1A_설계9.py"""
from pathlib import Path
import json, os, time
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.linalg import spsolve
from scipy.sparse.csgraph import breadth_first_order, connected_components, dijkstra
from PIL import Image, ImageDraw, ImageFont

T0 = time.time()
def log(*a): print(f'[{time.time()-T0:5.0f}s]', *a, flush=True)
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; PV = WS/'Preview'
z = np.load(ED/'03-1A_현황.npz')
g0 = z['ground'].astype(np.int32); sea = z['sea']; dsea = z['dsea'].astype(np.float32)
h8 = np.load(ED/'03-1A_설계높이_8차.npy').astype(np.int32)
h7 = np.load(ED/'03-1A_설계높이_7차.npy').astype(np.int32)
pm = np.load(ED/'03-1A_보존마스크3.npz'); pres = pm['preserve']; names = list(pm['names'])
M = [pm[f'm{i}'] for i in range(len(names))]
OTH = np.zeros_like(pres)
for i, m in enumerate(M):
    if i not in (8, 10): OTH |= m
EXTRA = pres & ~(OTH | M[8] | M[10])
A7 = np.load(ED/'03-1A_설계7_보조.npz'); A8 = np.load(ED/'03-1A_설계8_보조.npz'); AX6 = np.load(ED/'03-1A_설계6_보조.npz')
RANGE8 = A8['range']; RA8 = A8['range_zone']; ICE = A8['ice']; RAMP = AX6['ramp']
BL = np.load(ED/'03-1B_8차칼날.npz'); bx = BL['box']
RD = np.load(ED/'03-1B_8차산맥길.npz'); rb = RD['box']; RKEYS = json.loads((ED/'03-1B_8차산맥길_블록번호.json').read_text(encoding='utf8'))
rnm = np.array([k.split('[')[0].split(':')[-1] for k in RKEYS])
ROADc = np.zeros_like(pres); ROADY = np.zeros(g0.shape, np.int32)
sub = (rnm[RD['gid']] == 'dirt_path') | np.isin(rnm[RD['gid']], ['spruce_planks', 'spruce_slab']) | np.isin(rnm[RD['tid']], ['spruce_planks', 'spruce_slab', 'spruce_fence'])
ROADc[rb[2]:rb[3], rb[0]:rb[1]] = sub; ROADY[rb[2]:rb[3], rb[0]:rb[1]] = RD['gy']
RC = ROADc & M[9]
H, W = g0.shape
ZZ, XX = np.mgrid[0:H, 0:W]
land = ~sea
OUT = {}
rng = np.random.default_rng(9109)
def vnoise(wl, shape):
    gh, gw = shape[0]//wl+3, shape[1]//wl+3
    a = ndi.zoom(rng.standard_normal((gh, gw)), wl, order=3)[:shape[0], :shape[1]]
    return (a/np.abs(a).max()).astype(np.float32)
D8R = json.loads((ED/'03-1A_동선_8차.json').read_text(encoding='utf8'))
ROUTE8 = np.zeros_like(pres)
for r in D8R['동선']:
    for x, zc, _ in r['좌표']: ROUTE8[zc, x] = True

# ======================= 범위 =======================
BX = (slice(240, 1370), slice(4440, 5110)); Z0, X0 = BX[0].start, BX[1].start
hh, ww = h8[BX].shape
zr, xr = ZZ[BX].astype(np.float32), XX[BX].astype(np.float32)
old = h8[BX].astype(np.float32); oldi = h8[BX]
dice = ndi.distance_transform_edt(~ICE[BX])
COAST7 = ndi.binary_dilation(A7['face_c'] | A7['lip_c'] | A7['beach_r'] | A7['beach_s'], iterations=2) | A7['talus']
SOUTH7 = ndi.binary_dilation(A7['face_s'] | A7['lip_s'], iterations=2) | A7['canyon']
FIXG = OTH | EXTRA | sea | (M[10] & (ndi.distance_transform_edt(~ICE) <= 16)) | COAST7 | SOUTH7 | (dsea <= 10)
FIX = FIXG[BX]
inbox = (xr >= 4462) & (xr <= 5075) & (zr >= 258) & (zr <= 1262) & ~((xr < 4757) & (zr > 1230))   # 8차 상자(패드 서쪽 작은 조각 제외)
sep = np.zeros_like(inbox)                                                  # 패드 남쪽 골짜기(Z>1262)는 올리지 않는다(시험 결과 골짜기 경계에 벽이 생김)
# 산맥길 서쪽(길과 툰드라 사이, Z900–1262)은 8차처럼 그대로 둔다(길이 높아 완만하게 하면 길 아래 벽이 생김)
RCr = RC[BX]; roadE = np.full(hh, -1)
for i_ in range(hh):
    xs_ = np.nonzero(RCr[i_])[0]
    if len(xs_) and 900 <= i_+Z0 <= 1262: roadE[i_] = xs_.max()
WESTR = (np.arange(ww)[None, :] < roadE[:, None]) & (roadE[:, None] > 0)
ZONE = (inbox | sep) & ~FIX & land[BX] & ~WESTR
# 바깥(고정) 칸 = 범위 밖 전부
SRCF = ~ZONE
OUT['범위'] = dict(구역칸=int(ZONE.sum()), 패드남동쪽칸=int((sep & ZONE).sum()))

# ======================= ① 산체 T =======================
n1, n2, n3 = vnoise(90, (hh, ww)), vnoise(36, (hh, ww)), vnoise(14, (hh, ww))
N3 = 0.55*n1+0.3*n2+0.15*n3
def seg_feat(pts, X, Z):
    best = np.full(X.shape, 1e9, np.float32); hgt = np.zeros(X.shape, np.float32)
    for (x1, z1, y1), (x2, z2, y2) in zip(pts[:-1], pts[1:]):
        vx, vz = x2-x1, z2-z1; L2 = vx*vx+vz*vz
        t = np.clip(((X-x1)*vx+(Z-z1)*vz)/L2, 0, 1)
        d = np.hypot(X-(x1+t*vx), Z-(z1+t*vz))
        m = d < best
        best = np.where(m, d, best); hgt = np.where(m, y1+t*(y2-y1), hgt)
    return best, hgt
def profile(d, s, rc):
    return np.where(d < rc, s*d*d/(2*rc), s*(d-rc/2))
def smax(a, b, k=8.0):
    hq = np.clip(0.5+0.5*(a-b)/k, 0, 1)
    return b*(1-hq)+a*hq+k*hq*(1-hq)
ST = 0.38                                                                     # 산체 사면 1:2.6
MAIN = [[4590, 300, 150], [4660, 450, 178], [4728, 585, 196], [4773, 745, 206], [4782, 790, 200], [4800, 860, 221], [4813, 931, 238],
        [4812, 1030, 229], [4794, 1110, 221], [4772, 1180, 228], [4754, 1248, 235]]
SPURS = [dict(이름='동쪽 지릉(→서리 언덕)', pts=[[4826, 960, 229], [4860, 982, 212], [4885, 990, 216], [4916, 1005, 203], [4960, 1038, 182]]),
         dict(이름='북동 지릉', pts=[[4800, 800, 203], [4850, 830, 184], [4895, 862, 162]]),
         dict(이름='북봉 서릉', pts=[[4773, 745, 206], [4735, 720, 196]])]
dM, hM = seg_feat(MAIN, xr, zr)
T = hM-profile(dM, ST*(1+0.12*n2), 26.0)
dd = np.hypot(xr-4815, zr-940)
T = smax(T, 238.0-profile(dd, 0.36*(1+0.1*n2), 46.0), 6)
for sp in SPURS:
    ds, hs_ = seg_feat(sp['pts'], xr, zr)
    T = smax(T, hs_-profile(ds, ST*(1+0.12*n2), 18.0), 6)
T = T+2.5*N3/0.6*np.clip((T-140)/40, 0, 1)
T = np.minimum(T, 238.4)
Tp = np.where(ZONE, np.maximum(T, old), old)

# ======================= 경계 조건 =======================
SM0 = 0.70                                                                    # G의 최대 경사(1:1.43). 그보다 가파른 높이차는 턱 면이 나눠 맡는다
# 패드 남동쪽: 패드(Y236)와 남쪽 골짜기(Y≈100) 사이가 짧아 1:1.43로는 못 잇는다 → 그 띠만 경사 1.6까지 허용하고 계단식 바위 턱(면 6–8)으로 나눈다
xr0 = 4778-21*np.clip((zr-1195)/25, 0, 1)                                                          # 패드 가까이(Z>1195)는 X4757부터
PADSE = np.clip((zr-1050)/30, 0, 1)*np.clip((4905-xr)/30, 0, 1)*np.clip((xr-xr0)/12, 0, 1)        # 남쪽 어깨 마루(X<4778, Z≤1195)는 걷는 경사로 남긴다
SM = (SM0+(1.6-SM0)*PADSE).astype(np.float32)
UB = np.full((hh, ww), 238.4, np.float32); LB = np.full((hh, ww), -1e9, np.float32)
# 칼날: 얼음 24 안은 낮추지 않고 올림 ≤ 8, 24–40은 8 + 0.7·(거리−24)
nearI = dice <= 40
UB = np.where(nearI, np.minimum(UB, old+8+SM0*np.maximum(dice-24, 0)), UB); LB = np.where(dice <= 30, np.maximum(LB, old), LB)
# 분지(X4850–5300·Z1150–1500)에서 8차 Y≤100 칸은 100 위로 올리지 않는다
BAS = (xr >= 4850) & (xr < 5300) & (zr >= 1150) & (zr < 1500) & (old <= 100)
UB = np.where(BAS, np.minimum(UB, 100), UB)
# 산맥길·패드: 길 칸은 그대로, 둘레는 '가장 가까운 길 높이 ± (1 + SM·(거리−1))' (아래쪽 제한은 길 옆 4칸만 강제)
RCb = RC[BX]
dr, (iz, ix) = ndi.distance_transform_edt(~RCb, return_indices=True)
ry = ROADY[BX][iz, ix].astype(np.float32)
lim = 1+SM0*np.maximum(dr-1, 0)
nearR = (dr <= 60) & ZONE
dr9 = ndi.distance_transform_edt(~M[9][BX])                               # 길·패드 보존 칸(+4) 바깥 거리
RING = nearR & ((dr <= 4) | (dr9 <= 5))
UB = np.where(nearR, np.minimum(UB, ry+lim), UB); LB = np.where(RING, np.maximum(LB, np.minimum(ry-lim, old)), LB)   # 옛 지반보다 올리지는 않음
# 구역 가장자리(바깥 비고정 땅과 닿는 곳): 바깥 지반에서 1칸마다 SM0보다 많이 낮추지 않는다(가장자리에 오르막 벽이 생기지 않게)
dedge, (ez, ex) = ndi.distance_transform_edt(~(~ZONE & ~FIX & land[BX]), return_indices=True)
ho = old[ez, ex]                                                            # 가장 가까운 바깥 칸 높이: 그보다 SM0·거리 넘게 낮아지지 않게
LB = np.where(ZONE & (dedge <= 60), np.maximum(LB, ho-SM0*dedge-0.5), LB)
LB = np.minimum(LB, UB)
def cone(a, allow, s, up, it_max=900):
    a = a.copy(); d2 = s*1.41421
    big = -1e9 if up else 1e9
    for it in range(it_max):
        p = np.pad(a, 1, constant_values=big)
        if up:
            c = np.maximum.reduce([p[1:-1, :-2]-s, p[1:-1, 2:]-s, p[:-2, 1:-1]-s, p[2:, 1:-1]-s, p[:-2, :-2]-d2, p[:-2, 2:]-d2, p[2:, :-2]-d2, p[2:, 2:]-d2])
            m = allow & (c > a+1e-3)
        else:
            c = np.minimum.reduce([p[1:-1, :-2]+s, p[1:-1, 2:]+s, p[:-2, 1:-1]+s, p[2:, 1:-1]+s, p[:-2, :-2]+d2, p[:-2, 2:]+d2, p[2:, :-2]+d2, p[2:, 2:]+d2])
            m = allow & (c < a-1e-3)
        if not m.any(): break
        a = np.where(m, c, a)
    return a, it
# 바다 칸 높이는 63으로 본다(바다 쪽 원뿔)
base = np.where(sea[BX], 63.0, Tp)
G = np.clip(base, LB, UB); G = np.where(ZONE, G, base)
ITS = []
CREST = ZONE & (xr < 4792) & (zr >= 1050) & (zr <= 1195) & (dr9 <= 14)     # 남쪽 어깨 마루(산맥길 옆 14칸): 8차 높이 아래로 내리지 않음
LB = np.where(CREST, np.maximum(LB, np.minimum(old, UB)), LB)
FREE = ZONE & ~(RING | (dice <= 30) | CREST)              # 길 옆 4칸·칼날 둘레(아래 제한 칸)는 마지막 깎기에서 뺀다
for rd in range(3):
    G, i2 = cone(G, ZONE, SM, True); G = np.where(ZONE, np.minimum(G, UB), G)
    G, i1 = cone(G, FREE if rd == 2 else ZONE, SM, False)
    G = np.where(ZONE, np.maximum(G, LB), G) if rd < 2 else np.where(FREE, np.maximum(G, np.minimum(LB, UB)), G)
    ITS.append([i2, i1])
G = np.where(ZONE, np.minimum(G, UB), G)
G = np.where(ZONE, G, old)
OUT['원뿔반복'] = ITS
import sys
if 'debug' in sys.argv:
    for zc in (1150, 1184, 1220):
        r_ = zc-Z0; print(zc, 'G', np.round(G[r_, 4744-X0:4800-X0:2]).astype(int).tolist(), '\n old', oldi[r_, 4744-X0:4800-X0:2].tolist(),
                          '\n LB', np.round(np.maximum(LB[r_, 4744-X0:4800-X0:2], -1)).astype(int).tolist(), '\n UB', np.round(UB[r_, 4744-X0:4800-X0:2]).astype(int).tolist(),
                          '\n zone', ZONE[r_, 4744-X0:4800-X0:2].astype(int).tolist(), '\n road', RCb[r_, 4744-X0:4800-X0:2].astype(int).tolist())
    raise SystemExit
log('G 완료')

# ======================= 탐험 지점 (G 위에서 고름) =======================
def nearest_route8(x, zc):
    zs, xs = np.nonzero(ROUTE8[zc-60:zc+61, x-60:x+61]); i = np.argmin((zs-60)**2+(xs-60)**2)
    return int(x-60+xs[i]), int(zc-60+zs[i])
Gs = ndi.gaussian_filter(G, 2.0)
gzG, gxG = np.gradient(Gs); gradG = np.hypot(gzG, gxG)
def L(x, zc): return zc-Z0, x-X0
def flattest(x0, x1, z0, z1, r=10, extra=None):
    sl = ndi.uniform_filter(gradG, 2*r+1); sc = sl.copy()
    if extra is not None: sc = sc+extra
    m = np.zeros_like(ZONE); m[z0-Z0:z1-Z0, x0-X0:x1-X0] = True
    m &= ndi.binary_erosion(ZONE, iterations=r+3)
    i = np.argmin(np.where(m, sc, 1e9)); return int(i % ww+X0), int(i//ww+Z0)
# 얼음 호수: 동쪽 지릉과 북동 지릉 사이 골짜기(닫힌 오목)
LAKE_C = flattest(4860, 4960, 880, 975, r=12)
# 전망 턱: 남쪽(마루 남쪽 아래, 남쪽 조망), 서쪽(마루 서쪽, 툰드라·성채 조망)
LED_S = (4818, 984); LED_W = (4776, 905)
# 등산로 출발: 8차 탐험로 1(다리 골짜기 → 서쪽 분지)의 칸
START = nearest_route8(4875, 1325)
TRAIL_WP = [('출발: 서쪽 분지 북쪽 끝(탐험로 1)', START), ('남쪽 골짜기 머리', (4880, 1215)), ('남동 사면 턱', (4905, 1110)),
            ('동쪽 지릉 고개', (4916, 1008)), ('동릉 봉 남쪽 어깨', (4880, 1000)), ('삼거리(샛길 ①)', (4850, 1000)), ('남쪽 전망 턱(마루 아래)', LED_S)]
SIDE1_WP = [('3차 끝 패드 북쪽', (4757, 1236)), ('남쪽 어깨', (4790, 1120)), ('남쪽 어깨 북쪽', (4815, 1045)), ('삼거리', (4850, 1000))]
SIDE2_WP = [('서리 언덕', (4957, 1036)), ('은신 동굴 앞', None), ('얼음 호수 가', None)]

# 경로 찾기(G 위, 경사 비용) — 턱을 만들기 전에 길 선을 정하고, 길 둘레는 턱을 두지 않는다
nW = vnoise(24, (hh, ww))
def build_graph(A, slope, blocked, grade_ok=0.17):
    """8방향, 길이 × (1 + 40·(오르내림 기울기 − 0.17)² + 옆 경사 + 굽이 노이즈): 가파른 곳에서는 굽이치며 오른다"""
    N = hh*ww; idx = np.arange(N).reshape(hh, ww); S, D, C = [], [], []
    for dz, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        za = slice(0, hh-dz); zb = slice(dz, hh)
        xa = slice(max(0, -dx), ww-max(0, dx)); xb = slice(max(0, dx), ww+min(0, dx))
        ln = np.hypot(dz, dx); gr = np.abs(A[zb, xb]-A[za, xa])/ln
        ok = ~(blocked[za, xa] | blocked[zb, xb]) & (np.abs(A[zb, xb]-A[za, xa]) <= 1.0)
        c = ln*(1.0+40.0*np.clip(gr-grade_ok, 0, None)**2+1.5*np.clip(np.maximum(slope[za, xa], slope[zb, xb])-0.55, 0, None)+0.35*(nW[za, xa]+1))
        S += [idx[za, xa][ok], idx[zb, xb][ok]]; D += [idx[zb, xb][ok], idx[za, xa][ok]]; C += [c[ok], c[ok]]
    return coo_matrix((np.concatenate(C), (np.concatenate(S), np.concatenate(D))), shape=(N, N)).tocsr()
def four(pts):
    out = [pts[0]]
    for (x1, z1), (x2, z2) in zip(pts[:-1], pts[1:]):
        if x1 != x2 and z1 != z2: out.append((x2, z1))
        out.append((x2, z2))
    return out
def nd(p): return (p[1]-Z0)*ww+(p[0]-X0)
def leg(G_, p, q, avoid=None):
    dist, pred = dijkstra(G_, indices=nd(p), return_predecessors=True)
    n = nd(q)
    if not np.isfinite(dist[n]):
        fin = np.isfinite(dist).reshape(hh, ww); fz, fx = np.nonzero(fin)
        _, pq = dijkstra(G_, indices=n, return_predecessors=True, limit=60); dq = np.isfinite(_).reshape(hh, ww)
        raise SystemExit(f'경로 없음 {p}->{q}: 출발 성분 {fin.sum()}칸 X{fx.min()+X0}-{fx.max()+X0} Z{fz.min()+Z0}-{fz.max()+Z0}, 도착 60 안 {dq.sum()}칸')
    path = []
    while n != nd(p): path.append(n); n = pred[n]
    path.append(nd(p)); return [(int(i % ww+X0), int(i//ww+Z0)) for i in path[::-1]]
def route(G_, wps):
    pts = []
    for (na, a), (nb, b) in zip(wps[:-1], wps[1:]):
        p = leg(G_, a, b); pts += p if not pts else p[1:]
    return four(pts)
blockedR = FIX | ~(ZONE | ndi.binary_dilation(ZONE, iterations=40)) | sea[BX]
blockedR &= ~ROUTE8[BX]                                                   # 8차 동선 칸(바깥)은 지나갈 수 있게
blockedR = blockedR & ~(RC[BX])
# 고정 칸 중 길·패드 칸은 걸을 수 있다. 칼날 30 안은 피한다
blockedR |= (dice <= 22)
GG = build_graph(np.where(ZONE, G, old.astype(np.float32)), gradG, blockedR)
TRAIL = route(GG, TRAIL_WP)
# 샛길 ①은 산맥길·패드 옆 6칸을 피해 간다(길 옆을 파고들지 않게). 출발점은 패드 북동 모서리 바로 바깥
SIDE1_WP[1] = ('남쪽 어깨', (4795, 1125))
# 출발점: 3차 산맥길 칸 중 남쪽 어깨까지 단차 1로 이어지는 칸(가장 (4753,1184)에 가까운 것)
GA1 = build_graph(np.where(ZONE, G, old.astype(np.float32)), gradG, blockedR)
d1 = dijkstra(GA1, indices=nd(SIDE1_WP[1][1])).reshape(hh, ww)
rz_, rx_ = np.nonzero(RCb & np.isfinite(d1) & (zr >= 900) & (zr <= 1262))
log('샛길1 출발 후보', len(rz_))
j = np.argmin(np.hypot(rx_+X0-4753, rz_+Z0-1184)); S1 = (int(rx_[j]+X0), int(rz_[j]+Z0))
SIDE1_WP[0] = (f'3차 산맥길 칸(Y{int(ROADY[S1[1], S1[0]])})', S1)
SIDE1 = route(GA1, SIDE1_WP)
# 3차 산맥길·패드 위를 지나는 앞부분은 기존 길이므로 잘라 내고, 길을 벗어나는 칸부터 샛길로 한다
M9b = M[9][BX]
last = max(i for i, (x, zc) in enumerate(SIDE1) if M9b[zc-Z0, x-X0] or RCb[zc-Z0, x-X0])
SIDE1 = SIDE1[last:]
SIDE1_WP[0] = (f'3차 산맥길·끝 패드에서 벗어나는 곳', SIDE1[0])
log('등산로', len(TRAIL), '샛길1', len(SIDE1))

# ======================= ② 계단식 턱 =======================
def dist_line(pts):
    m = np.zeros((hh, ww), bool)
    for x, zc in pts: m[zc-Z0, x-X0] = True
    return ndi.distance_transform_edt(~m)
dT = dist_line(TRAIL); dS1 = dist_line(SIDE1)
DELTA = 10.0
nS = vnoise(46, (hh, ww)); nS2 = vnoise(20, (hh, ww)); nOff = vnoise(60, (hh, ww))
Sg = np.clip(((0.75*nS+0.25*nS2)+0.22)/0.22, 0, 1)                         # 끊긴 턱 조각(약 65%)
dfix = ndi.distance_transform_edt(~(FIX | ~ZONE))
dR8 = ndi.distance_transform_edt(~ROUTE8[BX])
tp_fix = np.clip((dfix-4)/5, 0, 1)*(1-PADSE)+np.clip((dfix-2)/2, 0, 1)*PADSE
tp_rd = np.clip((dr-8)/6, 0, 1)*(1-PADSE)+np.clip((dr-4)/2, 0, 1)*PADSE
taper = tp_fix*tp_rd*np.clip((dice-32)/8, 0, 1)*np.clip((dsea[BX]-30)/10, 0, 1)
corr = np.clip((np.minimum(dT, dS1)-4)/2, 0, 1)                             # 새 길 둘레 4칸은 턱 없음
corr8 = np.clip((dR8-3)/2, 0, 1)                                            # 8차 동선 선 둘레 3칸도 길목
# 길이 '바위 턱 사이'를 지나도록 길 양옆 5–16칸에서는 턱을 이어 둔다
flank = (np.minimum(dT, dS1) >= 5) & (np.minimum(dT, dS1) <= 18)
Sg = np.where(flank, np.maximum(Sg, 0.85), Sg)
def terrace(Sg_):
    qcap = np.minimum(0.72+0.08*PADSE, (7.6-gradG)/DELTA)                  # 턱 면 높이(q·Δ + 한 칸 경사) ≤ 8
    q0 = np.clip(1-0.26/np.maximum(gradG, 1e-3), 0, qcap)*np.clip((gradG-0.32)/0.08, 0, 1)
    qf = 0.5*np.clip((gradG-0.20)/0.06, 0, 1)*flank                          # 길 양옆: 완만한 곳도 턱(길이 턱 사이를 지나게)
    Sgp = np.maximum(Sg_, PADSE)                                             # 패드 남동쪽 띠는 턱을 끊지 않는다(끊으면 1.6 경사가 드러남)
    q = ndi.gaussian_filter(np.maximum(q0*Sgp, qf), 1.2)*taper*corr*corr8
    q = np.where(q*DELTA >= 2.6, q, np.minimum(q, 0.12))                    # 턱 면은 3 이상, 아니면 1칸 단차까지
    Fv = (G+3.0*nOff)/DELTA; f = Fv-np.floor(Fv)
    return G-q*DELTA*f, q, np.floor(Fv)
hT, Q, KB = terrace(Sg)
hR = np.where(ZONE, np.round(hT), oldi).astype(np.int32)
log('턱 완료')

# ======================= 지형 다듬기(턱 면 아닌 곳 단차 1) =======================
def face_pairs(q, kb):
    """방향별로 '턱 면' 쌍인지(띠 번호가 다르고 q·Δ ≥ 2.6)"""
    out = {}
    for sh in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        kb2 = np.roll(kb, sh, (0, 1)); q2 = np.roll(q, sh, (0, 1))
        out[sh] = (kb2 != kb) & (np.maximum(q, q2)*DELTA >= 2.6)
    return out
def relax(hR, q, kb, region, fixed_mask, it_max=400):
    """턱 면이 아닌 이웃끼리 단차 ≤1: 높은 칸은 (이웃 최저+1)까지 내리고, 낮은 칸은 (이웃 최고−1)까지 올린다.
    이웃에는 구역 밖 칸도 넣는다(경계에 벽이 생기지 않게). 내림은 아래 제한(LB), 올림은 위 제한(UB) 안에서."""
    FP = face_pairs(q, kb); seaB = sea[BX]
    for it in range(it_max):
        a0 = hR
        mn = np.full(hR.shape, 10**6); mx = np.full(hR.shape, -10**6)
        for sh, fpm in FP.items():
            nb = np.roll(hR, sh, (0, 1)); ok = ~fpm & ~np.roll(seaB, sh, (0, 1))
            mn = np.minimum(mn, np.where(ok, nb, 10**6)); mx = np.maximum(mx, np.where(ok, nb, -10**6))
        hR = np.where(region & (mn+1 < hR), np.maximum(mn+1, LBI), hR)
        mx = np.full(hR.shape, -10**6)
        for sh, fpm in FP.items():
            nb = np.roll(hR, sh, (0, 1)); ok = ~fpm & ~np.roll(seaB, sh, (0, 1))
            mx = np.maximum(mx, np.where(ok, nb, -10**6))
        hR = np.where(region & (mx-1 > hR), np.minimum(mx-1, UBI), hR)
        if (hR == a0).all(): break
    return hR, it
UBI = np.floor(np.where(ZONE, UB, 1e6)).astype(np.int64)
LBI = np.ceil(np.where(ZONE & (LB > -1e8), LB, -1e6)).astype(np.int64)
hR, itr = relax(hR, Q, KB, ZONE, FIX)
OUT['다듬기반복'] = itr

# ======================= 탐험 지형: 전망 턱·동굴 자리·얼음 호수 =======================
FEAT = np.zeros((hh, ww), bool)                    # 탐험 지형 칸(나중 다듬기에서 보호)
def mound_ledge(c, view, r=4.6, rise=3):
    """평탄 턱(지름 약 9–10): 중심 G+rise로 채운 둔덕. 앞(view 방향 ±55°)은 바위 턱 면, 옆·뒤는 1:1.6 이하로 이어진다."""
    lz, lx = L(*c); Lp = int(round(G[lz, lx]))+rise
    vx, vz = view; nv = np.hypot(vx, vz); vx, vz = vx/nv, vz/nv
    rr = 20; sz = slice(lz-rr, lz+rr+1); sx = slice(lx-rr, lx+rr+1)
    dzv, dxv = np.mgrid[-rr:rr+1, -rr:rr+1]
    ang = np.hypot(dxv, dzv)+1e-6; cosv = (dxv*vx+dzv*vz)/ang
    wob = 0.6*np.sin(np.arctan2(dzv, dxv)*3+c[0]*0.1)
    rad = r+wob
    plat = ang <= rad
    front = cosv > 0.57
    cur = hR[sz, sx]
    k = 0.62
    tgt = np.where(plat, Lp, np.where(front, cur, np.maximum(cur, np.floor(Lp-k*(ang-rad)))))
    tgt = np.where(~plat & ~front, np.minimum(tgt, Lp), tgt)
    tgt = np.where(plat, Lp, tgt)
    hR[sz, sx] = np.where(ZONE[sz, sx], tgt, cur).astype(np.int32)
    FEAT[sz, sx] |= plat
    fr = (~plat) & front & (ang <= rad+1.5)
    drop = Lp-hR[sz, sx][fr]
    return dict(중심=[c[0], c[1]], 높이=int(Lp), 지름=round(float(2*r), 1), 앞쪽방향=[round(vx, 2), round(vz, 2)],
                앞면높이_최소최대=[int(drop.min()), int(drop.max())] if fr.any() else None, 평탄칸=int(plat.sum()))
LEDGES = [('남쪽 전망 턱(분지·바람 고원 조망)', LED_S, (0, 1), 3), ('서쪽 전망 턱(툰드라·성채 조망)', LED_W, (-1, 0.15), 1)]
LEDINFO = []
for nm_, c, v, rs in LEDGES:
    LEDINFO.append(dict(이름=nm_, **mound_ledge(c, v, rise=rs)))
LEDGES = [(a, b, c) for a, b, c, _ in LEDGES]
# 얼음 호수: 불규칙 둘레(지름 약 26–34), 바닥 평탄(얼음), 둘레 1칸 높은 눈 둔덕, 바깥은 단차 1로 이어짐
lz, lx = L(*LAKE_C); rr = 30
dzv, dxv = np.mgrid[-rr:rr+1, -rr:rr+1]
th = np.arctan2(dzv, dxv)
rad = 13.5+2.6*np.sin(2*th+0.7)+1.8*np.sin(3*th+2.1)+1.0*np.sin(5*th)
ang = np.hypot(dxv*0.95, dzv*1.12)
LK = ang <= rad
sz = slice(lz-rr, lz+rr+1); sx = slice(lx-rr, lx+rr+1)
ringv = hR[sz, sx][(ang > rad) & (ang <= rad+1.5)]
Llake = int(np.percentile(hR[sz, sx][LK], 30))
cur = hR[sz, sx]
tgt = np.where(LK, Llake, cur)
rim = (ang > rad) & (ang <= rad+2.0)
tgt = np.where(rim, Llake+1, tgt)
# 둘레 바깥: 위쪽(높은 쪽)은 깎아서 단차 1로, 아래쪽은 채워서 단차 1로
for k_ in range(1, 25):
    band = (ang > rad+2.0+k_-1) & (ang <= rad+2.0+k_)
    tgt = np.where(band, np.clip(cur, Llake+1-k_, Llake+1+k_), tgt)
hR[sz, sx] = np.where(ZONE[sz, sx], tgt, cur).astype(np.int32)
LAKEM = np.zeros((hh, ww), bool); LAKEM[sz, sx] = LK & ZONE[sz, sx]
FEAT |= ndi.binary_dilation(LAKEM, iterations=2)
LAKEINFO = dict(중심=list(LAKE_C), 바닥Y=Llake, 칸=int(LAKEM.sum()), 지름_동서=int(np.ptp(np.nonzero(LAKEM)[1])+1), 지름_남북=int(np.ptp(np.nonzero(LAKEM)[0])+1),
                재질='얼음·단단한 얼음(물 없음)', 둘레='눈, 가장자리 단차 1')
# 은신 동굴: 호수 남쪽 사면(호수와 서리 언덕 사이)에 바닥 평탄 홈을 깎고 뒷벽(높이 ≥6)에 입구, 오르막 쪽으로 깊이 9
def cave_site():
    best = None
    for cz_ in range(LAKE_C[1]-70, LAKE_C[1]+90, 2):
        for cx_ in range(LAKE_C[0]-70, LAKE_C[0]+70, 2):
            if np.hypot(cz_-LAKE_C[1], cx_-LAKE_C[0]) < 28: continue
            lz_, lx_ = L(cx_, cz_)
            if not ZONE[lz_-14:lz_+15, lx_-14:lx_+15].all() or FEAT[lz_-14:lz_+15, lx_-14:lx_+15].any(): continue
            if min(dT[lz_, lx_], dS1[lz_, lx_]) < 14: continue
            g_ = gradG[lz_-8:lz_+9, lx_-8:lx_+9].mean()
            if not (0.38 <= g_ <= 0.8): continue
            sc = abs(g_-0.6)+0.003*np.hypot(cz_-LAKE_C[1], cx_-LAKE_C[0])
            if best is None or sc < best[0]: best = (sc, cx_, cz_)
    return best
cs_ = cave_site(); assert cs_, '동굴 자리 없음'
_, ccx, ccz = cs_
lz, lx = L(ccx, ccz)
ux, uz = gxG[lz, lx], gzG[lz, lx]; un = np.hypot(ux, uz); ux, uz = ux/un, uz/un        # 오르막 방향
# 홈(앞마당): 입구 앞 9×7 평탄, 바닥 = 홈 앞끝 지반
YD = 9
Lc = int(hR[int(round(lz-uz*YD)), int(round(lx-ux*YD))])
rr = 22; dzv, dxv = np.mgrid[-rr:rr+1, -rr:rr+1]
along = dxv*ux+dzv*uz; across = -dxv*uz+dzv*ux
sz = slice(lz-rr, lz+rr+1); sx = slice(lx-rr, lx+rr+1)
cur = hR[sz, sx]
yard = (along >= -YD) & (along <= 0.5) & (np.abs(across) <= 4.5)
tgt = np.where(yard, Lc, cur)
# 홈 양옆은 단차 1씩 이어짐(옆벽), 뒤(along>0.5)는 뒷벽 = 높은 지반(아래에서 Lc+6 이상으로 올림)
side = (along >= -YD) & (along <= 0.5) & (np.abs(across) > 4.5) & (np.abs(across) <= 14)
tgt = np.where(side, np.clip(cur, Lc-np.floor(np.abs(across)-4.5), Lc+np.floor(np.abs(across)-4.5)).astype(np.int32), tgt)
front = (along < -YD) & (along >= -YD-10) & (np.abs(across) <= 14)
tgt = np.where(front, np.clip(cur, Lc-np.ceil(-YD-along), Lc+np.ceil(-YD-along)).astype(np.int32), tgt)
# 뒷벽과 동굴 위: Lc+6 이상(천장 두께 ≥2), 바깥으로 단차 1씩 내려가 지형과 만남
back = (along > 0.5) & (along <= 12.5) & (np.abs(across) <= 3.5)
backd = np.maximum(along-12.5, 0)+np.maximum(np.abs(across)-3.5, 0)
roofm = (along > 0.5) & (along <= 24) & (np.abs(across) <= 14) & ~yard & ~side
tgt = np.where(roofm, np.maximum(tgt, np.floor(Lc+6-np.where(back, 0, backd))).astype(np.int32), tgt)
hR[sz, sx] = np.where(ZONE[sz, sx], tgt, cur).astype(np.int32)
FEAT[sz, sx] |= yard | back
# 동굴 칸: 입구(along 0.5)부터 깊이 9, 폭 3, 바닥 Lc(걷는 면 Lc), 공기 Lc+1..Lc+3
CAVE = []; roof_min = 999
for a_ in np.arange(1.0, 10.0, 0.5):
    for c_ in (-1.0, 0.0, 1.0):
        cx2 = int(round(lx+ux*a_-uz*c_)); cz2 = int(round(lz+uz*a_+ux*c_))
        CAVE.append((cx2+X0, cz2+Z0))                                      # 월드 좌표
CAVE = sorted(set(CAVE))
roof = [int(hR[c[1]-Z0, c[0]-X0])-(Lc+3) for c in CAVE]
CAVEINFO = dict(입구=[int(round(ccx+ux*0.5)), int(round(ccz+uz*0.5))], 앞마당중심=[ccx, ccz], 바닥Y=Lc, 공기Y=[Lc+1, Lc+3], 머리공간=3, 깊이=9, 폭=3,
                방향_오르막=[round(float(ux), 2), round(float(uz), 2)], 천장두께_최소=int(min(roof)), 칸수=len(CAVE),
                뒷벽높이=int(hR[int(round(lz+uz*1.5)), int(round(lx+ux*1.5))]-Lc))
log('동굴', CAVEINFO)
SIDE2_WP[1] = ('은신 동굴 앞마당', (int(round(ccx-ux*3)), int(round(ccz-uz*3))))
# 호수 가: 호수 둘레에서 동굴 쪽으로 가장 가까운 눈 둔덕 칸
lzs, lxs = np.nonzero(ndi.binary_dilation(LAKEM, iterations=3) & ~ndi.binary_dilation(LAKEM, iterations=2))
j = np.argmin((lzs+Z0-ccz)**2+(lxs+X0-ccx)**2); SIDE2_WP[2] = ('얼음 호수 남쪽 가', (int(lxs[j]+X0), int(lzs[j]+Z0)))

# ======================= 다시 다듬기 =======================
# 전망 턱·동굴 둘레는 일부러 만든 턱 면이 있으므로 다듬기에서 뺀다
MANUAL = np.zeros((hh, ww), bool)
for _, c, _v in LEDGES:
    lz_, lx_ = L(*c); MANUAL[lz_-13:lz_+14, lx_-13:lx_+14] = True
MANUAL[lz-rr:lz+rr+1, lx-rr:lx+rr+1] |= (yard | back | roofm | side | front)
MANUAL |= FEAT
hR, itr2 = relax(hR, Q, KB, ZONE & ~MANUAL, FIX | FEAT)
# 탐험 지형 둘레도 단차 맞춤(전망 턱 앞면·동굴 뒷벽은 의도한 턱 면)
LEDFACE = np.zeros((hh, ww), bool)
for (_, c, v), info in zip(LEDGES, LEDINFO):
    lz_, lx_ = L(*c); m = np.zeros((hh, ww), bool); m[lz_-8:lz_+9, lx_-8:lx_+9] = True
    LEDFACE |= m & ~FEAT
CAVEWALL = np.zeros((hh, ww), bool)
for a_ in np.arange(0.5, 14, 0.5):
    for c_ in np.arange(-6, 6.5, 0.5):
        CAVEWALL[int(round(lz+uz*a_-ux*0+(-ux)*0+ux*c_*0+uz*0)), int(round(lx+ux*a_))] = False
# 뒷벽: 입구 쪽 앞마당 뒤 1–3칸 띠
for a_ in np.arange(0.5, 3.5, 0.5):
    for c_ in np.arange(-5, 5.5, 0.5):
        CAVEWALL[int(round(lz+uz*a_+ux*c_)), int(round(lx+ux*a_-uz*c_))] = True

# ======================= 등산로·샛길 노면 =======================
# 샛길 ②: 턱을 만든 뒤 지형(hR) 위 단차 1 경로
blocked2 = blockedR | (dT <= 14) | (dS1 <= 14) | LAKEM
def build_graph_h(A, blocked):
    N = hh*ww; idx = np.arange(N).reshape(hh, ww); S, D, C = [], [], []
    for sa, sb in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
        dd_ = np.abs(A[sb]-A[sa]); ok = ~(blocked[sa] | blocked[sb]) & (dd_ <= 1)
        c = 1.0+0.6*dd_[ok]+4.0*np.clip((np.maximum(gradG[sa], gradG[sb])[ok]-0.3)/0.3, 0, 2)
        S += [idx[sa][ok], idx[sb][ok]]; D += [idx[sb][ok], idx[sa][ok]]; C += [c, c]
    return coo_matrix((np.concatenate(C), (np.concatenate(S), np.concatenate(D))), shape=(N, N)).tocsr()
# 서리 언덕 둘레는 등산로 14칸 금지에서 뺀다(출발점)
bl2 = blocked2.copy()
okc = ~bl2 & ZONE & (np.minimum(dT, dS1) > 16)
lz_, lx_ = L(*SIDE2_WP[0][1]); cz_l, cx_l = np.nonzero(okc)
j = np.argmin((cz_l-lz_)**2+(cx_l-lx_)**2); SIDE2_WP[0] = ('서리 언덕 북동 어깨', (int(cx_l[j]+X0), int(cz_l[j]+Z0)))
SIDE2 = route(build_graph(hR.astype(np.float32), gradG, bl2), SIDE2_WP)
dS2 = dist_line(SIDE2)
# 노면: 길 중심선 높이를 따라 매끈하게(앞뒤 단차 ≤1), 폭 5(반지름 2.2) 칸은 가장 가까운 중심선 높이
def pave(pts, hR, width_r=2.2, ends_free=()):
    ys = np.array([hR[zc-Z0, x-X0] for x, zc in pts], np.float64)
    inz = np.array([ZONE[zc-Z0, x-X0] for x, zc in pts])
    ub_ = np.array([UBI[zc-Z0, x-X0] for x, zc in pts], np.float64)
    ysm = ndi.uniform_filter1d(ys, 9, mode='nearest')
    yi = np.where(inz, np.minimum(np.round(ysm), ub_), ys).astype(np.int64)
    for _ in range(5000):                                  # 앞뒤 단차 ≤1: 구역 밖 칸은 고정, 구역 안 칸만 내려서 맞춘다
        a0 = yi.copy()
        nbmin = np.minimum(np.r_[yi[1:], 10**6], np.r_[10**6, yi[:-1]])
        yi = np.where(inz, np.minimum(yi, nbmin+1), yi)
        if (yi == a0).all(): break
    for _ in range(5000):                                  # 구역 밖(고정) 칸이 더 높으면 안쪽을 올려서 맞춘다
        a0 = yi.copy()
        nbmax = np.maximum(np.r_[yi[1:], -10**6], np.r_[-10**6, yi[:-1]])
        yi = np.where(inz, np.maximum(yi, nbmax-1), yi)
        if (yi == a0).all(): break
    assert np.abs(np.diff(yi)).max() <= 1 or not inz.all(), '노면 단차'
    m = np.zeros((hh, ww), bool); idxl = -np.ones((hh, ww), np.int64)
    for k, (x, zc) in enumerate(pts): m[zc-Z0, x-X0] = True; idxl[zc-Z0, x-X0] = k
    dl, (jz, jx) = ndi.distance_transform_edt(~m, return_indices=True)
    road = (dl <= width_r) & ZONE
    near_y = yi[idxl[jz, jx]]
    hR = np.where(road, near_y, hR)
    # 노면 가장자리 바깥 1–6칸: 노면 높이에서 단차 1씩(1:1 이하)으로 지형에 잇는다
    for k_ in range(1, 5):
        band = (dl > width_r+k_-1) & (dl <= width_r+k_) & ZONE & ~FEAT
        hR = np.where(band, np.minimum(np.clip(hR, near_y-k_, near_y+k_), np.maximum(UBI, hR)), hR)
    return hR, road, yi
hR, ROAD_T, yT = pave(TRAIL, hR)
hR, ROAD_1, y1 = pave(SIDE1, hR)
hR, ROAD_2, y2 = pave(SIDE2, hR)
PATHM = ROAD_T | ROAD_1 | ROAD_2
# 노면 안 단차 1(노면 칸끼리만, 내림 방향으로 맞춤)
for it in range(400):                                       # 노면 칸끼리 단차 ≤1: 내림만(상한을 넘지 않게)
    a0 = hR
    p = np.pad(np.where(PATHM, hR, 10**6), 1, constant_values=10**6)
    nb = np.minimum.reduce([p[1:-1, :-2], p[1:-1, 2:], p[:-2, 1:-1], p[2:, 1:-1]])
    hR = np.where(PATHM & (nb+1 < hR), nb+1, hR)
    if (hR == a0).all(): break
# 노면 옆 띠 다시 맞춤
for pts_, rm_ in ((TRAIL, ROAD_T), (SIDE1, ROAD_1), (SIDE2, ROAD_2)):
    m_ = np.zeros((hh, ww), bool)
    for x, zc in pts_: m_[zc-Z0, x-X0] = True
    dl_, (jz_, jx_) = ndi.distance_transform_edt(~rm_, return_indices=True)
    ny_ = hR[jz_, jx_]
    for k_ in range(1, 5):
        band = (dl_ > k_-1) & (dl_ <= k_) & ZONE & ~FEAT & ~PATHM
        hR = np.where(band, np.minimum(np.clip(hR, ny_-k_, ny_+k_), np.maximum(UBI, hR)), hR)
FEAT2 = MANUAL | PATHM
hR, itr3 = relax(hR, Q, KB, ZONE & ~FEAT2, FIX | FEAT2)
OUT['다듬기반복'] = [itr, itr2, itr3]

# ======================= 함정 골·못 나오는 칸 =======================
def escape(a, exits, climb=1):
    hh_, ww_ = a.shape; N = hh_*ww_; idx = np.arange(N).reshape(hh_, ww_); src, dst = [], []
    for sa, sb in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
        for p, q in ((sa, sb), (sb, sa)):
            ok = (a[q]-a[p]) <= climb; src.append(idx[q][ok]); dst.append(idx[p][ok])
    ex = np.zeros((hh_, ww_), bool); ex[0, :] = ex[-1, :] = ex[:, 0] = ex[:, -1] = True; ex |= exits
    src.append(np.full(int(ex.sum()), N)); dst.append(idx[ex])
    G_ = coo_matrix((np.ones(sum(len(v) for v in src), np.int8), (np.concatenate(src), np.concatenate(dst))), shape=(N+1, N+1)).tocsr()
    r = np.zeros(N+1, bool); r[breadth_first_order(G_, N, directed=True, return_predecessors=False)] = True
    return r[:N].reshape(hh_, ww_)
fp = np.hypot(*np.mgrid[-4:5, -4:5]) <= 4.0
FIN = []
for rd in range(12):
    if rd in (2, 5, 8): hR, _ = relax(hR, Q, KB, ZONE & ~FEAT2, FIX | FEAT2)
    c = ndi.grey_closing(hR, footprint=fp)
    tm = (c-hR > 6) & ZONE & (hR != oldi) & ~(FEAT | PATHM) & ~(ndi.grey_closing(oldi, footprint=fp)-oldi > 6)
    hR = np.where(tm, c-5, hR)
    ok = escape(hR, sea[BX])
    bad = ~ok & ZONE & (hR != oldi)
    nb_ = int(bad.sum())
    if nb_:
        V = np.where(ok, hR, -10**6).astype(np.int32); reg = ndi.binary_dilation(bad, iterations=8) & ZONE & ~PATHM
        for _ in range(80):
            p = np.pad(V, 1, constant_values=-10**6)
            m = np.maximum.reduce([p[1:-1, :-2], p[1:-1, 2:], p[:-2, 1:-1], p[2:, 1:-1]])-1
            nv = np.where(reg & ~ok, np.maximum(V, m), V)
            if (nv == V).all(): break
            V = nv
        hR = np.where(reg & ~ok & (V > hR), V, hR)
    FIN.append(dict(회=rd+1, 함정골=int(tm.sum()), 못나오는칸=nb_))
    if not tm.any() and nb_ == 0 and rd >= 8: break
OUT['마무리'] = FIN
# 강연결(오르기1·내리기3): 구역 바뀐 칸 중 큰 성분 밖 칸 → 그 둘레 턱을 없애고(q=0) 다시
def strong_lab(a):
    N = hh*ww; idx = np.arange(N).reshape(hh, ww); S_, D_ = [], []
    for sa, sb in (((slice(None), slice(0, -1)), (slice(None), slice(1, None))), ((slice(0, -1), slice(None)), (slice(1, None), slice(None)))):
        for p, q in ((sa, sb), (sb, sa)):
            dd_ = a[q]-a[p]; ok = (dd_ <= 1) & (dd_ >= -3) & ~sea[BX][p] & ~sea[BX][q]
            S_.append(idx[p][ok]); D_.append(idx[q][ok])
    _, lab = connected_components(coo_matrix((np.ones(sum(len(v) for v in S_), np.int8), (np.concatenate(S_), np.concatenate(D_))), shape=(N, N)), directed=True, connection='strong')
    return lab.reshape(hh, ww)
CONNLOG = []
for rd in range(6):
    lab = strong_lab(hR); big = lab[L(4957, 1036)]
    off_ = ZONE & (hR != oldi) & (lab != big)
    CONNLOG.append(int(off_.sum()))
    if off_.sum() <= 0.002*ZONE.sum(): break
    # 섬처럼 갇힌 턱 칸: 그 둘레의 턱 면을 낮춰(다듬기 대상에서 턱 쌍 해제) 단차 1로 잇는다
    kill = ndi.binary_dilation(off_, iterations=6) & ZONE & ~FEAT2
    Q = np.where(kill, 0, Q)
    hR, _ = relax(hR, Q, KB, ZONE & ~FEAT2, FIX | FEAT2)
OUT['강연결_큰성분밖칸(회차별)'] = CONNLOG
# 마지막 함정 골 정리(턱 면 모서리의 작은 주머니): 노면·동굴 앞마당 밖 칸만 올림
YARDB = np.zeros((hh, ww), bool); YARDB[lz-rr:lz+rr+1, lx-rr:lx+rr+1] = yard | back | side
for _ in range(4):
    c = ndi.grey_closing(hR, footprint=fp)
    tm = (c-hR > 6) & ZONE & ~PATHM & ~YARDB & ~A7['canyon'][BX]
    if not tm.any(): break
    hR = np.where(tm, c-6, hR)
hR = np.where(ZONE, hR, oldi)
log('다듬기·연결 끝')

# ======================= 반영 =======================
h9 = h8.copy(); h9[BX] = hR
# ---- NE 어깨: 8차 어깨를 넓혀(경사로 24칸) 다시 조화 보간 ----
NB = (slice(1400, 1640), slice(5190, 5380))
dRm = ndi.distance_transform_edt(~RAMP[NB])
FIXNE = (pres | sea | COAST7 | SOUTH7)[NB]
U = (dRm <= 36) & ~FIXNE & land[NB]
bnd = np.where(pres[NB], np.minimum(g0[NB], 138), h8[NB]).astype(np.float64)
def laplace_fill(unk, val):
    hh_, ww_ = unk.shape; idx = -np.ones((hh_, ww_), np.int64); n = int(unk.sum()); idx[unk] = np.arange(n)
    rows, cols, dat = [], [], []; b = np.zeros(n)
    zz_, xx_ = np.nonzero(unk); deg = np.zeros(n)
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        z2, x2 = zz_+dz, xx_+dx; ok = (z2 >= 0) & (z2 < hh_) & (x2 >= 0) & (x2 < ww_)
        i = idx[zz_[ok], xx_[ok]]; j = idx[z2[ok], x2[ok]]; inn = j >= 0
        rows += [i[inn]]; cols += [j[inn]]; dat += [np.full(inn.sum(), -1.0)]
        b[i[~inn]] += val[z2[ok][~inn], x2[ok][~inn]]; deg[idx[zz_[ok], xx_[ok]]] += 1
    rows.append(np.arange(n)); cols.append(np.arange(n)); dat.append(deg)
    A = csr_matrix((np.concatenate(dat), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
    out = val.copy(); out[unk] = spsolve(A, b); return out
fillN = laplace_fill(U, bnd)
hN = np.round(fillN).astype(np.int32)
sl = np.where(U, hN, h9[NB])
for _ in range(8):
    c_ = ndi.grey_closing(sl, footprint=fp); tm_ = (c_-sl > 6) & U
    if not tm_.any(): break
    sl = np.where(tm_, c_-5, sl)
h9[NB] = sl
NE9 = np.zeros_like(pres); NE9[NB] = U & (sl != h8[NB])

# ======================= 수치 =======================
NEW = h9 != h8
RANGE9 = np.zeros_like(pres); RANGE9[BX] = ZONE & (hR != oldi)
ZONEG = np.zeros_like(pres); ZONEG[BX] = ZONE
chg9 = (h9 != g0) & land
OUT['범위_바뀐칸'] = dict(산계_8차대비=int(RANGE9.sum()), NE어깨_8차대비=int(NE9.sum()), 올림=int((h9 > h8).sum()), 깎음=int((h9 < h8).sum()),
                     올림최대=int((h9-h8).max()), 깎음최대=int((h8-h9).max()))
OUT['보존마스크_8차대비'] = {names[i]: int((NEW & M[i]).sum()) for i in range(len(names))}
OUT['보존마스크_이름없음'] = int((NEW & EXTRA).sum())
m10x = M[10] & (h9 != g0)
OUT['보존마스크_예외(원지반 대비)'] = dict(m8=int((M[8] & (h9 != g0)).sum()), m10=int(m10x.sum()),
                                  m10_칼날얼음까지_최소거리=float(ndi.distance_transform_edt(~ICE)[m10x].min()) if m10x.any() else None)
OUT['바다_변경'] = int((NEW & sea).sum()); OUT['허용리전밖_변경'] = int((NEW & (ZZ >= 2048)).sum())
ch = chg9 & ~(pres & ~M[8] & ~M[10])
i = np.argmax(np.where(ch, h9, -1)); OUT['변경범위_최고'] = dict(X=int(i % W), Z=int(i//W), Y=int(h9.flat[i]))
# 턱 면
QG = np.zeros(g0.shape, np.float32); QG[BX] = np.where(ZONE, Q, 0); KBG = np.zeros(g0.shape, np.float32); KBG[BX] = KB
dh4 = np.zeros_like(h9)
for sh in ((1, 0), (-1, 0), (0, 1), (0, -1)): dh4 = np.maximum(dh4, h9-np.roll(h9, sh, (0, 1)))
LEDGEFACE = (dh4 >= 3) & ZONEG & ~ndi.binary_dilation(FIXG, iterations=2)          # 높은 쪽 칸(오름면)
OUT['턱면칸(단차3이상 높은쪽)'] = int(LEDGEFACE.sum())
lab_f, nf = ndi.label(LEDGEFACE, structure=np.ones((3, 3)))
segs = []
for k in range(1, nf+1):
    zz_, xx_ = np.nonzero(lab_f == k)
    if len(zz_) < 4: continue
    ext = int(np.hypot(np.ptp(zz_), np.ptp(xx_)))+1
    segs.append([int(xx_.mean()), int(zz_.mean()), len(zz_), ext, int(dh4[zz_, xx_].max())])
segl = np.array([s[3] for s in segs]) if segs else np.zeros(1)
OUT['턱면조각'] = dict(조각수=len(segs), 길이_p10_중앙_p90=np.percentile(segl, [10, 50, 90]).tolist(), 길이최대=int(segl.max()),
                   높이최대=int(max(s[4] for s in segs)) if segs else 0, 높이8초과칸=int(((dh4 > 8) & LEDGEFACE).sum()))
dh8 = np.max([h8-np.roll(h8, sh, (0, 1)) for sh in ((1, 0), (-1, 0), (0, 1), (0, -1))], 0)
t8b = (dh4 > 8) & LEDGEFACE
OUT['턱면조각']['높이8초과_8차에도8초과(옛 단)'] = int((t8b & (dh8 > 8)).sum()); OUT['턱면조각']['높이8초과_새로'] = int((t8b & (dh8 <= 8)).sum())
lb8, n8 = ndi.label(ndi.binary_dilation(t8b & (dh8 <= 8), iterations=2))
OUT['턱면조각']['새8초과_무리'] = sorted([[int(XX[lb8 == k].mean()), int(ZZ[lb8 == k].mean()), int((t8b & (lb8 == k)).sum()), int(dh4[lb8 == k].max())] for k in range(1, n8+1)], key=lambda t: -t[2])[:10]
# 경사
def slope8(h):
    hf = ndi.uniform_filter(h.astype(float), 3)
    gx = (np.roll(hf, -4, 1)-np.roll(hf, 4, 1))/8; gz = (np.roll(hf, -4, 0)-np.roll(hf, 4, 0))/8
    return np.hypot(gx, gz)
s9 = slope8(h9); s8 = slope8(h8)
presx = pres & ~M[8] & ~M[10]
nearfix = ndi.binary_dilation(presx | sea, iterations=5)
FACEBAND = ndi.binary_dilation(LEDGEFACE | (dh4 >= 3) & ZONEG, iterations=5)                  # 일부러 둔 바위 턱 면 둘레 5칸
CBAND = ndi.binary_dilation(A7['face_c'] | A7['talus'] | A7['face_s'], iterations=5) | (dsea <= 30)   # 해안 절벽 띠(바다 30칸 안 포함)
MEAS = (RA8 | A8['ne_shoulder'] | NE9) & ~nearfix                                   # 8차와 같은 범위(산계 구역 + NE 어깨)
def one(s, mm):
    v = s[mm]; n_ = max(len(v), 1)
    return {'칸': int(len(v)), '1:4보다 완만(%)': round(float((v <= .25).sum()/n_*100), 1), '1:4–1:2(%)': round(float(((v > .25) & (v <= .5)).sum()/n_*100), 1),
            '1:2–1:1.2(%)': round(float(((v > .5) & (v <= 1/1.2)).sum()/n_*100), 1), '1:2보다 가파름(칸)': int((v > .5).sum()), '1:1.2보다 가파름(칸)': int((v > 1/1.2).sum())}
OUT['경사_8블록'] = {'8차(산계+NE, 마스크 5칸 밖)': one(s8, (RA8 | A8['ne_shoulder']) & ~nearfix),
                   '9차(같은 범위+9차 구역)': one(s9, MEAS),
                   '9차, 턱 면 5칸·해안 띠 제외': one(s9, MEAS & ~FACEBAND & ~CBAND),
                   '8차, 해안 띠 제외(같은 칸)': one(s8, MEAS & ~FACEBAND & ~CBAND),
                   'NE 어깨 8차': one(s8, (A8['ne_shoulder'] | NE9) & ~nearfix), 'NE 어깨 9차': one(s9, (A8['ne_shoulder'] | NE9) & ~nearfix)}
stx = (s9 > 1/1.2) & MEAS & ~FACEBAND & ~CBAND
lb_, nb2 = ndi.label(ndi.binary_dilation(stx, iterations=3))
OUT['1:1.2초과_남은무리'] = sorted([[int(XX[lb_ == k].mean()), int(ZZ[lb_ == k].mean()), int((stx & (lb_ == k)).sum())] for k in range(1, nb2+1)], key=lambda t: -t[2])[:15]
STX = stx
# 턱 위 국소 경사(3칸, 턱 면 쌍 제외): 걷는 사면
hf = ndi.uniform_filter(h9.astype(float), 3); gzl, gxl = np.gradient(hf); sl3 = np.hypot(gzl, gxl)
mloc = MEAS & ~ndi.binary_dilation(dh4 >= 2, iterations=2) & ~CBAND
OUT['걷는사면_국소경사(3칸, 단차2이상 2칸 밖)'] = one(sl3, mloc)
OUT['8차_같은방식_국소경사'] = one(np.hypot(*np.gradient(ndi.uniform_filter(h8.astype(float), 3))), (RA8 | A8['ne_shoulder']) & ~nearfix & ~ndi.binary_dilation(
    np.max([h8-np.roll(h8, sh, (0, 1)) for sh in ((1, 0), (-1, 0), (0, 1), (0, -1))], 0) >= 2, iterations=2) & ~CBAND)
# 칼날
dIg = ndi.distance_transform_edt(~ICE)
OUT['칼날'] = dict(얼음30안_올림최대=int((h9-h8)[dIg <= 30].max()), 얼음30안_낮춘칸=int(((h9 < h8) & (dIg <= 30)).sum()), 얼음12안_바뀐칸=int((NEW & (dIg <= 12)).sum()))
# 얼음 열마다: 그 열에서 20칸 안 지반 올림 최대
izs, ixs = np.nonzero(ICE); vis = []
for zc, x in zip(izs[::7], ixs[::7]):
    d_ = (h9-h8)[zc-20:zc+21, x-20:x+21]; vis.append(int(d_.max()))
OUT['칼날_보이는높이감소(얼음 열 표본, 20칸 안 지반 올림 최대)'] = dict(표본=len(vis), 최대=int(max(vis)), 중앙=float(np.median(vis)), 분포={str(k): int((np.array(vis) == k).sum()) for k in sorted(set(vis))})
def box_low(h):
    b = h[1150:1500, 4850:5300]; return round(float((b <= 100).mean()*100), 1)
OUT['분지_Y100이하(%)'] = {'8차': box_low(h8), '9차': box_low(h9)}
# 길·패드 옆칸
nbr = ndi.binary_dilation(RC, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)) & ~RC & land & ~M[12]
dmax = 0; bad_r = 0
for sh in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    ry_ = np.roll(np.where(RC, ROADY, -999), sh, (0, 1)); mm = nbr & (ry_ > -999) & NEW
    dv = np.abs(h9-ry_)[mm]
    if len(dv): dmax = max(dmax, int(dv.max())); bad_r += int((dv > 1).sum())
OUT['산맥길_옆칸(바뀐칸)'] = dict(길칸_바뀜=int((NEW & RC).sum()), 단차최대=dmax, 단차2이상=bad_r)
TRAPM = (ndi.grey_closing(h9, footprint=fp)-h9 > 6) & NEW
CAVEZ = np.zeros_like(pres); CAVEZ[BX.__getitem__(0).start+lz-rr:BX[0].start+lz+rr+1, BX[1].start+lx-rr:BX[1].start+lx+rr+1] = (yard | back | side)
OUT['함정골'] = int((TRAPM & ~CAVEZ).sum()); OUT['함정골_동굴앞마당(의도한 홈)'] = int((TRAPM & CAVEZ).sum())
OUT['함정골_위치'] = [[int(x), int(zc)] for zc, x in zip(*np.nonzero(TRAPM & ~CAVEZ))][:12]
ok = escape(h9[BX], sea[BX]); OUT['못나오는칸'] = int((~ok & ZONE & (hR != oldi)).sum())
# 탐험 노면 단차
def path_steps(pts, h):
    ys = np.array([h[zc, x] for x, zc in pts]); st = np.abs(np.diff(ys))
    return dict(길이=len(pts), 최대단차=int(st.max()), 단차분포={str(k): int((st == k).sum()) for k in range(int(st.max())+1)}, 최저Y=int(ys.min()), 최고Y=int(ys.max()))
def turns(pts, win=25):
    p = np.array(pts, float); n = len(p)
    hd = [np.arctan2(p[min(i+win, n-1), 1]-p[i, 1], p[min(i+win, n-1), 0]-p[i, 0]) for i in range(0, n-win, win)]
    big = 0
    for a, b in zip(hd[:-1], hd[1:]):
        dd_ = abs((b-a+np.pi) % (2*np.pi)-np.pi)
        big += int(dd_ > np.radians(60))
    return big
def surface_steps(m, h):
    a0 = np.abs(np.diff(h, axis=0))[(m[:-1] & m[1:])]; a1 = np.abs(np.diff(h, axis=1))[(m[:, :-1] & m[:, 1:])]
    return int(max(a0.max(initial=0), a1.max(initial=0)))
PM = np.zeros_like(pres); PM[BX] = PATHM
def between_ledges(pts):
    """길 양옆(4–12칸)에 모두 턱 면(단차 ≥3)이 있는 구간 수(10칸 이상 이어진 것)"""
    hit = []
    for i in range(1, len(pts)-1):
        x, zc = pts[i]; xa, za = pts[i-1]; xb, zb = pts[i+1]
        tx, tz = xb-xa, zb-za; tn = np.hypot(tx, tz) or 1; nx, nz = -tz/tn, tx/tn
        l_ = r_ = False
        for k in range(4, 17):
            for s_, flag in ((1, 'r'), (-1, 'l')):
                xx_, zz_ = int(round(x+nx*k*s_)), int(round(zc+nz*k*s_))
                if dh4[zz_, xx_] >= 3 or (dh4[zz_+1, xx_] >= 3) or dh4[zz_, xx_+1] >= 3:
                    if flag == 'r': r_ = True
                    else: l_ = True
        hit.append(l_ and r_)
    hit = np.array(hit); lab_, n_ = ndi.label(hit)
    return [[list(pts[int(np.nonzero(lab_ == k)[0].mean())+1]), int((lab_ == k).sum())] for k in range(1, n_+1) if (lab_ == k).sum() >= 10]
EXP = dict(설명='03-1A 9차 탐험 요소(설계 높이장 좌표). 등산로·샛길 좌표는 [X,Z,Y].',
           주등산로=dict(이름='주 등산로: 서쪽 분지 북쪽 끝(탐험로 1) → 남쪽 골짜기 → 남동 사면 턱 → 동쪽 지릉 고개 → 동릉 봉 남쪽 어깨 → 삼거리 → 남쪽 전망 턱(마루 아래)',
                       경유=[dict(이름=n, X=p[0], Z=p[1]) for n, p in TRAIL_WP], 폭=5, 노면='흙길(dirt_path), 가장자리 1칸 눈·자갈',
                       **path_steps(TRAIL, h9), 큰방향전환=turns(TRAIL), 바위턱사이구간=between_ledges(TRAIL), 좌표=[[x, zc, int(h9[zc, x])] for x, zc in TRAIL]),
           샛길1=dict(이름='샛길 ①: 3차 끝 패드 북쪽 → 남쪽 어깨 → 삼거리(주 등산로 합류)', 경유=[dict(이름=n, X=p[0], Z=p[1]) for n, p in SIDE1_WP], 폭=5,
                    **path_steps(SIDE1, h9), 좌표=[[x, zc, int(h9[zc, x])] for x, zc in SIDE1]),
           샛길2=dict(이름='샛길 ②: 서리 언덕 → 은신 동굴 앞마당 → 얼음 호수 남쪽 가', 경유=[dict(이름=n, X=p[0], Z=p[1]) for n, p in SIDE2_WP], 폭=5,
                    **path_steps(SIDE2, h9), 좌표=[[x, zc, int(h9[zc, x])] for x, zc in SIDE2]),
           노면안_인접단차최대=surface_steps(PM, h9),
           전망턱=LEDINFO, 은신동굴=dict(**CAVEINFO, 칸=[[int(x), int(zc)] for x, zc in CAVE], 비고='보물·스포너·구조물 없음(자리만)'),
           얼음호수=LAKEINFO)
# 삼거리: 샛길 ①과 등산로가 만나는 곳
jx, jz = SIDE1_WP[-1][1]
EXP['삼거리'] = dict(X=jx, Z=jz, Y=int(h9[jz, jx]))
# 돌무더기: 삼거리 옆, 남쪽 전망 턱 가장자리(노면 밖)
def cairn_near(x, zc, avoid):
    for r_ in range(3, 9):
        for ang_ in np.linspace(0, 2*np.pi, 24, endpoint=False):
            cx_, cz_ = int(round(x+r_*np.cos(ang_))), int(round(zc+r_*np.sin(ang_)))
            if not PM[cz_, cx_] and not avoid[cz_, cx_] and ZONEG[cz_, cx_]:
                return [cx_, cz_, int(h9[cz_, cx_])]
    return None
LEDP = np.zeros_like(pres); LEDP[BX] = FEAT & ~LAKEM
CAIRNS = [dict(이름='삼거리 돌무더기', 자리=cairn_near(jx, jz, LEDGEFACE), 단=3)]
lsx, lsz = LED_S
cs2 = None
for r_ in (4, 3, 5):
    for ang_ in np.linspace(0, 2*np.pi, 16, endpoint=False):
        cx_, cz_ = int(round(lsx+r_*np.cos(ang_))), int(round(lsz+r_*np.sin(ang_)))
        if LEDP[cz_, cx_] and not PM[cz_, cx_] and np.cos(ang_)*0+np.sin(ang_) < 0.3: cs2 = [cx_, cz_, int(h9[cz_, cx_])]; break
    if cs2: break
CAIRNS.append(dict(이름='남쪽 전망 턱 돌무더기', 자리=cs2, 단=2))
EXP['돌무더기'] = CAIRNS
# 빙벽: 북쪽을 보는 턱 면(높은 쪽이 남쪽) 조각 중 높이 ≥4·길이 ≥10, 길·턱 지형에서 떨어진 곳, 최대 4곳
IW = []; ICEWALL = np.zeros_like(pres)
northface = np.zeros_like(pres)
northface |= (h9-np.roll(h9, -1, 0) >= 3)                                    # (z)가 (z−1, 북쪽 칸)보다 3 이상 높음 → 북쪽을 보는 면
cand = northface & LEDGEFACE & ~ndi.binary_dilation(PM, iterations=6) & (dh4 <= 8) & (h9 >= 160) & ~ndi.binary_dilation(FIXG | ~ZONEG, iterations=4) & ~LEDP
lab_i, ni = ndi.label(ndi.binary_dilation(cand, iterations=1) & cand | cand, structure=np.ones((3, 3)))
cl_i = []
for k in range(1, ni+1):
    zz_, xx_ = np.nonzero(lab_i == k)
    if len(zz_) < 10: continue
    cl_i.append((len(zz_), int(xx_.mean()), int(zz_.mean()), k))
cl_i.sort(reverse=True)
picked = []
for n_, x, zc, k in cl_i:
    if any(np.hypot(x-p[0], zc-p[1]) < 120 for p in picked): continue
    picked.append((x, zc)); m = lab_i == k; ICEWALL |= m
    IW.append(dict(중심=[x, zc], 칸=int(n_), 면높이최대=int(dh4[m].max()), 높이Y=[int(h9[m].min()), int(h9[m].max())]))
    if len(IW) >= 4: break
EXP['빙벽'] = IW
EXP['보존·제약'] = dict(다리·고원연결='만들지 않음', 물='넣지 않음(얼음 블록만)')
(ED/'03-1A_탐험_9차.json').write_text(json.dumps(EXP, ensure_ascii=False, indent=1, default=int), encoding='utf8')
OUT['탐험요약'] = {k: ({kk: vv for kk, vv in v.items() if kk not in ('좌표', '칸')} if isinstance(v, dict) else v) for k, v in EXP.items()}
KEYP = ['마무리', '강연결_큰성분밖칸(회차별)', '보존마스크_8차대비', '변경범위_최고', '턱면조각', '경사_8블록', '1:1.2초과_남은무리', '칼날', '칼날_보이는높이감소(얼음 열 표본, 20칸 안 지반 올림 최대)',
        '분지_Y100이하(%)', '산맥길_옆칸(바뀐칸)', '함정골', '함정골_동굴앞마당(의도한 홈)', '함정골_위치', '못나오는칸']
print(json.dumps({k: OUT[k] for k in KEYP}, ensure_ascii=False, default=int))
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk in ('길이', '최대단차', '최저Y', '최고Y', '큰방향전환', '바위턱사이구간', '앞면높이_최소최대', '높이', '천장두께_최소', '뒷벽높이', '바닥Y', '칸')} if isinstance(v, dict) else v
                  for k, v in OUT['탐험요약'].items() if k in ('주등산로', '샛길1', '샛길2', '노면안_인접단차최대', '전망턱', '은신동굴', '얼음호수', '빙벽')}, ensure_ascii=False, default=int))

# ======================= 저장 =======================
np.save(ED/'03-1A_설계높이_9차.npy', h9.astype(np.int16))
def G_(m):
    a = np.zeros_like(pres); a[BX] = m; return a
CAVEG = np.zeros_like(pres)
for x, zc in CAVE: CAVEG[zc, x] = True
np.savez_compressed(ED/'03-1A_설계9_보조.npz', range=RANGE9 | NE9, range_zone=ZONEG, ne_shoulder=NE9 | A8['ne_shoulder'], ice=ICE, road=RC,
                    path=G_(PATHM), path_trail=G_(ROAD_T), path_s1=G_(ROAD_1), path_s2=G_(ROAD_2), ledge_face=LEDGEFACE, ledges=LEDP,
                    lake=G_(LAKEM), cave=CAVEG, cave_wall=G_(CAVEWALL), icewall=ICEWALL, faceband=FACEBAND, coastband=CBAND, q=QG)
(ED/'03-1A_설계수치_설계9.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=int), encoding='utf8')

# ======================= 평면도 =======================
FS = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 12)
STOPS = np.array([[0, 70, 120, 90], [0.12, 105, 145, 88], [0.3, 140, 140, 105], [0.5, 165, 160, 150], [0.68, 215, 215, 222], [1, 252, 252, 255]])
def colorize(h, sl):
    hs = h[sl].astype(float); t = np.clip((hs-60)/(250-60), 0, 1)
    rgb = np.stack([np.interp(t, STOPS[:, 0], STOPS[:, i]) for i in (1, 2, 3)], -1)
    gz, gx = np.gradient(hs); rgb *= np.clip(0.9-0.07*gx-0.09*gz, 0.35, 1.3)[..., None]
    for l_ in range(70, 250, 10):
        e = hs >= l_; ed = (e ^ np.roll(e, 1, 0)) | (e ^ np.roll(e, 1, 1)); rgb[ed] *= (0.5 if l_ % 50 == 0 else 0.8)
    rgb[sea[sl]] = [40, 80, 165]
    return rgb
PB = (slice(250, 1400), slice(4440, 5120))
rgb = colorize(h9, PB)
rgb[LEDGEFACE[PB]] = (90, 80, 70)
rgb[ICEWALL[PB]] = (90, 170, 255)
rgb[PM[PB]] = (190, 140, 60)
rgb[G_(LAKEM)[PB]] = (150, 200, 245)
rgb[CAVEG[PB]] = (0, 0, 0)
for mi, col in ((5, (190, 60, 190)), (6, (0, 220, 255)), (9, (230, 200, 0)), (12, (0, 0, 0))):
    m = M[mi][PB]; e = m ^ ndi.binary_erosion(m); rgb[e] = col
im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255))); d = ImageDraw.Draw(im)
for x in range(4500, 5120, 100): d.text((x-4440+2, 2), str(x), fill=(0, 0, 0), font=FS)
for zc in range(300, 1400, 100): d.text((2, zc-250-7), str(zc), fill=(0, 0, 0), font=FS)
for info in LEDINFO: d.text((info['중심'][0]-4440+6, info['중심'][1]-250-6), f"전망 Y{info['높이']}", fill=(120, 0, 0), font=FS)
d.text((LAKE_C[0]-4440+16, LAKE_C[1]-250), '얼음 호수', fill=(0, 0, 120), font=FS)
d.text((ccx-4440+6, ccz-250+4), '동굴', fill=(0, 0, 0), font=FS)
can = Image.new('RGB', (im.width, im.height+30), (250, 250, 248)); can.paste(im, (0, 26)); dd_ = ImageDraw.Draw(can)
dd_.text((6, 6), '03-1B 9차 설계 평면 — 등고선 10/50, 갈색 띠=바위 턱 면(높은 쪽), 주황=등산로·샛길, 하늘=빙벽, 연하늘=얼음 호수, 검정=동굴', fill=(0, 0, 0), font=FS)
can.save(PV/'03-1B_9차설계_평면.png')
log('완료')
