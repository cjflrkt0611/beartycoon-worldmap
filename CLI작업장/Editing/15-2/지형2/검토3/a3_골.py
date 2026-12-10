"""독립 검토 a3: 골 중심선을 같은 식·같은 씨앗으로 다시 그려(설계 스크립트는 돌리지 않음) 바닥 높이 단면, 거꾸로 오르는 곳, 골 끝~구멍 사이 땅. 읽기만."""
import os, json, numpy as np
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
s = np.load(os.path.join(UP, '빈1', '설계.npz')); G = s['G'].astype(float); NEW = s['NEW'].astype(float); BED = s['BED']; PROT = s['PROT']; WLV = s['WLV']
BX0, BZ0 = [int(v) for v in s['origin']]; SZ, SX = G.shape
fl = np.load(os.path.join(HERE, 'a2_빈1_흐름.npz')); L1 = fl['L1']; F1 = fl['F1']; HOLE = fl['HOLE']; L0 = fl['L0']
def sstep(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def path(ctrl, seed, amp, sig=30.0, step=2.0):
    P = np.array(ctrl, float); seg = []
    for a, b in zip(P[:-1], P[1:]):
        k = max(int(np.hypot(*(b-a))/step), 1); seg.append(a+(b-a)*np.linspace(0, 1, k, endpoint=False)[:, None])
    seg.append(P[-1:]); Q = np.vstack(seg); Q = nd.gaussian_filter1d(Q, 10, axis=0, mode='nearest')
    dv = np.gradient(Q, axis=0); dv /= np.linalg.norm(dv, axis=1, keepdims=True)+1e-9; nrm = np.c_[-dv[:, 1], dv[:, 0]]
    m = len(Q); g = np.random.default_rng(seed)
    o = nd.gaussian_filter1d(g.standard_normal(m), sig/step, mode='nearest'); o = o/(o.std()+1e-9)*amp
    o2 = nd.gaussian_filter1d(g.standard_normal(m), 4/step, mode='nearest'); o2 = o2/(o2.std()+1e-9)*amp*0.15
    i_ = np.arange(m); tp_ = sstep(i_/12)*sstep((m-1-i_)/12)
    return Q+nrm*((o+o2)*tp_)[:, None]
def at(M, x, z): return M[int(np.clip(round(z)-BZ0, 0, SZ-1)), int(np.clip(round(x)-BX0, 0, SX-1))]
PS = PROT & ~HOLE; dP = nd.distance_transform_edt(~PS)
GULLY = [('북', [(3292, 1985), (3302, 2080), (3276, 2180), (3252, 2262), (3238, 2292)], 61, 14),
         ('북동', [(3482, 1995), (3415, 2088), (3350, 2172), (3292, 2242), (3254, 2294)], 62, 16),
         ('남서', [(3042, 2492), (3108, 2452), (3172, 2420), (3210, 2386), (3228, 2356)], 63, 7)]
ZZ, XX = np.mgrid[BZ0:BZ0+SZ, BX0:BX0+SX]; rr = np.hypot(XX-3230, ZZ-2324)
out = {}
for nm_, ctrl, sd, amp in GULLY:
    Q = path(ctrl, sd, amp)
    k = next((i for i, (x, z) in enumerate(Q) if at(dP, x, z) < 2 or at(HOLE, x, z)), len(Q)); Qs = Q[:max(k, 5)]
    # 바닥 = 중심선 둘레 반지름 3칸 안 최저
    floor = []; orig = []
    for x, z in Qs:
        iz, ix = int(round(z))-BZ0, int(round(x))-BX0
        sl = (slice(max(iz-3, 0), iz+4), slice(max(ix-3, 0), ix+4)); floor.append(NEW[sl].min()); orig.append(G[sl].min())
    floor = np.array(floor); orig = np.array(orig)
    rise = np.diff(floor)   # 하류로 갈수록 +면 거꾸로 오름
    # 연속 오르막 구간: 하류 쪽으로 가며 바닥 누적 최소보다 높아지는 칸
    cm = np.minimum.accumulate(floor); up = floor-cm
    o = dict(점수=len(Qs), 길이=int(len(Qs)*2), 시작=[int(Qs[0][0]), int(Qs[0][1])], 끝=[int(Qs[-1][0]), int(Qs[-1][1])], 끝_구멍중심거리=round(float(np.hypot(Qs[-1][0]-3230, Qs[-1][1]-2324)), 1),
             바닥_시작=int(floor[0]), 바닥_끝=int(floor[-1]), 원래바닥_끝=int(orig[-1]), 거꾸로오름_1칸이상_점=int((rise >= 1).sum()), 거꾸로오름_최대=int(rise.max()),
             누적최소보다높은_최대=int(up.max()), 누적최소보다_2칸이상높은점=int((up >= 2).sum()),
             깊이_원래대비_평균=round(float((orig-floor).mean()), 2), 깊이_최대=int((orig-floor).max()),
             끝_빠지는곳=int(L1[int(round(Qs[-1][1]))-BZ0, int(round(Qs[-1][0]))-BX0]), 끝_물높이=float(F1[int(round(Qs[-1][1]))-BZ0, int(round(Qs[-1][0]))-BX0]))
    # 바닥 단면 20점 간격
    o['바닥단면(20점마다)'] = [int(v) for v in floor[::20]]+[int(floor[-1])]
    o['원래단면(20점마다)'] = [int(v) for v in orig[::20]]+[int(orig[-1])]
    # 골 끝에서 구멍 가장자리까지 곧게: 땅 높이
    ex, ez = Qs[-1]; hz = np.nonzero(HOLE); dd = np.hypot(XX[hz]-ex, ZZ[hz]-ez); j = np.argmin(dd); tx, tz = XX[hz][j], ZZ[hz][j]
    n = int(np.hypot(tx-ex, tz-ez)); line = [int(at(NEW, ex+(tx-ex)*t/n, ez+(tz-ez)*t/n)) for t in range(n+1)] if n else []
    o['끝→구멍가장자리_거리'] = n; o['끝→구멍가장자리_땅(새)'] = line
    o['끝→구멍가장자리_PROT'] = [int(at(PROT, ex+(tx-ex)*t/n, ez+(tz-ez)*t/n)) for t in range(n+1)] if n else []
    out[nm_] = o
    print(nm_, json.dumps(o, ensure_ascii=False))
# 골 바닥(BED) 조각별: 크기, 끝 칸에서 어디로 빠지나
bl, nb = nd.label(BED, np.ones((3, 3), bool)); pcs = []
for i in range(1, nb+1):
    m = bl == i; zz_, xx_ = np.nonzero(m)
    pcs.append(dict(칸=int(m.sum()), 가운데=[int(BX0+xx_.mean()), int(BZ0+zz_.mean())], 높이=[int(NEW[m].min()), int(NEW[m].max())], 빠지는곳={str(k): int(v) for k, v in zip(*np.unique(L1[m], return_counts=True))}))
out['골바닥조각'] = sorted(pcs, key=lambda d: -d['칸'])
print(json.dumps(out['골바닥조각'], ensure_ascii=False))
# 구멍으로 새로 빠지게 된 땅이 어디인가(전엔 다른 곳)
nh = (L1 == 1) & (L0 != 1); zz_, xx_ = np.nonzero(nh)
out['구멍으로새로빠지는칸'] = dict(칸=int(nh.sum()), x범위=[int(BX0+xx_.min()), int(BX0+xx_.max())] if nh.any() else None, z범위=[int(BZ0+zz_.min()), int(BZ0+zz_.max())] if nh.any() else None)
lost = (L1 != 1) & (L0 == 1); out['구멍으로빠지다가_다른곳으로'] = int(lost.sum())
print(out['구멍으로새로빠지는칸'], out['구멍으로빠지다가_다른곳으로'])
json.dump(out, open(os.path.join(HERE, 'a3_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
