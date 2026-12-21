"""22-0 산장 독립검토 4: 곰굴 서쪽 골·동쪽 비탈 단면 (읽기만)"""
import sys
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L, scan151 as S
H = Path(__file__).parent
V, o = L.read_box(3680, 300, 3839, 447); T = S.tables(); N = io.REG.names
seen = np.load(H/'_seen.npy')
ch = {'stone': '#', 'snow_block': 'S', 'snow': '~', 'andesite': 'a', 'cobblestone': 'c', 'tuff': 't', 'dirt': 'd', 'coarse_dirt': 'd', 'air': ' ', 'mossy_cobblestone': 'm', 'podzol': 'p', 'spruce_log': 'L', 'gravel': 'g', 'packed_ice': 'i', 'powder_snow': 'P'}
def sec(axis, fixed, a0, a1, y0, y1):
    print(f'--- {"z" if axis=="x" else "x"}={fixed}, {axis} {a0}..{a1}')
    for y in range(y1, y0-1, -1):
        r = ''
        for a in range(a0, a1+1):
            x, z = (a, fixed) if axis == 'x' else (fixed, a)
            i = V[y+64, z-o[1], x-o[0]]; c = ch.get(N[i], '?' if not T['art'][i] else 'A')
            if c == ' ' and seen[y+64, z-o[1], x-o[0]]: c = '.'
            r += c
        print(y, r)
sec('x', 361, 3768, 3812, 132, 156)
sec('x', 350, 3768, 3812, 132, 156)
sec('z', 3792, 326, 368, 132, 150)
sec('z', 3738, 346, 372, 140, 168)
print({N[i] for i in np.unique(V[130+64:160+64, 340-o[1]:370-o[1], 3770-o[0]:3812-o[0]]) if not T['art'][i]} )
