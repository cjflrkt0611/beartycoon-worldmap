"""검토2 공용: 상자를 타일로 읽어 정확한 범위·y 범위만 int16 으로 돌려줌. base=None 이면 정본."""
import sys
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
TER = WS/'백업/15-2/가운데들지형_전/region'
def read_crop(x0, z0, x1, z1, y0, y1, base=None, T=256):
    """x0..x1, z0..z1, y0..y1 포함. 반환 A[y-y0, z-z0, x-x0] (int16)"""
    A = np.zeros((y1-y0+1, z1-z0+1, x1-x0+1), np.int16)
    for tz in range(z0, z1+1, T):
        for tx in range(x0, x1+1, T):
            ex, ez = min(tx+T-1, x1), min(tz+T-1, z1)
            V, (X0, Z0) = L.read_box(tx, tz, ex, ez, base=base)
            A[:, tz-z0:ez-z0+1, tx-x0:ex-x0+1] = V[y0+64:y1+65, tz-Z0:ez-Z0+1, tx-X0:ex-X0+1]
    return A
def names(): return io.REG.names
def keys(): return io.REG.keys
