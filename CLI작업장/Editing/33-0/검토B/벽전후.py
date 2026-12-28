"""같은 눈에서 전/후: 가운데 남벽 서쪽, 가운데 동벽, 서 고원 폭포 입구 / 새로 생긴 좁은 세로 틈 목록"""
import os, sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, '검토B')
from 자동 import *
D = np.load('검토B/_벽지도.npz'); H = D['H']; X0, Z0 = D['o']; gy = lambda x, z: float(H[min(int(z)-Z0, 1129), int(x)-X0])
L = [('가운데 남벽', 4860, 2060, 4870, 70, 1975), ('가운데 동벽', 5450, 1800, 5370, 70, 1790), ('폭포 ① 입구', 4284, 1978, 4330, 6, 1968)]; I = []
for t, ex, ez, lx, ly, lz in L:
    x0, x1, z0, z1 = min(ex, lx)-60, max(ex, lx)+60, min(ez, lz)-60, max(ez, lz)+60; x0 = max(x0, 4230)
    V, A, ch, _, _ = two('바람벽', x0, x1, z0, z1, -40, 180); O = (x0, -40, z0); e = (ex+.5, gy(ex, ez)+2.7, ez+.5)
    for n, W in (('전', A), ('후', V)): I.append(eyes(W, O, [(f'{t} {n}', e, (lx, ly, lz), 80)], '_t검B전후.png', cols=1, size=(760, 460)))
W_ = Image.new('RGB', (1520, 1380)); [W_.paste(i, ((q % 2)*760, (q//2)*460)) for q, i in enumerate(I)]; W_.save('../../Preview/33-0/_검토B_벽전후.png'); os.remove('../../Preview/33-0/_t검B전후.png')
