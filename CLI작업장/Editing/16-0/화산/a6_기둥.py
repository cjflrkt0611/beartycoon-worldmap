# 몇 칸 기둥의 블록을 위에서 아래로 찍는다 (읽기만). 인자: x,z[,y0,y1] ...
import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc
from hc import io, L
for a in sys.argv[1:]:
    p = [int(v) for v in a.split(',')]
    x, z = p[0], p[1]; y0, y1 = (p[2], p[3]) if len(p) > 2 else (50, 120)
    V, (X0, Z0) = L.read_box(x, z, x, z)
    print(f'== ({x},{z})')
    for y in range(y1, y0-1, -1):
        k = io.REG.keys[V[y+64, z-Z0, x-X0]]
        if 'air' in k and y > y0+2: continue
        print('  ', y, k.replace('minecraft:', ''))
