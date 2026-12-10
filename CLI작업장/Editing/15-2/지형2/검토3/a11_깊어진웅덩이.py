"""독립 검토 a11: 원래 얕은 웅덩이가 시안에서 2칸 이상으로 깊어진 곳의 자리·크기·바닥 높이. 읽기만."""
import os, json, numpy as np
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
out = {}
for r in ('빈1', '빈2'):
    s = np.load(os.path.join(UP, r, '설계.npz')); G = s['G'].astype(int); N = s['NEW'].astype(int); W = s['WLV']; BX0, BZ0 = [int(v) for v in s['origin']]
    fl = np.load(os.path.join(HERE, f'a2_{r}_흐름.npz')); P1 = fl['F1']-fl['H1']; P0 = fl['F0']-fl['H0']
    C = (N != G) | (W > -999); CHd = nd.binary_dilation(C, np.ones((5, 5), bool))
    m = (P1 >= 2) & (P0 < 2) & CHd & (W == -999)
    if r == '빈1': m &= ~fl['HOLE']
    lb, n = nd.label(m); res = []
    for i in range(1, n+1):
        k = lb == i; zz, xx = np.nonzero(k)
        res.append(dict(x=int(BX0+xx.mean()), z=int(BZ0+zz.mean()), 칸=int(k.sum()), 깊이_후=int(P1[k].max()), 깊이_전=int(P0[k].max()), 바닥_후=int(N[k].min()), 바닥_전=int(G[k].min()), 바뀐칸비율=round(float(C[k].mean()), 2)))
    res.sort(key=lambda q: -q['칸']); out[r] = dict(무리=n, 칸=int(m.sum()), 목록=res[:15])
    # 깊이 분포(바뀐 곳 둘레, 못·구멍 빼고)
    zone = CHd & (W == -999) & (~fl['HOLE'] if r == '빈1' else True)
    out[r]['깊이분포_후'] = {int(k): int(v) for k, v in zip(*np.unique(np.round(P1[zone]).astype(int), return_counts=True)) if k > 0}
    out[r]['깊이분포_전'] = {int(k): int(v) for k, v in zip(*np.unique(np.round(P0[zone]).astype(int), return_counts=True)) if k > 0}
    print(r, json.dumps(out[r], ensure_ascii=False))
json.dump(out, open(os.path.join(HERE, 'a11_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
