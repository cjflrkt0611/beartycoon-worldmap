"""칸 기둥 보기(읽기만): python -I -X utf8 s7_기둥.py x0 z0 x1 z1 y0 y1 [백업폴더]
상자 안 각 (x,z)의 y0..y1 블록 이름을 층별 글자 지도로 찍는다."""
import sys
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io
import b94_lib as L
x0, z0, x1, z1, y0, y1 = [int(v) for v in sys.argv[1:7]]
base = sys.argv[7] if len(sys.argv) > 7 else None
V, (X0, Z0) = L.read_box(x0, z0, x1, z1, base=base)
ab = {}
def a(n):
    n = n.replace('minecraft:', '')
    if n not in ab: ab[n] = chr(ord('A')+len(ab)) if len(ab) < 26 else chr(ord('a')+len(ab)-26)
    return ab[n]
for y in range(y1, y0-1, -1):
    print(f'y{y}  ' + ' '.join(''.join('.' if io.REG.names[V[y+64, z-Z0, x-X0]] in ('air', 'cave_air') else a(io.REG.names[V[y+64, z-Z0, x-X0]]) for x in range(x0, x1+1)) for z in range(z0, z1+1)))
print('줄 = z', z0, '..', z1, '(한 묶음 = x', x0, '..', x1, ')')
for k, v in ab.items(): print(v, k)
