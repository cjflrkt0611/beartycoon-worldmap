"""06-4 설계: 화산 발치 용암 천. 창 X0–2048 Z0–2560. 출력 Editing/06-4_설계.npz, QA/06-4_설계.json, Preview/06-4_설계.png
줄기(갈래):
  E  : 남동 웅덩이(Y67) → 동쪽 발치 → 동쪽 줄기 끝 웅덩이(Y62)      [동쪽 줄기(분화구→동쪽)와 합류]
  S  : 남동 웅덩이 → 남쪽 발치 → 남쪽 웅덩이(Y66, 길 옆)
  W  : (길 건널 자리) → 서남 웅덩이(Y64) → 남서 줄기 끝 구덩이(Y54)  [남서 줄기(분화구→남서)와 합류]
  V2 : 남동 분출구(원뿔 보존 바깥) → 남동 웅덩이
  V4 : 남남서 분출구 → W
중심선: 경유점 사이 최소 비용 경로(2칸 격자, 비용 = 1 + 골짜기 선호 + 굽은 노이즈, 잠금+8·물<24 금지) → 매끄럽게 → 1칸 간격.
폭 3–12(굽은 노이즈), 가장자리 굽은 노이즈, 섬·갈라짐·옆 웅덩이. 구간 용암면 일정, 낙차 ≤4(짧은 폭포).
배열: CH(용암 칸) LV(용암면 Y) FL(바닥 Y) ISL(섬, 윗면 Y) BANK(둑 띠 0/1) NT(새 윗면 Y, -999=그대로) MAT(윗면 재질 번호) ZONE(편집 칸) LVN(가장 가까운 용암면)
재질 번호: 0 그대로 1 현무암 2 흑암 3 매끈한 현무암 4 마그마 5 흑요석 6 응회암 7 옮긴 원래 윗면(높이만 내림)
실행: python -I Source/06-4_설계.py"""
import json, time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:5.0f}s]', *a, flush=True)
RNG = np.random.default_rng(64032)
A = np.load(ED/'06-4_전판독.npz'); K = np.load(ED/'06-4_잠금.npz')
g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32); H, W = g.shape
lava0 = K['lava0']; water0 = K['water0']; FB = K['FB']; WD = K['WD']; m0 = K['m0']
CX, CZ = 1072, 1104
def noise(sig, seed, shape=(H, W)):
    r = np.random.default_rng(seed).standard_normal(shape).astype(np.float32)
    n = nd.gaussian_filter(r, sig, mode='wrap'); return n/(n.std()+1e-9)
N48 = noise(48, 1); N16 = noise(16, 2); N6 = noise(6, 3); N3 = noise(3, 4); N2 = noise(2, 5)
gmin = nd.minimum_filter(g, 41); gsm = nd.uniform_filter(g.astype(np.float32), 9)

# ------------------------------------------------------------------ 중심선
S2 = 2
gc = g[::S2, ::S2]; hc, wc = gc.shape
LAVA_EX = nd.binary_dilation(lava0, iterations=3)
BAD = nd.binary_dilation(FB, iterations=9) | (WD < 26)
BAD &= ~LAVA_EX              # 이어 쓸 기존 용암 둘레는 지나갈 수 있음(실제 칸은 아래에서 다시 잠금 적용)
cost_f = 1.0+1.6*np.clip((gsm-gmin)/3.0, 0, 4)+0.9*(N16 > 0.4)+0.6*np.clip(N6, 0, 2)
cost_f = cost_f.astype(np.float32)
cc = cost_f[::S2, ::S2].copy(); cc[BAD[::S2, ::S2]] = 1e6
def route(p, q, pad=160):
    x0 = max(0, min(p[0], q[0])-pad)//S2; x1 = min(W-1, max(p[0], q[0])+pad)//S2
    z0 = max(0, min(p[1], q[1])-pad)//S2; z1 = min(H-1, max(p[1], q[1])+pad)//S2
    sub = cc[z0:z1+1, x0:x1+1]; h_, w_ = sub.shape
    idx = np.arange(h_*w_).reshape(h_, w_)
    rows = []; cols = []; vals = []
    for dz, dx, ln in ((0, 1, 1), (1, 0, 1), (1, 1, 1.4142), (1, -1, 1.4142)):
        if dx > 0: a = idx[0:h_-dz, 0:w_-dx]; b = idx[dz:h_, dx:w_]
        elif dx < 0: a = idx[0:h_-dz, -dx:w_]; b = idx[dz:h_, 0:w_+dx]
        else: a = idx[0:h_-dz, :]; b = idx[dz:h_, :]
        ca = sub.ravel()[a.ravel()]; cb = sub.ravel()[b.ravel()]
        v = (ca+cb)*0.5*ln
        rows += [a.ravel(), b.ravel()]; cols += [b.ravel(), a.ravel()]; vals += [v, v]
    G_ = csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(h_*w_, h_*w_))
    s = (p[1]//S2-z0)*w_+(p[0]//S2-x0); e = (q[1]//S2-z0)*w_+(q[0]//S2-x0)
    dist, pred = dijkstra(G_, indices=s, return_predecessors=True)
    if not np.isfinite(dist[e]) or dist[e] > 5e5: raise SystemExit(f'경로 없음 {p}->{q} 비용 {dist[e]}')
    path = []; k = e
    while k != s and k >= 0: path.append(k); k = pred[k]
    path.append(s); path = path[::-1]
    return [((k % w_+x0)*S2, (k//w_+z0)*S2) for k in path]
def smooth_resample(pts, sig=4):
    P = np.array(pts, np.float32)
    P = nd.gaussian_filter1d(P, sig, axis=0, mode='nearest')
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    s = np.arange(0, d[-1], 1.0)
    return np.stack([np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], -1)
def vent(theta, extra=5):
    for r in range(250, 900):
        x = int(round(CX+r*np.cos(np.deg2rad(theta)))); z = int(round(CZ+r*np.sin(np.deg2rad(theta))))
        if not nd.binary_dilation(m0, iterations=2)[z, x] if False else not m0[z, x]:
            r2 = r+extra
            return (int(round(CX+r2*np.cos(np.deg2rad(theta)))), int(round(CZ+r2*np.sin(np.deg2rad(theta)))))
    raise SystemExit('분출구 못 찾음')
REACH = {
    'E': dict(wp=[(1722, 1574), (1742, 1468), (1652, 1310), (1602, 1185), (1583, 1092)], kind='main', end_pool=62, start_pool=67),
    'S': dict(wp=[(1684, 1598), (1598, 1562), (1482, 1536), (1384, 1548), (1300, 1622), (1296, 1738), (1262, 1796)], kind='main', end_pool=66, start_pool=67),
    'W': dict(wp=[(1124, 1786), (1040, 1690), (962, 1586), (862, 1664), (748, 1826), (684, 1778)], kind='main', end_pool=64, start_pool=None),
    'W2': dict(wp=[(628, 1748), (598, 1660), (622, 1520), (682, 1400), (712, 1310)], kind='main', end_pool=54, start_pool=64),
}
v2 = vent(36, 6); v4 = vent(113, 6)
REACH['V2'] = dict(wp=[v2, (1468, 1452), (1452, 1538)], kind='stem', end_pool=None, start_pool=None, parent='S')
REACH['V4'] = dict(wp=[v4, (925, 1530), (945, 1590)], kind='stem', end_pool=None, start_pool=None, parent='W')
log('분출구', v2, v4)
FREE = ~BAD[::S2, ::S2]
_, (fz, fx) = nd.distance_transform_edt(~FREE, return_indices=True)
def snap(p):
    cz2, cx2 = p[1]//S2, p[0]//S2
    return (int(fx[cz2, cx2])*S2, int(fz[cz2, cx2])*S2)
SNAPS = {}
PATH = {}
for k, R in REACH.items():
    new = []
    for j, p in enumerate(R['wp']):
        q = snap(p) if (0 < j < len(R['wp'])-1 or not LAVA_EX[p[1], p[0]]) else p
        if q != p: SNAPS.setdefault(k, []).append((p, q))
        new.append(q)
    R['wp'] = new
    pts = []
    for a, b in zip(R['wp'][:-1], R['wp'][1:]):
        seg = route(a, b)
        pts += seg if not pts else seg[1:]
    P_ = smooth_resample(pts, 4 if R['kind'] == 'main' else 3)
    # 끝을 이어 쓸 기존 용암(웅덩이)까지 늘림: 끝점에서 가장 가까운 기존 용암 칸 + 2칸 안쪽
    def extend(P_, at_end):
        e = P_[-1] if at_end else P_[0]
        x, z = int(round(e[0])), int(round(e[1]))
        sub = lava0[z-40:z+41, x-40:x+41]
        if not sub.any(): return P_
        zz2, xx2 = np.nonzero(sub); d2 = np.hypot(zz2-40, xx2-40); j = int(np.argmin(d2))
        tx, tz = x-40+xx2[j], z-40+zz2[j]
        L_ = np.hypot(tx-e[0], tz-e[1])
        if L_ < 0.5: return P_
        ux, uz = (tx-e[0])/L_, (tz-e[1])/L_
        ext = np.array([[e[0]+ux*s_, e[1]+uz*s_] for s_ in np.arange(1, L_+2.5, 1.0)])
        return np.vstack([P_, ext]) if at_end else np.vstack([ext[::-1], P_])
    if R.get('parent') and R['parent'] in PATH:      # 분출구 줄기 끝 → 부모 갈래 중심선 가장 가까운 점까지
        Pp = PATH[R['parent']]; e = P_[-1]; j = int(np.argmin(np.hypot(*(Pp-e).T))); tgt = Pp[j]
        L_ = float(np.hypot(*(tgt-e)))
        if L_ > 0.5: P_ = np.vstack([P_, [e+(tgt-e)*s_/L_ for s_ in np.arange(1, L_+1, 1.0)]])
    if R.get('end_pool') is not None: P_ = extend(P_, True)
    if R.get('start_pool') is not None: P_ = extend(P_, False)
    nP = len(P_); tg_ = np.gradient(P_, axis=0); tg_ /= np.hypot(tg_[:, 0], tg_[:, 1])[:, None]+1e-9
    r_ = np.random.default_rng(900+len(PATH)).standard_normal(nP+120); wig = nd.gaussian_filter1d(r_, 9)[60:60+nP]; wig /= wig.std()+1e-9
    taper_ = np.clip(np.minimum(np.arange(nP), nP-1-np.arange(nP))/25.0, 0, 1)
    amp = 3.0 if R['kind'] == 'stem' else 2.5
    P_ = P_+np.stack([-tg_[:, 1], tg_[:, 0]], -1)*(amp*wig*taper_)[:, None]
    PATH[k] = P_
    log(k, '길이', len(PATH[k]), '옮긴 경유점', SNAPS.get(k))

# ------------------------------------------------------------------ 폭·용암면
def along_noise(n, sig, seed):
    r = np.random.default_rng(seed).standard_normal(n+200)
    v = nd.gaussian_filter1d(r, sig)[100:100+n]; v = (v-v.min())/(v.max()-v.min()+1e-9); return v
INFO = {}
for i, (k, R) in enumerate(REACH.items()):
    P = PATH[k]; n = len(P)
    u = along_noise(n, 22, 100+i)
    wdt = 4+8*u if R['kind'] == 'main' else 3+4*u
    taper = np.minimum(1, np.minimum(np.arange(n), n-1-np.arange(n))/25.0)    # 끝은 조금 좁게(웅덩이 연결부 제외)
    wdt = np.maximum(3, wdt*(0.75+0.25*taper))
    xi = np.clip(P[:, 0].round().astype(int), 0, W-1); zi = np.clip(P[:, 1].round().astype(int), 0, H-1)
    gp = np.array([np.percentile(g[max(0, z-int(w_/2)-1):z+int(w_/2)+2, max(0, x-int(w_/2)-1):x+int(w_/2)+2][~lava0[max(0, z-int(w_/2)-1):z+int(w_/2)+2, max(0, x-int(w_/2)-1):x+int(w_/2)+2]], 15)
                   if (~lava0[max(0, z-int(w_/2)-1):z+int(w_/2)+2, max(0, x-int(w_/2)-1):x+int(w_/2)+2]).any() else g[z, x] for x, z, w_ in zip(xi, zi, wdt)])
    gp = nd.median_filter(gp, 9, mode='nearest')
    INFO[k] = dict(P=P, w=wdt, gp=gp, xi=xi, zi=zi)
def levels(gp, start=None, end=None, floor_=None, minlen=22, maxfall=4):
    n = len(gp); L = np.zeros(n, np.int32)
    cur = int(gp[0])-1 if start is None else min(start, int(gp[0])-1)
    if floor_ is not None: cur = max(cur, floor_)
    s0 = 0
    for i in range(n):
        t = int(gp[i])-1
        if floor_ is not None: t = max(t, floor_)
        if (t < cur-1 and i-s0 >= minlen) or t < cur-2:
            cur = max(t, cur-maxfall); s0 = i
        L[i] = cur
    if end is not None:
        for i in range(n-1, -1, -1):
            k = (n-1-i)//minlen
            L[i] = min(L[i], end+maxfall*(k+1))
        L = np.minimum.accumulate(L)
        if floor_ is not None: L = np.maximum(L, floor_)
    return L
for k in ('E', 'S', 'W', 'W2'):
    R = REACH[k]; I = INFO[k]
    I['L'] = levels(I['gp'], start=R['start_pool'], end=R['end_pool'])
# W 는 W2 와 서남 웅덩이(Y64)로 이어짐 → W 끝 ≥ 64 는 levels end 로 맞춤.  분출구 줄기: 부모 줄기 합류점 용암면 이상
for k in ('V2', 'V4'):
    R = REACH[k]; I = INFO[k]; Pp = INFO[R['parent']]
    e = I['P'][-1]; j = int(np.argmin(np.hypot(*(Pp['P']-e).T)))
    lp = int(Pp['L'][j])
    I['L'] = levels(I['gp'], end=lp, floor_=lp)
    I['join'] = (j, lp)
for k, I in INFO.items():
    ch = np.nonzero(np.diff(I['L']))[0]
    log(k, '용암면', [int(I['L'][0])]+[int(I['L'][c+1]) for c in ch], '낙차 자리', len(ch), '폭', round(float(I['w'].min()), 1), '–', round(float(I['w'].max()), 1),
        '깎는 깊이 최대', int((I['gp']-I['L']).max()), '@', [int(I['xi'][np.argmax(I['gp']-I['L'])]), int(I['zi'][np.argmax(I['gp']-I['L'])])], '돋움 최대', int((I['L']+1-I['gp']).max()))

# ------------------------------------------------------------------ 래스터: 가장 가까운 중심선 점
SEED = np.zeros((H, W), np.int32)   # 1-based 전역 점 번호
GL = []; off = 0
for ki, (k, I) in enumerate(INFO.items()):
    n = len(I['P'])
    for i in range(n):
        x, z = int(I['xi'][i]), int(I['zi'][i])
        if SEED[z, x] == 0: SEED[z, x] = off+i+1
    GL.append((k, off, n)); off += n
ALLP = np.concatenate([INFO[k]['P'] for k in INFO]); ALLW = np.concatenate([INFO[k]['w'] for k in INFO]); ALLL = np.concatenate([INFO[k]['L'] for k in INFO])
ALLK = np.concatenate([np.full(len(INFO[k]['P']), i) for i, k in enumerate(INFO)])
dist, (iz, ix) = nd.distance_transform_edt(SEED == 0, return_indices=True)
near = SEED[iz, ix]-1
halfw = ALLW[near]/2.0
edge = 1.3*N3+0.6*N2
CH = (dist <= np.maximum(halfw+edge, 1.75)) & (dist < 9)
# 옆 웅덩이: 굽이 바깥쪽에 4–7 반지름 덩어리
POOLS = []
for k in ('E', 'S', 'W', 'W2'):
    I = INFO[k]; P = I['P']; n = len(P)
    for frac in (0.3, 0.72) if k in ('E', 'W') else (0.5,):
        i = int(frac*n); tng = P[min(n-1, i+5)]-P[max(0, i-5)]; tng /= np.hypot(*tng)+1e-9
        nrm = np.array([-tng[1], tng[0]])*(1 if (i % 2) else -1)
        r = 4+3*RNG.random(); c = P[i]+nrm*(I['w'][i]/2+r*0.6)
        POOLS.append((float(c[0]), float(c[1]), float(r), k, i))
ZZ, XX = np.mgrid[0:H, 0:W]
POOLM = np.zeros((H, W), bool); POOLLV = np.zeros((H, W), np.int32)
for (cx, cz, r, k, i) in POOLS:
    x0, x1, z0, z1 = int(cx-r-4), int(cx+r+5), int(cz-r-4), int(cz+r+5)
    sub = np.hypot(XX[z0:z1, x0:x1]-cx, ZZ[z0:z1, x0:x1]-cz) <= r+1.2*N3[z0:z1, x0:x1]
    POOLM[z0:z1, x0:x1] |= sub; POOLLV[z0:z1, x0:x1][sub] = INFO[k]['L'][i]
# 섬·갈라짐: 넓은 곳(폭 ≥ 9)에서 4곳, 그중 1곳은 긴 섬(갈라짐)
ISLM = np.zeros((H, W), bool)
cand = [(k, i) for k in ('E', 'S', 'W', 'W2') for i in range(30, len(INFO[k]['P'])-30, 9) if INFO[k]['w'][i] >= 9.0]
RNG.shuffle(cand)
chosen = []
for (k, i) in cand:
    if all(np.hypot(*(INFO[k]['P'][i]-INFO[k2]['P'][i2])) > 140 for k2, i2 in chosen): chosen.append((k, i))
    if len(chosen) >= 5: break
ISLES = []
for j, (k, i) in enumerate(chosen):
    I = INFO[k]; P = I['P']; c = P[i]; tng = P[min(len(P)-1, i+6)]-P[max(0, i-6)]; tng /= np.hypot(*tng)+1e-9
    ln = 16 if j == 0 else 5+4*RNG.random(); wd = min(3.5, I['w'][i]/2-2.2) if j == 0 else 1.3+0.8*RNG.random()
    x0, x1, z0, z1 = int(c[0]-ln-4), int(c[0]+ln+5), int(c[1]-ln-4), int(c[1]+ln+5)
    dx = XX[z0:z1, x0:x1]-c[0]; dz = ZZ[z0:z1, x0:x1]-c[1]
    a = dx*tng[0]+dz*tng[1]; b = -dx*tng[1]+dz*tng[0]
    sub = (a/ln)**2+(b/wd)**2 <= 1+0.25*N2[z0:z1, x0:x1]
    ISLM[z0:z1, x0:x1] |= sub
    ISLES.append(dict(줄기=k, 점=int(i), 중심=[int(c[0]), int(c[1])], 길이=round(2*ln, 1), 폭=round(2*wd, 1), 갈라짐=(j == 0)))
CH = (CH | POOLM) & ~ISLM
LV = np.where(POOLM & ~((dist <= np.maximum(halfw+edge, 1.75)) & (dist < 9)), POOLLV, ALLL[near]).astype(np.int32)
# 잠금·물·기존 용암
CH &= ~FB & (WD >= 17) & ~lava0
lab, n = nd.label(CH)
sz = np.bincount(lab.ravel()); CH &= sz[lab] >= 12
ISLM &= nd.binary_dilation(CH, iterations=2)
log('용암 칸', int(CH.sum()), '섬', int(ISLM.sum()), '옆 웅덩이', len(POOLS))
# 이어짐: 새 용암 + 기존 용암(4이웃·8이웃) 덩어리
labc, nc = nd.label(CH, structure=np.ones((3, 3)))
szc = np.bincount(labc.ravel())[1:]
laba, na = nd.label(CH | lava0, structure=np.ones((3, 3)))
comps = sorted(set(laba[CH].tolist()))
CONN = dict(새용암덩어리=int(nc), 새용암덩어리_크기=sorted(szc.tolist(), reverse=True)[:12], 기존과합친덩어리=len(comps),
            덩어리별=[dict(칸=int((laba == c).sum()), 새칸=int(((laba == c) & CH).sum()), 기존칸=int(((laba == c) & lava0).sum())) for c in comps])
log('이어짐', CONN)

# ------------------------------------------------------------------ 단면
de = nd.distance_transform_edt(CH)
FLR = LV-np.clip(1+(de >= 2).astype(int)+((de >= 3.5) & (N6 > -0.3)).astype(int), 1, 3)
# 둑·깎기·돋움: 용암까지 거리 dd, 가장 가까운 용암 칸의 용암면 LVN
dch, (jz, jx) = nd.distance_transform_edt(~CH, return_indices=True)
LVN = LV[jz, jx]
# 지형 기울기 → 전이 폭(완만·낮을수록 넓게): 2–6
gy_, gx_ = np.gradient(gsm); slope = np.hypot(gx_, gy_)
ALLU = np.concatenate([along_noise(len(INFO[k]['P']), 7, 300+i) for i, k in enumerate(INFO)])      # 천을 따라 15–25칸마다 바뀌는 폭
tw = np.clip(0.8+5.6*ALLU[near]+1.1*N6+0.6*N3-1.6*np.clip(slope/0.8, 0, 1), 0, 6)               # 완만할수록 넓게, 천 따라 2–6, 군데군데 끊김
# 천 양쪽을 따로: 왼쪽·오른쪽마다 25–35칸 주기로 '전이 없음(둑만)'과 '식은 용암 혀(7–11칸)'가 번갈아
ALLT = np.concatenate([np.gradient(INFO[k]['P'], axis=0) for k in INFO])
tg = ALLT[near]; side = np.sign((XX-ALLP[near, 0])*tg[..., 1]-(ZZ-ALLP[near, 1])*tg[..., 0])
def side_pattern(n, seed):
    # 혀(12–20칸)와 혀 아닌 구간(14–26칸: 전이 없음 또는 보통 2–6)이 번갈아 → 64칸 안에 늘 폭이 크게 바뀜
    r = np.random.default_rng(seed); st = np.zeros(n, np.int8); i = 0; tongue = bool(r.random() < 0.5)
    while i < n:
        L_ = int(r.integers(12, 21)) if tongue else int(r.integers(14, 27))
        st[i:i+L_] = 2 if tongue else (0 if r.random() < 0.45 else 1); i += L_; tongue = not tongue
    return st
SL = np.concatenate([side_pattern(len(INFO[k]['P']), 500+i) for i, k in enumerate(INFO)])
SR = np.concatenate([side_pattern(len(INFO[k]['P']), 600+i) for i, k in enumerate(INFO)])
stt = np.where(side >= 0, SL[near], SR[near])
u2 = stt
TONGUE = (stt == 2) & (slope < 0.9)                                                 # 식은 용암 혀(옛 넘침)
GAP = (stt == 0) | ((stt == 2) & ~TONGUE)                                           # 전이 없음(둑만)
tw = np.where(GAP, 0, tw)
tw = np.where(TONGUE, np.clip(8.5+1.8*N3, 7, 11), tw)
bw = np.clip(1.4+0.7*N6+0.5*N3, 1, 2.6)
BANK = (~CH) & (dch <= bw) & (dch > 0)
TRANS = (~CH) & (~BANK) & (dch <= bw+tw)
# 깎기: 둑 바깥은 경사 1:1 로 내려 골짜기(깊은 곳만)
NT = np.full((H, W), -999, np.int32)
ZONE = np.zeros((H, W), bool)
cutlim = LVN+1+np.floor((0.75+0.35*np.clip(N16, -1.5, 1.5))*np.maximum(dch-1, 0)+0.9*N3+0.5*N2).astype(np.int32)   # 1:1 안팎, 경계선은 굽게
cutlim = np.maximum(cutlim, LVN+1)                                   # 둑은 늘 용암면+1 이상
GULLY = (~CH) & (dch <= 12) & (g > cutlim)
NT[GULLY] = cutlim[GULLY]
# 둑 높이: 용암면+1 이상(낮은 곳은 돋움)
raise_ = BANK & (g < LVN+1)
NT[raise_] = (LVN+1)[raise_]
ISL_T = np.where(ISLM, LV[jz, jx]+1+(N3 > 0.6).astype(np.int32), -999)
NT[ISLM] = ISL_T[ISLM]
for m in (BANK, TRANS, GULLY, ISLM, CH): ZONE |= m
ZONE &= ~FB
NT[~ZONE] = -999
CH &= ZONE
# 재질(굽은 무리, 점 섞임 없음)
MAT = np.zeros((H, W), np.uint8)
blob1 = nd.gaussian_filter(N3, 1.0); blob2 = nd.gaussian_filter(N6, 1.0)
bankm = np.where(blob2 > 0.55, 2, 1)                              # 흑암 무리 / 현무암
bankm = np.where((dch <= 1.01) & (blob1 > 1.0), 4, bankm)          # 물가 마그마 조각
bankm = np.where((dch <= 1.01) & (blob1 < -1.55) & (N2 > 0.8), 5, bankm)  # 흑요석 드물게
MAT[BANK | ISLM] = bankm[BANK | ISLM]
tfrac = (dch-bw)/np.maximum(tw, 1)
tm = np.where(tfrac < 0.45+0.25*N16, np.where(blob2 > -0.25, 1, 6), np.where(N6+0.6*N3 > 0.2-0.9*(1-tfrac), 6, 0))   # 현무암 → 응회암 무리 → 둘레 그대로
tm = np.where(TONGUE & (tfrac < 0.85+0.2*N3), np.where(blob2 > 0.6, 2, 1), tm)                                           # 혀는 현무암(흑암 무리)
MAT[TRANS] = tm[TRANS]
MAT[GULLY & ~BANK & ~TRANS] = 7
MAT[CH] = np.where(blob1 > 0.9, 4, np.where(blob2 > 0.2, 2, 1))[CH]   # 바닥(용암 밑)
MAT[~ZONE] = 0
# 각도·고리 지표
cz_, cx_ = np.nonzero(CH)
ang = (np.rad2deg(np.arctan2(cz_-CZ, cx_-CX)) % 360)
hist = np.bincount((ang//1).astype(int), minlength=360) > 0
covered = int(hist.sum())
# 가장 긴 연속 각도 구간(0/360 이음)
hh = np.r_[hist, hist]; best = cur = 0
for v in hh:
    cur = cur+1 if v else 0; best = max(best, cur)
rad = np.hypot(cz_-CZ, cx_-CX)
mainpts = np.concatenate([INFO[k]['P'] for k in ('E', 'S', 'W', 'W2')])
rp = np.hypot(mainpts[:, 0]-CX, mainpts[:, 1]-CZ)
ring = dict(용암칸_반지름_평균=round(float(rad.mean()), 1), 표준편차=round(float(rad.std()), 1), 비=round(float(rad.std()/rad.mean()), 3),
            본류중심선_반지름_평균=round(float(rp.mean()), 1), 본류중심선_표준편차=round(float(rp.std()), 1), 본류중심선_비=round(float(rp.std()/rp.mean()), 3))
log('각도 덮음(1° 칸)', covered, '최장 연속', min(best, 360), '고리', ring)
np.savez_compressed(ED/'06-4_설계.npz', CH=CH, LV=LV.astype(np.int16), FLR=FLR.astype(np.int16), ISL=ISLM, BANK=BANK, TRANS=TRANS, GULLY=GULLY, NT=NT.astype(np.int16),
                    MAT=MAT, ZONE=ZONE, LVN=LVN.astype(np.int16), DCH=np.minimum(dch, 255).astype(np.uint8))
rep = dict(이어짐=CONN, 분출구=dict(V2=v2, V4=v4), 줄기={k: dict(길이=len(INFO[k]['P']), 폭=[round(float(INFO[k]['w'].min()), 1), round(float(INFO[k]['w'].max()), 1)],
                                              용암면=[int(INFO[k]['L'][0])]+[int(INFO[k]['L'][c+1]) for c in np.nonzero(np.diff(INFO[k]['L']))[0]],
                                              낙차자리=[[int(INFO[k]['xi'][c+1]), int(INFO[k]['zi'][c+1]), int(INFO[k]['L'][c]), int(INFO[k]['L'][c+1])] for c in np.nonzero(np.diff(INFO[k]['L']))[0]],
                                              시작=[int(INFO[k]['xi'][0]), int(INFO[k]['zi'][0])], 끝=[int(INFO[k]['xi'][-1]), int(INFO[k]['zi'][-1])],
                                              중심선=[[int(a), int(b)] for a, b in zip(INFO[k]['xi'][::10], INFO[k]['zi'][::10])]) for k in INFO},
           섬=ISLES, 옆웅덩이=[dict(중심=[int(a), int(b)], 반지름=round(r, 1), 줄기=k) for a, b, r, k, i in POOLS],
           용암칸=int(CH.sum()), 섬칸=int(ISLM.sum()), 둑칸=int((BANK & ZONE).sum()), 전이칸=int((TRANS & ZONE).sum()), 깎은칸=int((GULLY & ZONE).sum()), 돋운칸=int((raise_ & ZONE).sum()),
           각도=dict(덮은_1도칸=covered, 최장연속=min(best, 360)), 고리=ring)
(QA/'06-4_설계.json').write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding='utf8')
# 그림
from PIL import Image, ImageDraw
t = np.clip((g.astype(np.float32)-50)/120, 0, 1); gy2, gx2 = np.gradient(g.astype(np.float32)); s = np.clip(0.7+(-gx2-gy2)*0.3, 0.3, 1.2)
rgb = np.stack([0.35+0.5*t, 0.42+0.35*t, 0.3+0.4*t], -1)*s[..., None]
rgb = (np.clip(rgb, 0, 1)*255).astype(np.uint8)
rgb[FB] = (rgb[FB]*0.6).astype(np.uint8); rgb[water0] = (30, 60, 200); rgb[WD < 17] = (rgb[WD < 17]*0.5+np.array([40, 60, 160])).astype(np.uint8)
rgb[lava0] = (200, 70, 0)
pal = {1: (60, 60, 66), 2: (30, 28, 34), 3: (95, 95, 100), 4: (160, 60, 20), 5: (40, 10, 60), 6: (120, 125, 115), 7: (150, 140, 120)}
for k_, c in pal.items(): rgb[ZONE & (MAT == k_) & ~CH] = c
rgb[CH] = (255, 120, 0)
im = Image.fromarray(rgb)
d = ImageDraw.Draw(im)
for k, I in INFO.items():
    for c in np.nonzero(np.diff(I['L']))[0]:
        x, z = int(I['xi'][c+1]), int(I['zi'][c+1]); d.ellipse([x-5, z-5, x+5, z+5], outline=(255, 255, 0), width=2)
    d.text((int(I['xi'][len(I['xi'])//2])+8, int(I['zi'][len(I['zi'])//2])), k, fill=(255, 255, 255))
im.crop((450, 950, 1850, 1900)).save(PV/'06-4_설계.png')
im.crop((200, 200, 2000, 2400)).resize((900, 1100)).save(PV/'06-4_설계_전체.png')
log('끝')
