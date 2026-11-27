import sys, importlib.util, collections
import numpy as np
sp = importlib.util.spec_from_file_location('c121', r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\12-1_공통.py'); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
from PIL import Image
from scipy import ndimage as nd
X0, Z0, X1, Z1, Y0, Y1 = 1230, 3990, 1520, 4720, 40, 120
B = C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True).analyze()
rows = []
for eye, look in [((1300, 71, 4300), (1420, 66, 4300)), ((1300, 71, 4300), (1340, 67, 4180)), ((1345, 69, 4250), (1335, 67, 4120)), ((1360, 68, 4130), (1330, 68, 4180)), ((1380, 68, 4200), (1325, 68, 4170))]:
    rows.append([(C.eye_image(B.V, X0, Y0, Z0, eye, look, maxd=200, size=(700, 380)), f'{eye}→{look}')])
C.compose(rows, C.ED / 'm12_west_eye.png')
# 물가 둑 높이 지도: 물(66)에서 2칸 안 땅의 (지면−66)
w66 = B.wet & ((B.fi + Y0) == 66)
near = nd.binary_dilation(w66, iterations=2) & ~B.wet
hh = (B.g - 66)[near]
print('늪 물가 2칸 안 땅 높이−수면', sorted(collections.Counter(hh.tolist()).items()))
zz, xx = np.nonzero(near & (B.g >= 68))
west = xx + X0 < 1400
print('서쪽(x<1400) 물가 2칸 안 Y68↑ 칸', int(west.sum()))
cz = collections.Counter(((zz[west] + Z0) // 10 * 10).tolist()); print(sorted(cz.items()))
