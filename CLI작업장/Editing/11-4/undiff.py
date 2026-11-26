r"""되돌린 세계 = 기준? undiff.py <기준 사본> <되돌린 사본> <보관 상자 x1 y1 z1 x2 y2 z2>  (QA/11-4/<이름>/r.6.6.mca)
잔디↔흙 번짐은 따로 셈."""
import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\09-3c_시험'); import blk, numpy as np
from collections import Counter
Q = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\11-4'
a_, b_ = sys.argv[1], sys.argv[2]; X1, Y1, Z1, X2, Y2, Z2 = map(int, sys.argv[3:9])
X1 -= 4; Z1 -= 4; X2 += 4; Z2 += 4; Y1 -= 4; Y2 += 4
a = blk.box(rf'{Q}\{a_}\r.6.6.mca', X1, Y1, Z1, X2, Y2, Z2); b = blk.box(rf'{Q}\{b_}\r.6.6.mca', X1, Y1, Z1, X2, Y2, Z2)
d = a != b
pairs = Counter((blk.name(int(a[y, z, x])).split('[')[0], blk.name(int(b[y, z, x])).split('[')[0]) for y, z, x in zip(*np.nonzero(d)))
soft = sum(v for (p, q), v in pairs.items() if {p, q} <= {'grass_block', 'dirt'} or p == q)
print('다른 칸', int(d.sum()), '/ 잔디↔흙·같은 이름(상태만) 빼면', int(d.sum()) - soft)
print(pairs.most_common(10))
