"""평면 보기: python plan.py x0 x1 z0 z1 y [y2]  (y 층 블록 글자 지도)"""
import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
x0, x1, z0, z1 = map(int, sys.argv[1:5]); ys = list(map(int, sys.argv[5:]))
V, (X0, Z0) = L.read_box(x0, z0, x1, z1)
ab = {'air': '.', 'cave_air': ',', 'water': '~', 'lava': '%'}; seen = {}
def sym(n):
    if n in ab: return ab[n]
    if n not in seen: seen[n] = chr(ord('A')+len(seen)) if len(seen) < 26 else chr(ord('a')+len(seen)-26)
    return seen[n]
for y in ys:
    print('Y', y, 'x', x0, '→', x1)
    for z in range(z0, z1+1):
        print(f'{z:5d} '+''.join(sym(io.REG.names[V[y+64, z-Z0, x-X0]]) for x in range(x0, x1+1)))
print({v: k for k, v in seen.items()})
