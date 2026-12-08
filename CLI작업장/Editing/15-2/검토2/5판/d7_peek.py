"""검토2-7: 자리 둘레 층별 글자 그림. python -I -X utf8 d7_peek.py x y z [r] [아래층] [위층] [전]
글자: .공기 ,풀 ~물 W흐르는물 L줄기 *잎 f울타리 G잔디 D흙 S돌 A안산암 g자갈 s모래 c점토 P흙길 B돌벽돌류 C조약돌류 #그밖"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import h_read as H
x, y, z = map(int, sys.argv[1:4]); r = int(sys.argv[4]) if len(sys.argv) > 4 else 4
lo = int(sys.argv[5]) if len(sys.argv) > 5 else 2; hi = int(sys.argv[6]) if len(sys.argv) > 6 else 2
base = H.TER if (len(sys.argv) > 7 and sys.argv[7] == '전') else None
A = H.read_crop(x-r, z-r, x+r, z+r, y-lo, y+hi, base=base)
K = H.keys()
def ch(i):
    k = K[i]; n = k.split('[')[0].split(':')[1]
    if n in ('air', 'cave_air'): return '.'
    if n == 'water': return '~' if 'level=0' in k else 'W'
    if n.endswith(('_log', '_wood')): return 'L'
    if n.endswith('_leaves'): return '*'
    if n.endswith('_fence'): return 'f'
    m = {'grass_block': 'G', 'dirt': 'D', 'coarse_dirt': 'd', 'stone': 'S', 'andesite': 'A', 'gravel': 'g', 'sand': 's', 'clay': 'c', 'dirt_path': 'P', 'podzol': 'p', 'mud_brick_slab': 'm'}
    if n in m: return m[n]
    if 'stone_brick' in n: return 'B'
    if 'cobblestone' in n: return 'C'
    if n in ('short_grass', 'fern', 'large_fern', 'tall_grass', 'bush', 'leaf_litter', 'moss_carpet', 'dandelion', 'poppy', 'cornflower', 'wildflowers', 'firefly_bush', 'snow') or n.endswith('_tulip'): return ','
    return '#'
for yy in range(A.shape[0]-1, -1, -1):
    print(f'Y{y-lo+yy}   (x {x-r}..{x+r} →, z 위→아래 {z-r}..{z+r})')
    for zz in range(A.shape[1]):
        print('  ' + ''.join(ch(i) for i in A[yy, zz]) + ('   <' if zz == r else ''))
others = sorted({K[i] for i in np.unique(A) if ch(i) == '#'})
print('그밖:', others[:20])
