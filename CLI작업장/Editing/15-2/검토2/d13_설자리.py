"""검토2-13: 보고서 /tp 자리 판독(정본). 자리마다 위에서 내려와 처음 만나는 단단한 블록 위(발 칸·머리 칸이 빈칸)를 찾는다. y 를 주면 그 높이 아래로만 찾음."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import h_read as H
P = [('언덕 꼭대기', 1959, 2172, None), ('언덕 남동 들', 2160, 2330, None), ('개울 머리 둑', 2518, 1887, None), ('큰길 밑 물길(길 위)', 2697, 1866, None),
     ('개울 속 나무 옆 둑', 2750, 1868, None), ('뼈 동쪽 개울 둑', 2872, 1930, None), ('구멍 서쪽 테 홈 옆', 3204, 2318, None), ('구멍 나선계단 Y64 자리', 3215, 2320, 70),
     ('구멍 동쪽 테', 3252, 2330, None), ('돌기둥 문 앞', 2960, 2438, None), ('상자 남쪽 경계 밖', 3230, 2446, None), ('상자 동쪽 경계 밖', 3286, 2240, None),
     ('둑 6칸 벽 골', 3088, 2311, None), ('엘프 뜬 유리 아래', 508, 2169, None), ('황혼 남은 조각 아래', 3449, 1061, None), ('엘프 밑빈칸 예', 656, 2102, None)]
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
