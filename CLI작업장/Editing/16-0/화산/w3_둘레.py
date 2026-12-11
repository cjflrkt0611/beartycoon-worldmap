# 자리 둘레 윗면 높이·종류 글자 지도(읽기만). 인자: x0 z0 x1 z1 [설계...]
import sys, json
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc, ap
from hc import io, L, CAT
x0, z0, x1, z1 = map(int, sys.argv[1:5]); plans = sys.argv[5:]
c = np.load(hc.HERE/'길칸_B.npz'); ROAD = c['ROAD']; RH = c['RH']; AX0, AZ0 = [int(v) for v in c['origin']]
V, (RX, RZ) = L.read_box(x0, z0, x1, z1)
if plans:
    for (x, y, z), (b, a) in ap.load(plans).items():
        if x0 <= x <= x1 and z0 <= z <= z1: V[y+64, z-RZ, x-RX] = ap.parse_key(a)
CAT.refresh(); nm = io.REG.names; pr = io.REG.props
def top(x, z):
    col = V[:, z-RZ, x-RX]
    for yi in range(383, 0, -1):
        b = col[yi]; a = nm[b]
        if CAT.air[b] or CAT.plant[b] or a in ('water',) or 'torch' in a: continue
        y = yi-64; p = pr[b]
        if a.endswith('_slab') and p.get('type') == 'bottom': return y+0.5, 's'
        if a.endswith('_stairs'): return y+1, {'east': '>', 'west': '<', 'south': 'v', 'north': '^'}[p['facing']]
        return y+1, ('#' if a.startswith('polished') or a in ('smooth_basalt', 'basalt', 'tuff', 'gravel') else '.')
print('     ' + ' '.join(f'{x % 100:>4}' for x in range(x0, x1+1)))
for z in range(z0, z1+1):
    row = []
    for x in range(x0, x1+1):
        h, t = top(x, z); r = 'R' if ROAD[z-AZ0, x-AX0] else ' '
        row.append(f'{int(h) % 1000:>3}{t}{r}')
    print(f'{z:>5}' + ' '.join(r_ for r_ in row))
