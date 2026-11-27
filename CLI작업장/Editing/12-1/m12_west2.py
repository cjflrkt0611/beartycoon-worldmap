import sys, importlib.util, collections
import numpy as np
sp = importlib.util.spec_from_file_location('c121', r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\12-1_공통.py'); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
X0, Z0, X1, Z1, Y0, Y1 = 1230, 3990, 1520, 4720, 40, 120
B = C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True).analyze()
names, kind = C.tables()
wl = np.where(B.wet, B.fi + Y0, -1)
for z in range(4000, 4720, 8):
    w66 = np.nonzero(wl[z - Z0] == 66)[0]
    if not len(w66): print(z, '물 없음'); continue
    x = w66.min()
    hs = B.g[z - Z0, max(0, x - 8):x].tolist(); gn = B.gname[z - Z0, max(0, x - 8):x].tolist()
    print(z, '물 서쪽 끝 x', x + X0, '서쪽 8칸 높이', hs, ''.join({'grass_block': 'G', 'mud': 'm', 'dirt': 'd', 'coarse_dirt': 'C'}.get(n, '?') for n in gn), '물깊이', int(wl[z - Z0, x] - B.g[z - Z0, x]))
