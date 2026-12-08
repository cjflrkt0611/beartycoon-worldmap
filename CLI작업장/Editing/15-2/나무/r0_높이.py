"""땅 높이 격자(읽기만). python -I -X utf8 r0_높이.py x0 z0 x1 z1 step"""
import sys
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
x0, z0, x1, z1, st = [int(v) for v in sys.argv[1:6]]
d = np.load(WS/'Editing/15-1/모자이크_후.npz')
hg = d['hg']; hf = d['hf']; tree = d['tree']
print('     '+''.join(f'{x:>4}' for x in range(x0, x1, st)))
for z in range(z0, z1, st):
    print(f'{z:5d}'+''.join((f'{hg[z,x]:>3}'+('~' if hf[z, x] > hg[z, x] else ('t' if tree[z-2:z+3, x-2:x+3].any() else ' '))) for x in range(x0, x1, st)))
