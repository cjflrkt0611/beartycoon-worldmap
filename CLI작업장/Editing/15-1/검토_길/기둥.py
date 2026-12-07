"""기둥 단면 출력(읽기만). 인자: x0 z0 x1 z1 ylo yhi [b=백업]  → 각 칸의 위에서부터 블록 약자"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
x0, z0, x1, z1, ylo, yhi = [int(v) for v in sys.argv[1:7]]
base = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\백업\15-0\길_전\region') if len(sys.argv) > 7 else None
V, (vx, vz) = L.read_box(x0, z0, x1, z1, base=base); N = io.REG.names; K = io.REG.keys
C = np.load(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-0\길\길칸.npz'); R = C['ROAD']; RH = C['RH']
def ab(i):
    n = N[i]
    if n in ('air', 'cave_air'): return '.'
    s = n.replace('sandstone', 'SS').replace('stone_brick', 'SB').replace('smooth_', 's').replace('_slab', '/')
    if '_slab' in n: s += ('b' if 'type=bottom' in K[i] else 't' if 'type=top' in K[i] else 'd')
    return s[:10]
for z in range(z0, z1+1):
    for x in range(x0, x1+1):
        col = V[:, z-vz, x-vx]
        rd = R[z-1500, x-500]; rh = int(RH[z-1500, x-500]) if rd else None
        print(f'{x},{z} 길={rh}', ' '.join(f'{y}:{ab(col[y+64])}' for y in range(yhi, ylo-1, -1) if N[col[y+64]] not in ('air', 'cave_air')))
