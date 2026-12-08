"""한 열 블록 보기: python -I -X utf8 peekcol.py x z y0 y1"""
import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
x, z, y0, y1 = map(int, sys.argv[1:5])
V, (X0, Z0) = L.read_box(x, z, x, z)
for y in range(y1, y0-1, -1): print(y, io.REG.keys[V[y+64, z-Z0, x-X0]])
