# 큰길 굽잇길 고친 자리 둘레 걷기 재검사(읽기만): 길 재질 칸끼리 이웃 윗면 높이 차가 1칸 넘는 곳 수
import sys; sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np, b94_lib as L
V, (X0, Z0) = L.read_box(1080, 1270, 1140, 1310)
road = L.lut(lambda i, n: any(k in n for k in ('basalt', 'blackstone')))
solid = ~L.lut(lambda i, n: n.endswith('air') or 'water' in n or 'lava' in n or 'grass' == n.split(':')[-1] or 'fern' in n or 'flower' in n)
H = np.full(V.shape[1:], -999.0); R = np.zeros(V.shape[1:], bool)
for z in range(V.shape[1]):
    for x in range(V.shape[2]):
        c = np.nonzero(solid[V[:, z, x]])[0]
        if len(c): t = c[-1]; H[z, x] = t-64+(0.5 if 'slab' in L.io.REG.names[V[t, z, x]] and 'type=double' not in L.io.REG.names[V[t, z, x]] else 1.0); R[z, x] = road[V[t, z, x]]
bad = []
for dz, dx in ((0, 1), (1, 0)):
    a = R[:V.shape[1]-dz, :V.shape[2]-dx] & R[dz:, dx:]
    dd = np.abs(H[:V.shape[1]-dz, :V.shape[2]-dx]-H[dz:, dx:])
    for z, x in zip(*np.nonzero(a & (dd > 1.0))): bad.append((int(x+X0), int(z+Z0), float(dd[z, x])))
print('길 칸', int(R.sum()), '1칸 넘는 턱', len(bad), bad[:20])
