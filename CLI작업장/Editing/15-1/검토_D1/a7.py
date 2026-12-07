import json, collections
from pathlib import Path
import numpy as np
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\검토_D1')
d = np.load(OUT/'cache.npz'); V, B, X0, Z0 = d['V'], d['B'], int(d['X0']), int(d['Z0'])
NM = json.load(open(OUT/'names.json', encoding='utf8')); N = [n.split('[')[0] for n in NM]
SK = {'air', 'cave_air', 'water', 'short_grass', 'tall_grass'}
def topb(A, x, z):
    for y in range(64 + 100, 0, -1):
        n = N[A[y, z - Z0, x - X0]]
        if n not in SK: return y - 64, NM[A[y, z - Z0, x - X0]]
# 북쪽 다리 자리 물 위로 솟은 것
c = collections.Counter(); ex = []
for x in range(3995, 4150):
    for z in range(2528, 2552):
        y, s = topb(V, x, z)
        if y >= 62 and not s.startswith(('grass_block', 'sand', 'gravel', 'dirt', 'stone', 'andesite', 'coarse', 'rooted', 'oak_leaves', 'tuff')):
            c[s] += 1; ex.append((x, y, z, s, topb(B, x, z)))
print(c); print(ex[:30])
# 양 끝 흙 무더기
for x in (3999, 4001, 4003, 4142, 4145):
    print(x, [(z, topb(V, x, z), topb(B, x, z)[1][:12]) for z in range(2534, 2547, 2)])
# 바뀐 칸 중 북쪽 다리 자리: 전→후
chg = collections.Counter()
for y in range(384):
    pass
sub = (V != B)[:, 2528 - Z0:2552 - Z0, 3995 - X0:4150 - X0]
for a, b, cc in zip(*np.nonzero(sub)):
    chg[(N[B[a, b + 2528 - Z0, cc + 3995 - X0]], N[V[a, b + 2528 - Z0, cc + 3995 - X0]])] += 1
print(chg)
