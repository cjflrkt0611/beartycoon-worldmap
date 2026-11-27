import sys, importlib.util, collections
import numpy as np
sp = importlib.util.spec_from_file_location('c121', r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\12-1_공통.py'); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
from PIL import Image
from scipy import ndimage as nd
X0, Z0, X1, Z1, Y0, Y1 = 1240, 3940, 1440, 4330, 40, 120
B = C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True).analyze()
names, kind = C.tables()
ch = {'mud': 'm', 'grass_block': 'G', 'dirt': 'd', 'stone': 'S', 'coarse_dirt': 'C', 'gravel': 'v', 'clay': 'c', 'sand': 's', 'podzol': 'p', 'andesite': 'A'}
for z in range(3950, 4320, 10):
    xs = range(1296, 1366)
    print(z, ''.join('~' if B.wet[z - Z0, x - X0] else chr(ord('0') + min(9, max(0, int(B.g[z - Z0, x - X0]) - 64))) for x in xs))
    print('    ', ''.join('~' if B.wet[z - Z0, x - X0] else ch.get(B.gname[z - Z0, x - X0], '?') for x in xs))
cd = (B.gname == 'coarse_dirt')
lab, n = nd.label(cd, structure=np.ones((3, 3)))
sizes = nd.sum(cd, lab, np.arange(1, n + 1))
for i in np.argsort(-sizes)[:8]:
    zs, xs = np.nonzero(lab == i + 1)
    print('거친 흙 덩어리', int(sizes[i]), 'x', xs.min() + X0, xs.max() + X0, 'z', zs.min() + Z0, zs.max() + Z0, 'Y', int(B.g[lab == i + 1].min()), int(B.g[lab == i + 1].max()))
im = C.top_image(B.V, Y0, 3); Image.fromarray(im).save(C.ED / 'm12_dike.png')
# 거친 흙 아래 단면
z, x = 4175, 1322
print([names[B.V[B.gi[z - Z0, x - X0] - k, z - Z0, x - X0]] for k in range(6)])
