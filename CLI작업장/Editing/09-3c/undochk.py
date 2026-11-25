"""보관 차원 사본과 원래(s_base)를 비교: undochk.py <슬롯> x1 y1 z1 x2 y2 z2"""
import sys, os
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\09-3c_시험'); import blk, numpy as np
from collections import Counter
Q = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\09-3c'
sl = sys.argv[1]; X1, Y1, Z1, X2, Y2, Z2 = map(int, sys.argv[2:8])
u = blk.box(Q + rf'\srv\world\dimensions\bt_place\undo{sl}\region\r.6.6.mca', X1, Y1, Z1, X2, Y2, Z2)
a = blk.box(Q + r'\s_base\r.6.6.mca', X1, Y1, Z1, X2, Y2, Z2)
d = a != u; print('보관본≠원래', int(d.sum()), '/', d.size)
print(Counter((blk.name(a[y, z, x]).split('[')[0], blk.name(u[y, z, x]).split('[')[0]) for y, z, x in zip(*np.nonzero(d))).most_common(8))
