"""15-1 검토 뼈: 바뀐 칸과 상관없이 새로 뜬 덩어리(잎 포함) 모두. 원래(PRE) 땅에 붙어 있던 칸이 지금 뜬 것."""
import json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\검토_뼈')
D = np.load(OUT/'vol.npz'); V, PRE = D['V'], D['PRE']; Y0 = int(D['Y0']); X0, Z0 = D['origin']
names = json.load(open(OUT/'names.json', encoding='utf8')); bn = [n.split('[')[0].split(':')[-1] for n in names]
M = np.load(OUT/'masks.npz'); fl = M['fl']
NS = ('air', 'cave_air', 'water', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'leaf_litter', 'snow', 'moss_carpet', 'vine', 'lantern', 'bush', 'firefly_bush')
solid = np.array([n not in NS and not n.endswith(('tulip', 'carpet', '_sapling', 'flower')) and n not in ('dandelion', 'poppy', 'wildflowers', 'pink_petals', 'azure_bluet', 'oxeye_daisy', 'cornflower') for n in bn])
S0 = solid[PRE]; l0, _ = nd.label(S0, structure=np.ones((3,3,3))); fl0 = S0 & ~np.isin(l0, np.unique(l0[0][l0[0] > 0]))
S1 = solid[V]; l1, _ = nd.label(S1, structure=np.ones((3,3,3))); fl1 = S1 & ~np.isin(l1, np.unique(l1[0][l1[0] > 0]))
new = fl1 & ~fl0
lab, n = nd.label(fl1, structure=np.ones((3,3,3)))
out = []
for k, sl in enumerate(nd.find_objects(lab), 1):
    m = lab[sl] == k
    if not (new[sl] & m).any(): continue
    idx = np.argwhere(m)[0] + [s.start for s in sl]
    out.append(dict(칸=int(m.sum()), 좌표=[int(X0 + idx[2]), int(idx[0] + Y0 - 64), int(Z0 + idx[1])], 재질=collections.Counter(bn[v] for v in V[sl][m]).most_common(2)))
out.sort(key=lambda d: -d['칸'])
print(len(out), sum(o['칸'] for o in out)); [print(o) for o in out]
json.dump(out, open(OUT/'d26_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
