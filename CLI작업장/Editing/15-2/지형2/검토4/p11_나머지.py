"""검토4 p11: 나무 칸 변화(p1 차이), 같은 높이 평판(바뀐 열 안) 전/후 비교, 밋밋 타일(64칸, 높낮이 ≤10) 전/후. 읽기만."""
import os, sys, json, collections
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rd
d = np.load(rd.HERE/'p1_차이.npz'); B, A, names = d['B'], d['A'], d['names']; X, Z = d['X'], d['Z']
tree = np.array([n.endswith(('_leaves', '_log', '_wood')) for n in names])
m = tree[B] | tree[A]
out = dict(나무칸_바뀜=int(m.sum()), 나무칸_종류={f'{a}→{b}': v for (a, b), v in collections.Counter(zip(names[B[m]].tolist(), names[A[m]].tolist())).most_common(10)})
if m.any(): out['나무칸_자리'] = [[int(X[i]), int(Z[i])] for i in np.nonzero(m)[0][:20]]
UP = rd.HERE.parent
for R in ('빈1', '빈2'):
    s = np.load(UP/f'{R}_2판'/'설계.npz'); WLV = s['WLV']; BX0, BZ0 = [int(v) for v in s['origin']]; SZ, SX = WLV.shape
    mp = np.load(rd.HERE/f'p2_{R}_지도.npz'); MX0, MZ0 = [int(v) for v in mp['origin']]
    o_ = (slice(BZ0-MZ0, BZ0-MZ0+SZ), slice(BX0-MX0, BX0-MX0+SX))
    Gb, Ga = mp['GYb'][o_], mp['GYa'][o_]; CHG = mp['CHG'][o_] > 0; PW = WLV > -999
    o = {}
    for st, G in (('전', Gb), ('후', Ga)):
        best = []
        for h in np.unique(G[CHG & ~PW]):
            mm = (G == h) & CHG & ~PW; lab, k = nd.label(mm)
            if k: best += nd.sum(mm, lab, range(1, k+1)).astype(int).tolist()
        best.sort(reverse=True); o['같은높이덩이_상위_'+st] = best[:6]; o['1000칸이상_'+st] = sum(1 for v in best if v >= 1000)
    WT = mp['WTa'][o_]; WTb = mp['WTb'][o_]
    for st, G, W in (('전', Gb, WTb), ('후', np.where(PW, WLV, Ga), WT)):
        n = 0; t = 0; nc = 0
        for z0 in range(0, SZ-63, 64):
            for x0 in range(0, SX-63, 64):
                g = G[z0:z0+64, x0:x0+64]; t += 1
                if g.max()-g.min() <= 10: n += 1
        o['밋밋타일_'+st] = f'{n}/{t}'
    out[R] = o
print(json.dumps(out, ensure_ascii=False, indent=0))
json.dump(out, open(rd.HERE/'p11_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
