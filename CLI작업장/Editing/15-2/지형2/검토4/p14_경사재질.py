"""검토4 p14: 빈1·빈2 바뀐 열의 윗면 재질을 경사(이웃 4칸 최대 높이차)별로, 그리고 3×3 창 섞임(전/후). 읽기만."""
import os, sys, json, collections
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rd
UP = rd.HERE.parent
out = {}
for R in ('빈1', '빈2'):
    s = np.load(UP/f'{R}_2판'/'설계.npz'); WLV = s['WLV']; RK = s['ROCKM']; BX0, BZ0 = [int(v) for v in s['origin']]; SZ, SX = WLV.shape
    m = np.load(rd.HERE/f'p2_{R}_지도.npz'); MX0, MZ0 = [int(v) for v in m['origin']]; names = m['names']
    o_ = (slice(BZ0-MZ0, BZ0-MZ0+SZ), slice(BX0-MX0, BX0-MX0+SX))
    CHG = m['CHG'][o_] > 0; PW = WLV > -999; land = CHG & ~PW & ~RK
    o = {}
    for st in ('b', 'a'):
        G = m['GY'+st][o_].astype(int); T = m['TOP'+st][o_]; P = np.pad(G, 1, mode='edge')
        stp = np.max(np.abs(np.stack([P[2:, 1:-1], P[:-2, 1:-1], P[1:-1, 2:], P[1:-1, :-2]])-G[None]), 0)
        tab = {}
        for lo, hi, nm_ in ((0, 1, '0-1'), (2, 2, '2'), (3, 3, '3'), (4, 99, '4이상')):
            sel = land & (stp >= lo) & (stp <= hi); c = collections.Counter(names[T[sel]].tolist()); t = max(sum(c.values()), 1)
            tab[nm_] = dict(열=int(sel.sum()), **{k: round(v/t*100, 1) for k, v in c.most_common(5)})
        o['경사별_'+('전' if st == 'b' else '후')] = tab
        # 3×3 창 섞임(경사 2↑ 땅)
        mats = np.unique(T[land]); cnt = np.zeros(G.shape, int)
        for q in mats: cnt += nd.maximum_filter((T == q).astype(np.uint8), 3).astype(int)
        sl = land & (stp >= 2)
        o['경사2이상_3x3창_세재질이상_'+('전' if st == 'b' else '후')] = round(float((cnt[sl] >= 3).mean()), 3) if sl.any() else None
    out[R] = o
print(json.dumps(out, ensure_ascii=False))
json.dump(out, open(rd.HERE/'p14_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
