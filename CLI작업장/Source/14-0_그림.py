"""14-0 전/후 그림(읽기만): 백업/14-0/정본_조경전 vs 지금 정본. 풀·꽃은 그림에서 뺌(그림 도구가 상자로 그려서). 출력 Preview/14-0/결과_*.png"""
import importlib.util
from pathlib import Path
import numpy as np
from PIL import Image
WS = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('g', WS/'Source/09-2_그림.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
import b31_io as io
g.OUT = WS/'Preview/14-0'; BK = WS/'백업/14-0/정본_조경전/region'
PLANT = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'dandelion', 'poppy', 'oxeye_daisy', 'cornflower', 'azure_bluet', 'lily_of_the_valley', 'wildflowers', 'leaf_litter', 'firefly_bush')
CAMS = [('스폰에서_동쪽', (3082.5, 172.6, 3219.5, 270, 2)), ('분수에서_서쪽_나무', (3165, 176, 3214, 90, -14)), ('서쪽진입로에서_중앙', (2945.5, 196, 3236.5, 270, 12)),
        ('건물사이_남쪽', (3071.5, 172.6, 3265.5, 180, -4)), ('언덕_지면', (3180, 205, 3120, 200, 14))]
for nm, (x, y, z, yw, pt) in CAMS:
    ims = []
    for base in (BK, g.AR):
        V, X0, Z0 = g.load(base, int(x)-220, int(z)-220, 440, 440, y0=60, y1=320)
        pl = np.array([n in PLANT or n.endswith('tulip') for n in io.REG.names]); V[pl[V]] = io.AIR
        ims.append(g.eye_img(V, X0, 60, Z0, (x, y, z), yw, pt, W=560, H=340, fov=78, far=220))
    g.pair(ims[0], ims[1], f'14-0 {nm} ({int(x)},{int(y)},{int(z)})', f'결과_{nm}.png')

# 위에서 본 중앙(북쪽 위·동쪽 오른쪽, 풀·꽃 뺌)
ims = []
for base in (BK, g.AR):
    V, X0, Z0 = g.load(base, 2950, 3110, 260, 220, y0=60, y1=320)
    pl = np.array([n in PLANT or n.endswith('tulip') for n in io.REG.names]); V[pl[V]] = io.AIR
    im = g.top_img(V); ims.append(im.resize((im.width*2, im.height*2), Image.NEAREST))
g.pair(ims[0], ims[1], '14-0 위에서 본 중앙(북쪽이 위, 동쪽이 오른쪽)', '결과_위에서_중앙.png')
