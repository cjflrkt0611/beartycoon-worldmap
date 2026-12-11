import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE)); import c0_공통 as C
io, L = C.io, C.L
V, (X0, Z0) = L.read_box(1240, 1500, 2060, 1990); N = io.REG.names
lv = np.array([n == 'lava' for n in N])[V]
ys, zs, xs = np.nonzero(lv)
print('용암 칸', len(ys))
lb, n = nd.label(lv.any(0)); print('덩이', n)
for i in range(1, n+1):
    zz, xx = np.nonzero(lb == i); yy = ys[(np.isin(zs*10000+xs, zz*10000+xx))]
    print(i, '열', len(zz), 'x', xx.min()+X0, xx.max()+X0, 'z', zz.min()+Z0, zz.max()+Z0, 'y', yy.min()-64, yy.max()-64)
x, z = 1505, 1781
print([ (y-64, N[V[y, z-Z0, x-X0]]) for y in range(64+52, 64+70)])
