"""검토2-13: 보고서 /tp 자리 판독(정본). 자리마다 위에서 내려와 처음 만나는 단단한 블록 위(발 칸·머리 칸이 빈칸)를 찾는다. y 를 주면 그 높이 아래로만 찾음."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import h_read as H
P = [('언덕 노두 옆', 1925, 2150, None), ('북쪽 골 바닥', 2556, 1856, None), ('뜬 수관 2814 남쪽', 2818, 1918, None), ('뜬 수관 2568 남쪽', 2570, 1912, None),
     ('뜬 수관 2645 남쪽', 2648, 1902, None), ('큰길 위', 2699, 1866, None), ('구멍 서쪽 테 홈 옆', 3204, 2330, None), ('엘프 뜬 유리 아래', 1603, 2333, None)]
SOFT = ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'moss_carpet', 'dandelion', 'poppy', 'cornflower', 'wildflowers', 'firefly_bush', 'snow')
for nm, x, z, ymax in P:
    A = H.read_crop(x, z, x, z, -20, 250)[:, 0, 0]
    K = H.keys(); n = [K[i].split('[')[0].split(':')[1] for i in A]
    top = 250 if ymax is None else ymax
    y = top
    while y > -20:
        b = n[y+20]
        if b not in SOFT and not b.endswith('_leaves') and b != 'water' and n[y+21] in SOFT and n[y+22] in SOFT: break
        y -= 1
    print(f'{nm}: /tp {x} {y+1} {z}  (발밑 {n[y+20]}, 발 {n[y+21]})')
