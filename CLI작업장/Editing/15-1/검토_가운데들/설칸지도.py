"""설칸지도 <자리> x0 z0 x1 z1 y0 y1 : 층마다 설칸(o)·닿은칸(@)"""
import sys, numpy as np
from pathlib import Path
tag = sys.argv[1]; x0, z0, x1, z1, y0, y1 = map(int, sys.argv[2:8])
D = np.load(Path(__file__).parent/f'{tag}.npz'); st, seen, ylo, X0, Z0 = D['st'], D['seen'], int(D['ylo']), int(D['X0']), int(D['Z0'])
for y in range(y0, y1 + 1):
    print('y', y, 'x', x0, '..', x1)
    for z in range(z0, z1 + 1):
        print(z, ''.join('@' if seen[y + 64 - ylo, z - Z0, x - X0] else 'o' if st[y + 64 - ylo, z - Z0, x - X0] else '.' for x in range(x0, x1 + 1)))
