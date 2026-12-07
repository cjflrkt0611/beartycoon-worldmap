import sys
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
V, (X0, Z0) = L.read_box(2680, 1864, 2825, 2296)
nm = [n.split('[')[0].split(':')[-1] for n in io.REG.names]
nat = np.array([n in ('grass_block', 'dirt', 'coarse_dirt', 'stone', 'andesite', 'diorite', 'granite', 'gravel', 'tuff', 'podzol', 'rooted_dirt', 'moss_block', 'clay', 'sand', 'calcite', 'mud') for n in nm])
G = 383 - np.argmax(nat[V][::-1], 0) - 64
for z in range(1864, 2297, 24):
    r = G[z - Z0, 2680 - X0:2826 - X0]
    print(z, ' '.join(f'{v:3d}' for v in r[::12]))
