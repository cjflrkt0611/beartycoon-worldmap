"""07-0A 읽기만: 세이브 상자 안 인공 블록 구성·높이 분포(작은 덩어리 판단용)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from b70_save import cat, short
import importlib; ex = importlib.import_module('07-0A_추출')
WS = Path(__file__).resolve().parents[1]
name, tag = sys.argv[1], sys.argv[2]; box = list(map(int, sys.argv[3:9]))
ex.extract(name, tag, *box)
d = np.load(WS/f'Editing/07-0A_{name}_{tag}_vol.npz'); vol = d['vol']; keys = list(d['keys']); Y0 = int(d['Y0'])
cats = np.array([cat(k) for k in keys]); a = cats[vol] == 9
bc = np.bincount(vol[a].ravel(), minlength=len(keys))
agg = {}
for i, c in enumerate(bc):
    if c: agg[short(keys[i])] = agg.get(short(keys[i]), 0)+int(c)
print('인공', int(a.sum()), sorted(agg.items(), key=lambda t: -t[1])[:25])
ys = np.nonzero(a.any((1, 2)))[0]+Y0
hist = np.bincount((np.nonzero(a)[0]+Y0+64)//16, minlength=24)
print('Y 구간별(16칸)', {f'{i*16-64}': int(h) for i, h in enumerate(hist) if h})
