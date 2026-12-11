"""고원밑숲 칸 둘레 용암 검사(읽기만): 새 잎·원목에서 4칸 안 용암 수(불이 옮을 수 있음)."""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE)); import c0_공통 as C
io, L = C.io, C.L
cells = json.load(open(HERE/'고원밑숲_칸.json', encoding='utf8'))['칸']
grp = collections.defaultdict(list)
for c in cells:
    if 'leaves' in c['후'] or '_log' in c['후'] or '_wood' in c['후']: grp[(c['x']//128*128, c['z']//128*128)].append(c)
lavaN = np.array([n == 'lava' for n in io.REG.names]); hit = 0; near = []
for (wx, wz), cs in grp.items():
    V, (X0, Z0) = L.read_box(wx-4, wz-4, wx+131, wz+131)
    lv = np.array([n == "lava" for n in io.REG.names])[V]
    if not lv.any(): continue
    d = nd.binary_dilation(lv, np.ones((9, 9, 9), bool))
    for c in cs:
        if d[c['y']+64, c['z']-Z0, c['x']-X0]: hit += 1; near.append((c['x'], c['y'], c['z']))
print(json.dumps(dict(나무칸=sum(len(v) for v in grp.values()), 용암4칸안=hit, 자리=near[:10]), ensure_ascii=False))
