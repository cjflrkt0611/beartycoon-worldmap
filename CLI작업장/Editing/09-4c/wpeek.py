"""09-4c: 세계 단면 보기(읽기만). 실행: python -I -X utf8 wpeek.py x y0 y1 z0 z1  (x 고정, y·z 단면)"""
import sys
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
x, y0, y1, z0, z1 = map(int, sys.argv[1:6])
V, (X0, Z0) = L.read_box(x, z0, x, z1, base=(WS/'백업/09-4/건축배치_전/region') if len(sys.argv) > 6 and sys.argv[6] == 'bk' else None)
for y in range(y1, y0 - 1, -1):
    print(f'y{y}: ' + ' | '.join(io.REG.keys[int(V[y + 64, z - Z0, x - X0])].replace('minecraft:', '').replace('stone_brick_', 'sb_').replace('waterlogged=false', '').replace('mossy_', 'm_') for z in range(z0, z1 + 1)))
print('z', list(range(z0, z1 + 1)))
