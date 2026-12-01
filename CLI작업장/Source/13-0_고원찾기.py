import os, sys, json
import numpy as np
from scipy import ndimage as ndi
E = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Editing', '13-0')
H = np.load(os.path.join(E, 'H.npy')); X0, Z0 = 4200, 1000
res = []
for T in (200, 210, 220, 230, 240):
    lab, n = ndi.label(H >= T)
    sizes = ndi.sum(np.ones_like(H), lab, range(1, n + 1))
    for i in np.argsort(sizes)[::-1][:3]:
        m = lab == i + 1
        zs, xs = np.nonzero(m)
        hs = H[m]
        res.append(dict(T=T, area=int(m.sum()), x=(int(xs.min() + X0), int(xs.max() + X0)), z=(int(zs.min() + Z0), int(zs.max() + Z0)),
                        cen=(int(xs.mean() + X0), int(zs.mean() + Z0)), h_med=int(np.median(hs)), h_p90=int(np.percentile(hs, 90)),
                        eqdia=round(2 * (m.sum() / np.pi) ** 0.5, 1)))
for r in res: print(r)
json.dump(res, open(os.path.join(E, '고원.json'), 'w'), ensure_ascii=False, indent=0)
