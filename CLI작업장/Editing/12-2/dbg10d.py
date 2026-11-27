import numpy as np
D = np.load('M10_설계.npz'); n = [str(s) for s in D['names']]; h = D['h_before']; a = D['surf_after_A']; b = D['surf_before']
for z, xs in ((1200, range(215, 300, 2)), (1500, range(250, 330, 2))):
    print('z', z, [(x, int(h[z, x-100]), n[b[z, x-100]][:5], n[a[z, x-100]][:5]) for x in xs])
x = 1000; print('x', x, [(z, int(h[z, x-100]), n[b[z, x-100]][:5], n[a[z, x-100]][:5]) for z in range(1900, 2010, 3)])
