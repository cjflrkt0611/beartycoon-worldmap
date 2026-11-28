import numpy as np
from scipy import ndimage as nd
D = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\12-2\M10_설계2_작은안.npz')
bn = D['biome_names']; a = D['biome_after']; b = D['biome_before']; bc = D['biome_changed']
for nm, arr in (('전', b), ('후', a)):
    out = []
    for v in np.unique(arr):
        lab, n = nd.label(arr == v); sz = np.bincount(lab.ravel())[1:]
        near = nd.maximum(nd.binary_dilation(bc, iterations=1), lab, np.arange(1, n + 1))
        for i in np.nonzero(sz < 16)[0]:
            zs, xs = np.nonzero(lab == i + 1)
            out.append((str(bn[v]), int(sz[i]), int(xs.min() * 4 + 100), int(zs.min() * 4), bool(near[i])))
    print(nm, len(out), [o for o in out if o[4]])
