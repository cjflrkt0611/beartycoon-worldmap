"""D1: 다리 바로 옆(z2750, 2770) 자연 땅·물 높이 단면(읽기만)."""
import sys
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
V, (X0, Z0) = L.read_box(3850, 2740, 4230, 2780)
N = io.REG.names
nat = {'grass_block', 'dirt', 'stone', 'sand', 'gravel', 'coarse_dirt', 'terracotta', 'sandstone', 'clay', 'andesite', 'diorite', 'granite', 'tuff', 'red_sand', 'podzol', 'mud'}
for zc in (2748, 2772):
    s = []
    for x in range(3850, 4231, 10):
        col = [N[v].split('[')[0] for v in V[:, zc - Z0, x - X0]]
        g = max(i for i, n in enumerate(col) if n in nat or n.endswith('terracotta')) - 64
        w = [i - 64 for i, n in enumerate(col) if n == 'water']
        s.append(f"{x}:{g}{'w' + str(max(w)) if w else ''}")
    print(zc, ' '.join(s))
