import numpy as np
from pathlib import Path
from scipy.ndimage import maximum_filter, minimum_filter
H = Path(__file__).resolve().parent
d = np.load(H.parent/'15-1/모자이크_1218.npz', allow_pickle=True)
hg = d['hg'].astype(int); names = d['names']; sf = d['sf']
X0, X1, Z0, Z1 = 3450, 4650, 110, 520
s = hg[Z0:Z1, X0:X1]
mf = maximum_filter(s, 71)
pk = np.argwhere((s == mf) & (s > 140))
seen = []
for z, x in sorted(pk.tolist(), key=lambda p: -s[p[0], p[1]]):
    if all(abs(z-a)+abs(x-b) > 50 for a, b in seen): seen.append((z, x))
for z, x in seen:
    X, Z = X0+x, Z0+z
    w = hg[Z-6:Z+7, X-6:X+7]
    print(X, Z, 'Y', s[z, x], '13창 높이차', int(w.max()-w.min()), '윗블록', names[sf[Z, X]] if sf[Z, X] < len(names) else sf[Z, X])
