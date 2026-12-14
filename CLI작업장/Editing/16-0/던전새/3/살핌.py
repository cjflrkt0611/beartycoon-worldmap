r"""판독_새.npz 살펴보기(읽기만): 지면 높이·겉 재질·물·얼음 칼날(땅 위 얼음 기둥)·나무·땅속 빈칸. 4칸 한 글자 지도.
python -I -X utf8 살핌.py [x1 z1 x2 z2]"""
import sys, json, collections
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
d = np.load(HERE / '판독_새.npz'); V = d['V']; X0, Z0 = int(d['X0']), int(d['Z0'])
K = json.load(open(HERE / 'names.json', encoding='utf8')); B = np.array([k.split('[')[0].replace('minecraft:', '') for k in K])
SOFT = {'air', 'cave_air', 'snow', 'short_grass', 'fern', 'tall_grass', 'large_fern', 'sweet_berry_bush', 'dead_bush', 'bush', 'leaf_litter', 'vine'}
isair = np.isin(B, ['air', 'cave_air'])
soft = np.array([b in SOFT or b.endswith(('_leaves', '_log', '_wood', '_sapling')) or b in ('water', 'ice', 'packed_ice', 'blue_ice', 'powder_snow') for b in B])
S = soft[V]; Y = S.shape[0]
top = Y - 1 - np.argmax(~S[::-1], 0); GT = top - 64          # 꽉 찬 자연 땅 꼭대기 y
zi, xi = np.indices(GT.shape); surf = B[V[top, zi, xi]]; above = B[V[np.minimum(top + 1, Y - 1), zi, xi]]
icecol = np.isin(B, ['ice', 'packed_ice', 'blue_ice'])[V]; ICE = icecol[top + 1:, :, :].any(0) if False else np.array([[icecol[top[z, x] + 1:top[z, x] + 40, z, x].sum() for x in range(V.shape[2])] for z in range(V.shape[1])])
WAT = np.isin(B, ['water'])[V].any(0)
TREE = np.array([b.endswith(('_log', '_leaves', '_wood')) for b in B])[V].any(0)
a = isair[V]; c = np.cumsum(a, 0)
HOLE = c[np.maximum(top - 3, 0), zi, xi] - c[np.maximum(top - 70, 0), zi, xi]    # 지면 3칸 밑 ~ 70칸 밑 빈칸 수
np.savez_compressed(HERE / '살핌.npz', GT=GT, ICE=ICE, WAT=WAT, TREE=TREE, HOLE=HOLE, X0=X0, Z0=Z0)
json.dump(dict(surf=collections.Counter(surf.ravel().tolist()).most_common(12), above=collections.Counter(above.ravel().tolist()).most_common(12)), sys.stdout, ensure_ascii=False); print()
x1, z1, x2, z2 = (map(int, sys.argv[1:5]) if len(sys.argv) > 4 else (X0, Z0, X0 + V.shape[2] - 1, Z0 + V.shape[1] - 1))
print('지면 높이 범위', int(GT.min()), int(GT.max()), '얼음 칼날 열', int((ICE > 0).sum()), '물 열', int(WAT.sum()), '나무 열', int(TREE.sum()), '땅속 빈칸 있는 열', int((HOLE > 0).sum()))
print('     ' + ''.join(f'{x:<8}' for x in range(x1, x2 + 1, 8)))
for z in range(z1, z2 + 1, 4):
    row = ''
    for x in range(x1, x2 + 1, 4):
        sz, sx = slice(z - Z0, z - Z0 + 4), slice(x - X0, x - X0 + 4)
        if WAT[sz, sx].any(): ch = '~ '
        elif (ICE[sz, sx] > 0).any(): ch = '^' + str(min(9, int(ICE[sz, sx].max()) // 3))
        elif TREE[sz, sx].any(): ch = 'T '
        elif (HOLE[sz, sx] > 0).any(): ch = 'o' + str(int(GT[sz, sx].mean()) % 10)
        else: ch = f'{int(GT[sz, sx].mean()) % 100:02d}'
        row += ch
    print(f'{z:<5}' + row)
