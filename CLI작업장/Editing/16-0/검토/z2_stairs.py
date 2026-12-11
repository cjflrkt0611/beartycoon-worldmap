import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from common import *
V, (X0, Z0) = state_box('now', 1100, 1284, 1122, 1297)
N = np.array(io.REG.names); K = io.REG.keys if hasattr(io.REG, 'keys') else None
nm = N[V]
for z in range(1286, 1296):
    row = []
    for x in range(1103, 1121):
        c = nm[:, z-Z0, x-X0]; s = np.nonzero(~np.isin(c, AIRS+PLANTS))[0]; t = s.max()
        row.append(f'{t-64}{c[t][:4]}')
    print(z, ' '.join(row))
print('x:', list(range(1103, 1121)))
