"""칸 상태 직접 보기: 칸보기.py [백업폴더|now] x z y0 y1 [반경]"""
import sys
from pathlib import Path
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io
b = None if sys.argv[1] == 'now' else WS/sys.argv[1]
x, z, y0, y1 = map(int, sys.argv[2:6]); r = int(sys.argv[6]) if len(sys.argv) > 6 else 1
V, (ox, oz) = L.read_box(x-r, z-r, x+r, z+r, base=b); K = io.REG.keys
for y in range(y1, y0-1, -1):
    for dz in range(-r, r+1):
        print(y, z+dz, ' | '.join(f'{K[V[y+64, z+dz-oz, x+dx-ox]][10:]:24.24}' for dx in range(-r, r+1)))
    print()
