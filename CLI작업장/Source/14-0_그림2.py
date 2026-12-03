"""14-0 수정(12/03) 전/후 그림(읽기만): 백업/14-0/정본_수정전 vs 지금. 출력 Preview/14-0/수정결과_*.png"""
import importlib.util
from pathlib import Path
import numpy as np
from PIL import Image
WS = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('g', WS/'Source/09-2_그림.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
import b31_io as io
g.OUT = WS/'Preview/14-0'; BK = WS/'백업/14-0/정본_수정전/region'
PLANT = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'dandelion', 'poppy', 'oxeye_daisy', 'cornflower', 'azure_bluet', 'lily_of_the_valley', 'wildflowers', 'leaf_litter', 'firefly_bush', 'moss_carpet')
CAMS = [('중앙_고리남쪽에서', (3070.5, 171.6, 3238.5, 180, -14)), ('중앙_스폰에서_서쪽', (3092.5, 172.6, 3219.5, 90, -6)), ('마을길_계단', (3130.5, 181.6, 3088.5, 180, 14)),
        ('마을밖_흙길', (2858.5, 176.6, 3322.5, 0, 10)), ('동굴_길드밑방', (3252.5, 174, 3212.5, 54, -4)), ('동굴_연못폭포방', (3338.5, 160.5, 3195.5, 180, -18))]
import sys
ONLY = sys.argv[1:]
for nm, (x, y, z, yw, pt) in CAMS:
    if ONLY and nm not in ONLY: continue
    ims = []
    for base in (BK, g.AR):
        V, X0, Z0 = g.load(base, int(x)-200, int(z)-200, 400, 400, y0=60, y1=320)
        pl = np.array([n in PLANT or n.endswith('tulip') for n in io.REG.names]); V[pl[V]] = io.AIR
        ims.append(g.eye_img(V, X0, 60, Z0, (x, y, z), yw, pt, W=560, H=340, fov=80, far=200))
    g.pair(ims[0], ims[1], f'14-0 수정 {nm} ({int(x)},{int(y)},{int(z)})', f'수정결과_{nm}.png')
