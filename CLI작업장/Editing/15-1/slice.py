"""세로 단면 보기: python slice.py x|z 고정값 a0 a1 y0 y1  (x 고정이면 가로축 z)"""
import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
ax, c, a0, a1, y0, y1 = sys.argv[1], *map(int, sys.argv[2:7])
if ax == 'x': V, (X0, Z0) = L.read_box(c, a0, c, a1)
else: V, (X0, Z0) = L.read_box(a0, c, a1, c)
ab = {'air': '.', 'cave_air': ',', 'water': '~', 'lava': '%'}
seen = {}
def sym(n):
    if n in ab: return ab[n]
    if n not in seen: seen[n] = chr(ord('A')+len(seen)) if len(seen) < 26 else chr(ord('a')+len(seen)-26)
    return seen[n]
print('가로', 'z' if ax == 'x' else 'x', a0, '→', a1)
for y in range(y1, y0-1, -1):
    row = ''
    for a in range(a0, a1+1):
        x, z = (c, a) if ax == 'x' else (a, c)
        row += sym(io.REG.names[V[y+64, z-Z0, x-X0]])
    print(f'{y:4d} {row}')
print({v: k for k, v in seen.items()})
