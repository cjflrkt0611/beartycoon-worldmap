"""07-0A 읽기만: 추출 배열에서 높이대별 인공 블록 구성, 열별 지반 높이."""
import sys
from pathlib import Path
from collections import Counter
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from b70_save import cat, short

WS = Path(__file__).resolve().parents[1]
name, tag = sys.argv[1], sys.argv[2]; step = int(sys.argv[3]) if len(sys.argv) > 3 else 16
d = np.load(WS/f'Editing/07-0A_{name}_{tag}_vol.npz'); vol = d['vol']; keys = list(d['keys']); X0, Y0, Z0 = int(d['X0']), int(d['Y0']), int(d['Z0'])
cats = np.array([cat(k) for k in keys], np.int8); art = cats[vol] == 9
print('shape', vol.shape, 'art', int(art.sum()))
for y in range(0, vol.shape[0], step):
    sl = vol[y:y+step]; a = art[y:y+step]
    if not a.any(): continue
    bc = np.bincount(sl[a].ravel(), minlength=len(keys))
    top = sorted(((short(keys[i]), int(n)) for i, n in enumerate(bc) if n), key=lambda t: -t[1])[:7]
    zz, xx = np.nonzero(a.any(0))
    print(f'Y{y+Y0:4d}-{y+Y0+step-1:4d} art {int(a.sum()):7d} X{xx.min()+X0}-{xx.max()+X0} Z{zz.min()+Z0}-{zz.max()+Z0}', top)
