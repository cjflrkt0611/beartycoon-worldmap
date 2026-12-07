import json, collections
from pathlib import Path
import numpy as np
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\검토_D1')
d = np.load(OUT/'cache.npz'); V, B, X0, Z0 = d['V'], d['B'], int(d['X0']), int(d['Z0'])
NM = json.load(open(OUT/'names.json', encoding='utf8')); N = [n.split('[')[0] for n in NM]
D = json.load(open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\15-0\D1다리_설계.json', encoding='utf8'))['블록']
DC = {tuple(map(int, k.split(','))) for k in D}
def n_(x, y, z, A=V): return N[A[y + 64, z - Z0, x - X0]]
exp = collections.Counter(); ex = []
for x in range(3925, 4125):
    for z in range(2740, 2762):
        for y in range(55, 82):
            if (x, y, z) in DC: continue
            n = n_(x, y, z)
            if n in ('stone_bricks', 'stone') and V[y + 64, z - Z0, x - X0] != B[y + 64, z - Z0, x - X0]:
                opn = [k for k, (dx, dz) in dict(북=(0, -1), 남=(0, 1), 서=(-1, 0), 동=(1, 0)).items() if n_(x + dx, y, z + dz) in ('air', 'cave_air', 'short_grass', 'tall_grass')]
                if opn: exp[n] += 1; ex.append((x, y, z, n, opn))
print('드러난 새 받침', dict(exp)); print(ex[:20])
# 교각 모퉁이 대각 틈 자리 상태
for p in [(3996, 2746), (4002, 2746), (3997, 2746), (3996, 2747), (4001, 2746)]:
    x, z = p; print(p, [(y, NM[V[y + 64, z - Z0, x - X0]][:60]) for y in range(70, 75)])
