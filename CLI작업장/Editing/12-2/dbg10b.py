import numpy as np
D = np.load('M10_설계.npz'); names = list(D['names']); conv = D['changed']; sb = D['surf_before']; h = D['h_before']
lab3 = np.zeros(conv.shape, np.int8); lab3[conv] = 1; lab3[(sb == names.index('stone')) & ~conv] = 2
out = []
for ax in (0, 1):
    m = lab3 if ax == 0 else lab3.T; hh = h if ax == 0 else h.T
    for a_, b_ in ((1, 2), (2, 1)):
        ee = (m[1:] == a_) & (m[:-1] == b_); pad = np.zeros((ee.shape[0], ee.shape[1]+2), np.int8); pad[:, 1:-1] = ee; dd = np.diff(pad, axis=1)
        rs, cs = np.nonzero(dd == 1); L = np.nonzero(dd == -1)[1]-cs
        for i in np.nonzero(L >= 16)[0]:
            r, c = rs[i], cs[i]; out.append((int(L[i]), 'z' if ax == 0 else 'x', int(r+1+(0 if ax == 0 else 100)), int(c+(100 if ax == 0 else 0)), int(hh[r, c+2]), int(hh[r+1, c+2])))
for o in sorted(out, reverse=True)[:26]: print(o)
