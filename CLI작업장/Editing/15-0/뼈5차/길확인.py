import sys
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
box = (2600, 1840, 2860, 2330)
V, (X0, Z0) = L.read_box(*box); B, _ = L.read_box(*box, base=WS/'백업/15-0/뼈5차_전/region')
nm = [n.split('[')[0].split(':')[-1] for n in io.REG.names]
dp = np.array([n == 'dirt_path' for n in nm])
pb = dp[B].any(0); pv = dp[V].any(0); D = (V != B).any(0)
print('전 흙길 열', int(pb.sum()), '지금', int(pv.sum()), '흙길 열 중 바뀐 열', int((pb & D).sum()))
idx = np.argwhere(pb & D)[:5]; print([(int(X0 + j), int(Z0 + i)) for i, j in idx])
idx = np.argwhere(pb)[:: max(1, int(pb.sum()) // 6)]; print('흙길 자리 예', [(int(X0 + j), int(Z0 + i)) for i, j in idx])
