"""글자 지도: python -I -X utf8 peek.py x z [r]  → 지금 높이(H-길높이 기준 아님, 절대 H), 전 높이 HB, 길(R)·턱(!)"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); OUT = WS/'Editing/15-2/시안'
C = np.load(WS/'Editing/15-0/길/길칸.npz'); OX, OZ = [int(v) for v in C['origin']]; ROAD = C['ROAD']
S = np.load(OUT/'scan.npz'); H = S['H']; HB = S['HB']
x, z = int(sys.argv[1]), int(sys.argv[2]); r = int(sys.argv[3]) if len(sys.argv) > 3 else 12
L = json.load(open(OUT/'ledge_now.json', encoding='utf8')); led = {tuple(c) for e in L for c in e['cells']}
base = int(H[z-OZ, x-OX])
for tag, A in (('지금', H), ('전', HB)):
    print(tag, 'base', base, 'x', x-r, '..', x+r)
    for zz in range(z-r, z+r+1):
        row = []
        for xx in range(x-r, x+r+1):
            v = int(A[zz-OZ, xx-OX])-base
            m = 'R' if ROAD[zz-OZ, xx-OX] else ('!' if (xx, zz) in led and tag == '지금' else ' ')
            row.append(f'{v:3d}{m}')
        print(f'{zz:5d}', ''.join(row))
