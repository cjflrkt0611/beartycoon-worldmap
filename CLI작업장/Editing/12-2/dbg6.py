import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c12 import *
if __name__ == '__main__':
    X0, Z0, X1, Z1, Y0, Y1 = 1605, 3688, 1932, 4016, 55, 262
    V, keys = read_volume('M6', X0, Z0, X1, Z1, Y0, Y1)
    nm = np.array([k.split('[')[0].split(':')[-1] for k in keys])
    kind = np.array([kind_of(n) for n in nm]); K = kind[V]
    sol = K == 3
    g = (V.shape[0]-1-np.argmax(sol[::-1], 0))+Y0
    cx, cz = 1748, 3792
    print('정상 둘레 지면 높이 (행 z, 열 x)'); print('      '+' '.join(f'{x%1000:3d}' for x in range(cx-16, cx+17)))
    for z in range(cz-16, cz+17): print(z, ' '.join(f'{g[z-Z0, x-X0]:3d}' for x in range(cx-16, cx+17)))
    sub = V[225-Y0:250-Y0, cz-16-Z0:cz+17-Z0, cx-16-X0:cx+17-X0]
    u, c = np.unique(nm[sub], return_counts=True); print(dict(zip(u, c)))
    for k in ('ladder',):
        yy, zz, xx = np.nonzero(np.char.find(nm[V], k) >= 0)
        m = (abs(xx+X0-cx) < 40) & (abs(zz+Z0-cz) < 40)
        print(k, [(int(x+X0), int(y+Y0), int(z+Z0), keys[V[y, z, x]]) for y, z, x in zip(yy[m], zz[m], xx[m])])
    # 보스 바닥
    C = (1768.2, 3851.9); X, Z = np.meshgrid(np.arange(X0, X1), np.arange(Z0, Z1)); r = np.hypot(X+.5-C[0], Z+.5-C[1])
    print('바닥 반지름<46 지면 높이 분포', dict(zip(*np.unique(g[r < 46], return_counts=True))))
    u, c = np.unique(nm[V[67-Y0]][r < 46], return_counts=True); print(dict(zip(u, c)))
    print('동봉?', np.unravel_index(np.argmax(np.where(X > 1790, g, 0)), g.shape), g.max())
