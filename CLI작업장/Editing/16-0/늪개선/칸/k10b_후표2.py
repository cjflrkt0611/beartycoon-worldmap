"""보정 칸을 얹은 뒤 높이·재질 표(읽기만). python k10_후표.py x0 z0 x1 z1"""
import json, sys
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
from pathlib import Path
HERE = Path(__file__).resolve().parent
a, b, c, e = map(int, sys.argv[1:5])
C = json.load(open(HERE/'늪보정2_칸.json', encoding='utf8'))['칸']
def gid(k): return io.REG.get(k.split('[')[0], **(dict(p.split('=') for p in k[k.index('[')+1:-1].split(',')) if '[' in k else {}))
V, (OX, OZ) = L.read_box(a, b, c, e); V1 = V.copy()
for q in C:
    if OX <= q['x'] < OX+V.shape[2] and OZ <= q['z'] < OZ+V.shape[1]: V1[q['y']+64, q['z']-OZ, q['x']-OX] = gid(q['후'])
N = io.REG.names
soft = np.array([n in ('air', 'cave_air', 'water') or n.endswith(('_leaves', '_log', '_wood', '_fence')) or n in ('short_grass', 'fern', 'large_fern', 'moss_carpet', 'firefly_bush', 'bush', 'blue_orchid', 'lily_pad', 'vine', 'leaf_litter', 'mangrove_roots', 'sugar_cane', 'tall_grass', 'seagrass', 'tall_seagrass') for n in N])
W = np.array([n == 'water' for n in N])
ab = {'stone': 'S', 'andesite': 'A', 'cobblestone': 'C', 'mossy_cobblestone': 'M', 'mud': 'm', 'grass_block': 'g', 'dirt': 'd', 'tuff': 'T', 'gravel': 'v', 'moss_block': 'o', 'coarse_dirt': 'c', 'clay': 'y'}
for VV, nm in ((V, '전'), (V1, '후')):
    S = ~soft[VV]; H = VV.shape[0]-1-np.argmax(S[::-1], 0); Wm = W[VV[130]]
    print(nm, 'x', a, '..', c)
    for z in range(b, e+1):
        print(z, ''.join(f"{H[z-OZ, x-OX]-64-60:2d}{ab.get(N[VV[H[z-OZ, x-OX], z-OZ, x-OX]], '?')}{'~' if Wm[z-OZ, x-OX] and H[z-OZ, x-OX]-64 < 66 else ' '}" for x in range(a, c+1)))
