import sys, json, collections
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE)); import c0_공통 as C
io, L = C.io, C.L
cells = json.load(open(HERE/'빈3_칸.json', encoding='utf8'))['칸']
W = {(c['x'], c['z']): max(cc['y'] for cc in [c]) for c in cells if c['후'].startswith('minecraft:water')}
top = {}
for c in cells:
    if c['후'].startswith('minecraft:water'): top[(c['x'], c['z'])] = max(top.get((c['x'], c['z']), -99), c['y'])
put = {(c['x'], c['y'], c['z']): c['후'] for c in cells}
cnt = collections.Counter(); where = []
xs = [k[0] for k in top]; zs = [k[1] for k in top]
V, (X0, Z0) = L.read_box(min(xs), min(zs), max(xs), max(zs)); N = io.REG.names
for (x, z), y in top.items():
    for yy in range(y+1, 320):
        b = put.get((x, yy, z), 'minecraft:'+N[V[yy+64, z-Z0, x-X0]])
        n = b.split('[')[0].replace('minecraft:', '')
        if n not in ('air', 'cave_air', 'lily_pad'): cnt[(n, yy-y)] += 1; where.append((x, yy, z, n)); break
print(cnt.most_common(20)); print(where[:10])
