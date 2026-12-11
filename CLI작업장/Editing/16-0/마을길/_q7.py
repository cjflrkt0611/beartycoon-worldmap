import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as nd
W = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '연하게2d.npz')); MAT, COL = W['MAT'], W['COL']
mn = 1.0
for a in range(-32, COL.shape[0], 32):
    for b in range(-32, COL.shape[1], 32):
        a0, b0 = max(0, a), max(0, b); r = COL[a0:a+64, b0:b+64]
        if r.sum() >= 30: mn = min(mn, ((MAT[a0:a+64, b0:b+64] == 0) & r).sum()/r.sum())
sz = []
for k in (1, 2):
    lab, n = nd.label((MAT == k) & COL); sz += list(nd.sum((MAT == k) & COL, lab, range(1, n+1)))
print('64창 주재질 최저', round(mn, 3), '보조 무리 수', len(sz), '가장 작은 무리', min(sz) if sz else None, '보조 칸', int(((MAT > 0) & COL).sum()), '/', int(COL.sum()))
