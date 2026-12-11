"""작은 상자 블록 찍어 보기(읽기만). python -I -X utf8 probe.py x0 z0 x1 z1 y0 y1  → 층마다 글자 지도"""
import sys
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io
x0, z0, x1, z1, y0, y1 = [int(v) for v in sys.argv[1:7]]
V, (X0, Z0) = L.read_box(x0, z0, x1, z1)
sub = V[y0+64:y1+65, z0-Z0:z1-Z0+1, x0-X0:x1-X0+1]
ids = sorted(set(sub.ravel().tolist())); sym = {}
alpha = '.ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789#$%&*+=?!<>~^@'
for i in ids:
    if io.REG.names[i] in ('air', 'cave_air'): sym[i] = '.'
    else: sym[i] = alpha[len([v for v in sym.values() if v != '.'])+1]
for y in range(y1, y0-1, -1):
    print(f'y={y}  (x {x0}..{x1} →, z {z0}..{z1} ↓)')
    for z in range(z0, z1+1):
        print('   ', ''.join(sym[int(V[y+64, z-Z0, x-X0])] for x in range(x0, x1+1)), z)
for i in ids:
    if sym[i] != '.': print(sym[i], io.REG.keys[i])
