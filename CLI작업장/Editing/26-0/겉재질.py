from 공통 import *; import collections
V = snap('쌍둥이'); x0, x1, z0, z1, y0, y1 = BOX['쌍둥이']; G = ground(V); s = np.hypot(*np.gradient(ndi.gaussian_filter(G.astype(float), 1.5))); nm = io.REG.names
top = V[G, np.arange(V.shape[1])[:, None], np.arange(V.shape[2])[None]]; ab = V[G+1, np.arange(V.shape[1])[:, None], np.arange(V.shape[2])[None]]
for t, (a, b, c, d) in {'서봉': (1560, 1760, 3620, 3960), '동봉': (1830, 1980, 3660, 3800)}.items():
    q = np.s_[c-z0:d-z0, a-x0:b-x0]
    for lo, hi in ((0, .5), (.5, 1), (1, 2), (2, 9)):
        m = (s[q] >= lo) & (s[q] < hi) & (G[q]+y0 > 0); print(t, lo, hi, int(m.sum()), [(k, round(v/m.sum(), 2)) for k, v in collections.Counter(nm[i] for i in top[q][m]).most_common(8)], '위', [(k, round(v/m.sum(), 2)) for k, v in collections.Counter(nm[i] for i in ab[q][m]).most_common(5)])
    m = G[q]+y0 > 20; r = G[q].astype(float); print('거칠기', round(float(np.abs(r-ndi.gaussian_filter(r, 2))[m].mean()), 2))
