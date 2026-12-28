"""낚시 자리 물이 32-0 때는 얼음이었는지(설계 판과 견줌), 이번 목록에서 바꾼 얼음"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *
d = np.load('../32-0/_산장_호수.npz'); k = ids(d['keys']); U = k[d['v']]; o = tuple(int(q) for q in d['o']); print('판 자리', o, U.shape)
V = rdw(3680, 3712, 512, 534, 48, 52); n = 0; L = []
for y, z, x in np.argwhere(LN(V).isin(['water'])):
    q = (int(x+3680), int(y+48), int(z+512)); a, b, c = q[1]-o[1], q[2]-o[2], q[0]-o[0]
    if 0 <= a < U.shape[0] and 0 <= b < U.shape[1] and 0 <= c < U.shape[2] and q[1] == 49: L.append((q, nx(U[a, b, c])))
print('지금 물(y49)', len(L), '그때', cnt([m for _, m in L])); print(L)
c, b, a = chg('산장호수'); m = np.isin(names(b), ['ice', 'water']) | np.isin(names(a), ['ice', 'packed_ice', 'water']); print('목록에서 바꾼 얼음·물', [(tuple(int(v) for v in t), nx(p), nx(q)) for t, p, q in zip(c[m], b[m], a[m])])
W = rdw(3680, 3712, 512, 534, 48, 56); print('등·불', [((int(x+3680), int(y+48), int(z+512)), names(W)[y, z, x]) for y, z, x in np.argwhere(np.isin(names(W), ['lantern', 'campfire']))])
