import os, sys, numpy as np
import importlib.util
spec = importlib.util.spec_from_file_location('m', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'v17b.py')); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
io = m.io
from collections import Counter
cnt = Counter(); tops = Counter(); ex = []
for f in ('r.1.4.mca', 'r.2.4.mca'):
    ro = open(os.path.join(m.O, f), 'rb').read(); rw = open(os.path.join(m.SNAP, f), 'rb').read()
    for i in range(1024):
        po, pw = io.payload(ro, i), io.payload(rw, i)
        if po == pw: continue
        va = io.chunk_volume(io.parse(po)[1]); vb = io.chunk_volume(io.parse(pw)[1])
        d = va != vb
        if not d.any(): continue
        ga, ta, ka = m.ground(va); gb, tb, kb = m.ground(vb)
        yy = np.arange(384)[:, None, None]; low = np.minimum(ga, gb)[None]
        deep = d & (yy < low - 8)
        for y, z, x in zip(*np.nonzero(deep)):
            cnt[(io.REG.names[va[y, z, x]], io.REG.names[vb[y, z, x]])] += 1
            tops[io.REG.names[va[ga[z, x], z, x]]] += 1
            if len(ex) < 3: ex.append((f, i, y - 64, int(ga[z, x]) - 64))
print(cnt.most_common(8)); print('그 열 맨 위 블록', tops.most_common(5)); print(ex)
