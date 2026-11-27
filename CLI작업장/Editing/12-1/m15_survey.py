import sys, importlib.util, collections
from pathlib import Path
import numpy as np
sp = importlib.util.spec_from_file_location('c121', r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\12-1_공통.py'); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
from PIL import Image
X0, Z0, X1, Z1, Y0, Y1 = 1080, 1020, 1400, 1180, 150, 320
B = C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True).analyze()
names, kind = C.tables()
nm = names[B.V]
lava = nm == 'lava'
print('용암 칸', int(lava.sum()))
keys = np.array(C.R.keys)
print(collections.Counter(keys[B.V[lava]].tolist()).most_common())
ys, zs, xs = np.nonzero(lava)
print('y', collections.Counter((ys + Y0).tolist()).most_common(20))
# 용암 맨 위 Y 지도
ny = B.V.shape[0]
lt = ny - 1 - np.argmax(lava[::-1], axis=0); lt[~lava.any(0)] = -1
print('용암 열', int((lt >= 0).sum()))
# 각 x 에서 용암 열의 z 범위와 표면 y
for x in range(X0, X1, 4):
    col = lt[:, x - X0]
    z = np.nonzero(col >= 0)[0]
    if len(z): print(x, 'z', z.min() + Z0, z.max() + Z0, 'n', len(z), 'y', sorted(set((col[z] + Y0).tolist())), '깊이', int(lava[:, :, x - X0].sum()))
im = C.top_image(B.V, Y0, 4)
Image.fromarray(im).save(C.ED / 'm15_top.png')
print(collections.Counter(nm[kind[B.V] >= 4].tolist()).most_common(15))
print('인공', collections.Counter(nm[kind[B.V] == 5].tolist()).most_common(15), '나무', int((kind[B.V] == 3).sum()))
