import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as nd
import mg_lib as M
N = np.load('노선_바람.npz'); D = M.load('바람'); X0, Z0 = D['X0'], D['Z0']
BR = N['BR']; block = N['BLOCK']; GN = D['GN']; ART = D['ART']
lab, n = nd.label(BR, np.ones((3, 3)))
for i, s in enumerate(nd.find_objects(lab)):
    m = lab == i+1
    ring = nd.binary_dilation(m, iterations=1) & ~m
    ok = ring & ~block
    zz, xx = np.nonzero(ok)
    print('다리', i+1, 'x', s[1].start+X0, s[1].stop+X0, 'z', s[0].start+Z0, s[0].stop+Z0, '칸', int(m.sum()), '이웃 열린 칸', len(zz), (list(zip((xx+X0)[:6], (zz+Z0)[:6]))))
# B6 끝 근처 살펴보기
for (x, z) in [(5055, 2012), (5055, 2120), (5355, 1643), (5355, 1724), (5278, 1927), (5278, 2092)]:
    print((x, z), 'GN', GN[z-Z0-3:z-Z0+4, x-X0].tolist(), 'ART', ART[z-Z0-3:z-Z0+4, x-X0].astype(int).tolist(), 'BR', BR[z-Z0-3:z-Z0+4, x-X0].astype(int).tolist(), 'ARTH', D['ARTH'][z-Z0-3:z-Z0+4, x-X0].tolist())
