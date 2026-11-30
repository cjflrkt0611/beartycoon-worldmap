# -*- coding: utf-8 -*-
"""12-20 열 보기: 판독_C?.npz 에서 한 줄(X 또는 Z 방향)의 블록 이름을 Y 범위로 찍는다. 사용: 12-20_열보기.py C1 x0 x1 z y0 y1  (z 고정, x 범위)  또는 C1 x z0 z1 y0 y1 z (x 고정)"""
import sys
from pathlib import Path
import numpy as np
ED = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\12-20')
name = sys.argv[1]; a = [int(v) for v in sys.argv[2:7]]; axis = sys.argv[7] if len(sys.argv) > 7 else 'x'
Z = np.load(ED/f'판독_{name}.npz'); V = Z['V']; keys = [str(k).split('[')[0].split(':')[-1] for k in Z['keys']]; bx = [int(v) for v in Z['box']]
SH = {'air': '.', 'cave_air': '.', 'stone': '#', 'water': '~', 'grass_block': 'g', 'dirt': 'd', 'ladder': 'H', 'vine': 'v', 'cave_vines': 'c', 'cave_vines_plant': 'c',
      'glow_lichen': 'l', 'andesite': 'a', 'tuff': 't', 'mossy_cobblestone': 'm', 'cobblestone': 'o', 'bubble_column': 'B', 'soul_sand': 'S', 'moss_block': 'M',
      'short_grass': ',', 'tall_grass': ',', 'oak_leaves': '*', 'spruce_leaves': '*', 'oak_log': '|', 'spruce_log': '|', 'gravel': ':', 'deepslate': 'D', 'calcite': 'C',
      'dripstone_block': 'r', 'pointed_dripstone': '^', 'shroomlight': 'L', 'sea_lantern': 'L', 'clay': 'y', 'diorite': 'i', 'granite': 'n', 'coarse_dirt': 'd'}
seen = {}
if axis == 'x':
    xa, xb, z, y0, y1 = a; cols = [(x, z) for x in range(xa, xb+1)]
else:
    x, za, zb, y0, y1 = a; cols = [(x, z) for z in range(za, zb+1)]
for y in range(y1, y0-1, -1):
    row = ''
    for (x, z) in cols:
        k = keys[V[y-bx[4], z-bx[1], x-bx[0]]]
        ch = SH.get(k)
        if ch is None:
            ch = seen.setdefault(k, chr(ord('A')+len(seen)) if len(seen) < 26 else '?')
        row += ch
    print(f'{y:4d} {row}')
print('기타:', seen)
print('열:', cols[0], '→', cols[-1])
