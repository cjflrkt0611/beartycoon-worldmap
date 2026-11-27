import sys, importlib.util, collections
import numpy as np
sp = importlib.util.spec_from_file_location('c121', r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\12-1_공통.py'); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
from PIL import Image
from scipy import ndimage as nd
X0, Z0, X1, Z1, Y0, Y1 = 3550, 200, 3950, 600, 150, 320
B = C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True).analyze()
names, kind = C.tables()
hi = B.g > 240
print('Y>240 열', int(hi.sum()), '최고', int(B.g.max()))
lab, n = nd.label(hi)
for i in range(1, n + 1):
    zs, xs = np.nonzero(lab == i)
    print(i, '칸', len(zs), 'x', xs.min() + X0, xs.max() + X0, 'z', zs.min() + Z0, zs.max() + Z0, '최고', int(B.g[lab == i].max()))
print('Y>240 지표', collections.Counter(B.gname[hi].tolist()).most_common())
print('236–240 지표', collections.Counter(B.gname[(B.g >= 236) & (B.g <= 240)].tolist()).most_common())
print('높이 분포', collections.Counter(B.g[hi].tolist()))
# Y>240 열의 지면 위 블록
ab = collections.Counter()
for z, x in zip(*np.nonzero(hi)):
    col = B.V[B.gi[z, x] + 1:B.gi[z, x] + 4, z, x]
    for b in col: ab[names[b]] += 1
print('지면 위 3칸', ab.most_common())
# 지표 아래 5칸 단면
sec = collections.Counter()
for z, x in list(zip(*np.nonzero(hi)))[::7]:
    sec['/'.join(names[B.V[B.gi[z, x] - k, z, x]] for k in range(6))] += 1
print(sec.most_common(8))
L = B.locks()
for k, m in L.items(): print(' 잠금', k, int((m & hi).sum()), '/ 둘레8칸', int((m & nd.binary_dilation(hi, iterations=8)).sum()))
print('인공', collections.Counter(names[B.V][kind[B.V] == 5].tolist()).most_common(15))
zs, xs = np.nonzero(hi)
a0, a1, c0, c1 = xs.min() - 30, xs.max() + 30, zs.min() - 30, zs.max() + 30
im = C.top_image(B.V[:, c0:c1, a0:a1], Y0, 4)
m = np.repeat(np.repeat(hi[c0:c1, a0:a1], 4, 0), 4, 1); im[m & ~nd.binary_erosion(m)] = (255, 0, 0)
Image.fromarray(im).save(C.ED / 'm9_top.png')
print('그림 범위 x', a0 + X0, a1 + X0, 'z', c0 + Z0, c1 + Z0)
# 바이옴은 읽지 않음. 높이 지도 일부
for z in range(zs.min() - 4, zs.max() + 5, 3):
    print(z + Z0, ''.join(('#' if B.g[z, x] > 244 else '+' if B.g[z, x] > 240 else str(min(9, max(0, (B.g[z, x] - 200) // 5)))) for x in range(xs.min() - 6, xs.max() + 7)))
