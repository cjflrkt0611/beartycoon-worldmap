"""D1 옛 다리 둘레 인공 블록 덩어리(읽기만): 종류·범위별로."""
import sys, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
V, (X0, Z0) = L.read_box(3840, 2480, 4240, 2800)
N = io.REG.names
NAT = {'stone', 'dirt', 'grass_block', 'gravel', 'andesite', 'diorite', 'granite', 'tuff', 'coarse_dirt', 'podzol', 'rooted_dirt', 'moss_block', 'clay', 'sand', 'red_sand', 'calcite',
       'deepslate', 'mud', 'dirt_path', 'sandstone', 'red_sandstone', 'water', 'air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'bush', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant',
       'leaf_litter', 'wildflowers', 'dead_bush', 'cactus', 'short_dry_grass', 'tall_dry_grass', 'copper_ore', 'iron_ore', 'coal_ore', 'gold_ore', 'lapis_ore', 'redstone_ore', 'emerald_ore', 'diamond_ore', 'firefly_bush', 'lily_pad', 'sugar_cane', 'smooth_sandstone'}
base = [n.split('[')[0] for n in N]
art = np.array([not (b in NAT or b.endswith(('terracotta', '_leaves', '_log', '_wood', 'flower', 'tulip', 'sapling'))) for b in base])[V]
lab, n = nd.label(art, np.ones((3, 3, 3)))
for c in range(1, n + 1):
    q = np.argwhere(lab == c)
    if len(q) < 5: continue
    cnt = collections.Counter(base[V[a, b, c_]] for a, b, c_ in q)
    print(len(q), 'x', q[:, 2].min() + X0, q[:, 2].max() + X0, 'z', q[:, 1].min() + Z0, q[:, 1].max() + Z0, 'y', q[:, 0].min() - 64, q[:, 0].max() - 64, cnt.most_common(6))
C = np.load(WS/'Editing/15-0/길/길칸.npz'); RX, RZ = [int(v) for v in C['origin']]; R = C['ROAD']; RH = C['RH']
zs, xs = np.nonzero(R[2700 - RZ:2820 - RZ, 3820 - RX:4260 - RX]); print('새 길 칸 (x,z,h) 예')
pts = sorted(set((int(x + 3820), int(z + 2700), int(RH[z + 2700 - RZ, x + 3820 - RX])) for z, x in zip(zs, xs)))
for p in pts[::25]: print(' ', p)
for p in ('Editing/14-0/길_재현.npz',):
    d = np.load(WS/p); ox_, oz_ = [int(v) for v in d['origin']]; R2 = d['ROAD']; RH2 = d['RH']
    zs, xs = np.nonzero(R2); sel = (xs + ox_ > 3800) & (zs + oz_ > 2700) & (zs + oz_ < 2820)
    print('14-0 길 동쪽 끝', sorted(set((int(x + ox_), int(z + oz_), int(RH2[z, x])) for z, x in zip(zs[sel], xs[sel])))[-8:])
