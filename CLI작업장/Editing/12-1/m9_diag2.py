import sys, importlib.util
import numpy as np
sp = importlib.util.spec_from_file_location('m9', r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\12-1_M9_툰드라240.py')
sys.argv = ['x', 'none']
M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
from scipy import ndimage as nd
B = M.B
new, h, T, ch = M.design(B, 236, 5, 2.5)
for v in np.unique(new[ch]):
    lab, n = nd.label(ch & (new == v))
    sz = nd.sum(np.ones_like(lab), lab, np.arange(1, n + 1))
    i = int(np.argmax(sz)); m = lab == i + 1
    zs, xs = np.nonzero(m)
    print(v, '가장 큰', int(sz[i]), 'x', xs.min() + M.X0, xs.max() + M.X0, 'z', zs.min() + M.Z0, zs.max() + M.Z0, '원래 높이', np.unique(h[m], return_counts=True))
for z in range(360, 425, 2):
    print(z, ''.join(chr(ord('a') + int(new[z - M.Z0, x - M.X0]) - 226) if 226 <= new[z - M.Z0, x - M.X0] <= 251 else '.' for x in range(3712, 3770)), ' ', ''.join(chr(ord('a') + int(h[z - M.Z0, x - M.X0]) - 226) if 226 <= h[z - M.Z0, x - M.X0] <= 251 else '.' for x in range(3712, 3770)))
