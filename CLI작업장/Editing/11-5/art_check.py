r"""가운데 고원 인공 블록이 무엇인지(읽기만): 재질별 칸 수·덩어리·그림. python -I -X utf8 -B art_check.py"""
import json, numpy as np
from scipy import ndimage as nd
from collections import Counter
from PIL import Image, ImageDraw
WS = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'
A = np.load(WS + r'\Editing\11-5\wind.npz'); N = json.load(open(WS + r'\Editing\11-5\wind_names.json', encoding='utf8'))['블록']
X0, Z0 = 4096, 1024
g = A['g'].astype(int); gid = A['gid']; tid = A['tid']; top = A['top'].astype(int); cov = A['cov']
nm = np.array([n.replace('minecraft:', '').split('[')[0] for n in N])
xa, xb, za, zb = 4700, 5420, 1520, 2100
sl = (slice(za - Z0, zb - Z0), slice(xa - X0, xb - X0))
G_, T_, C_ = nm[gid[sl]], nm[tid[sl]], nm[cov[sl]]
print('맨위땅', Counter(G_.ravel()).most_common(12))
print('꼭대기', Counter(T_.ravel()).most_common(15))
print('덮개', Counter(C_.ravel()).most_common(12))
sp = np.isin(G_, ['spruce_planks', 'spruce_slab', 'spruce_stairs', 'spruce_fence']) | np.isin(T_, ['spruce_planks', 'spruce_slab', 'spruce_stairs', 'spruce_fence', 'spruce_trapdoor'])
lab, n = nd.label(nd.binary_dilation(sp, iterations=2)); sz = np.bincount(lab.ravel()); sz[0] = 0
for i in np.argsort(-sz)[:12]:
    if sz[i] < 10: break
    z_, x_ = np.nonzero((lab == i) & sp)
    print('가문비덩어리', int(((lab == i) & sp).sum()), 'X', int(x_.min() + xa), int(x_.max() + xa), 'Z', int(z_.min() + za), int(z_.max() + za), '높이', int(np.median(g[sl][lab == i])), int(np.median(top[sl][lab == i])))
img = np.zeros(G_.shape + (3,), np.uint8); img[:] = (90, 140, 70)
img[G_ == 'dirt_path'] = (200, 170, 110); img[sp] = (160, 40, 40)
img[np.char.find(T_.astype(str), 'leaves') >= 0] = (40, 90, 40)
Image.fromarray(img).save(WS + r'\Preview\11-5\가운데고원_인공.png'); print('그림')
