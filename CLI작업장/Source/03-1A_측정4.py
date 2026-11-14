"""03-1A 4차: 고원 접촉부·고개·분지 현황 높이 확인(판독 자료만 읽음)."""
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'
z = np.load(ED/'03-1A_현황.npz'); g = z['ground'].astype(int)
p = np.load(ED/'03-1A_보존마스크3.npz')['preserve']
def show(x0, x1, z0, z1, st):
    print('     '+' '.join(f'{x:4d}' for x in range(x0, x1, st)))
    for zz in range(z0, z1, st):
        print(f'{zz:4d} '+' '.join(f"{g[zz, x]:3d}{'*' if p[zz, x] else ' '}" for x in range(x0, x1, st)))
print('NW contact'); show(4730, 4850, 1400, 1540, 8)
print('NE contact'); show(5250, 5370, 1380, 1510, 8)
print('E1 west / band'); show(4780, 4900, 1020, 1220, 10)
print('bridge valley/basin'); show(4700, 5100, 1240, 1380, 20)
print('basin g0 pct', np.percentile(g[1200:1350, 4900:5400], [5, 50, 95]))
