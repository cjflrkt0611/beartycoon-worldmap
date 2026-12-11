"""세로 단면 찍기(읽기만). python -I -X utf8 slice.py x|z 고정값 a0 a1 y0 y1"""
import sys
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io
ax, c, a0, a1, y0, y1 = sys.argv[1], *[int(v) for v in sys.argv[2:7]]
if ax == 'x': V, (X0, Z0) = L.read_box(c, a0, c, a1); get = lambda a, y: V[y+64, a-Z0, c-X0]
else: V, (X0, Z0) = L.read_box(a0, c, a1, c); get = lambda a, y: V[y+64, c-Z0, a-X0]
sym = {}; alpha = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789#$%&*+=?!<>~^@'
def s(i):
    n = io.REG.names[i]
    if n in ('air', 'cave_air'): return '.'
    if i not in sym: sym[i] = alpha[len(sym)]
    return sym[i]
print(f'{"x" if ax=="x" else "z"}={c}, 가로 {"z" if ax=="x" else "x"} {a0}..{a1}')
for y in range(y1, y0-1, -1): print(f'{y:4d} ', ''.join(s(int(get(a, y))) for a in range(a0, a1+1)))
for i, k in sym.items(): print(k, io.REG.keys[i])
