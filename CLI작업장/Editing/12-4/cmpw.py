"""세계 ↔ 설치팩 새 판 대조: cmpw.py <세계 bk|wd> n r gm x y z gd"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
from collections import Counter
def cmp(W, n, r, gm, x, y, z, gd, show=6, pack=PACK):
    P, K, nbe, cmds = expected(n, r, gm, x, y, z, gd, pack); A = world_keys(W, P)
    dn = base(A) != base(K); ds = (A != K) & ~dn
    res = dict(칸=len(K), 이름다름=int(dn.sum()), 상태만다름=int(ds.sum()), 조각=[c[0] for c in cmds if gd or not c[6]], 블록엔티티=nbe)
    if show:
        res['이름다름_예'] = Counter((base(A[dn]) + '→' + base(K[dn])).tolist()).most_common(show)
        res['상태다름_예'] = Counter((A[ds] + '→' + K[ds]).tolist()).most_common(show)
    return res, P, K, A
if __name__ == '__main__':
    W = World(BK if sys.argv[1] == 'bk' else WD); n, r, gm = sys.argv[2], int(sys.argv[3]), sys.argv[4]; x, y, z, gd = map(int, sys.argv[5:9])
    res, *_ = cmp(W, n, r, gm, x, y, z, gd, 12)
    for k, v in res.items(): print(k, v)
