r"""판독 결과 살피기(읽기만): python -I -X utf8 살핌.py x1 x2 z1 z2 [step]  → 지면 높이 + 그 위 줄기(T)·잎(L)·지은 것(B)"""
import sys, json, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent
d = np.load(HERE / '판독_6.npz'); V, X0, Z0 = d['V'], int(d['X0']), int(d['Z0']); G = np.load(HERE / 'G6.npy')
K = json.load(open(HERE / 'names_6.json', encoding='utf8')); B = [k.split('[')[0].replace('minecraft:', '') for k in K]
x1, x2, z1, z2 = map(int, sys.argv[1:5]); st = int(sys.argv[5]) if len(sys.argv) > 5 else 1
print('      ' + ''.join(f'{x % 1000:4d}' for x in range(x1, x2 + 1, st)))
for z in range(z1, z2 + 1, st):
    row = []
    for x in range(x1, x2 + 1, st):
        g = int(G[z - Z0, x - X0]); m = ' '
        for y in range(g + 1, g + 30):
            b = B[V[y + 64, z - Z0, x - X0]]
            if b.endswith(('_log', '_wood')): m = 'T'; break
            if b.endswith('_leaves') and m == ' ': m = 'L'
            if b not in ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'leaf_litter', 'bush', 'water') and not b.endswith(('_leaves', 'flower', 'petals', 'tulip', 'poppy', 'dandelion', 'vine')) and m != 'T': m = 'B'
        row.append(f'{g:3d}{m}')
    print(f'{z:5d} ' + ''.join(row))
if len(sys.argv) > 6:
    y = int(sys.argv[6]); import collections
    print('Y', y, collections.Counter(B[i] for i in V[y + 64, z1 - Z0:z2 - Z0 + 1, x1 - X0:x2 - X0 + 1].ravel()).most_common(12))
