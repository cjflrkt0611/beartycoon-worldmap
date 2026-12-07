"""옆이 드러난 흙(dirt) 칸이 많은 열을 찾아 덩어리별로 출력. 실행: python -I -X utf8 흙벽찾기.py x0 z0 x1 z1"""
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
x0, z0, x1, z1 = map(int, sys.argv[1:5])
V, (X0, Z0) = L.read_box(x0, z0, x1, z1); nm = [n.split('[')[0].split(':')[-1] for n in io.REG.names]
dirt = np.array([n in ('dirt', 'coarse_dirt') for n in nm])[V]
air = np.array([n in ('air', 'cave_air') for n in nm])[V]
ex = np.zeros_like(dirt)
for ax, sh in ((1, 1), (1, -1), (2, 1), (2, -1)):
    ex |= dirt & np.roll(air, sh, axis=ax)
cnt = ex.sum(0)
m = cnt >= 4
lab, n = nd.label(nd.binary_dilation(m, iterations=2))
for i, sl in enumerate(nd.find_objects(lab), 1):
    k = (lab[sl] == i) & m[sl]
    if k.sum() < 15: continue
    zs, xs = sl
    ys = np.nonzero(ex[:, sl[0], sl[1]][:, k].any(1))[0]
    print(f'x{xs.start+X0}-{xs.stop+X0-1} z{zs.start+Z0}-{zs.stop+Z0-1} 열{int(k.sum())} 드러난흙칸{int(cnt[sl][k].sum())} Y{ys.min()-64}-{ys.max()-64}')
