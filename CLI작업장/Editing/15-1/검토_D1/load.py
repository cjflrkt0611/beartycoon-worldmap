"""정본·백업 상자 읽어 캐시(npz). 세계는 읽기만."""
import sys, json
from pathlib import Path
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
OUT = WS/'Editing/15-1/검토_D1'
box = (3856, 2496, 4207, 2799)
V, (X0, Z0) = L.read_box(*box)
B, _ = L.read_box(*box, base=WS/'백업/15-0/D1다리_전/region')
np.savez_compressed(OUT/'cache.npz', V=V, B=B, X0=X0, Z0=Z0)
json.dump([k.split(':', 1)[1] for k in io.REG.keys],open(OUT/'names.json', 'w', encoding='utf8'))
print(V.shape, X0, Z0, len(io.REG.names))
