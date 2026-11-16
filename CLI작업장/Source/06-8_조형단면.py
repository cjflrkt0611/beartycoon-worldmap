"""06-8 판독(읽기만): 설계 편집을 얹은 상자의 세로 단면(X 고정, Z–Y) 글자 지도.
실행: python -I Source/06-8_조형단면.py x z [반폭=8] [높이=26]"""
import sys
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b68_img import box
from b31_io import REG
x, z = int(sys.argv[1]), int(sys.argv[2])
w = int(sys.argv[3]) if len(sys.argv) > 3 else 8; h = int(sys.argv[4]) if len(sys.argv) > 4 else 26
bx = (x-w, z-w, x+w+1, z+w+1, 60, 60+h+30)
V = box(bx, ('06-8', [str(WS/'Editing/06-8_편집_선인장조형.npz')]))
nm = np.array(REG.names)
sym = {'air': '.', 'sand': ':', 'red_sand': ':', 'green_terracotta': 'G', 'green_concrete': 'C', 'lime_terracotta': 'L', 'brown_terracotta': 'B', 'terracotta': 'T',
       'light_gray_terracotta': 'g', 'pink_terracotta': 'P', 'yellow_terracotta': 'Y', 'sandstone': 's', 'dead_bush': 'd', 'short_dry_grass': ',', 'tall_dry_grass': ';', 'cactus': 'K'}
for dxs in (0, 2, -2):
    print('X', x+dxs)
    for y in range(V.shape[0]-1, -1, -1):
        row = ''.join(sym.get(nm[V[y, zz, w+dxs]], '#') for zz in range(V.shape[1]))
        if set(row) != {'.'}: print(f'{y+60:4d} {row}')
print('위에서(Y별 칸 수)')
for y in range(V.shape[0]-1, -1, -1):
    m = np.isin(nm[V[y]], ['green_terracotta', 'green_concrete', 'lime_terracotta', 'brown_terracotta', 'light_gray_terracotta', 'terracotta'])
    if m.any(): print(y+60, int(m.sum()))
