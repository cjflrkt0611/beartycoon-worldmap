"""D1 두 다리 범위(읽기만): 다리 재질 블록 칸의 x·z·y 범위와 갑판 높이별 칸 수."""
import sys, collections
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
V, (X0, Z0) = L.read_box(3850, 2480, 4220, 2820)
N = io.REG.names
for nmset in (('stone_bricks', 'mossy_stone_bricks', 'stone_brick_slab', 'stone_brick_stairs', 'stone_brick_wall', 'mossy_stone_brick_wall', 'lantern', 'chiseled_stone_bricks', 'cracked_stone_bricks'), ('dark_oak_planks', 'dark_oak_fence', 'dark_oak_log', 'dark_oak_slab', 'dark_oak_stairs', 'lantern', 'spruce_fence')):
    m = np.isin(V, [i for i, n in enumerate(N) if n.split('[')[0] in nmset])
    y, z, x = np.nonzero(m)
    sel = (z + Z0 > 2700) if 'stone_bricks' in nmset else (z + Z0 < 2700)
    y, z, x = y[sel], z[sel], x[sel]
    print(nmset[0], '칸', len(y), 'x', x.min() + X0, x.max() + X0, 'z', z.min() + Z0, z.max() + Z0, 'y', y.min() - 64, y.max() - 64)
    print('  y별', sorted(collections.Counter((y - 64).tolist()).items())[-12:])
    print('  z별', sorted(collections.Counter((z + Z0).tolist()).items()))
    u = collections.Counter(N[V[a, b, c]].split('[')[0] for a, b, c in zip(y, z, x)); print('  ', u.most_common())
