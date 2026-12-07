"""D1 다리 자리 판독(읽기만): 남쪽 돌다리 z2740-2780 줄의 물 높이·강 폭·양쪽 둑 높이·지금 다리 블록."""
import sys, collections
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
V, (X0, Z0) = L.read_box(3930, 2500, 4180, 2790)
N = io.REG.names
for zc in (2540, 2760):
    c = collections.Counter(); prof = []
    for x in range(3930, 4181, 5):
        col = V[:, zc - Z0, x - X0]; nm = [N[v] for v in col]
        top = max(i for i, n in enumerate(nm) if n not in ('air', 'cave_air'))
        w = [i for i, n in enumerate(nm) if n == 'water']
        prof.append((x, top - 64, nm[top].replace('minecraft:', ''), (max(w) - 64) if w else None, (min(w) - 64) if w else None))
    print('z', zc)
    for r in prof: print(' ', r)
# 다리 블록 종류
for zr in ((2530, 2552), (2748, 2775)):
    c = collections.Counter()
    for v in np.unique(V[:, zr[0] - Z0:zr[1] - Z0, :]): pass
    sub = V[120:200, zr[0] - Z0:zr[1] - Z0, :]
    u, n = np.unique(sub, return_counts=True)
    print(zr, sorted(((int(k), N[a]) for a, k in zip(u, n) if 'stone' in N[a] or 'oak' in N[a] or 'lantern' in N[a] or 'brick' in N[a]), reverse=True)[:15])
