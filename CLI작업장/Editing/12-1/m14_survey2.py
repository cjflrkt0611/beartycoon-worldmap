import sys, importlib.util, collections, time
import numpy as np
sp = importlib.util.spec_from_file_location('c121', r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\12-1_공통.py'); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
from PIL import Image
from scipy import ndimage as nd
t = time.time()
X0, Z0, X1, Z1, Y0, Y1 = 90, 60, 1750, 2100, 56, 74
B = C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True)
print('읽기', round(time.time() - t), 's'); B.analyze(); names, kind = C.tables(); print('판독', round(time.time() - t))
solid_top = (B.gi == B.V.shape[0] - 1)
print('상자 윗면까지 찬 열(높은 땅)', int(solid_top.sum()))
sea = B.wet & ((B.fi + Y0) == 62)
lab, n = nd.label(sea); sizes = nd.sum(sea, lab, np.arange(1, n + 1)); big = lab == (np.argmax(sizes) + 1)
dist = nd.distance_transform_edt(~big)
land = ~B.wet & ~solid_top
pg = land & np.isin(B.gname, ['podzol', 'gravel'])
z12 = (dist >= 3) & (dist <= 12) & ~B.wet
print('3–12칸 땅', int(z12.sum()), '띠 재질', int((z12 & pg).sum()), round(100 * float((z12 & pg).sum()) / int(z12.sum()), 1), '%', collections.Counter(B.gname[z12].tolist()).most_common(6))
lab, n = nd.label(pg, structure=np.ones((3, 3)))
touch = np.unique(lab[z12 & pg]); touch = touch[touch > 0]
print('해안 3–12에 닿는 회백토·자갈 덩어리', len(touch))
for i in touch:
    m = lab == i
    if m.sum() < 200: continue
    zs, xs = np.nonzero(m)
    d = dist[m]
    print('  칸', int(m.sum()), 'x', xs.min() + X0, xs.max() + X0, 'z', zs.min() + Z0, zs.max() + Z0, '바다거리 최대', int(d.max()), '분위 50/90/99', np.percentile(d, [50, 90, 99]).round(0).tolist(), collections.Counter(B.gname[m].tolist()).most_common(2))
band = np.isin(lab, touch)
for a, b in ((0, 12), (12, 20), (20, 30), (30, 45), (45, 80), (80, 400)):
    mm = band & (dist > a) & (dist <= b); print('  띠 덩어리 거리', a, b, int(mm.sum()))
np.savez_compressed(C.ED / 'm14_전체.npz', dist=dist.astype(np.float32), band=band, big=big)
print('띠 아래 단면', collections.Counter('/'.join(names[B.V[B.gi[z, x] - k, z, x]] for k in range(4)) for z, x in list(zip(*np.nonzero(band)))[::97]).most_common(8))
