"""검토4 p13: 골 중심선 바닥이 하류로 가며 누적 최소보다 높아지는 점의 자리(전/후). 읽기만."""
import os, sys, json
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rd
UP = rd.HERE.parent
s = np.load(UP/'빈1_2판'/'설계.npz'); WLV = s['WLV']; BX0, BZ0 = [int(v) for v in s['origin']]; SZ, SX = WLV.shape
m = np.load(rd.HERE/'p2_빈1_지도.npz'); MX0, MZ0 = [int(v) for v in m['origin']]
o_ = (slice(BZ0-MZ0, BZ0-MZ0+SZ), slice(BX0-MX0, BX0-MX0+SX)); Ga = m['GYa'][o_].astype(int); Gb = m['GYb'][o_].astype(int)
def sstep(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def path(ctrl, seed, amp, sig=30.0, step=2.0):
    P = np.array(ctrl, float); seg = []
    for a, b in zip(P[:-1], P[1:]):
        k = max(int(np.hypot(*(b-a))/step), 1); seg.append(a+(b-a)*np.linspace(0, 1, k, endpoint=False)[:, None])
    seg.append(P[-1:]); Q = np.vstack(seg); Q = nd.gaussian_filter1d(Q, 10, axis=0, mode='nearest')
    dv = np.gradient(Q, axis=0); dv /= np.linalg.norm(dv, axis=1, keepdims=True)+1e-9; nrm = np.c_[-dv[:, 1], dv[:, 0]]
    mm_ = len(Q); g = np.random.default_rng(seed)
    o1 = nd.gaussian_filter1d(g.standard_normal(mm_), sig/step, mode='nearest'); o1 = o1/(o1.std()+1e-9)*amp
    o2 = nd.gaussian_filter1d(g.standard_normal(mm_), 4/step, mode='nearest'); o2 = o2/(o2.std()+1e-9)*amp*0.15
    i_ = np.arange(mm_); tp_ = sstep(i_/12)*sstep((mm_-1-i_)/12)
    return Q+nrm*((o1+o2)*tp_)[:, None]
GULLY = [('북', [(3292, 1985), (3302, 2080), (3276, 2180), (3252, 2262), (3238, 2292)], 61, 14),
         ('북동', [(3482, 1995), (3415, 2088), (3350, 2172), (3292, 2242), (3254, 2294)], 62, 16),
         ('남서', [(3042, 2492), (3108, 2452), (3172, 2420), (3210, 2386), (3228, 2356)], 63, 7)]
out = {}
for nm_, ctrl, sd, amp in GULLY:
    Q = path(ctrl, sd, amp); res = {}
    for st, H in (('전', Gb), ('후', np.where(WLV > -999, WLV, Ga))):
        fl = []; pts = []
        for x, z in Q:
            iz, ix = int(round(z))-BZ0, int(round(x))-BX0
            if not (0 <= iz < SZ and 0 <= ix < SX): continue
            fl.append(H[max(iz-3, 0):iz+4, max(ix-3, 0):ix+4].min()); pts.append((int(x), int(z)))
        fl = np.array(fl); up = fl-np.minimum.accumulate(fl)
        idx = np.nonzero(up >= 1)[0]
        res[st] = dict(점=len(fl), 오르막1이상_점=int(len(idx)), 오르막2이상_점=int((up >= 2).sum()), 첫점=int(idx.min()) if len(idx) else None, 끝점=int(idx.max()) if len(idx) else None,
                       자리=[pts[i] for i in idx[::4]][:10], 그곳깊이=[int(Gb[pts[i][1]-BZ0, pts[i][0]-BX0]-Ga[pts[i][1]-BZ0, pts[i][0]-BX0]) for i in idx[::4]][:10])
    out[nm_] = res
print(json.dumps(out, ensure_ascii=False))
