"""두 사본 r.6.6 블록 비교 + 보관 차원 해시 비교: dif.py <사본A> <사본B> x1 y1 z1 x2 y2 z2"""
import sys, os, json
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\09-3c_시험'); import blk, numpy as np
from collections import Counter
Q = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\09-3d'
a_, b_ = sys.argv[1], sys.argv[2]; X1, Y1, Z1, X2, Y2, Z2 = map(int, sys.argv[3:9])
a = blk.box(os.path.join(Q, a_, 'r.6.6.mca'), X1, Y1, Z1, X2, Y2, Z2); b = blk.box(os.path.join(Q, b_, 'r.6.6.mca'), X1, Y1, Z1, X2, Y2, Z2)
d = a != b; print('세계 다른 칸', int(d.sum()), '/', d.size)
if d.any():
    ys, zs, xs = np.nonzero(d); print('range x', xs.min()+X1, xs.max()+X1, 'y', ys.min()+Y1, ys.max()+Y1, 'z', zs.min()+Z1, zs.max()+Z1)
    print(Counter((blk.name(a[y, z, x]).split('[')[0], blk.name(b[y, z, x]).split('[')[0]) for y, z, x in zip(ys, zs, xs)).most_common(12))
ha = json.load(open(os.path.join(Q, a_, 'undo_hash.json'))); hb = json.load(open(os.path.join(Q, b_, 'undo_hash.json')))
ch = sorted(k for k in set(ha) | set(hb) if ha.get(k) != hb.get(k))
print('보관 리전 바뀜', len(ch), ch[:20])
