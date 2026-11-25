"""ana.py가 남긴 높이(npz)로 새 급경사 자리 자세히: steep.py <이름> [제외상자...]"""
import sys, numpy as np
from collections import Counter
Q = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\09-3c'
z_ = np.load(Q + rf'\{sys.argv[1]}_h.npz'); ha, hb, D, X1, Z1 = z_['ha'], z_['hb'], z_['D'], int(z_['X1']), int(z_['Z1'])
EXC = [tuple(map(int, s.split(','))) for s in sys.argv[2:]]
zz, xx = np.mgrid[Z1:Z1 + D.shape[0], X1:X1 + D.shape[1]]
ex = np.zeros(D.shape, bool)
for (e1, f1, e2, f2) in EXC: ex |= (xx >= e1) & (xx <= e2) & (zz >= f1) & (zz <= f2)
ok = (D > 0) & ~ex
pairs = Counter(); ex_ = []
for dz, dx in ((0, 1), (1, 0)):
    a1 = ha[:ha.shape[0] - dz, :ha.shape[1] - dx]; a2 = ha[dz:, dx:]; b1 = hb[:hb.shape[0] - dz, :hb.shape[1] - dx]; b2 = hb[dz:, dx:]
    o = ok[:ok.shape[0] - dz, :ok.shape[1] - dx] & ok[dz:, dx:] & (D[:D.shape[0] - dz, :D.shape[1] - dx] <= 26)
    new = o & (np.abs(b1 - b2) > 2) & ~(np.abs(a1 - a2) > 2)
    for z, x in zip(*np.nonzero(new)):
        d1, d2 = int(D[z, x]), int(D[z + dz, x + dx])
        c1 = int(b1[z, x] - a1[z, x]); c2 = int(b2[z, x] - a2[z, x])
        kind = ('깎음' if min(c1, c2) < 0 else '') + ('높임' if max(c1, c2) > 0 else '')
        pairs[(min(d1, d2), max(d1, d2), kind)] += 1
        ex_.append((int(x + X1), int(z + Z1), d1, d2, int(a1[z, x]), int(a2[z, x]), int(b1[z, x]), int(b2[z, x])))
print('새 급경사 쌍(거리1,거리2,종류):', sorted(pairs.items(), key=lambda kv: -kv[1])[:20])
for e in ex_[::max(1, len(ex_) // 25)]: print('x,z,d1,d2,전1,전2,후1,후2', e)
