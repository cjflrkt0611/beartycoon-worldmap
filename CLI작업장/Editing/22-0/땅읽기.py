"""정본에서 설산 상자의 땅 높이(얼음 칼날·눈 겹·풀 뺀 단단한 윗면), 윗블록, 인공·나무 표시 → 땅.npz"""
import sys, numpy as np
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io, scan151
X0, Z0, X1, Z1 = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
V, (ox, oz) = L.read_box(X0, Z0, X1, Z1)
T = scan151.tables()
names = io.REG.names if hasattr(io.REG, 'names') else None
nm = np.array([io.REG.get(i) if False else '' for i in range(0)])
soft = T['air'] | T['plant'] | T['leaf'] | T['fluid']
keys = io.REG.keys() if callable(getattr(io.REG, 'keys', None)) else io.REG.keys
lab = [str(k) for k in keys]
ice = np.array(['packed_ice' in k or 'blue_ice' in k or k.startswith('ice') or k.startswith('minecraft:ice') for k in lab] + [False]*(len(soft)-len(lab)))
snowl = np.array([('snow[' in k or k.endswith('snow') or 'minecraft:snow[' in k) and 'block' not in k for k in lab] + [False]*(len(soft)-len(lab)))
sub = V[:, Z0-oz:Z1-oz+1, X0-ox:X1-ox+1]
solid = ~(soft[sub] | snowl[sub])
ground = solid & ~ice[sub]
ny = sub.shape[0]
def topof(m):
    idx = ny - 1 - np.argmax(m[::-1], 0); idx[~m.any(0)] = 0; return idx - 64
hg = topof(ground); ht = topof(solid)
Z, X = np.indices(hg.shape)
topblk = np.array(lab, dtype=object)[sub[hg + 64, Z, X]] if True else None
art = T['art'][sub].any(0); tree = (T['leaf'][sub]).any(0)
np.savez_compressed(Path(__file__).parent/f'땅_{X0}_{Z0}.npz', hg=hg, ht=ht, top=topblk.astype(str), art=art, tree=tree, x0=X0, z0=Z0)
print('읽음', hg.shape, '최고 땅', hg.max(), np.unravel_index(hg.argmax(), hg.shape), '최고 포함 얼음', ht.max())
