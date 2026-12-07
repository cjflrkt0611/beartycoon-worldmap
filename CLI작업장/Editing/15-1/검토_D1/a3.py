import json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\검토_D1')
d = np.load(OUT/'cache.npz'); V, B, X0, Z0 = d['V'], d['B'], int(d['X0']), int(d['Z0'])
NM = json.load(open(OUT/'names.json', encoding='utf8')); N = [n.split('[')[0] for n in NM]
D = json.load(open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\15-0\D1다리_설계.json', encoding='utf8'))['블록']
DC = {tuple(map(int, k.split(','))) for k in D}
def g(A, x, y, z): return A[y + 64, z - Z0, x - X0]
def s_(x, y, z, A=None):
    s = NM[g(V if A is None else A, x, y, z)]; return s.replace('stone_brick', 'SB').replace('waterlogged=false', '').replace('[', '(').replace(']', ')')
for x in (3940, 3999, 4020, 4090):
    print('== 단면 x', x)
    for y in range(79, 68, -1):
        print(y, ' | '.join(f'{s_(x, y, z)[:22]:22s}' for z in range(2745, 2756)))
# 설계 밖 석재: 새로 생긴 것 / 전부터 있던 것
BR = ('stone_brick', 'mossy_stone_brick', 'cracked_stone_brick', 'chiseled_stone_brick', 'cobblestone', 'mossy_cobblestone', 'lantern', 'sandstone_slab', 'smooth_sandstone', 'cut_sandstone')
new, old = collections.Counter(), collections.defaultdict(list)
for x in range(3860, 4200):
    for z in range(2735, 2790):
        for y in range(55, 95):
            n = N[g(V, x, y, z)]
            if n.startswith(BR) and (x, y, z) not in DC:
                if g(V, x, y, z) != g(B, x, y, z): new[(n, N[g(B, x, y, z)])] += 1
                else: old[n].append((x, y, z))
print('새로 생긴 설계밖 석재', new)
for n, L_ in old.items():
    a = np.array(L_); print('전부터', n, len(L_), 'x', a[:, 0].min(), a[:, 0].max(), 'y', a[:, 1].min(), a[:, 1].max(), 'z', a[:, 2].min(), a[:, 2].max())
    m = np.zeros((60, 345), bool)
    for x, y, z in L_: m[z - 2735, x - 3860] = True
    lab, k = nd.label(m, structure=np.ones((3, 3)))
    for i in range(1, k + 1):
        zz, xx = np.nonzero(lab == i); ys = [y for x, y, z in L_ if lab[z - 2735, x - 3860] == i]
        print('    덩어리', len(ys), 'x', 3860 + xx.min(), 3860 + xx.max(), 'z', 2735 + zz.min(), 2735 + zz.max(), 'y', min(ys), max(ys))
