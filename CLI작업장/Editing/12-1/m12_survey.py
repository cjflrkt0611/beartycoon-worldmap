import sys, importlib.util, collections
import numpy as np
sp = importlib.util.spec_from_file_location('c121', r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\12-1_공통.py'); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
from PIL import Image
X0, Z0, X1, Z1, Y0, Y1 = 1250, 3950, 2350, 4040, 40, 120
B = C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True).analyze()
names, kind = C.tables()
gn = B.gname.copy(); gn[B.wet] = '~'
for z in range(3984, 4002):
    a = gn[z - Z0]; b = gn[z - 1 - Z0]
    t_all = int((a != b).sum()); t_land = int(((a != b) & (a != '~') & (b != '~')).sum())
    print(z, '바뀜(물 포함)', t_all, '땅끼리', t_land, '진흙', int((a == 'mud').sum()), '잔디', int((a == 'grass_block').sum()), '물', int((a == '~').sum()))
ch = {'mud': 'm', 'grass_block': 'G', '~': '~', 'dirt': 'd', 'stone': 'S', 'andesite': 'A', 'coarse_dirt': 'C', 'gravel': 'v', 'clay': 'c', 'tuff': 'T', 'podzol': 'p', 'moss_block': 'o', 'sand': 's'}
for x0 in (1440, 1560, 1680, 1800, 1920, 2010):
    print('x', x0)
    for z in range(3982, 4003):
        print(z, ''.join(ch.get(v, '?') for v in gn[z - Z0, x0 - X0:x0 - X0 + 120]))
print('지면', collections.Counter(B.gname.ravel().tolist()).most_common(12))
L = B.locks()
for k, m in L.items(): print(' 잠금', k, int(m.sum()))
print('인공', collections.Counter(names[B.V][kind[B.V] == 5].tolist()).most_common(15))
print('나무', collections.Counter(names[B.V][kind[B.V] == 3].tolist()).most_common(8))
print('물 표면', collections.Counter((B.fi[B.wet] + Y0).tolist()).most_common(4))
for x in (1470, 1700, 2050): print('g x', x, B.g[3984 - Z0:4002 - Z0, x - X0].tolist())
Image.fromarray(C.top_image(B.V, Y0, 2)).save(C.ED / 'm12_north.png')
