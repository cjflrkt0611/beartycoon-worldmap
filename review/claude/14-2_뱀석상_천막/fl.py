import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '07-2_마을건축'))
import numpy as np
from scipy import ndimage as nd
import importlib
mod = importlib.import_module(sys.argv[1]); import pipe09
for key, title, fn in mod.SAMPLES:
    b, _ = pipe09.build(('바람(마야)', key, title, fn)); B = b.b
    ks = list(B); mn = [min(k[i] for k in ks) for i in range(3)]; mx = [max(k[i] for k in ks) for i in range(3)]
    a = np.zeros([mx[i]-mn[i]+1 for i in range(3)], bool)
    for k in ks: a[tuple(k[i]-mn[i] for i in range(3))] = True
    lab, n = nd.label(a, nd.generate_binary_structure(3, 1)); base = set(lab[:, 0, :].ravel()) - {0}
    for c in range(1, n+1):
        if c in base: continue
        w = np.argwhere(lab == c)
        print(key, len(w), [ (int(p[0]+mn[0]), int(p[1]+mn[1]), int(p[2]+mn[2]), B[(int(p[0]+mn[0]), int(p[1]+mn[1]), int(p[2]+mn[2]))].split('[')[0]) for p in w[:3]])
