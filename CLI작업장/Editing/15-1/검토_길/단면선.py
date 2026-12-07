"""한 줄(z 고정 또는 x 고정)을 따라 서는 높이(맨 위 단단한 블록 윗면, 반블록 0.5)와 윗블록. 인자: z x0 x1 [b]"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
z, x0, x1 = [int(v) for v in sys.argv[1:4]]
base = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\백업\15-0\길_전\region') if len(sys.argv) > 4 else None
V, (vx, vz) = L.read_box(x0, z, x1, z, base=base); N = io.REG.names; K = io.REG.keys
OPEN = ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'lantern')
C = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-0\길\길칸.npz'); R = C['ROAD']; RH = C['RH']
out = []; prev = None
for x in range(x0, x1+1):
    col = V[:, z-vz, x-vx]
    y = max(i for i in range(384) if N[col[i]] not in OPEN and not N[col[i]].endswith(('_fence', '_wall')))
    h = y-64+(0.5 if ('_slab' in N[col[y]] and 'type=bottom' in K[col[y]]) else 1.0)
    rd = int(RH[z-1500, x-500]) if R[z-1500, x-500] else '-'
    mark = '  <<' if prev is not None and abs(h-prev) > 1.0 else ''
    out.append(f'{x} 서는높이 {h} {N[col[y]]} 길RH {rd}{mark}'); prev = h
print('\n'.join(out))
