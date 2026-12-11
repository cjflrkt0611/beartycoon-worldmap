"""16-0 설계시안 3번: 가운데 들 새 동선·흙길 설계(읽기만, 세계 쓰기 0).
입력 판독_가운데들.npz(c1_판독.py). 출력 설계_가운데들길.npz(길 칸·높이·턱), 설계_가운데들길.json(노선·수치), 그림은 p2.
방식: 1칸 격자 다익스트라(8방향). 이웃 칸 높이 차 2 이상은 못 지나감(한 칸에 1단까지), 1단은 벌점.
 못 지나감: 물(+2칸), 인공 블록(+3칸), 설치 상자(+6칸), 가운데 들 소재 18곳(반지름+20, 큰 구멍은 테두리 밖 125),
           15-2 망루·틈·봉화탑(반지름 30–45), 잔디·흙·회백토가 아닌 윗면(돌·자갈·모래 등).
 벌점: 1단 오르내림, 나무 밑, 거친 흙, 낮은 주파수 잡음(곧은 길 방지).
 노선마다 들를 점(전망 자리·못가·등성이)을 차례로 잇는다. 노선 폭 2–4칸(굽이에서 넓어지고 좁아짐).
python -I -X utf8 p1_가운데들길.py"""
import sys, json, math
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
import c0_공통 as C
d = np.load(C.HERE/'판독_가운데들.npz'); X0, Z0, X1, Z1 = [int(v) for v in d['box']]
HG = d['hg'].astype(np.int32); WY = d['wy']; TREE = d['tree']; TRUNK = d['trunk']; ART = d['art']; PATH = d['path']; TOP = d['top']; NAMES = d['names']
SZ, SX = HG.shape
zz, xx = np.mgrid[0:SZ, 0:SX]; WX = xx+X0; WZ = zz+Z0
topn = NAMES[TOP]
OKTOP = np.isin(topn, ['grass_block', 'dirt', 'podzol', 'rooted_dirt', 'coarse_dirt', 'dirt_path'])
COARSE = topn == 'coarse_dirt'
WET = (WY > HG)
NEARP = nd.binary_dilation(PATH, iterations=2)
ROADART = ART & NEARP & np.isin(topn, ['mud_brick_slab', 'mossy_cobblestone_slab', 'cobblestone_slab', 'sandstone_slab', 'smooth_sandstone_slab'])   # 큰길 턱 반블록
BLOCK = nd.binary_dilation(WET, iterations=2) | nd.binary_dilation(ART & ~ROADART, iterations=3) | (~OKTOP & ~ROADART) | nd.binary_dilation(TRUNK, iterations=1)
for e in json.load(open(C.WS/'Editing/15-2/나무2/설치상자_지금.json', encoding='utf8')):
    a, b, c, dd = e['box'][:4]
    BLOCK[max(b-6-Z0, 0):max(dd+7-Z0, 0), max(a-6-X0, 0):max(c+7-X0, 0)] = True
SOJAE = {'거인 뼈': (2740, 2088, 142), '거목 그루터기': (1848, 2348, 58), '큰 구멍': (3230, 2324, 125), '무너진 성문(옛 전장)': (2401, 2557, 71),
         '지하 묘지 영묘': (2134, 2722, 44), '왕의 거상': (1421, 2633, 51), '단풍 샘': (2498, 1410, 36), '호박 샘': (2906, 1274, 36), '분홍 샘': (2505, 1873, 35)}
EXTRA = {'부러진 망루': (1962, 2172, 45), '틈1': (1898, 2425, 32), '틈2': (2344, 2636, 32), '틈3': (1676, 2109, 32), '무너진 봉화탑': (1602, 2306, 30)}
for nm, (x, z, r) in list(SOJAE.items())+list(EXTRA.items()):
    BLOCK |= np.hypot(WX-x, WZ-z) <= r
rng = np.random.default_rng(1611)
def noise(sig, seed):
    r = np.random.default_rng(seed).standard_normal((SZ//8+2, SX//8+2)); r = nd.zoom(nd.gaussian_filter(r, sig/8), 8, order=1)[:SZ, :SX]
    return (r-r.mean())/(r.std()+1e-6)
NZ = 0.75*noise(28, 1612)+0.6*noise(70, 1613)
# 등성이 선호: 빈2 구릉에서 올린 양(설계 NEW-G)이 큰 칸일수록 싸게
CREST = np.zeros((SZ, SX), np.float32)
f2 = np.load(C.WS/'Editing/15-2/지형2/빈2_2판/설계.npz'); bx, bz = [int(v) for v in f2['origin']]; D2 = (f2['NEW']-f2['G']).astype(np.float32)
CREST[bz-Z0:bz-Z0+D2.shape[0], bx-X0:bx-X0+D2.shape[1]] = np.clip(D2/12, 0, 1)
# 지킬 곳 둘레를 따라 원호로 붙지 않게: 막힌 곳에서 가까울수록 비싸게
DB = nd.distance_transform_edt(~BLOCK)
COST0 = 1.0+0.75*np.clip(NZ, -1.2, 2.5)+1.2*TREE+2.5*COARSE+2.5*np.exp(-DB/7.0)-0.55*CREST
COST0 = np.clip(COST0, 0.3, None)
# ---------------- 노선 (들를 점 차례). 시작·끝은 기존 흙길 위 칸.
ROUTES = [
    dict(이름='동: 꺼진 땅 벼랑길', 들머리='북쪽 큰길(황혼 남쪽 가)', 날머리='로비 북동 길',
         점=[('북쪽 큰길 갈림', 3316, 1652), ('북동 골 윗머리 둑', 3468, 2005), ('골 따라 구멍 쪽(구멍 테 밖)', 3352, 2208),
             ('벼랑 밑 위 못 물가', 3495, 2330), ('벼랑 위 전망 자리', 3415, 2385), ('벼랑 밑 아래 못 물가', 3405, 2500),
             ('낮은 들', 3520, 2610), ('로비 북동 길 갈림', 3668, 2752)]),
    dict(이름='서: 밀려난 흙 등성이길', 들머리='가운데 큰길(뼈 북서)', 날머리='가운데 큰길(제단 서쪽)',
         점=[('큰길 갈림(북)', 2588, 1992), ('북서 구릉 동쪽 꼬리', 2215, 2065), ('북서 구릉 등성이 끝(전망)', 2085, 2040),
             ('가운데서 구릉 등성이', 2185, 2255), ('가운데 구릉 머리(남서 끝)', 2305, 2440), ('가운데 구릉 등성이', 2400, 2390), ('가운데 구릉 꼬리', 2490, 2360),
             ('큰길 갈림(남)', 2598, 2330)]),
]
def nearest_ok(x, z, want_path=False):
    i, j = z-Z0, x-X0; best = None
    for r in range(0, 40):
        for di in range(-r, r+1):
            for dj in range(-r, r+1):
                if max(abs(di), abs(dj)) != r: continue
                a, b = i+di, j+dj
                if not (0 <= a < SZ and 0 <= b < SX): continue
                ok = PATH[a, b] if want_path else (not BLOCK[a, b])
                if ok:
                    q = (di*di+dj*dj, a, b)
                    if best is None or q < best: best = q
        if best: return best[1], best[2]
    raise SystemExit(f'들를 점 둘레에 지날 칸 없음 {x},{z}')
def seg_path(p, q, extra_ok=None):
    (a0, b0), (a1, b1) = p, q
    pad = 260
    i0, i1 = max(min(a0, a1)-pad, 0), min(max(a0, a1)+pad, SZ-1); j0, j1 = max(min(b0, b1)-pad, 0), min(max(b0, b1)+pad, SX-1)
    H = HG[i0:i1+1, j0:j1+1]; B = BLOCK[i0:i1+1, j0:j1+1].copy(); Cc = COST0[i0:i1+1, j0:j1+1]
    if extra_ok is not None: B &= ~extra_ok[i0:i1+1, j0:j1+1]
    B[a0-i0, b0-j0] = False; B[a1-i0, b1-j0] = False
    h, w = H.shape; idx = np.arange(h*w).reshape(h, w); rows, cols, vals = [], [], []
    for di, dj in ((0, 1), (1, 0), (1, 1), (1, -1)):
        sa = (slice(max(0, -di), h-max(0, di)), slice(max(0, -dj), w-max(0, dj)))
        sb = (slice(max(0, di), h-max(0, -di) if max(0, -di) else h), slice(max(0, dj), w-max(0, -dj) if max(0, -dj) else w))
        sb = (slice(sa[0].start+di, sa[0].stop+di), slice(sa[1].start+dj, sa[1].stop+dj))
        dh = np.abs(H[sa]-H[sb]); ok = ~B[sa] & ~B[sb] & (dh <= 1)
        if di and dj:   # 대각: 옆 두 칸도 1단 이하여야
            ok &= (np.abs(H[sa]-H[(sa[0], sb[1])]) <= 1) & (np.abs(H[sa]-H[(sb[0], sa[1])]) <= 1) & ~B[(sa[0], sb[1])] & ~B[(sb[0], sa[1])]
        L_ = math.hypot(di, dj); c = L_*(0.5*(Cc[sa]+Cc[sb]))+dh*3.0
        r_ = idx[sa][ok]; c_ = idx[sb][ok]; v = c[ok]
        rows += [r_, c_]; cols += [c_, r_]; vals += [v, v]
    M = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(h*w, h*w)).tocsr()
    s = idx[a0-i0, b0-j0]; t = idx[a1-i0, b1-j0]
    dist, pred = dijkstra(M, indices=s, return_predecessors=True)
    if not np.isfinite(dist[t]): return None, None
    out = []; k = t
    while k != s and k >= 0: out.append((k//w+i0, k % w+j0)); k = pred[k]
    out.append((a0, b0)); return out[::-1], float(dist[t])
def straight_windows(Q):
    P_ = np.asarray(Q, float); c = 0
    for i in range(len(P_)-31):
        a, b = P_[i], P_[i+31]; v = b-a; L_ = np.hypot(*v)+1e-9
        if (np.abs((P_[i:i+32, 0]-a[0])*v[1]-(P_[i:i+32, 1]-a[1])*v[0])/L_).max() <= 1.0: c += 1
    return c
LVS = [1.0, 0.5, 0.0]
if len(sys.argv) > 1: LVS = [float(v) for v in sys.argv[1].split(',')]
SEEDS = int(sys.argv[2]) if len(sys.argv) > 2 else 80
def smooth_line(line, sig=6.0, seeds=None):
    seeds = seeds or SEEDS
    """8방향 격자 계단(45°·곧은 토막)을 걷어 내고 굽게: 좌표를 가우스로 다듬고 옆으로 흔든 뒤 반올림.
    1단 넘는 곳·막힌 곳은 그 둘레만 흔들기를 반으로, 그래도 안 되면 원래 칸으로. 여러 씨앗 중 곧은 32칸 토막이 가장 적은 것."""
    P_ = np.array(line, float); n = len(P_)
    S0 = nd.gaussian_filter1d(P_, sig, axis=0, mode='nearest')
    T_ = np.gradient(nd.gaussian_filter1d(S0, 4, axis=0), axis=0); T_ /= np.hypot(T_[:, 0], T_[:, 1])[:, None]+1e-9
    Nn = np.stack([-T_[:, 1], T_[:, 0]], 1)
    ramp = np.clip(np.minimum(np.arange(n), n-1-np.arange(n))/25, 0, 1)
    best = None
    for sd in range(seeds):
        g_ = np.random.default_rng(int(P_[0, 0]*7+P_[0, 1])*31+sd)
        def nz1(sg): v = nd.gaussian_filter1d(g_.standard_normal(n), sg); return v/(v.std()+1e-9)
        w_ = (2.0*nz1(7)+3.0*nz1(22))*ramp
        scale = np.ones(n); LV = LVS
        for it in range(len(LV)):
            S_ = S0+Nn*(w_*scale)[:, None]; S_[:3] = P_[:3]; S_[-3:] = P_[-3:]
            if it == len(LV)-1: S_[scale == 0] = P_[scale == 0]
            Q = np.round(S_).astype(int); Q[:, 0] = np.clip(Q[:, 0], 0, SZ-1); Q[:, 1] = np.clip(Q[:, 1], 0, SX-1)
            bad = np.zeros(n, bool)
            for i in range(n):
                a, b = Q[i]
                if BLOCK[a, b] and not PATH[a, b]: bad[i] = True
                if i and (abs(HG[a, b]-HG[Q[i-1][0], Q[i-1][1]]) > 1 or max(abs(a-Q[i-1][0]), abs(b-Q[i-1][1])) > 1): bad[i] = True
            if not bad.any(): break
            bw = nd.binary_dilation(bad, iterations=6)          # 어긋난 창만 흔들기를 한 단계씩 줄임(1 → .75 → .5 → .3 → .15 → 0)
            if it+1 < len(LV): scale[bw] = np.minimum(scale[bw], LV[it+1])
        out = []
        for i in range(n):
            a, b = int(Q[i][0]), int(Q[i][1])
            if out and (a, b) == out[-1]: continue
            if out:
                pa, pb = out[-1]
                while max(abs(a-pa), abs(b-pb)) > 1:
                    pa += int(np.sign(a-pa)); pb += int(np.sign(b-pb)); out.append((pa, pb))
            out.append((a, b))
        nb = sum(1 for k in range(1, len(out)) if abs(HG[out[k]]-HG[out[k-1]]) > 1 or (BLOCK[out[k]] and not PATH[out[k]]))
        sc = straight_windows(out)+200*nb
        if best is None or sc < best[0]: best = (sc, out, sd)
    print('  흔들기 씨앗', best[2], '점수', best[0], flush=True)
    return best[1]
res = []; CL = np.zeros((SZ, SX), np.int16)
for ri, R in enumerate(ROUTES):
    pts = []
    for k, (nm, x, z) in enumerate(R['점']):
        want = ('갈림' in nm)
        pts.append(nearest_ok(x, z, want_path=want))
    line = []; segs = []
    for k in range(len(pts)-1):
        ok = PATH.copy() if k in (0, len(pts)-2) else None
        seg, cost = seg_path(pts[k], pts[k+1], ok)
        if seg is None: raise SystemExit(f"{R['이름']} 구간 {k} 이을 수 없음")
        segs.append(dict(구간=f"{R['점'][k][0]} → {R['점'][k+1][0]}", 길이=len(seg), 값=round(cost, 1)))
        line += seg if not line else seg[1:]
    line = smooth_line(line)
    for (a, b) in line: CL[a, b] = ri+1
    res.append(dict(R, 실제점=[[int(b+X0), int(a+Z0)] for a, b in pts], 구간=segs, 중심선=[[int(b+X0), int(a+Z0)] for a, b in line]))
    print(R['이름'], '길이', len(line), [s['길이'] for s in segs], flush=True)
# ---------------- 폭 2–4: 중심선 거리 + 길이 따라 바뀌는 폭
ROAD = np.zeros((SZ, SX), bool); RID = np.zeros((SZ, SX), np.int8)
for ri, r in enumerate(res):
    line = [(z-Z0, x-X0) for x, z in r['중심선']]; n = len(line)
    wn = nd.gaussian_filter1d(np.random.default_rng(1700+ri).standard_normal(n), 25); wn = wn/(wn.std()+1e-6)
    # 굽이(방향 바뀜)에서 넓게
    P_ = np.array(line, float); dP = np.gradient(nd.gaussian_filter1d(P_, 6, axis=0), axis=0); ang = np.unwrap(np.arctan2(dP[:, 0], dP[:, 1]))
    curv = np.abs(nd.gaussian_filter1d(np.gradient(ang), 8))
    half = np.clip(1.5+0.45*wn+np.clip(curv*25, 0, 0.6), 1.0, 2.0)          # 폭 = 2*half (2–4)
    # 끝 25칸은 기존 길과 맞닿게 폭 3
    half[:25] = np.maximum(half[:25], 1.5); half[-25:] = np.maximum(half[-25:], 1.5)
    m = np.zeros((SZ, SX), bool); hm = np.zeros((SZ, SX), np.float32)
    for (a, b), hh in zip(line, half): m[a, b] = True; hm[a, b] = hh
    dist, (ia, ib) = nd.distance_transform_edt(~m, return_indices=True)
    edge = nd.gaussian_filter(np.random.default_rng(1800+ri).standard_normal((SZ, SX)), 1.2); edge /= edge.std()+1e-6
    band = (dist <= hm[ia, ib]+0.25*edge) & (dist <= 2.4)
    band &= ~BLOCK | PATH
    band &= np.abs(HG-HG[ia, ib]) <= 1                       # 옆 칸이 중심보다 2단 넘게 다르면 뺌
    band &= ~PATH                                            # 기존 길 칸은 그대로
    ROAD |= band; RID[band] = ri+1
# 이웃 길 칸 2단 이상 차이 남은 곳: 높은 쪽 칸을 뺌(중심선 칸은 남김)
for _ in range(3):
    H = np.where(ROAD, HG, -9999); mx = nd.grey_dilation(H, size=(3, 3), mode='constant', cval=-9999)
    Hn = np.where(ROAD, HG, 9999); mn = -nd.grey_dilation(-Hn, size=(3, 3), mode='constant', cval=-9999)
    bad = ROAD & ((HG-mn) >= 2) & (CL == 0)
    ROAD &= ~bad
    H = np.where(ROAD, HG, -9999); mx = nd.grey_dilation(H, size=(3, 3), mode='constant', cval=-9999)
    ROAD &= ~(ROAD & ((mx-HG) >= 2) & (CL == 0))              # 낮은 쪽 옆 칸(높은 쪽이 중심선일 때)도 뺌
H = np.where(ROAD, HG, -9999); mx = nd.grey_dilation(H, footprint=np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], bool), mode='constant', cval=-9999)
ROAD &= ~(ROAD & (mx-HG >= 2))                               # 그래도 남은 2단 낮은 칸(중심선 포함)은 뺌: 옆 칸으로 돌아감
H = np.where(ROAD, HG, -9999); mx = nd.grey_dilation(H, footprint=np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], bool), mode='constant', cval=-9999)
STEP2 = ROAD & (mx-HG >= 2)
STEP1 = ROAD & (mx-HG == 1)                                  # 낮은 쪽: 흙 + 진흙 벽돌 반블록
st = dict(길칸=int(ROAD.sum()), 턱반블록칸=int(STEP1.sum()), 이웃2단남음=int(STEP2.sum()), 나무밑칸=int((ROAD & TREE).sum()), 거친흙위칸=int((ROAD & COARSE).sum()))
for ri, r in enumerate(res):
    m = RID == ri+1; r['칸'] = int(m.sum()); line = np.array(r['중심선'])
    hs = HG[line[:, 1]-Z0, line[:, 0]-X0]; r['높이'] = [int(hs.min()), int(hs.max())]
    P_ = line.astype(float); nstr = 0; runs = []
    for i in range(len(P_)-31):
        a, b = P_[i], P_[i+31]; v = b-a; L_ = np.hypot(*v)+1e-9
        dd_ = np.abs((P_[i:i+32, 0]-a[0])*v[1]-(P_[i:i+32, 1]-a[1])*v[0])/L_
        if dd_.max() <= 1.0: nstr += 1; runs.append(i)
    r['곧은32칸창'] = nstr; r['곧은창자리'] = [r['중심선'][i] for i in runs[::8]][:12]
    r['1단오르내림수'] = int((np.abs(np.diff(hs)) == 1).sum())
print(json.dumps(st, ensure_ascii=False))
np.savez_compressed(C.HERE/'설계_가운데들길.npz', ROAD=ROAD, RID=RID, STEP1=STEP1, CL=CL, HG=HG, origin=np.array([X0, Z0]))
json.dump(dict(수치=st, 노선=res, 소재=SOJAE, 기타지킬곳=EXTRA), open(C.HERE/'설계_가운데들길.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('끝')
