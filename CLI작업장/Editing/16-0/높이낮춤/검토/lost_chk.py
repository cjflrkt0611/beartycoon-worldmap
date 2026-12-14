import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import numpy as np
from collections import Counter
c = Counter(); n = 0
for i, o in chunks(OLD/'dimensions/minecraft/overworld/region/r.7.4.mca'):
    v = io.chunk_volume(o); n += 1
    u, k = np.unique(v[0:53], return_counts=True)
    for g, kk in zip(u, k): c[io.REG.names[int(g)]] += int(kk)
    for e in plain(9, o['block_entities'][1]): c['BEy'+str(e['y']//16*16)] += 1
print(n, c.most_common())
