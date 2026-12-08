"""검토2-5: d3 결함 자리 살펴보기. 자리마다 덩어리 칸, 밑으로 땅까지 거리, 3칸 안 줄기 유무, 밑 블록.
python -I -X utf8 d5_자리보기.py <단계> <종류> [개수]"""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, str(Path(__file__).parent))
import h_read as H
OUT = Path(__file__).parent
st, kind = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 25
S = json.load(open(OUT/f'd3_나무_{st}.json', encoding='utf8'))['자리'][kind]
stat = collections.Counter(); rows = []
for s in S[:N]:
    x, y, z = s[0], s[1], s[2]
    A = H.read_crop(x-6, z-6, x+6, z+6, y-24, y+6)
    nm = np.array(H.names())
    n = nm[A]
    isleaf = np.char.endswith(n, '_leaves') | np.char.endswith(n, '_fence')
    islog = np.char.endswith(n, '_log') | np.char.endswith(n, '_wood')
    TP = isleaf | islog | (np.char.find(n, 'stained_glass') >= 0) | (n == 'glowstone') | (n == 'spruce_planks')
    lab, k = nd.label(TP, np.ones((3, 3, 3), bool))
    c = lab[24, 6, 6]
    if c == 0: rows.append((s, '자리 비어 있음')); continue
    cells = np.argwhere(lab == c)
    soft = np.isin(n, ['air', 'cave_air', 'short_grass', 'fern', 'large_fern', 'tall_grass', 'bush', 'leaf_litter', 'moss_carpet', 'snow', 'dandelion', 'poppy', 'cornflower', 'wildflowers'])
    gaps = []
    for (yy, zz, xx) in cells:
        g = 0; y2 = yy-1
        while y2 >= 0 and (soft[y2, zz, xx] or TP[y2, zz, xx] and lab[y2, zz, xx] == c): y2 -= 1; g += 1
        gaps.append((g, n[y2, zz, xx] if y2 >= 0 else '?'))
    gmin = min(gaps)
    near = nd.binary_dilation(lab == c, np.ones((3, 3, 3), bool), iterations=3) & islog & (lab != c)
    blocks = collections.Counter(n[lab == c].tolist())
    rows.append((s, f'칸 {len(cells)} {dict(blocks)} 밑땅까지 최소 {gmin[0]}칸({gmin[1]}) 3칸안 다른줄기 {int(near.sum())}'))
    stat['3칸안줄기있음' if near.any() else '3칸안줄기없음'] += 1
    for b_, v_ in blocks.items(): stat['블록_'+b_] += v_
    stat[f'땅까지{min(gmin[0], 6)}'] += 1
for r in rows: print(r)
print(dict(stat))
