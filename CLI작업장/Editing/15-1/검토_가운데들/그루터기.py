import sys, numpy as np
from pathlib import Path
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
D = np.load(Path(__file__).parent/'cen_old_stump.npz'); st, seen, ylo, X0, Z0 = D['st'], D['seen'], int(D['ylo']), int(D['X0']), int(D['Z0'])
cx, cz = 1848, 2348
zz, xx = np.mgrid[0:st.shape[1], 0:st.shape[2]]; r = np.hypot(xx + X0 - cx, zz + Z0 - cz)
inner = (r < 11.5)[None]
for y in range(st.shape[0]):
    s = st[y] & inner[0]; k = seen[y] & inner[0]
    if s.any(): print(y + ylo - 64, '설', int(s.sum()), '닿', int(k.sum()))
# 닿은 가장 높은 안쪽 칸 둘레
ys, zs, xs = np.nonzero(seen & inner)
i = np.argmax(ys); print('닿은 최고', xs[i] + X0, ys[i] + ylo - 64, zs[i] + Z0)
V, (vx, vz) = L.read_box(cx - 12, cz - 12, cx + 12, cz + 12)
yy = ys[i] + ylo
for dy in (2, 1, 0, -1):
    print('y', yy + dy - 64)
    for z in range(cz - 12, cz + 13):
        row = ''
        for x in range(cx - 12, cx + 13):
            n = io.REG.keys[V[yy + dy, z - vz, x - vx]].split(':')[-1]
            row += '.' if n in ('air', 'cave_air') else ('=' if 'slab' in n else 'P' if 'planks' in n else 'f' if 'fence' in n else 'L' if 'lantern' in n else '#')
        print(z, row)
