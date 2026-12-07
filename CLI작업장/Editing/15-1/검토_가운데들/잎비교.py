"""잎비교 x z y r : 지금/백업에서 반경 r 안 통나무·잎 수와 그 자리 열"""
import sys, numpy as np
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
x, z, y, r = map(int, sys.argv[1:5])
BK = WS/'백업/15-0/가운데들_전/region'
for nm_, base in (('지금', None), ('백업', BK)):
    V, (X0, Z0) = L.read_box(x - r, z - r, x + r, z + r, base=base)
    S = V[y + 64 - r: y + 64 + r + 1, z - r - Z0: z + r + 1 - Z0, x - r - X0: x + r + 1 - X0]
    K = [k.split(':')[-1].split('[')[0] for k in io.REG.keys]
    lg = np.array([(n.endswith(('_log', '_wood')) and 'stripped' not in n) for n in K])[S]; lf = np.array([n.endswith('_leaves') for n in K])[S]
    print(nm_, '통나무', int(lg.sum()), '잎', int(lf.sum()))
