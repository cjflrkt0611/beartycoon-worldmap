"""검토2-13: 보고서 /tp 자리 판독(정본). 자리마다 위에서 내려와 처음 만나는 단단한 블록 위(발 칸·머리 칸이 빈칸)를 찾는다. y 를 주면 그 높이 아래로만 찾음."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import h_read as H
P = [('언덕 꼭대기', 1959, 2172, None), ('언덕 남쪽 비탈', 2010, 2250, None), ('곁봉우리 북동', 2150, 2060, None), ('언덕 남동 들', 2160, 2330, None),
     ('샘 넘침 남동', 2524, 1884, None), ('숲 들머리 골 바닥', 2549, 1868, None), ('뜬 수관 남쪽 둑', 2588, 1915, None), ('길 밑 서쪽 입구 둑', 2690, 1861, None),
     ('큰길 위', 2699, 1866, None), ('뜬 수관 동 남쪽', 2830, 1925, None), ('구멍 서쪽 테 홈 옆', 3204, 2330, None), ('상자 남동 밖', 3283, 2446, None)]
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
