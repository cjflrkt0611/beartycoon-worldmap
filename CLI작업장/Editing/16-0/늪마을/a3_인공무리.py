"""16-0 늪마을 3: 인공·나무 블록 무리와 들머리 흙길 살펴보기(읽기만)."""
import sys
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\늪마을')
import m0_공통 as M
W = M.World()
v = W.v
for grp in (('dark_oak_planks', 'dark_oak_wood'), ('oak_log', 'oak_leaves'), ('mud_brick_slab',), ('stone_brick_stairs',)):
    ids = [i for i, n in enumerate(W.names) if n in grp]
    m = np.isin(v, ids)
    lab, n = nd.label(m, structure=np.ones((3, 3, 3)))
    print(grp, '무리', n)
    for s in nd.find_objects(lab)[:40]:
        y, z, x = s
        print('   x', x.start+W.X0, x.stop-1+W.X0, 'z', z.start+W.Z0, z.stop-1+W.Z0, 'y', y.start+W.Y0, y.stop-1+W.Y0, '칸', int(m[s].sum()))
P = (W.topname == 'dirt_path')
for (x, z) in ((1909, 4138), (1906, 4206), (1845, 4318)):
    print('들머리', x, z)
    for zz in range(z-5, z+6):
        print('   ', zz, ''.join(('#' if P[zz-W.Z0, xx-W.X0] else ('~' if W.wet[zz-W.Z0, xx-W.X0] else str(W.hg[zz-W.Z0, xx-W.X0] % 10))) for xx in range(x-12, x+13)), f'x{x-12}..{x+12}')
