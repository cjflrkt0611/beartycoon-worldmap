"""재검토-2: 3판에서 높이가 바뀐 열 중 맨 위 자연 블록이 흙(dirt)인 칸 목록(잔디로 덮을 후보). 물 열 제외.
결과 고칠칸_윗면흙.json: [x, y, z, 높이변화]"""
import json, collections
from pathlib import Path
import numpy as np
OUT = Path(__file__).parent
d = np.load(OUT/'d8_지면.npz'); ox, oz = d['origin']
k1 = json.load(open(OUT/'d8_keys_후.json', encoding='utf8')); n1 = np.array([s.split('[')[0].split(':')[1] for s in k1])
T1 = n1[d['TOP_후']]; G0 = d['G_전'].astype(int); G1 = d['G_후'].astype(int); W1 = d['W_후']
Zn, Xn = G0.shape; zz, xx = np.mgrid[oz:oz+Zn, ox:ox+Xn]
inb = (xx >= 1640) & (xx <= 3279) & (zz >= 1800) & (zz <= 2439)
m = inb & (G1 != G0) & (T1 == 'dirt') & (W1 <= -999)
out = [(int(a), int(b), int(c), int(e)) for a, b, c, e in zip(xx[m], G1[m], zz[m], (G1-G0)[m])]
json.dump(out, open(OUT/'고칠칸_윗면흙.json', 'w', encoding='utf8'))
g = collections.Counter(zip((xx[m]//64*64).tolist(), (zz[m]//64*64).tolist()))
print('칸', len(out), '범위', xx[m].min(), zz[m].min(), xx[m].max(), zz[m].max())
