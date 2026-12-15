r"""칸 이름(읽기만): python -I -X utf8 칸34.py <N> x0 x1 y0 y1 z0 z1 — 공기 빼고 이름."""
import sys, json, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; n = sys.argv[1]
d = np.load(HERE / n / '판독.npz'); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0'])
K = json.load(open(HERE / n / 'names.json', encoding='utf8'))
x0, x1, y0, y1, z0, z1 = map(int, sys.argv[2:8]); allp = len(sys.argv) > 8
for y in range(y0, y1 + 1):
    for z in range(z0, z1 + 1):
        for x in range(x0, x1 + 1):
            k = K[V[y + 64, z - Z0, x - X0]].replace('minecraft:', '')
            if allp or k not in ('air', 'cave_air'): print(x, y, z, k)
