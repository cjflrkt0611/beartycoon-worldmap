"""15-1 검토 뼈: 세부 확인(정강이 단면, 매단 랜턴 받침, 새 줄기 밖 잎이 붙은 덩어리, 뜬 이끼)."""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\검토_뼈')
D = np.load(OUT/'vol.npz'); V, PRE, DM = D['V'], D['PRE'], D['DM']; Y0 = int(D['Y0']); X0, Z0 = D['origin']
names = json.load(open(OUT/'names.json', encoding='utf8')); bn = [n.split('[')[0].split(':')[-1] for n in names]
M = np.load(OUT/'masks.npz')
CH = {'air': '.', 'cave_air': '.', 'bone_block': 'B', 'calcite': 'c', 'diorite': 'd', 'tuff': 't', 'dripstone_block': 'r', 'moss_block': 'M', 'grass_block': 'g', 'dirt': 'D',
      'coarse_dirt': 'o', 'stone': 's', 'rooted_dirt': 'R', 'gravel': 'v', 'short_grass': ',', 'moss_carpet': '_', 'fern': ',', 'vine': '|', 'lantern': 'L', 'chest': 'C'}
def sec(z, xa, xb, ya, yb):
    i = z - Z0; print(f'--- 단면 z={z} x {xa}..{xb} (위가 높음)')
    for y in range(yb, ya - 1, -1):
        k = y + 64 - Y0
        row = ''.join((CH.get(bn[V[k, i, x - X0]], '?').upper() if DM[k, i, x - X0] >= 0 else CH.get(bn[V[k, i, x - X0]], '?').lower()) for x in range(xa, xb + 1))
        print(f'{y:4d} {row}')
# 매단 랜턴 위 칸
for p in np.argwhere(np.isin(V, [i for i, n in enumerate(names) if 'lantern[hanging=true' in n])):
    k, i, j = p; print('매단랜턴', X0 + j, k + Y0 - 64, Z0 + i, '위:', bn[V[k + 1, i, j]])
for p in np.argwhere(np.isin(V, [i for i, n in enumerate(names) if 'lantern[hanging=false' in n])):
    k, i, j = p; print('세운랜턴', X0 + j, k + Y0 - 64, Z0 + i, '밑:', bn[V[k - 1, i, j]])
# 새 줄기 밖 잎: 26연결 잎 덩어리가 줄기에 닿는지
leaf = np.array([n.endswith('_leaves') for n in bn]); log = np.array([(n.endswith(('_log', '_wood')) and 'stripped' not in n) for n in bn])
lv = leaf[V]; lab, _ = nd.label(lv, structure=np.ones((3, 3, 3)))
FO = nd.find_objects(lab)
lgd = nd.binary_dilation(log[V], structure=np.ones((3, 3, 3)))
for p in np.argwhere(M['newfar']):
    k, i, j = p; L_ = lab[k, i, j]; sl = FO[L_ - 1]
    m = lab[sl] == L_
    print('새줄기밖잎', X0 + j, k + Y0 - 64, Z0 + i, '덩어리칸', int(m.sum()), '줄기닿음', bool((lgd[sl] & m).any()), '밑', bn[V[k - 1, i, j]])
for x, y, z in ((2740, 77, 2075), (2708, 91, 2280)):
    k, i, j = y + 64 - Y0, z - Z0, x - X0
    print('뜬이끼', x, y, z, [[bn[V[k + a, i + b, j + c]] for a, b, c in ((-1, 0, 0), (1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]])
