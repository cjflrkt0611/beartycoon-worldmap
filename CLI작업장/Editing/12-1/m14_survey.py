import sys, importlib.util, collections, time
import numpy as np
sp = importlib.util.spec_from_file_location('c121', r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source\12-1_공통.py'); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
from PIL import Image
from scipy import ndimage as nd
t = time.time()
for tag, (X0, Z0, X1, Z1) in {'북': (150, 60, 1750, 340), '서': (90, 200, 400, 2100)}.items():
    Y0, Y1 = 45, 110
    B = C.Box(X0, Z0, X1, Z1, Y0, Y1, src=True).analyze()
    names, kind = C.tables()
    print(tag, '읽기', round(time.time() - t), 's', '물 표면', collections.Counter((B.fi[B.wet] + Y0).tolist()).most_common(3))
    sea = B.wet & ((B.fi + Y0) == 62)
    lab, n = nd.label(sea); sizes = nd.sum(sea, lab, np.arange(1, n + 1)); big = lab == (np.argmax(sizes) + 1)
    dist = nd.distance_transform_edt(~big)
    band = (dist >= 3) & (dist <= 12) & ~B.wet
    print(' 바다에서 3–12칸 땅', int(band.sum()), collections.Counter(B.gname[band].tolist()).most_common(8))
    for a, b in ((0, 3), (3, 12), (12, 20), (20, 40)):
        m = (dist > a) & (dist <= b) & ~B.wet
        c = collections.Counter(B.gname[m].tolist()); tot = sum(c.values())
        print('  거리', a, b, tot, [(k, round(100 * v / tot, 1)) for k, v in c.most_common(6)])
    print(' 띠 높이', sorted(collections.Counter(B.g[band & np.isin(B.gname, ['podzol', 'gravel'])].tolist()).items()))
    L = B.locks()
    for k, m in L.items(): print('  잠금', k, int((m & band).sum()))
    print(' 인공', collections.Counter(names[B.V][kind[B.V] == 5].tolist()).most_common(10))
    print(' 덮개(띠 위)', collections.Counter(names[np.take_along_axis(B.V, np.clip(B.gi + 1, 0, B.V.shape[0] - 1)[None], 0)[0][band & np.isin(B.gname, ['podzol', 'gravel'])]].tolist()).most_common(10))
    im = C.top_image(B.V, Y0, 1)
    Image.fromarray(im).save(C.ED / f'm14_{tag}.png')
    np.savez_compressed(C.ED / f'm14_{tag}_지면.npz', g=B.g.astype(np.int16), wet=B.wet, gb=B.gname.astype(str), big=big)
