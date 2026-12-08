"""검토2-4b: 새 물 칸 옆 같은 높이 빈칸을 그 빈칸 밑으로 나눔: 물(단 폭포·계단식 흐름) / 땅(둑 위로 번짐) / 빈칸(떨어짐). 폭포 기둥(x3220)·구멍 반지름 40 안은 따로."""
import json, collections
from pathlib import Path
import numpy as np
OUT = Path(__file__).parent
X0, Z0, Y0 = 2440, 1800, 15
d = np.load(OUT/'d4_상자.npz'); A1, A0 = d['A1'], d['A0']; keys = json.load(open(OUT/'d4_keys.json', encoding='utf8'))
nm = np.array([k.split('[')[0].split(':')[1] for k in keys])
isw = np.isin(nm, ['water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant'])
soft = np.isin(nm, ['air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'moss_carpet', 'dandelion', 'poppy', 'cornflower', 'wildflowers', 'firefly_bush', 'snow', 'oxeye_daisy', 'azure_bluet', 'allium', 'lily_of_the_valley', 'sunflower', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'pink_petals']) | np.char.endswith(nm, '_tulip')
W1 = isw[A1]; NW = W1 & ~isw[A0]
src = np.array([k == 'minecraft:water[level=0]' for k in keys])[A1]
c = collections.Counter(); ex = collections.defaultdict(list)
Hh, Zn, Xn = A1.shape
for (y, z, x) in np.argwhere(NW):
    X, Z = x+X0, z+Z0
    inhole = np.hypot(X-3230, Z-2324) < 40
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        zz, xx = z+dz, x+dx
        if not (0 <= zz < Zn and 0 <= xx < Xn): continue
        if not soft[A1[y, zz, xx]]: continue
        b = A1[y-1, zz, xx]
        kind = '밑물' if isw[b] else ('밑빈칸' if soft[b] else '밑땅')
        tag = ('구멍' if inhole else '개울') + '_' + kind + ('_원천' if src[y, z, x] else '_흐름')
        c[tag] += 1
        if len(ex[tag]) < 40: ex[tag].append((int(X), int(y+Y0), int(Z), int(xx+X0), int(zz+Z0), nm[b]))
print(dict(c))
for k, v in ex.items():
    if '밑땅' in k or '밑빈칸' in k: print(k, v[:40])
json.dump(dict(수=dict(c), 예=ex), open(OUT/'d4b_샘구분.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
