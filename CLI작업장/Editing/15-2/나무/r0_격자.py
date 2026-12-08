"""바이옴 글자 격자(읽기만). python -I -X utf8 r0_격자.py x0 z0 x1 z1 step"""
import sys
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
x0, z0, x1, z1, st = [int(v) for v in sys.argv[1:6]]
d = np.load(WS/'Editing/15-1/모자이크_후.npz')
bn = [str(s).split(':')[-1] for s in d['bnames']]; g = d['gbio']; hg = d['hg']; tree = d['tree']; hf = d['hf']
AB = {'dark_forest': 'D', 'forest': 'F', 'flower_forest': 'f', 'swamp': 'S', 'meadow': 'm', 'plains': 'p', 'ocean': '~', 'river': 'r', 'pale_garden': 'P',
      'windswept_hills': 'w', 'stony_peaks': 'k', 'sunflower_plains': 's', 'maple': 'M', 'amber': 'A', 'copper': 'C', 'russet': 'R', 'olive': 'O',
      'old_lakebed': 'L', 'taiga': 't', 'snowy_plains': '*', 'snowy_taiga': 'T', 'beach': 'b', 'cherry_grove': 'c'}
print('      '+''.join(f'{x:<5}'[0] if (x-x0) % (st*5) == 0 else ' ' for x in range(x0, x1, st)))
for z in range(z0, z1, st):
    row = ''
    for x in range(x0, x1, st):
        c = AB.get(bn[g[z//4, x//4]], '?')
        if hf[z, x] > hg[z, x]: c = c.lower() if c.isalpha() else c
        row += c
    print(f'{z:5d} '+row)
print('x 눈금:', list(range(x0, x1, st*5)))
