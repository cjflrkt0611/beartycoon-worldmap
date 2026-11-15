"""06-1 설계(읽기만 → Editing/06-1_설계.npz, QA/06-1_설계.json). 창 X0–4096 Z0–5120, 출발 = 06-1_전판독(= 백업/06-1).
열마다: NG 새 지면 높이, (DX,DZ) 출처 열 오프셋(그 열의 블록 층을 위 맞춤으로 옮겨 씀: 해안·절벽 휨은 다른 열, 높이 바꾸기는 제 열),
TOPK 윗면 재질(0 출처 그대로, 1 낙석 산록, 2 돌출 암벽, 3 부드러운 땅 — 가까운 안 바뀐 잔디류 열에서), BIOCOPY 바이옴을 출처 칸에서 옮김.
항목: T1 원뿔 3곳(T1a는 03-1 확정 범위라 뺌) · T2a·T2b 해안 · T3 엘프 숲 도장 · T4 남쪽 절단·북쪽 홈 · T10 로비 고원 남쪽 + 곧은 절벽 24↑ 전부(로비 고원 둘레 등) · 도장 24↑(더 찾기)
실행: python -I Source/06-1_설계.py"""
import sys, json, time, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import noise2
from b61 import straight_cliffs, stamp_edges, cone_metrics, coast_offset, coast_periodicity, _runs
ED = WS/'Editing'; QA = WS/'QA'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
A = np.load(ED/'06-1_전판독.npz'); NM = json.loads((ED/'06-1_전이름.json').read_text(encoding='utf8'))
L = np.load(ED/'06-1_잠금.npz'); F = np.load(ED/'06-1_고정잠금.npz'); CV = np.load(ED/'06-1_T1동굴.npz')
g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32)
H, W = g.shape
water = (fl > g) & ~A['flv']; land = ~water & (g > -64)
OCEAN = F['OCEAN']; KEEP = F['KEEP']; LMK = F['LMK']; ROAD = F['ROAD']
gname = np.array(NM['블록'])[A['gid']]
PKG = L['B_PKG']; TRUNK = L['trunk']
SEA = 62
NG = g.astype(np.float64).copy()
DX = np.zeros((H, W), np.int16); DZ = np.zeros((H, W), np.int16)
ITEM = np.zeros((H, W), np.uint8); TOPK = np.zeros((H, W), np.uint8); BIOCOPY = np.zeros((H, W), bool)
NWAT = water.copy()                      # 새 물(그림·검사용)
ITN = {1: 'T1', 2: 'T2a', 3: 'T2b', 4: 'T3', 5: 'T4남', 6: 'T4북', 7: '곧은절벽(T10·로비 고원 등)', 8: '도장24(더 찾기)'}
OUT = dict(항목={})
def ss(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def N(x0, z0, x1, z1, scale, seed): return noise2(np.arange(x0, x1, dtype=float), np.arange(z0, z1, dtype=float), scale, seed).astype(np.float64)
def N1(x0, x1, scale, seed, row=0.0): return noise2(np.arange(x0, x1, dtype=float), [row*1000.0], scale, seed)[0].astype(np.float64)
def dist(m): return nd.distance_transform_edt(~m) if m.any() else np.full(m.shape, 1e9)
def run_mask(mask, rz, rx):
    """mask 칸이 (rz,rx) 방향 줄에 속할 때 그 줄 전체 길이."""
    f = _runs(mask, rz, rx); b = _runs(mask[::-1, ::-1], rz, rx)[::-1, ::-1]
    return np.where(mask, f+b-1, 0)

# ================================================================== T1 원뿔 → 비대칭 언덕
CAVE6 = nd.binary_dilation(CV['CAVE'], iterations=6)
OUT['항목']['T1'] = {}
for nm, (cx, cz, seed) in dict(T1b=(469, 1117, 611), T1c=(1732, 1289, 612), T1d=(1338, 1727, 613)).items():
    R = 132; x0, x1, z0, z1 = cx-150, cx+151, cz-150, cz+151
    sg = g[z0:z1, x0:x1].astype(np.float64)
    XX, ZZ = np.meshgrid(np.arange(x0, x1), np.arange(z0, z1))
    r = np.hypot(XX-cx, ZZ-cz)
    before = cone_metrics(g, cx, cz, R=110)
    # 바닥면: 반지름 R 둘레 값으로 라플라스 채움(원형 받침·동심 고리도 함께 지움)
    inner = r < R
    B = sg.copy(); B[inner] = sg[(r >= R) & (r < R+8)].mean()
    for _ in range(900):
        Bn = 0.25*(np.roll(B, 1, 0)+np.roll(B, -1, 0)+np.roll(B, 1, 1)+np.roll(B, -1, 1)); B[inner] = Bn[inner]
    def design(seed):
        rng = np.random.default_rng(seed)
        Hold = before['높이']
        th1 = rng.uniform(0, 2*np.pi)
        ths = th1+np.pi+rng.uniform(-0.7, 0.7); off = rng.uniform(14, 22)
        S = np.array([cx+off*np.cos(ths), cz+off*np.sin(ths)])
        L1 = rng.uniform(70, 88); L2 = rng.uniform(40, 55)
        th2 = th1+rng.choice([-1, 1])*rng.uniform(2.0, 2.6)
        def ridge(th, Ln, sd):
            t = np.arange(0, Ln+1, 1.0)
            lat = 9*N1(0, len(t), 40, sd)+3*N1(0, len(t), 14, sd+1)
            d = np.array([np.cos(th), np.sin(th)]); nrm = np.array([-d[1], d[0]])
            P = S[None, :]+t[:, None]*d[None, :]+(lat*np.clip(t/25, 0, 1))[:, None]*nrm[None, :]
            return t, P
        hs = []
        for (th, Ln, wl, wr, h0, ex, sd) in ((th1, L1, rng.uniform(15, 20), rng.uniform(26, 33), 1.0, 1.5, seed*10), (th2, L2, rng.uniform(12, 16), rng.uniform(19, 25), 0.8, 1.15, seed*10+5)):
            t, P = ridge(th, Ln, sd)
            best = np.full(XX.shape, 1e9); bt = np.zeros(XX.shape); side = np.zeros(XX.shape)
            tang = np.gradient(P, axis=0)
            for k in range(len(t)):
                dxp = XX-P[k, 0]; dzp = ZZ-P[k, 1]; dd = np.hypot(dxp, dzp)
                m = dd < best; best[m] = dd[m]; bt[m] = t[k]; side[m] = (tang[k, 0]*dzp[m]-tang[k, 1]*dxp[m])/max(np.hypot(*tang[k]), 1e-6)
            sm = np.tanh(nd.gaussian_filter(side, 6)/10.0)          # 옆쪽(부호 있는 거리)을 부드럽게: 폭 바뀜이 주름이 되지 않게
            w = (0.5*(wl+wr)+0.5*(wl-wr)*sm)*(1+0.22*N(x0, z0, x1, z1, 48, sd+2))
            along = h0*(0.12+0.88*np.clip(1-(bt/Ln)**ex, 0, 1))     # 끝에서 0으로 꺾이지 않게(끝 너머는 거리로만 사라짐)
            # 줄 끝 너머는 둥글게 사라짐
            endd = np.hypot(XX-P[-1, 0], ZZ-P[-1, 1])
            u = best/np.maximum(w, 6)
            hs.append(along*np.exp(-u**1.7))
        h = (hs[0]**4+hs[1]**4)**0.25          # 부드러운 최댓값(두 능선 만나는 곳에 곧은 주름 없게)
        h *= (1+0.10*N(x0, z0, x1, z1, 48, seed+7)+0.05*N(x0, z0, x1, z1, 16, seed+8))
        h *= ss((R-4-r)/40)
        h = h/max(h.max(), 1e-6)
        Hnew = Hold*rng.uniform(0.93, 1.07)
        hh = Hnew*h+1.0*N(x0, z0, x1, z1, 11, seed+9)*np.clip(h*4, 0, 1)
        NGd = B+hh
        # 최고 높이 ±15%
        rel = (NGd.max()-B[150, 150])/Hold
        if not 0.86 <= rel <= 1.14: NGd = B+hh*(1.0/rel)
        al = ss((R-r)/20)
        lockoth = ((KEEP & ~LMK) | F['ART6'] | F['FEAT2'])[z0:z1, x0:x1]     # 랜드마크(언덕 동굴)와 겹쳐도 구조물 6칸·통나무 2칸은 잠금
        al *= ss(dist(CAVE6[z0:z1, x0:x1])/10.0)*ss(dist(lockoth)/8.0)
        al[CAVE6[z0:z1, x0:x1] | lockoth] = 0
        new = np.round(sg+(NGd-sg)*al)
        return new, S
    cand = []
    for k in range(8):
        new_, S_ = design(seed+101*k)
        tmp = g.copy(); tmp[z0:z1, x0:x1] = new_
        m_ = cone_metrics(tmp, cx, cz, R=110, base=before['바닥'])
        sc_ = m_['방사대칭지수']-0.8*m_['방향경사_변동계수']-0.4*m_['등고선중심이동']-0.2*m_['꼭대기치우침']
        cand.append((sc_, k, new_, S_))
    cand.sort(key=lambda c: c[0]); _, kbest, new, S = cand[0]
    NG[z0:z1, x0:x1] = new
    ITEM[z0:z1, x0:x1][new != sg] = 1
    after = cone_metrics(NG.astype(np.int32), cx, cz, R=110, base=before['바닥'])
    OUT['항목']['T1'][nm] = dict(전=before, 후=after, 최고높이_전=int(sg[r < R].max()), 최고높이_후=int(new[r < R].max()), 바뀐열=int((new != sg).sum()),
                               동굴잠금열=int(CAVE6[z0:z1, x0:x1][r < R].sum()), 꼭대기=[round(float(S[0])), round(float(S[1]))])
    log(nm, '대칭', before['방사대칭지수'], '→', after['방사대칭지수'], '경사표준편차', before['방향경사_표준편차'], '→', after['방향경사_표준편차'], '최고', int(sg[r < R].max()), '→', int(new[r < R].max()),
        '중심이동', before['등고선중심이동'], '→', after['등고선중심이동'], '타원IoU', before['타원IoU평균'], '→', after['타원IoU평균'], '장단축', before['반높이_장단축비'], '→', after['반높이_장단축비'], '치우침', before['꼭대기치우침'], '→', after['꼭대기치우침'])
import importlib.util
_spec = importlib.util.spec_from_file_location('sh', WS/'Source/06-1_음영.py'); SH = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(SH)
from PIL import Image
def pair(nm, x0, z0, x1, z1, sc=1.0):
    a = Image.fromarray(SH.shade(g[z0:z1, x0:x1], water[z0:z1, x0:x1]))
    nw = np.round(NG[z0:z1, x0:x1]).astype(np.int32)
    b = Image.fromarray(SH.shade(nw, NWAT[z0:z1, x0:x1]))
    if sc != 1: a = a.resize((int((x1-x0)*sc), int((z1-z0)*sc))); b = b.resize(a.size)
    im = Image.new('RGB', (a.width*2+6, a.height), (255, 255, 255)); im.paste(a, (0, 0)); im.paste(b, (a.width+6, 0))
    im.save(WS/'Preview'/f'06-1_설계_{nm}.png')
for nm, (cx, cz) in dict(T1b=(469, 1117), T1c=(1732, 1289), T1d=(1338, 1727)).items(): pair(nm, cx-150, cz-150, cx+150, cz+150, 1.5)
if 'T1만' in sys.argv: raise SystemExit
OUT['항목']['T1']['T1a'] ='03-1 북부 설산 9차 확정 범위 안(반지름 60 안 88%가 03-1 변경 열)이고 이미 비대칭(방사 대칭 0.568, 방향 경사 변동계수 1.08)이라 손대지 않음'

# ================================================================== T2 해안: 같은 간격 톱니 → 여러 크기 노이즈 해안선
KEEPNS = F['VOLC'] | F['ART6'] | F['FEAT2'] | nd.binary_dilation(ROAD, iterations=2) | F['TZ'] | LMK | nd.binary_dilation(F['INLAND'], iterations=6)   # 03-1 범위를 뺀 잠금
def coast(nm, it, dr, x0, x1, zlo, zhi, seeds, amp=(16, 8, 3), inland=110, keep=None):
    keep = KEEP if keep is None else keep
    ext = 90
    xa, xb = x0-ext, x1+ext
    sub = ~OCEAN[zlo:zhi, xa:xb]
    c = coast_offset(sub, dr)+zlo          # 열마다 해안 z
    ok = ~np.isnan(c)
    c = np.interp(np.arange(len(c)), np.nonzero(ok)[0], c[ok])
    before = coast_periodicity(c-zlo, minlag=20, detrend=300)
    T = nd.gaussian_filter1d(c, 110)
    xs = np.arange(xa, xb)
    tx = ss((xs-xa)/80)*ss((xb-1-xs)/80)
    best = None
    for sd in seeds:
        nz = amp[0]*N1(xa, xb, 128, sd)+amp[1]*N1(xa, xb, 44, sd+1)+amp[2]*N1(xa, xb, 15, sd+2)
        cn = T+nz
        D = (cn-c)*tx
        D -= tx*(D.sum()/tx.sum())
        per = coast_periodicity(c+D-zlo, minlag=20, detrend=300)
        if best is None or per['봉우리'] < best[1]['봉우리']: best = (D, per, sd)
        if per['봉우리'] < 0.25: break
    D, per, sd = best
    sgn = 1 if dr == 'N' else -1          # N: 땅은 z>c, 해안이 남쪽(+z)으로 가면 땅이 줄어듦
    Z = np.arange(zlo, zhi)[:, None]
    dzc = (Z-c[None, :])*sgn               # +: 땅쪽
    lk = keep[zlo:zhi, xa:xb] & ~OCEAN[zlo:zhi, xa:xb]
    lkw = 1-ss(1-dist(lk)/40)               # 잠금(부두 등) 둘레는 넓게 줄여 곧은 단이 생기지 않게
    XI = np.broadcast_to(xs[None, :], (zhi-zlo, len(xs)))
    box = (slice(zlo, zhi), slice(x0, x1))
    la0 = int((~OCEAN[box]).sum())
    def mapz(D):
        P = np.abs(D)[None, :]+12
        w = np.where(np.abs(dzc) <= P, 1.0, ss(1-(np.abs(dzc)-P)/np.where(dzc > 0, inland, 90)))*lkw
        Sh = D[None, :]*w
        # 해안에서 멀수록 이동량을 동서로 퍼뜨림(열마다 다른 이동이 남북 줄무늬가 되지 않게)
        q = np.clip((np.abs(dzc)-6)/30, 0, 1)
        Sh = (1-q)*Sh+q*nd.gaussian_filter1d(nd.gaussian_filter1d(Sh, 10, axis=1), 6, axis=1)
        zs = np.clip(np.round(Z-Sh).astype(int), 0, H-1)
        newland = ~OCEAN[zs, XI]
        return zs, int(newland[:, ext:ext+(x1-x0)].sum())
    for _ in range(6):                      # 육지 면적 맞춤(±1% 안)
        zs, la1 = mapz(D)
        if abs(la1-la0) <= 0.01*la0: break
        D = D+sgn*tx*(la1-la0)/tx[ext:ext+(x1-x0)].sum()
    per = coast_periodicity(c+D-zlo, minlag=20, detrend=300)
    src_g = g[zs, XI]
    m = (zs != Z)
    sl = (slice(zlo, zhi), slice(xa, xb))
    NG[sl] = np.where(m, src_g, NG[sl]); DZ[sl] = np.where(m, zs-Z, DZ[sl]); ITEM[sl][m] = it
    BIOCOPY[sl] |= m
    NWAT[sl] = np.where(m, water[zs, XI], NWAT[sl])
    OUT['항목'][nm] = dict(주기성_전=before, 주기성_후=per, 씨앗=sd, 육지면적_전=la0, 육지면적_후=la1, 육지면적_변화율=round((la1-la0)/la0, 4),
                         바뀐열=int(m.sum()), 해안이동_최대=round(float(np.abs(D).max()), 1), 해안선_전=[int(v) for v in c[ext:-ext:20]],
                         해안선_후=[int(v) for v in (c+D)[ext:-ext:20]])
    log(nm, '주기성', before, '→', per, '육지', la0, '→', la1)
    return c, D
# T2a 해안은 03-1 변경 범위(+16) 안이지만 지시서가 고칠 대상으로 명시 → 해안 띠만(땅쪽 감쇠 70칸), 03-1 밖 잠금은 그대로
coast('T2a', 2, 'N', 2300, 3000, 500, 1060, [2201, 2203, 2207, 2213, 2221, 2231, 2243, 2257], inland=70, keep=KEEPNS)
T2AOK = (ITEM == 2)
coast('T2b', 3, 'S', 3000, 3780, 3640, 4100, [2301, 2303, 2307, 2313, 2321, 2331, 2343, 2357], amp=(16, 8, 3))
# T2b: r.7.7(B5 몫)은 지형만 — 바이옴 옮김 안 함
BIOCOPY[3584:4096, 3584:4096] = False
if 'T2만' in sys.argv:
    pair('T2a', 2200, 600, 3100, 1000); pair('T2b', 2950, 3640, 3850, 4000); raise SystemExit
T4MODE = 'T4만' in sys.argv

# ================================================================== 도장 녹이기(T3 + 더 찾기 24↑)
def stamp_mask(gg, sel, minlen):
    pad = np.pad(gg, 1, mode='edge'); M = np.zeros(gg.shape, bool)
    def nb(dz, dx): return pad[1+dz:1+dz+gg.shape[0], 1+dx:1+dx+gg.shape[1]]
    for (dz, dx, rz, rx) in ((1, 0, 0, 1), (-1, 0, 0, 1), (0, 1, 1, 0), (0, -1, 1, 0)):
        d = gg-nb(dz, dx); e = (d >= 1) & (d <= 3) & sel & (np.abs(gg-nb(-dz, -dx)) <= 1)
        M |= run_mask(e, rz, rx) >= minlen
    return M
def melt(nm, it, x0, z0, x1, z1, minlen, seed, sig=3.0, zone=10, tr=True, roadfar=0):
    sl = (slice(z0, z1), slice(x0, x1))
    gg = NG[sl].astype(np.int32)
    sel = land[sl] & ~KEEP[sl]
    if roadfar: sel &= dist(ROAD[sl]) > roadfar
    E = stamp_mask(gg, sel, minlen)
    if not E.any(): return 0
    gs = nd.gaussian_filter(gg.astype(np.float64), sig)
    zz, xx = np.mgrid[z0:z1, x0:x1]
    vx = 4*N(x0, z0, x1, z1, 24, seed)+1.6*N(x0, z0, x1, z1, 9, seed+1); vz = 4*N(x0, z0, x1, z1, 24, seed+2)+1.6*N(x0, z0, x1, z1, 9, seed+3)
    gw = nd.map_coordinates(gs, [np.clip(zz-z0+vz, 0, z1-z0-1), np.clip(xx-x0+vx, 0, x1-x0-1)], order=1)
    gw += 0.6*N(x0, z0, x1, z1, 7, seed+4)
    a = ss(1-dist(E)/zone)
    ft = ss((dist(TRUNK[sl])-4)/3.0) if tr else 1.0
    a *= ft*ss(dist(KEEP[sl])/6.0)
    # 상자 가장자리에서 0으로(상자 테두리가 곧은 단이 되지 않게)
    hb, wb = gg.shape
    eb = np.minimum(np.minimum(zz-z0, z1-1-zz), np.minimum(xx-x0, x1-1-xx))
    a *= ss(eb/12.0)
    a[KEEP[sl] | ~land[sl]] = 0
    dv = np.clip(gw-gg, -3, 3)              # 도장 단은 1–3칸: 가파른 곳에서 흐림이 높이를 크게 바꾸지 않게
    new = np.round(gg+dv*a)
    ch = new != gg
    NG[sl] = new; ITEM[sl][ch & (ITEM[sl] == 0)] = it
    return int(ch.sum())
T3B = (200, 2500, 1400, 3100)
def stamp_stats(gg, sel):
    st = stamp_edges(gg, sel, 1, 3, 12)
    return dict(줄12=len(st), 총길이12=int(sum(a for a, _, _ in st)), 줄24=sum(1 for a, _, _ in st if a >= 24), 최장=st[0][0] if st else 0)
sl3 = (slice(T3B[1], T3B[3]), slice(T3B[0], T3B[2]))
sel3 = land[sl3] & ~KEEP[sl3]
s3b = stamp_stats(g[sl3], sel3)
n3 = 0
for k, (mn, sg_) in enumerate(((10, 3.0), (10, 2.5))):
    n3 += melt('T3', 4, *T3B, mn, 4400+k*10, sig=sg_)
s3a = stamp_stats(NG[sl3].astype(np.int32), sel3)
# 남은 도장 중 나무 줄기 4칸 안에 걸린 것
st_left = stamp_edges(NG[sl3].astype(np.int32), sel3, 1, 3, 12)
dT3 = dist(TRUNK[sl3])
near_tr = sum(1 for a, b, (x, z) in st_left if dT3[z, x] <= 7)
OUT['항목']['T3'] = dict(전=s3b, 후=s3a, 바뀐열=n3, 남은줄12_나무줄기7칸안=near_tr, 남은줄12_그밖=len(st_left)-near_tr)
log('T3', s3b, '→', s3a, '바뀐열', n3)

# ================================================================== T4 북쪽 남북 홈 줄무늬
x0, z0, x1, z1 = 1510, 3450, 2070, 3630
sl = (slice(z0, z1), slice(x0, x1))
gg = NG[sl].copy()
def stripe_index(h):
    h = h.astype(np.float64)
    ax = np.abs(np.diff(h, 2, axis=1)).mean(); az = np.abs(np.diff(h, 2, axis=0)).mean()
    return round(float(ax/max(az, 1e-6)), 3)
selN = land[sl] & ~KEEP[sl]
si_b = stripe_index(np.where(selN, g[sl], nd.gaussian_filter(g[sl].astype(float), 2))[20:-20, 20:-20])
stN_b = stamp_stats(g[sl].astype(np.int32), selN)
ga = nd.gaussian_filter(gg.astype(np.float64), sigma=(1.2, 6.0))
ga = nd.gaussian_filter(ga, 1.5)+1.3*N(x0, z0, x1, z1, 30, 4601)+0.6*N(x0, z0, x1, z1, 11, 4602)
XXb, ZZb = np.meshgrid(np.arange(x0, x1), np.arange(z0, z1))
a = ss((XXb-x0)/20)*ss((x1-1-XXb)/20)*ss((ZZb-z0)/20)*ss((z1-1-ZZb)/20)
a *= ss(dist(KEEP[sl])/6.0); a[KEEP[sl] | ~land[sl]] = 0
new = np.round(gg+(ga-gg)*a)
NG[sl] = new; ITEM[sl][(new != gg) & (ITEM[sl] == 0)] = 6
si_a = stripe_index(np.where(selN, new, nd.gaussian_filter(new, 2))[20:-20, 20:-20])
stN_a = stamp_stats(new.astype(np.int32), selN)
OUT['항목']['T4북'] = dict(줄무늬지수_전=si_b, 줄무늬지수_후=si_a, 도장_전=stN_b, 도장_후=stN_a, 바뀐열=int((new != gg).sum()),
                         설명='줄무늬지수 = 동서 방향 2차 차분 평균 / 남북 방향(남북 홈 줄무늬면 큼, 자연 사면 ≈1)')
log('T4북', si_b, '→', si_a, stN_b, '→', stN_a)

# ================================================================== T4 곧은 꺾임선(남쪽 Z≈3974, 북쪽 Z≈3608): 발치선 굽힘 + 돌출 암벽 + 낙석 산록
def break_runs(h, sel, axis_dir, thr=0.6, minlen=24):
    """가파른 사면(경사 ≥ thr)이 평지로 바뀌는 꺾임선 칸이 동서로 곧게 이어진 줄 길이 목록. axis_dir=+1: 평지가 남쪽(z+), -1: 북쪽."""
    hz, hx = np.gradient(nd.gaussian_filter(h.astype(np.float64), 1.0)); s_ = np.hypot(hz, hx)
    st = s_ >= thr
    nb = np.roll(st, -axis_dir, axis=0)
    brk = st & ~nb & sel
    # 열마다 띠 가운데(zf)에 가장 가까운 꺾임 z → 직선 맞춤 잔차 ≤1.5 로 이어지는 가장 긴 동서 구간
    mid = h.shape[0]//2+(-10 if axis_dir > 0 else 10)
    zc = np.full(h.shape[1], np.nan)
    for i in range(h.shape[1]):
        k = np.nonzero(brk[:, i])[0]
        if len(k): zc[i] = k[np.argmin(np.abs(k-mid))]
    best = 0; best_at = None; n_ = len(zc)
    for a in range(n_):
        if np.isnan(zc[a]): continue
        for b_ in range(a+best+1, n_+1):
            seg = zc[a:b_]
            if np.isnan(seg).any(): break
            xx = np.arange(len(seg))
            if len(seg) >= 3:
                c_ = np.polyfit(xx, seg, 1); r_ = np.abs(seg-np.polyval(c_, xx)).max()
                if r_ > 1.5: break
            if len(seg) > best: best = len(seg); best_at = a
    return dict(최장=int(best), 시작열=int(best_at) if best_at is not None else None)
def zwarp(nm, x0, x1, zf, side, seed, amp=(18, 9, 4)):
    z0, z1 = zf-70, zf+60
    sl = (slice(z0, z1), slice(x0, x1))
    xs = np.arange(x0, x1)
    selb = land[sl] & ~KEEP[sl]
    rb = break_runs(g[sl], selb, side)
    o = amp[0]*N1(x0, x1, 64, seed)+amp[1]*N1(x0, x1, 24, seed+1)+amp[2]*N1(x0, x1, 10, seed+2)
    o *= ss((xs-x0)/25)*ss((x1-1-xs)/25)
    Z = np.arange(z0, z1)[:, None]
    dzf = np.abs(Z-zf)
    P = np.abs(o)[None, :]+10
    w = np.where(dzf <= P, 1.0, ss(1-(dzf-P)/36))
    w *= ss(dist(KEEP[sl])/8.0); w[KEEP[sl]] = 0
    Sh = o[None, :]*w
    q = np.clip((dzf-6)/30, 0, 1)
    Sh = (1-q)*Sh+q*nd.gaussian_filter1d(Sh, 8, axis=1)
    zs = np.clip(np.round(Z-Sh).astype(int), 0, H-1)
    XI = np.broadcast_to(xs[None, :], zs.shape)
    newh = NG[zs, XI].copy()
    m = (zs != Z) & np.isin(ITEM[sl], [0, 6])
    NG[sl] = np.where(m, newh, NG[sl]); DZ[sl] = np.where(m, zs-Z, DZ[sl]); BIOCOPY[sl] |= m
    NWAT[sl] = np.where(m, water[zs, XI], NWAT[sl])
    ITEM[sl][m] = 5
    foot = zf+o
    dfoot = (Z-foot[None, :])*side            # +: 평지 쪽, -: 사면 쪽
    nO = N(x0, z0, x1, z1, 18, seed+4)
    outc = (dfoot < -2) & (dfoot > -24) & (nO > 0.45) & ~KEEP[sl] & land[sl]
    addo = np.where(outc, np.round(3+5*(nO-0.45)/0.55), 0)
    Wt = 5+4*N(x0, z0, x1, z1, 30, seed+6)
    tal = (dfoot >= -2) & (dfoot < Wt) & ~KEEP[sl] & land[sl]
    addt = np.where(tal, np.round(np.clip((Wt-dfoot)*0.45, 0, 4)), 0)
    NG[sl] += addo+addt
    TOPK[sl][outc & (addo > 0)] = 2; TOPK[sl][tal & (addt > 0)] = 1
    ITEM[sl][((addo+addt) > 0) & (ITEM[sl] == 0)] = 5
    ra = break_runs(np.round(NG[sl]), selb, side)
    for d_ in (rb, ra):
        if d_['시작열'] is not None: d_['시작X'] = x0+d_['시작열']
    OUT['항목'][nm] = dict(곧은꺾임_전=rb, 곧은꺾임_후=ra, 발치선이동_최대=round(float(np.abs(o).max()), 1),
                         돌출암벽열=int((addo > 0).sum()), 낙석산록열=int((addt > 0).sum()), 바뀐열=int((np.round(NG[sl]) != g[sl]).sum()),
                         설명='곧은꺾임 = 가파른 사면(경사 0.6↑)이 평지로 바뀌는 꺾임선이 직선(잔차 1.5칸 안)으로 이어지는 가장 긴 동서 길이')
    log(nm, OUT['항목'][nm])
zwarp('T4남', 1520, 2040, 3974, +1, 4701)
zwarp('T4북경계', 1570, 2010, 3608, -1, 4711)
if T4MODE:
    pair('T4남확대', 1500, 3900, 2050, 4020, 1.6); pair('T4북확대', 1500, 3560, 2050, 3660, 1.6); raise SystemExit

# ================================================================== 곧은 절벽 24↑ (T10·로비 고원 둘레·그 밖 칠한 곳): 절벽선 휨 + 발치 산록
SELc = (PKG > 0) & ~KEEP & land
gi = NG.astype(np.int32)
gsea = np.where(land, gi, np.minimum(gi, SEA))
pad = np.pad(gsea, 1, mode='edge')
def nbf(dz, dx): return pad[1+dz:1+dz+H, 1+dx:1+dx+W]
SC = np.zeros((H, W), bool)
pad2 = np.pad(gsea, 2, mode='edge')
for (dz, dx, rz, rx) in ((1, 0, 0, 1), (-1, 0, 0, 1), (0, 1, 1, 0), (0, -1, 1, 0), (1, 1, 1, -1), (-1, -1, 1, -1), (1, -1, 1, 1), (-1, 1, 1, 1)):
    drop = ((gsea-nbf(dz, dx)) >= 4)
    top = drop & ((nbf(-dz, -dx)-gsea) < 4) & SELc                       # 절벽 윗선
    nb2 = pad2[2+2*dz:2+2*dz+H, 2+2*dx:2+2*dx+W]
    foot = drop & ((nbf(dz, dx)-nb2) < 4) & SELc                         # 발치선
    SC |= (run_mask(top, rz, rx) >= 16) | (run_mask(foot, rz, rx) >= 16)
cl_before = straight_cliffs(gsea, SELc, 4, 24)
T10B = (slice(3640-40, 3700+40), slice(3000, 3300))
t10_before = straight_cliffs(gsea[T10B], SELc[T10B], 4, 24, X0=3000, Z0=3600)
dSC = dist(SC)
zoneC = dSC <= 18
zz_, xx_ = np.nonzero(zoneC)
zb0, zb1, xb0, xb1 = zz_.min(), zz_.max()+1, xx_.min(), xx_.max()+1
sl = (slice(zb0, zb1), slice(xb0, xb1))
al = ss(1-dSC[sl]/18)*ss(dist(KEEP[sl])/8.0)
al[KEEP[sl]] = 0
vx = 9*N(xb0, zb0, xb1, zb1, 56, 7001)+2.2*N(xb0, zb0, xb1, zb1, 16, 7002)
vz = 9*N(xb0, zb0, xb1, zb1, 56, 7003)+2.2*N(xb0, zb0, xb1, zb1, 16, 7004)
ZZc, XXc = np.mgrid[zb0:zb1, xb0:xb1]
sz_ = np.clip(np.round(ZZc-al*vz).astype(int), 0, H-1); sx_ = np.clip(np.round(XXc-al*vx).astype(int), 0, W-1)
mC = ((sz_ != ZZc) | (sx_ != XXc)) & (al > 0) & (ITEM[sl] == 0)
# 출처가 잠금이거나 물이면 쓰지 않음
mC &= ~KEEP[sz_, sx_] & land[sz_, sx_]
NG[sl] = np.where(mC, NG[sz_, sx_], NG[sl])
DX[sl] = np.where(mC, sx_-XXc, DX[sl]); DZ[sl] = np.where(mC, sz_-ZZc, DZ[sl]); BIOCOPY[sl] |= mC
NWAT[sl] = np.where(mC, water[sz_, sx_], NWAT[sl])
ITEM[sl][mC] = 7
# 발치 산록: 새 절벽 밑(이웃이 6↑ 높은 칸)에서 폭 3–8 낙석 비탈
gi2 = NG[sl].astype(np.int32)
p2 = np.pad(gi2, 1, mode='edge')
hi_nb = np.max(np.stack([p2[1+dz:1+dz+gi2.shape[0], 1+dx:1+dx+gi2.shape[1]] for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))]), 0)
footc = ((hi_nb-gi2) >= 6) & (al > 0.3) & land[sl]
dF = dist(footc)
Wt = 4+3*N(xb0, zb0, xb1, zb1, 26, 7005)
nT = N(xb0, zb0, xb1, zb1, 8, 7006)
tal = (dF < Wt) & (al > 0.2) & ~KEEP[sl] & land[sl] & ~((hi_nb-gi2) < 0)
add = np.where(tal, np.round(np.clip((Wt-dF)*0.55+0.6*nT, 0, 5)), 0)
# 산록은 절벽 위 칸(높은 쪽)에는 얹지 않음: 둘레 최저보다 많이 높은 칸 제외
lo_nb = np.min(np.stack([p2[1+dz:1+dz+gi2.shape[0], 1+dx:1+dx+gi2.shape[1]] for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))]), 0)
add[(gi2-lo_nb) >= 4] = 0
NG[sl] += add
TOPK[sl][add > 0] = 1; ITEM[sl][(add > 0) & (ITEM[sl] == 0)] = 7
gi = NG.astype(np.int32); gsea2 = np.where(land, gi, np.minimum(gi, SEA))
cl_after = straight_cliffs(gsea2, SELc, 4, 24)
t10_after = straight_cliffs(gsea2[T10B], SELc[T10B], 4, 24, X0=3000, Z0=3600)
LOB = (slice(2580, 3780), slice(2480, 3960))
lob_b = straight_cliffs(gsea[LOB], SELc[LOB], 4, 24, X0=2480, Z0=2580); lob_a = straight_cliffs(gsea2[LOB], SELc[LOB], 4, 24, X0=2480, Z0=2580)
OUT['항목']['곧은절벽'] = dict(칠한곳_전=dict(수=len(cl_before), 최장=cl_before[0][0] if cl_before else 0), 칠한곳_후=dict(수=len(cl_after), 최장=cl_after[0][0] if cl_after else 0),
                          T10_전=[dict(길이=a, 방향=b, 자리=c) for a, b, c in t10_before], T10_후=[dict(길이=a, 방향=b, 자리=c) for a, b, c in t10_after],
                          로비고원_전=dict(수=len(lob_b), 최장=lob_b[0][0] if lob_b else 0), 로비고원_후=dict(수=len(lob_a), 최장=lob_a[0][0] if lob_a else 0),
                          남은줄=[dict(길이=a, 방향=b, 자리=c) for a, b, c in cl_after[:40]], 휜열=int(mC.sum()), 산록열=int((add > 0).sum()))
log('곧은절벽', len(cl_before), '→', len(cl_after), 'T10', len(t10_before), '→', len(t10_after), '로비', len(lob_b), '→', len(lob_a))

# ================================================================== 도장 24↑ 더 찾기(칠한 곳, 길 둑 12칸 밖)
SELs = (PKG > 0) & ~KEEP & land
gi = NG.astype(np.int32)
st_all_b = stamp_edges(np.where(land, gi, np.minimum(gi, SEA)), SELs, 1, 3, 24)
cnt = 0; spots = []
for (Ln, dr_, (x, z)) in st_all_b:
    if T3B[0] <= x < T3B[2] and T3B[1] <= z < T3B[3]: continue
    if dist(ROAD[max(0, z-40):z+40, max(0, x-40):x+40])[min(z, 40), min(x, 40)] <= 12: continue
    bx0, bz0 = max(0, x-60), max(0, z-60)
    n_ = melt('도장', 8, bx0, bz0, min(W, x+60), min(H, z+60), 20, 8800+len(spots))
    cnt += n_; spots.append(dict(자리=[x, z], 길이=Ln, 방향=dr_, 바뀐열=n_))
gi = NG.astype(np.int32)
st_all_a = stamp_edges(np.where(land, gi, np.minimum(gi, SEA)), SELs, 1, 3, 24)
OUT['항목']['도장24'] = dict(전=len(st_all_b), 후=len(st_all_a), 고친자리=spots, 바뀐열=cnt, 설명='칠한 곳 전체, 도장 테두리 24↑ 줄(길 둑 12칸 안은 동선 단계 몫이라 뺌)')
log('도장24', len(st_all_b), '→', len(st_all_a))

# ================================================================== 마무리: 윗면 재질(바위 → 완만해진 곳은 부드러운 땅)
NGi = np.round(NG).astype(np.int32)
# 통나무가 있는 열: 새 땅이 가장 낮은 통나무 칸까지 오르지 않게(줄기·가지를 묻지 않음, 밑동 잠금에서 빠진 나무 포함)
LOGLOW = L['loglow'].astype(np.int32)
bury = (NGi >= LOGLOW) & (LOGLOW < 999) & (NGi != g)
OUT['통나무밑까지만_낮춘열'] = int(bury.sum())
NGi = np.where(bury, np.maximum(np.minimum(NGi, LOGLOW-1), np.minimum(g, LOGLOW-1)), NGi)
MOD = (NGi != g) | (DX != 0) | (DZ != 0)
MOD &= ~KEEP | (ITEM == 1) | (T2AOK & ~KEEPNS)
MOD[CAVE6] = False
NGi = np.where(MOD, NGi, g)
gz_, gx_ = np.gradient(NGi.astype(np.float64)); slope = np.hypot(gx_, gz_)
ROCK = np.isin(gname, ['andesite', 'tuff', 'cobblestone', 'gravel', 'diorite', 'granite', 'calcite', 'mossy_cobblestone'])   # 비탈 재질(경사 규칙). 돌 바탕(stone)은 그대로 둠
srcz = np.clip(np.arange(H)[:, None]+DZ, 0, H-1); srcx = np.clip(np.arange(W)[None, :]+DX, 0, W-1)
srcrock = ROCK[srcz, srcx]
gz0_, gx0_ = np.gradient(g.astype(np.float64)); slope0 = np.hypot(gx0_, gz0_)
# 둘레 칠한 방식 이어 쓰기: 가까운 안 바뀐 완만한 열(경사 0.45 미만)의 윗면 — 화산 돌 바탕이면 돌, 잔디밭이면 잔디
SOFTOK = (slope0 < 0.45) & ~MOD & land & ~ROAD & ~np.isin(gname, ['andesite', 'tuff', 'gravel', 'sand', 'dirt_path']) & ~F['ART6']
_, (tz, tx) = nd.distance_transform_edt(~SOFTOK, return_indices=True)
soft = MOD & srcrock & (slope < 0.45) & np.isin(ITEM, [1, 4, 6, 8]) & (TOPK == 0)
TOPK[soft] = 3
TSZ = np.where(soft, tz-np.arange(H)[:, None], 0).astype(np.int16); TSX = np.where(soft, tx-np.arange(W)[None, :], 0).astype(np.int16)
OUT['합계'] = dict(바뀐열=int(MOD.sum()), 항목별={ITN[k]: int((MOD & (ITEM == k)).sum()) for k in ITN}, 윗면=dict(낙석=int((MOD & (TOPK == 1)).sum()), 암벽=int((MOD & (TOPK == 2)).sum()), 부드러운땅=int(soft.sum())),
                 최고높이_바뀐열=int(NGi[MOD].max()) if MOD.any() else None, 잠금열변경=int((MOD & KEEP & (ITEM != 1)).sum()), 동굴6칸변경=int((MOD & CAVE6).sum()),
                 길노면변경=int((MOD & ROAD).sum()), 바이옴옮김열=int((MOD & BIOCOPY).sum()))
mz, mx = np.nonzero(MOD)
regs = sorted({f'r.{x//512}.{z//512}' for x, z in zip(mx.tolist(), mz.tolist())})
OUT['쓸리전'] = regs
log('합계', OUT['합계'], regs)
NG = NGi.astype(np.float64)
for nm_, bx in dict(T2a=(2200, 600, 3100, 1000, 1.0), T2b=(2950, 3640, 3850, 4000, 1.0), T3=(200, 2500, 1400, 3100, 0.8), T4=(1450, 3400, 2100, 4050, 1.0),
                    로비고원=(2450, 2600, 3950, 3800, 0.5), T10=(2950, 3560, 3400, 3760, 1.5), T4남확대=(1500, 3900, 2050, 4020, 1.6),
                    T4북확대=(1500, 3560, 2050, 3660, 1.6), 로비남동=(3300, 3300, 3950, 3700, 1.0)).items():
    pair(nm_, *bx)
np.savez_compressed(ED/'06-1_설계.npz', 창=np.array([0, 0, W, H]), MOD=MOD, NG=NGi.astype(np.int16), DX=DX, DZ=DZ, ITEM=ITEM, TOPK=TOPK, TSX=TSX, TSZ=TSZ,
                    BIOCOPY=BIOCOPY & MOD, CAVE6=CAVE6, NWAT=NWAT)
(QA/'06-1_설계.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1, default=str), encoding='utf8')
log('끝')
