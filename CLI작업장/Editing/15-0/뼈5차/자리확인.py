"""거인 뼈 5차 자리 넓이 확인: 새 설계도 판(블록 열+2칸, 둘레 이음 7칸)에 길·인공물·물이 있는지(정본 읽기만)."""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
RV = WS.parent/'review/claude/07-2_마을건축'; sys.path[1:1] = [str(RV), str(RV.parent/'07-1_경유구조물')]
import b31_io as io, b94_lib as L, designs09, pipe09
E = {e[1]: e for e in designs09.all_designs()}['cen_giant_bones']
b, _ = pipe09.build(E)
cx, cz, R = 2740, 2088, 1
rot = lambda x, z: [(x, z), (-z, x), (-x, -z), (z, -x)][R]
pts = [rot(x, z) for (x, y, z), s in b.b.items() if s and y >= -1 and s not in ('air', 'cave_air')]
xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
print('새 판 범위 x', cx + min(xs), cx + max(xs), 'z', cz + min(zs), cz + max(zs))
M = 24
V, (X0, Z0) = L.read_box(cx + min(xs) - M, cz + min(zs) - M, cx + max(xs) + M, cz + max(zs) + M)
nm = [n.split('[')[0].split(':')[-1] for n in io.REG.names]
surf = np.zeros(V.shape[1:], bool)
for dx, dz in pts: surf[cz + dz - Z0, cx + dx - X0] = True
pad = nd.binary_dilation(surf, iterations=2); ring = nd.binary_dilation(pad, iterations=7) & ~pad
OLDB = {'bone_block', 'calcite', 'diorite', 'dripstone_block', 'tuff', 'moss_block', 'moss_carpet', 'coarse_dirt', 'rooted_dirt', 'chest', 'lantern', 'vine', 'short_grass', 'fern', 'gravel', 'dirt', 'grass_block'}
NAT = {'stone', 'andesite', 'granite', 'deepslate', 'water', 'air', 'cave_air', 'sand', 'clay', 'podzol', 'snow', 'tall_grass', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush'}
def scan(mask, nm_):
    c = collections.Counter(); where = {}
    for i, j in zip(*np.nonzero(mask)):
        col = V[60:200, i, j]
        for y, v in enumerate(col):
            n = nm[v]
            if n in OLDB or n in NAT or n.endswith(('_leaves', '_log', '_wood', 'flower', 'tulip', 'sapling')) or n in ('poppy', 'dandelion', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'wildflowers', 'pink_petals', 'allium', 'mangrove_roots'): continue
            c[n] += 1; where.setdefault(n, (X0 + j, y + 60 - 64, Z0 + i))
    print(nm_, dict(c.most_common(15)), where)
scan(pad, '판 안')
scan(ring, '둘레 7칸')
d = np.load(WS/'Editing/15-0/길/길칸.npz'); ox, oz = d['origin']
RD = d['ROAD']; sub = RD[Z0 - oz:Z0 - oz + V.shape[1], X0 - ox:X0 - ox + V.shape[2]]
print('15-0 새 길 칸: 판 안', int((sub & pad).sum()), '둘레', int((sub & ring).sum()))
wat = np.array([n == 'water' for n in nm])[V[120:150]].any(0)
print('물 열: 판 안', int((wat & pad).sum()), '둘레', int((wat & ring).sum()))
dp = np.array([n == 'dirt_path' for n in nm])[V[100:200]].any(0)
print('흙길 열: 판 안', int((dp & pad).sum()), '둘레', int((dp & ring).sum()))
if (dp & (pad | ring)).any():
    i, j = np.argwhere(dp & (pad | ring))[0]; print(' 흙길 예', X0 + j, Z0 + i)
