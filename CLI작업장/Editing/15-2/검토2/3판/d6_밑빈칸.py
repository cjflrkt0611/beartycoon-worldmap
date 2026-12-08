"""검토2-6: 밑빈칸 자리(맨 아래 두 층 줄기 칸 밑이 공기·풀)의 빈 높이와 밑 블록, 그 줄기 칸 종류(세운 줄기/누운 가지).
python -I -X utf8 d6_밑빈칸.py <단계> [개수]"""
import sys, json, collections
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import h_read as H
OUT = Path(__file__).parent
st = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 60
S = json.load(open(OUT/f'd3_나무_{st}.json', encoding='utf8'))['자리']['밑빈칸']
stat = collections.Counter(); rows = []
for s in S[:N]:
    x, y, z = s[0], s[1], s[2]
    A = H.read_crop(x-1, z-1, x+1, z+1, y-12, y+1)
    keys = np.array(H.keys()); nm = np.array(H.names())
    col = nm[A[:, 1, 1]]
    g = 0; i = 11
    while i >= 0 and col[i] in ('air', 'cave_air', 'short_grass', 'fern', 'large_fern', 'tall_grass', 'bush', 'leaf_litter', 'moss_carpet', 'snow', 'dandelion', 'poppy', 'cornflower', 'wildflowers', 'firefly_bush', 'short_dry_grass', 'sweet_berry_bush'):
        g += 1; i -= 1
    under = col[i] if i >= 0 else '?'
    me = keys[A[12, 1, 1]]
    ax = 'y' if 'axis=y' in me else ('xz' if 'axis=' in me else '-')
    rows.append((x, y, z, s[3], g, under, me.split(':')[1][:30]))
    stat[f'빈높이{min(g, 5)}'] += 1; stat['축'+ax] += 1; stat['밑'+under] += 1
for r in rows[:40]: print(r)
print(dict(stat))
