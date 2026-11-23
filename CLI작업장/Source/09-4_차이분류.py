"""09-4: 차이.npz 를 나눠 본다. 판 칸(땅 → 공기), 쌓은 땅(공기·풀 → 돌·흙), 건물 블록, 우물(가마솥) 자리.
덩어리(26-이웃)로 묶어 좌표·크기를 Editing/09-4/조사.json 에, 위에서 본 그림을 Preview/09-4/조사_*.png 에.
실행: python -I Source/09-4_차이분류.py"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image
WS = Path(__file__).resolve().parents[1]
E = WS/'Editing/09-4'; PV = WS/'Preview/09-4'; PV.mkdir(parents=True, exist_ok=True)
D = np.load(E/'차이.npz'); K = json.load(open(E/'차이_keys.json', encoding='utf8'))
base = [k.split('[')[0].replace('minecraft:', '') for k in K]
x, y, z, o, n = (D[k].astype(np.int32) for k in ('x', 'y', 'z', 'old', 'new'))
ob, nb = np.array(base)[o], np.array(base)[n]
keep = ob != nb                                               # 상태값만 바뀐 칸(심층암 축 등) 뺌
x, y, z, ob, nb = x[keep], y[keep], z[keep], ob[keep], nb[keep]
AIR = {'air', 'cave_air', 'void_air'}
NATURAL = {'stone', 'dirt', 'grass_block', 'deepslate', 'andesite', 'diorite', 'granite', 'tuff', 'gravel', 'coarse_dirt', 'calcite', 'rooted_dirt', 'podzol', 'moss_block',
           'clay', 'sand', 'sandstone', 'dirt_path', 'mud', 'packed_mud', 'cobbled_deepslate', 'smooth_basalt', 'dripstone_block', 'snow_block', 'powder_snow', 'mycelium'}
NATURAL |= {b for b in set(ob) if b.endswith('_ore')}
PLANT = lambda b: b in AIR or b in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'vine', 'snow', 'leaf_litter', 'wildflowers', 'firefly_bush', 'dandelion', 'poppy',
                                   'pink_petals', 'sweet_berry_bush', 'dead_bush', 'glow_lichen', 'moss_carpet', 'short_dry_grass', 'tall_dry_grass') or b.endswith(('_leaves', '_log', '_wood', 'tulip', 'orchid', 'daisy', 'bluet', 'allium', 'cornflower', 'lily_of_the_valley'))
isair_n = np.isin(nb, list(AIR)); isnat_o = np.isin(ob, list(NATURAL)); isnat_n = np.isin(nb, list(NATURAL))
plant_o = np.array([PLANT(b) for b in ob])
DIG = isnat_o & isair_n
FILL = plant_o & isnat_n
BUILD = ~isnat_n & ~isair_n & ~np.isin(nb, ['water', 'lava'])
print('판 칸', DIG.sum(), '쌓은 땅', FILL.sum(), '건물 블록', BUILD.sum())
out = {}
def clusters(mask, name, minsz=50, gap=3):
    xs, ys, zs = x[mask], y[mask], z[mask]
    if not len(xs): return []
    x0, y0, z0 = xs.min(), ys.min(), zs.min()
    G = np.zeros((ys.max()-y0+1, zs.max()-z0+1, xs.max()-x0+1), bool); G[ys-y0, zs-z0, xs-x0] = True
    Gd = nd.binary_dilation(G, np.ones((gap, gap, gap))) if gap > 1 else G
    lab, k = nd.label(Gd, np.ones((3, 3, 3)))
    lab = np.where(G, lab, 0)
    res = []
    for i, sl in enumerate(nd.find_objects(lab)):
        if sl is None: continue
        cnt = int((lab[sl] == i+1).sum())
        if cnt < minsz: continue
        res.append(dict(n=cnt, x=[int(sl[2].start+x0), int(sl[2].stop-1+x0)], y=[int(sl[0].start+y0), int(sl[0].stop-1+y0)], z=[int(sl[1].start+z0), int(sl[1].stop-1+z0)]))
    res.sort(key=lambda r: -r['n'])
    print(name, len(res)); [print('  ', r) for r in res[:30]]
    return res
out['판'] = clusters(DIG, '판 덩어리', 200)
out['쌓음'] = clusters(FILL, '쌓은 땅 덩어리', 500)
out['건물'] = clusters(BUILD, '건물 덩어리', 30, 5)
cz = np.isin(nb, ['cauldron', 'water_cauldron'])
out['가마솥'] = [[int(a), int(b), int(c), str(d)] for a, b, c, d in zip(x[cz], y[cz], z[cz], nb[cz])]
print('가마솥', out['가마솥'])
json.dump(out, open(E/'조사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
# 위에서 본 그림: 판 = 빨강, 쌓음 = 초록, 건물 = 파랑 (r.5–7 = x,z 2560–4095, 반 크기)
img = np.full((768, 768, 3), 235, np.uint8)
for m, c in ((FILL, (60, 170, 60)), (BUILD, (60, 80, 220)), (DIG, (220, 40, 40))):
    xi, zi = (x[m]-2560)//2, (z[m]-2560)//2
    img[zi, xi] = c
Image.fromarray(img).save(PV/'조사_위.png')
