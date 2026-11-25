"""두 사본의 바뀐 칸 목록: diflist.py <A> <B> x1 y1 z1 x2 y2 z2 [최대줄]"""
import sys, os
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\09-3c_시험'); import blk, numpy as np
Q = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\09-3c'
A, B = sys.argv[1], sys.argv[2]; X1, Y1, Z1, X2, Y2, Z2 = map(int, sys.argv[3:9]); N = int(sys.argv[9]) if len(sys.argv) > 9 else 40
a = blk.box(os.path.join(Q, A, 'r.6.6.mca'), X1, Y1, Z1, X2, Y2, Z2); b = blk.box(os.path.join(Q, B, 'r.6.6.mca'), X1, Y1, Z1, X2, Y2, Z2)
for y, z, x in list(zip(*np.nonzero(a != b)))[:N]:
    print(x + X1, y + Y1, z + Z1, blk.name(a[y, z, x]), '->', blk.name(b[y, z, x]), '| 위:', blk.name(a[min(y + 1, a.shape[0] - 1), z, x]).split('[')[0], '/', blk.name(b[min(y + 1, b.shape[0] - 1), z, x]).split('[')[0])
