"""창 하나의 전/후 그루 차이 보기. python -I -X utf8 dbg_그루.py <지역> <번호>"""
import sys, json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
nm, k = sys.argv[1], int(sys.argv[2])
r = json.loads(str(np.load(HERE/f'w/D_{nm}_{k:03d}.npz')['r']))
b = json.loads(str(np.load(HERE/f'w/B_{nm}_{k:03d}.npz')['extra']))
print('전', len(r['전']), '후', len(r['후']), '심음', len(b['placed']), '못놓음', b['skipped'])
pre = r['전']; post = r['후']
for p in b['placed']:
    near = [t for t in post if abs(t[0]-p['x']) <= 2 and abs(t[1]-p['z']) <= 2]
    if not near: print('후 재기에 없음', p['x'], p['z'], p['t'], p['tcls'], p['h'], p['w'])
for t in pre:
    near = [q for q in b['placed'] if abs(t[0]-q['x']) <= 4 and abs(t[1]-q['z']) <= 4]
    if not near: print('전 나무에 짝 없음', t)
