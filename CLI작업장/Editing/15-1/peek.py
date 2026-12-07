import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
x, y, z = map(int, sys.argv[1:4]); r = int(sys.argv[4]) if len(sys.argv) > 4 else 2
V, (X0, Z0) = L.read_box(x-r, z-r, x+r, z+r)
for yy in range(y+r, y-r-1, -1):
    print('Y', yy)
    for zz in range(z-r, z+r+1):
        print(' '.join(f"{io.REG.names[V[yy+64, zz-Z0, xx-X0]][:10]:>10}" for xx in range(x-r, x+r+1)))
