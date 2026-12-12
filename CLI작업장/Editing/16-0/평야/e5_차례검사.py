# -*- coding: utf-8 -*-
"""13절 칸 파일을 쓰는 차례대로 사본 위에 얹어 보며 '지금=전'이 모두 맞는지, 들끼리 겹친 칸이 있는지 잼(세계 쓰기 0).
python -I -X utf8 e5_차례검사.py <사본 region> → 차례검사3.json"""
import sys, json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2]/'Source'))
import b31_io as io, b94_lib as L
st = {}; R = {}; ps = lambda p: io.REG.get(p.split('[')[0], **(dict(kv.split('=') for kv in p[:-1].split('[')[1].split(',')) if '[' in p else {}))
for f in '3 5 6 8 7 1'.split():
    d = np.load(HERE/f'칸3_{f}.npz'); I = np.array([ps(str(p)) for p in d['pal']]); x, y, z = d['x'].astype(int), d['y'].astype(int), d['z'].astype(int); a, b = I[d['전']], I[d['후']]; bad = over = 0; T = (x >> 8)*100+(z >> 8)
    for t in np.unique(T):
        k = np.nonzero(T == t)[0]; X0, Z0 = (t//100) << 8, (t % 100) << 8; v, (ox, oz) = L.read_box(X0, Z0, X0+255, Z0+255, base=Path(sys.argv[1])); cur = v[y[k]+64, z[k]-oz, x[k]-ox].astype(int)
        for i, j in enumerate(k.tolist()):
            q = st.get((x[j], y[j], z[j]))
            if q is not None: cur[i] = q; over += 1
        bad += int((cur != a[k]).sum())
    D2 = None
    for i, j, l, n in zip(x.tolist(), y.tolist(), z.tolist(), b.tolist()): 
        if f != '1': st[(i, j, l)] = n
    R[f] = dict(칸=len(x), 지금과다름=bad, 앞들과겹친칸=over); print(f, R[f], flush=True)
json.dump(R, open(HERE/'차례검사3.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
