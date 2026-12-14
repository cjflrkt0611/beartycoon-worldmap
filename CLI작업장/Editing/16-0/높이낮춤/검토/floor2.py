import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import numpy as np
from collections import Counter
BED = io.REG.get('bedrock')
nc = dict(chunks(NEW/'dimensions/minecraft/overworld/region/r.7.8.mca'))
agree = Counter()
for i, o in chunks(OLD/'dimensions/minecraft/overworld/region/r.7.8.mca'):
    vo = io.chunk_volume(o); vn = io.chunk_volume(nc[i])
    ob = (vo[0:5] == BED).any(axis=0); nb = vn[0] == BED
    for x, y in zip(ob.ravel(), nb.ravel()): agree[(bool(x), bool(y))] += 1
print('(옛 y-64..-60에 기반암 있음, 새 y-64 기반암) 칸 수', agree)
