"""22-0 산장 독립검토 6: 골 단면 (읽기만)  python c6_단면2.py"""
import sys
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L, scan151 as S
H = Path(__file__).parent
V, o = L.read_box(3680, 300, 3839, 447); T = S.tables(); N = io.REG.names
B, _ = L.read_box(3680, 300, 3839, 447, base=WS/'백업/15-1/22-0_설산산장_전/region')
ch = {'stone': '#', 'snow_block': 'S', 'snow': '~', 'andesite': 'a', 'cobblestone': 'c', 'tuff': 't', 'dirt': 'd', 'coarse_dirt': 'd', 'air': ' ', 'mossy_cobblestone': 'm', 'podzol': 'p', 'gravel': 'g', 'grass_block': 'G', 'packed_mud': 'M', 'stone_bricks': 'B'}
def c_(i):
    n = N[i]
    if n in ch: return ch[n]
    if n.endswith('_log') or n.endswith('_wood'): return 'L'
    if 'planks' in n: return 'P'
    if 'slab' in n: return '_'
    if 'stairs' in n: return '/'
    if 'fence' in n: return 'f'
    if T['art'][i]: return 'A'
    if T['plant'][i]: return ','
    return '?'
def sec(axis, fixed, a0, a1, y0, y1):
    print(f'--- {"z" if axis=="x" else "x"}={fixed}, {axis} {a0}..{a1}   지금 | 전')
    for y in range(y1, y0-1, -1):
        r = q = ''
        for a in range(a0, a1+1):
            x, z = (a, fixed) if axis == 'x' else (fixed, a)
            r += c_(V[y+64, z-o[1], x-o[0]]); q += c_(B[y+64, z-o[1], x-o[0]])
        print(y, r, '|', q)
for a in sys.argv[1:]:
    ax, f, a0, a1, y0, y1 = a.split(','); sec(ax, *map(int, (f, a0, a1, y0, y1)))
