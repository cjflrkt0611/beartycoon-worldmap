"""진입로 단면 글자 지도: python -I -X utf8 peekw.py x0 z0 x1 z1 dx dz  — 칸마다 땅 높이와 윗면 기호"""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
x0, z0, x1, z1, sx, sz = map(int, sys.argv[1:7])
D = np.load(HERE/'판독.npz'); OX, OZ = [int(v) for v in D['origin']]; gn = D['gnames']
G = D['G']; GB = D['GB']; ART = D['ART']; TR = D['TR']; W = D['W']
SYM = {'dirt_path': '=', 'grass_block': '.', 'stone': '#', 'andesite': '#', 'gravel': ':', 'mud_brick_slab': 's', 'dirt': 'd', 'coarse_dirt': 'c', 'cobblestone': 'o',
       'sand': '~', 'snow_block': '*', 'podzol': 'p', 'tuff': '#', 'terracotta': 't', 'mossy_cobblestone': 'o'}
print('     ' + ''.join(f'{x:>5d}' for x in range(x0, x1+1, sx)))
for z in range(z0, z1+1, sz):
    row = []
    for x in range(x0, x1+1, sx):
        i, j = z-OZ, x-OX; n = str(gn[GB[i, j]]) if GB[i, j] >= 0 else '?'
        s = SYM.get(n, 'A' if ART[i, j] else '?')
        if W[i, j] > G[i, j]: s = 'w'
        row.append(f'{G[i, j]:4d}{s}')
    print(f'{z:5d}' + ''.join(row))
