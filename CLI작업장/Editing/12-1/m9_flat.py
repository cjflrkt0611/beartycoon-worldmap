import sys, importlib.util
import numpy as np
sp = importlib.util.spec_from_file_location('m9', r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\12-1_M9_툰드라240.py')
sys.argv = ['x', 'none']
M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
from scipy import ndimage as nd
B = M.B; h = B.g
T, ice = M.target(B)
def stats(mask, name):
    sizes = []
    for v in np.unique(h[mask]):
        lab, n = nd.label(mask & (h == v))
        if n: sizes += nd.sum(np.ones_like(lab), lab, np.arange(1, n + 1)).tolist()
    s = np.array(sizes)
    print(name, '칸', int(mask.sum()), '덩어리', len(s), '16칸 넘는', int((s > 16).sum()), '가장 큰', int(s.max()), '16칸 넘는 덩어리에 든 칸 비율', round(float(s[s > 16].sum() / s.sum()), 2))
stats(T, '대상(전)')
ring = nd.binary_dilation(T, iterations=25) & ~T & ~nd.binary_dilation(ice, iterations=2)
stats(ring, '둘레 25칸(전)')
gy, gx = np.gradient(h.astype(float)); print('대상 평균 기울기', np.hypot(gx, gy)[T].mean().round(2), '둘레', np.hypot(gx, gy)[ring].mean().round(2))
