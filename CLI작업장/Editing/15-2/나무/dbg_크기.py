"""재기(A) 크기 vs 심음(B) 도감 크기. python -I -X utf8 dbg_크기.py <지역>"""
import sys, json, collections
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
nm = sys.argv[1]
a = collections.Counter(); lf = collections.Counter(); b = collections.Counter(); pair = collections.Counter(); hs = collections.Counter()
for f in sorted((HERE/'w').glob(f'A_{nm}_*.npz')):
    for t in json.loads(str(np.load(f)['extra']))['trees']: a[t['cls']] += 1; lf[t['leaf']] += 1; hs[t['h']] += 1
for f in sorted((HERE/'w').glob(f'B_{nm}_*.npz')):
    for p in json.loads(str(np.load(f)['extra']))['placed']: b[p['tcls']] += 1; pair[(p['cls'], p['tcls'], p['h'])] += 1
print('재기 크기', dict(a), '잎', dict(lf)); print('재기 높이', sorted(hs.items()))
print('심음 도감 크기', dict(b)); print('원래→도감(높이)', sorted(pair.items(), key=lambda kv: -kv[1])[:30])
