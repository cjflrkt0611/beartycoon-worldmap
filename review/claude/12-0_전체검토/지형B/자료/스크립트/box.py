import sys, os
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np
from pathlib import Path
import b31_io as io
RG = Path(r'C:\Users\처리\AppData\Local\Temp\claude\38cc650df89c5242\a7603fd1-8044-47b4-aaf4-68e87003ad76\scratchpad\정본분석사본\dimensions\minecraft\overworld\region')
_raw = {}
def load_box(x0, y0, z0, x1, y1, z1, rg=RG):
    """[x0,x1) 등. 반환 V[y,z,x] 전역 번호(io.REG)"""
    V = np.full((y1-y0, z1-z0, x1-x0), io.AIR, np.int32)
    for cz in range(z0 >> 4, ((z1-1) >> 4)+1):
        for cx in range(x0 >> 4, ((x1-1) >> 4)+1):
            fn = rg/f'r.{cx>>5}.{cz>>5}.mca'
            if fn not in _raw:
                _raw[fn] = fn.read_bytes() if fn.exists() else None
            raw = _raw[fn]
            if raw is None: continue
            pl = io.payload(raw, 32*(cz & 31)+(cx & 31))
            if pl is None: continue
            v = io.chunk_volume(io.parse(pl)[1])
            ax0, ax1 = max(x0, cx*16), min(x1, cx*16+16); az0, az1 = max(z0, cz*16), min(z1, cz*16+16)
            V[:, az0-z0:az1-z0, ax0-x0:ax1-x0] = v[y0+64:y1+64, az0-cz*16:az1-cz*16, ax0-cx*16:ax1-cx*16]
    return V
names = io.REG.names
keys = io.REG.keys
