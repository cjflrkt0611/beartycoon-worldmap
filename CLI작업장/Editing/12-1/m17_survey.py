import sys, importlib.util, collections
import numpy as np
sp = importlib.util.spec_from_file_location('c121', r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\12-1_공통.py'); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
from PIL import Image
X0, Z0, X1, Z1, Y0, Y1 = 3780, 1840, 4020, 2140, 40, 110
B = C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True).analyze()
names, kind = C.tables()
Image.fromarray(C.top_image(B.V, Y0, 3)).save(C.ED / 'm17_top.png')
print(collections.Counter(B.gname[~B.wet].tolist()).most_common(12))
print('물 표면 Y', collections.Counter((B.fi[B.wet] + Y0).tolist()).most_common(5))
L = B.locks()
for k, m in L.items(): print(k, int(m.sum()))
print('인공', collections.Counter(names[B.V][kind[B.V] == 5].tolist()).most_common(20))
print('나무', collections.Counter(names[B.V][kind[B.V] == 3].tolist()).most_common(20))
print('덮개', collections.Counter(names[B.V][kind[B.V] == 2].tolist()).most_common(20))
ch = {'sand': 's', 'grass_block': 'G', 'gravel': 'v', 'dirt': 'd', 'stone': 'S', 'clay': 'c', 'coarse_dirt': 'C', 'andesite': 'A', 'sandstone': 'N'}
for z in range(1870, 2110, 5):
    row = ''.join('~' if B.wet[z - Z0, x - X0] else ch.get(B.gname[z - Z0, x - X0], '?') for x in range(3820, 3990))
    print(z, row)
for z in range(1890, 2100, 20):
    print(z, 'g', B.g[z - Z0, 3850 - X0:3940 - X0].tolist())
