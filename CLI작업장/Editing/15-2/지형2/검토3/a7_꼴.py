"""독립 검토 a7: 인위적인 꼴(곧은 턱 16칸·±1칸 32칸, 구릉 모양·방향·간격, 바위 높이·폭, 골 바닥 칠 덩이 크기·이어짐, 못 바닥 재질 섞임, 풀 격자). 읽기만."""
import os, json, collections, numpy as np
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
def fbm(shape, seed, scales, amps):
    g = np.random.default_rng(seed); o = np.zeros(shape)
    for s_, a in zip(scales, amps):
        n_ = nd.gaussian_filter(g.standard_normal(shape), s_); o += a*n_/(n_.std()+1e-9)
    return o/sum(amps)
def steps(H, k=3):
    a = np.pad(np.abs(np.diff(H, axis=0)) >= k, ((0, 1), (0, 0))); b = np.pad(np.abs(np.diff(H, axis=1)) >= k, ((0, 0), (0, 1))); return a | b
def straight(M, n=16):
    ks = [np.ones((1, n), bool), np.ones((n, 1), bool), np.eye(n, dtype=bool), np.eye(n, dtype=bool)[::-1]]
    return sum(int(nd.binary_erosion(M, k).sum()) for k in ks)
def straight_tol(M, n=32):
    """±1칸 띠 안에 n칸 이어진 줄(가로·세로): 3칸 폭 띠로 넓힌 뒤 n칸 곧은 침식."""
    a = nd.binary_dilation(M, np.ones((3, 1), bool)); b = nd.binary_dilation(M, np.ones((1, 3), bool))
    ra = nd.binary_erosion(a, np.ones((1, n), bool)) & nd.binary_erosion(nd.binary_dilation(M, np.ones((3, 1), bool)), np.ones((1, n), bool))
    # 띠 안에 실제 턱 칸이 n칸 중 80% 이상 있어야 함
    cnt_a = nd.uniform_filter(nd.binary_dilation(M, np.ones((3, 1), bool)).astype(float), (1, n)) >= 0.999
    cnt_b = nd.uniform_filter(nd.binary_dilation(M, np.ones((1, 3), bool)).astype(float), (n, 1)) >= 0.999
    return int(cnt_a.sum()), int(cnt_b.sum())
out = {}
for r in ('빈1', '빈2'):
    s = np.load(os.path.join(UP, r, '설계.npz')); G = s['G'].astype(int); N = s['NEW'].astype(int); W = s['WLV']; RK = s['ROCKM']; BED = s['BED']; CDN = s['CDN']
    BX0, BZ0 = [int(v) for v in s['origin']]; SZ, SX = G.shape; ZZ, XX = np.mgrid[BZ0:BZ0+SZ, BX0:BX0+SX]
    C = (N != G) | (W > -999); C9 = nd.binary_dilation(C, np.ones((9, 9), bool))
    o = {}
    s0, s1 = steps(G) & C9, steps(N) & C9; new = s1 & ~s0
    o['3칸턱_전'] = int(s0.sum()); o['3칸턱_후'] = int(s1.sum()); o['새3칸턱'] = int(new.sum())
    o['새3칸턱_바위칸빼고'] = int((new & ~nd.binary_dilation(RK, iterations=1)).sum())
    o['곧은16_후(새턱)'] = straight(new); o['곧은16_후(전체)'] = straight(s1)
    o['±1칸32칸_새턱(가로,세로)'] = straight_tol(new & ~nd.binary_dilation(RK, iterations=1))
    o['±1칸32칸_전체턱_후'] = straight_tol(s1); o['±1칸32칸_전체턱_전'] = straight_tol(s0)
    # 2칸 턱 곧은 줄(완만한 곳의 계단 띠)
    t2 = steps(N, 2) & ~steps(G, 2) & C9; o['새2칸턱'] = int(t2.sum()); o['새2칸턱_곧은16'] = straight(t2)
    # 등고선 띠: 바뀐 곳 안 1칸 턱 줄이 같은 높이로 나란한가 → 같은 높이 평판(3x3) 큰 덩어리
    MATN = fbm(G.shape, 77, (3, 1.2), (1, .5))
    # 바위: 덩어리별 높이·폭
    lb, n = nd.label(RK); rk = []
    for i in range(1, n+1):
        m = lb == i; h = (N-G)[m]; a = int(m.sum()); zz_, xx_ = np.nonzero(m)
        span = max(np.ptp(xx_)+1, np.ptp(zz_)+1); rk.append(dict(x=int(BX0+xx_.mean()), z=int(BZ0+zz_.mean()), 칸=a, 높이=int(h.max()), 폭=int(span), 높이나누기폭=round(float(h.max()/max(min(np.ptp(xx_)+1, np.ptp(zz_)+1), 1)), 2)))
    o['바위덩이수'] = n; o['바위_높이분포'] = collections.Counter(q['높이'] for q in rk).most_common()
    o['바위_높이≥폭(기둥꼴)'] = [q for q in rk if q['높이나누기폭'] >= 1.0]
    o['바위_목록'] = sorted(rk, key=lambda q: -q['칸'])[:30]
    # 바위 재질(설계 식): mt>1.1 이끼조약돌, >0.5 조약돌, >-0.2 안산암, 나머지 돌
    mt = MATN[RK]; o['바위재질비율'] = dict(이끼조약돌=round(float((mt > 1.1).mean()), 2), 조약돌=round(float(((mt > 0.5) & (mt <= 1.1)).mean()), 2), 안산암=round(float(((mt > -0.2) & (mt <= 0.5)).mean()), 2), 돌=round(float((mt <= -0.2).mean()), 2))
    # 바위 무더기 둘레가 평평한 땅인가(받침)
    # 못 바닥 재질
    if (W > -999).any():
        mp = MATN[W > -999]; o['못바닥재질'] = dict(점토=round(float((mp > 0.6).mean()), 2), 자갈=round(float(((mp > -0.3) & (mp <= 0.6)).mean()), 2), 진흙=round(float((mp <= -0.3).mean()), 2))
        # 3x3 창 서로 다른 재질 수
        cls = np.where(MATN > 0.6, 1, np.where(MATN > -0.3, 2, 3)); cls = np.where(W > -999, cls, 0)
        k = [nd.maximum_filter((cls == c).astype(int), 3) for c in (1, 2, 3)]; nk = sum(k); o['못바닥_3x3창_재질2종이상비율'] = round(float((nk[W > -999] >= 2).mean()), 2)
    # 골 바닥 칠: build 식 그대로(깎은 칸·steep≤3일 때만): CDN>0.45 자갈, >-0.2 거친 흙, 나머지 잔디
    if BED.any():
        Np = np.pad(N, 1, mode='edge'); steep = np.maximum(np.abs(Np[2:, 1:-1]-Np[:-2, 1:-1]), np.abs(Np[1:-1, 2:]-Np[1:-1, :-2]))
        bed = BED & (steep <= 3) & (W == -999)
        gv = bed & (CDN > 0.45); cd = bed & (CDN > -0.2) & (CDN <= 0.45); gr = bed & (CDN <= -0.2)
        o['골바닥칠'] = dict(칸=int(bed.sum()), 자갈=int(gv.sum()), 거친흙=int(cd.sum()), 잔디=int(gr.sum()))
        for nm_, M in (('자갈', gv), ('거친흙', cd), ('자갈+거친흙', gv | cd)):
            lb2, n2 = nd.label(M, np.ones((3, 3), bool)); sz = nd.sum(M, lb2, range(1, n2+1)) if n2 else np.array([0])
            o[f'{nm_}_덩이수'] = int(n2); o[f'{nm_}_덩이크기(10,50,90,최대)'] = [int(v) for v in np.percentile(sz, [10, 50, 90])]+[int(sz.max())]
            o[f'{nm_}_10칸미만덩이'] = int((sz < 10).sum())
            # 가장 긴 덩이 길이(맞모금 포함)
            if n2:
                big = np.argmax(sz)+1; zz_, xx_ = np.nonzero(lb2 == big); o[f'{nm_}_가장큰덩이_길이'] = int(max(np.ptp(xx_), np.ptp(zz_))+1); o[f'{nm_}_가장큰덩이_자리'] = [int(BX0+xx_.mean()), int(BZ0+zz_.mean())]
        # 골 바닥 칠 폭
        o['골바닥_폭(칸, 거리변환 2배 중앙)'] = round(float(np.median(nd.distance_transform_edt(BED)[BED])*2), 1)
    # 풀 격자: 바뀐 잔디 열 중 (7X+13Z)%9==0
    lat = ((XX*7+ZZ*13) % 9 == 0); o['풀격자_바뀐열중비율'] = round(float(lat[C].mean()), 3); o['풀격자_칸수(바뀐열)'] = int((lat & C & (W == -999) & ~RK).sum())
    # 격자 꼴 확인: 한 줄(z 고정)에서 풀 칸 간격
    z_ = SZ//2; xs_ = np.nonzero(lat[z_])[0]; o['풀격자_한줄간격'] = sorted(set(np.diff(xs_).tolist()))
    out[r] = o
# 구릉(빈2): D≥1 덩이별 주축 길이·폭·방향·최대높이·앞뒤 경사
s = np.load(os.path.join(UP, '빈2', '설계.npz')); G = s['G'].astype(float); N = s['NEW'].astype(float); RK = s['ROCKM']; BX0, BZ0 = [int(v) for v in s['origin']]
Dh = np.where(RK, 0, N-G); lb, n = nd.label(nd.binary_opening(Dh >= 1, np.ones((3, 3), bool))); hills = []
BXc, BZc = 2730, 2120
for i in range(1, n+1):
    m = lb == i
    if m.sum() < 300: continue
    zz_, xx_ = np.nonzero(m); w = Dh[m]; X = np.c_[xx_+BX0, zz_+BZ0].astype(float); c = (X*w[:, None]).sum(0)/w.sum()
    cov = np.cov((X-c).T, aweights=w); ev, evc = np.linalg.eigh(cov); ax = evc[:, 1]
    proj = (X-c)@ax; perp = (X-c)@evc[:, 0]
    L_ = proj.max()-proj.min(); W_ = perp.max()-perp.min()
    to_bone = np.array([BXc, BZc])-c; to_bone /= np.linalg.norm(to_bone)
    if ax@to_bone < 0: ax = -ax; proj = -proj
    ang = np.degrees(np.arctan2(ax[1], ax[0])); bang = np.degrees(np.arctan2(to_bone[1], to_bone[0]))
    # 축 따라 높이 단면(축 ±3칸 띠 최대): 뼈 반대쪽 경사 vs 뼈 쪽 경사
    band = np.abs(perp) < 4; pb = proj[band]; hb = w[band]
    bins = np.arange(np.floor(pb.min()), np.ceil(pb.max())+1, 2); prof = np.array([hb[(pb >= b0) & (pb < b0+2)].max() if ((pb >= b0) & (pb < b0+2)).any() else 0 for b0 in bins])
    k = int(np.argmax(prof)); hmax = prof[k]
    away = (bins[k]-bins[0]); toward = (bins[-1]-bins[k])
    hills.append(dict(가운데=[int(c[0]), int(c[1])], 칸=int(m.sum()), 최대높이=round(float(w.max()), 1), 길이=int(L_), 폭=int(W_), 길이나누기폭=round(float(L_/max(W_, 1)), 2),
                      긴축방향=round(float(ang), 1), 뼈방향=round(float(bang), 1), 어긋남=round(float((ang-bang+180) % 360-180), 1),
                      꼭대기에서_뼈반대끝까지=int(away), 꼭대기에서_뼈쪽끝까지=int(toward), 뼈반대쪽기울기=round(float(hmax/max(away, 1)), 3), 뼈쪽기울기=round(float(hmax/max(toward, 1)), 3)))
hills.sort(key=lambda q: -q['칸'])
cs = np.array([q['가운데'] for q in hills], float); dd = np.hypot(*(cs[:, None, :]-cs[None, :, :]).transpose(2, 0, 1)); np.fill_diagonal(dd, np.inf)
out['빈2_구릉'] = hills; out['빈2_구릉_가장가까운이웃거리'] = [int(v) for v in dd.min(1)]
# 나란함: 이웃 구릉끼리 긴축 방향 차
pa = []
for i in range(len(hills)):
    for j in range(i+1, len(hills)):
        pa.append((i, j, round(abs((hills[i]['긴축방향']-hills[j]['긴축방향']+90) % 180-90), 1), int(dd[i, j])))
out['빈2_구릉쌍_방향차_거리'] = pa
print(json.dumps(out, ensure_ascii=False))
json.dump(out, open(os.path.join(HERE, 'a7_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
