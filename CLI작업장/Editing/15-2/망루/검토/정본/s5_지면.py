"""지면 마감(읽기만): 바뀐 칸 둘레의 길·물, 위가 열린 흙(맨흙 노출), 위가 막힌 잔디, 바뀐 칸 위에 새로 생긴 덮개.
python -I -X utf8 s5_지면.py"""
import sys, json, collections
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/15-2/검토2/5판'))
import h_read as H
BK = WS/'백업/15-2/망루_전/region'
X0, Z0, X1, Z1, Y0, Y1 = 1925, 2120, 2010, 2195, 110, 180
B = H.read_crop(X0, Z0, X1, Z1, Y0, Y1).astype(np.int32); A = H.read_crop(X0, Z0, X1, Z1, Y0, Y1, base=BK).astype(np.int32); K = list(H.keys())
def nm(s): return s.split('[')[0].replace('minecraft:', '')
N = [nm(k) for k in K]
dif = [(int(x)+X0, int(y)+Y0, int(z)+Z0) for y, z, x in np.argwhere(A != B)]
def at(V, x, y, z): return N[V[y-Y0, z-Z0, x-X0]]
AIRP = lambda n: n.endswith('air') or n in ('short_grass', 'tall_grass', 'fern', 'snow') or 'flower' in n
R = dict(바뀐칸=len(dif))
near = collections.Counter()
for (x, y, z) in dif:
    for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        n = at(B, x+d[0], y+d[1], z+d[2])
        if n in ('dirt_path', 'water', 'lava') or 'log' in n and (x+d[0], y+d[1], z+d[2]) not in set() and n != 'dark_oak_log' or 'leaves' in n: near[n] += 1
R['바뀐칸_6이웃_길물나무(바뀌지 않은 칸 포함)'] = dict(near)
# 위가 열린 흙(dirt/coarse) 중 바뀐 칸
open_dirt = [(x, y, z) for (x, y, z) in dif if at(B, x, y, z) == 'dirt' and AIRP(at(B, x, y+1, z))]
R['맨흙_노출(바뀐칸)'] = dict(칸=len(open_dirt), 예=open_dirt[:10])
cov_grass = [(x, y, z) for (x, y, z) in dif if at(B, x, y, z) == 'grass_block' and not AIRP(at(B, x, y+1, z))]
R['위막힌_잔디(바뀐칸)'] = dict(칸=len(cov_grass), 예=cov_grass[:6])
# 바뀐 칸 '후' 종류 중 땅 겉(위가 열린) 재질
top = collections.Counter(at(B, x, y, z) for (x, y, z) in dif if not at(B, x, y, z).endswith('air') and AIRP(at(B, x, y+1, z)))
R['바뀐칸_겉면재질'] = dict(top.most_common())
json.dump(R, open(Path(__file__).parent/'s5_지면.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(R, ensure_ascii=False))
