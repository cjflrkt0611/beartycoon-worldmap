"""22-6 독립검토 1: 백업 대 지금 r.6.6 전체 대조 → 목록 밖 변경 수"""
import sys, json, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io
import numpy as np
F = json.load(open(WS/'QA/22-6/물고침.json', encoding='utf8'))
B = WS/'백업/15-1/22-6_물_전/region'
V, (ox, oz) = L.read_box(3072, 3072, 3583, 3583)
V0, _ = L.read_box(3072, 3072, 3583, 3583, base=B)
K = io.REG.keys
d = np.argwhere(V != V0)
print('다른 칸', len(d), '목록', len(F))
lst = {(e['x'], e['y'], e['z']): e for e in F}
got = set(); bad = []
for y, z, x in d:
    p = (int(x)+ox, int(y)-64, int(z)+oz); got.add(p)
    e = lst.get(p)
    if not e: bad.append((p, K[V0[y,z,x]], K[V[y,z,x]])); continue
    if K[V0[y,z,x]] != e['전'] or K[V[y,z,x]] != e['후']: bad.append((p, 'MISMATCH', K[V0[y,z,x]], K[V[y,z,x]], e))
print('목록 밖/불일치', len(bad)); [print(b) for b in bad[:20]]
miss = [p for p in lst if p not in got]
print('목록인데 안 바뀜', len(miss), miss[:10])
print(collections.Counter((e['전'].split('[')[0][10:], e['후'].split('[')[0][10:]) for e in F))
