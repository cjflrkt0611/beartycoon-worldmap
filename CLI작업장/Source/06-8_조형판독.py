"""06-8 판독(읽기만): 상자 안 블록 종류 수와 Y층별 단면 글자 지도.
실행: python -I Source/06-8_조형판독.py x0 z0 x1 z1 y0 y1 [리전폴더]"""
import sys
from pathlib import Path
from collections import Counter
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_vol import load_box
from b31_io import REG
x0, z0, x1, z1, y0, y1 = map(int, sys.argv[1:7])
SRC = Path(sys.argv[7]) if len(sys.argv) > 7 else WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
V = load_box(x0, z0, x1, z1, y0, y1, src=SRC)
nm = REG.names
c = Counter(nm[s] for s in V.ravel())
print(c.most_common(30))
sym = {}
for y in range(V.shape[0]-1, -1, -3):
    print('Y', y+y0)
    for z in range(V.shape[1]):
        row = ''
        for x in range(V.shape[2]):
            n = nm[V[y, z, x]]
            if n in ('air', 'cave_air'): ch = '.'
            else:
                if n not in sym: sym[n] = chr(ord('A')+len(sym)) if len(sym) < 26 else '#'
                ch = sym[n]
            row += ch
        print(f'{z+z0:5d} {row}')
print(sym)
