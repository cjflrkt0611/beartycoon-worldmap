import sys, importlib.util, collections
import numpy as np
sp = importlib.util.spec_from_file_location('c121', r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\12-1_공통.py'); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
from PIL import Image
X0, Z0, X1, Z1, Y0, Y1 = 1230, 3990, 1520, 4720, 40, 120
B = C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True).analyze()
names, kind = C.tables()
im = C.top_image(B.V, Y0, 2)
# 2칸 이상 단을 빨강으로
h = B.g; st = np.zeros(h.shape, bool)
st[1:] |= np.abs(h[1:] - h[:-1]) >= 2; st[:, 1:] |= np.abs(h[:, 1:] - h[:, :-1]) >= 2
m = np.repeat(np.repeat(st & ~B.wet, 2, 0), 2, 1); im[m] = (255, 0, 0)
Image.fromarray(im).save(C.ED / 'm12_west.png')
ch = {'mud': 'm', 'grass_block': 'G', 'dirt': 'd', 'stone': 'S', 'coarse_dirt': 'C', 'gravel': 'v', 'clay': 'c', 'sand': 's', 'podzol': 'p'}
for z in range(4060, 4700, 40):
    row = B.g[z - Z0, 1260 - X0:1460 - X0]
    print(z, ''.join('~' if B.wet[z - Z0, x - X0] else chr(ord('0') + min(9, max(0, int(B.g[z - Z0, x - X0]) - 62))) for x in range(1260, 1460)))
    print('    ', ''.join('~' if B.wet[z - Z0, x - X0] else ch.get(B.gname[z - Z0, x - X0], '?') for x in range(1260, 1460)))
print('물 표면', collections.Counter((B.fi[B.wet] + Y0).tolist()).most_common(4))
L = B.locks()
for k, m_ in L.items(): print(' 잠금', k, int(m_.sum()))
print('인공', collections.Counter(names[B.V][kind[B.V] == 5].tolist()).most_common(15))
