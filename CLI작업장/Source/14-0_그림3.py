"""14-0 3차 전후 그림(읽기만): 백업 정본_3차전 대비. 출력 Preview/14-0/3차_*.png"""
import sys, importlib.util
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
spec = importlib.util.spec_from_file_location('g', WS/'Source/09-2_그림.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
BK = WS/'백업/14-0/정본_3차전/region'
ft = ImageFont.truetype('malgun.ttf', 18)
N = io.REG.names
def plmask():
    return np.array([n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'dandelion', 'poppy', 'allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'wildflowers', 'leaf_litter', 'lily_of_the_valley', 'pink_petals') or n.endswith('tulip') for n in io.REG.names])
# 1) 풀·꽃 지도(위에서)
x0, z0, w, h = 2990, 3020, 160, 120
row = []
for base in (BK, g.AR):
    V, X0, Z0 = g.load(base, x0, z0, w, h, y0=150, y1=230)
    N = io.REG.names
    PL = plmask(); W2 = V.copy(); W2[PL[W2]] = io.AIR
    im = np.array(g.top_img(W2)).astype(np.float32) * 0.85
    s = ~np.array([n in ('air', 'cave_air') for n in N])[V]
    t = V.shape[0] - 1 - np.argmax(s[::-1], 0); top = np.take_along_axis(V, t[None], 0)[0]
    nm = np.array(N)[top]
    fl = np.isin(nm, ['dandelion', 'poppy', 'allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'wildflowers', 'pink_petals']) | np.char.endswith(nm.astype(str), 'tulip')
    im[nm == 'short_grass'] = (150, 210, 90); im[nm == 'tall_grass'] = (40, 120, 30); im[fl] = (230, 60, 200)
    cd = np.array([n == 'coarse_dirt' for n in N])[top]; im[cd] = (120, 80, 40)
    img = Image.fromarray(im.clip(0, 255).astype(np.uint8)); row.append(img.resize((img.width*4, img.height*4), Image.NEAREST))
cv = Image.new('RGB', (row[0].width*2+20, row[0].height+40), (250, 250, 250)); d = ImageDraw.Draw(cv)
for k, (tt, im) in enumerate(zip(('전', '후 (분홍=꽃, 연두=짧은 풀, 진초록=큰 풀, 갈색=거친 흙)'), row)): cv.paste(im, (k*(im.width+20), 40)); d.text((k*(im.width+20)+6, 8), tt, fill=0, font=ft)
cv.save(WS/'Preview/14-0/3차_풀꽃지도.png'); print('풀꽃')
# 2) 거석 고리 눈높이(풀 빼고)
CAMS = [('거석고리_남쪽', 2969, 2930, (2969.5, 200, 2968.5, 180, 20)), ('길가우물18', 3533, 3085, (3533.5, 182, 3112.5, 180, 22))]
for nm_, cx, cz, cam in CAMS:
    row = []
    for base in (BK, g.AR):
        V, X0, Z0 = g.load(base, cx-120, cz-120, 240, 240, y0=60, y1=320); PL = plmask(); V[PL[V]] = io.AIR
        row.append(g.eye_img(V, X0, 60, Z0, cam[:3], cam[3], cam[4], W=640, H=400, fov=75, far=160))
    cv = Image.new('RGB', (1300, 440), (250, 250, 250)); d = ImageDraw.Draw(cv)
    for k, (tt, im) in enumerate(zip(('전', '후'), row)): cv.paste(im, (k*660, 36)); d.text((k*660+6, 6), f'{nm_} {tt}', fill=0, font=ft)
    cv.save(WS/f'Preview/14-0/3차_{nm_}.png'); print(nm_)
