"""재검토-3: 개울 물(새 물이 든 3차원 물 덩어리, 6-이웃)마다 아래 덩어리로 흘러 넘칠 자리(옆 같은 높이 빈칸 → 그 밑으로 내려가 다른 물에 닿음)가 있는지.
없으면 '막힌 웅덩이'(위 덩어리 물이 아래 덩어리와 흐름으로 이어지지 않음)."""
import json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
OUT = Path(__file__).parent
X0, Z0, Y0 = 2440, 1800, 15
d = np.load(OUT/'d4_상자.npz'); A1, A0 = d['A1'], d['A0']; keys = json.load(open(OUT/'d4_keys.json', encoding='utf8'))
nm = np.array([k.split('[')[0].split(':')[1] for k in keys])
isw = np.isin(nm, ['water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant']); soft = np.isin(nm, ['air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'moss_carpet'])
W = isw[A1]; NW = W & ~isw[A0]
lab, n = nd.label(W, nd.generate_binary_structure(3, 1))
ids = np.unique(lab[NW]); ids = ids[ids > 0]
Hh, Zn, Xn = W.shape
res = []
for i in ids:
    m = lab == i; yy, zz, xx = np.nonzero(m)
    inhole = np.hypot(xx.mean()+X0-3230, zz.mean()+Z0-2324) < 45
    spill = 0; reach = set()
    for y, z, x in zip(yy, zz, xx):
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            z2, x2 = z+dz, x+dx
            if not (0 <= z2 < Zn and 0 <= x2 < Xn) or not soft[A1[y, z2, x2]]: continue
            y2 = y-1
            while y2 >= 0 and soft[A1[y2, z2, x2]]: y2 -= 1
            if y2 >= 0 and W[y2, z2, x2]: spill += 1; reach.add(int(lab[y2, z2, x2]))
    res.append(dict(덩어리=int(i), 칸=int(m.sum()), 높이=[int(yy.min()+Y0), int(yy.max()+Y0)], x=[int(xx.min()+X0), int(xx.max()+X0)], z=[int(zz.min()+Z0), int(zz.max()+Z0)],
                    구멍쪽=bool(inhole), 넘침자리=spill, 닿는덩어리=sorted(reach - {int(i)})))
res.sort(key=lambda r: -r['높이'][1])
for r in res: print(r)
json.dump(res, open(OUT/'r3_물이음.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
