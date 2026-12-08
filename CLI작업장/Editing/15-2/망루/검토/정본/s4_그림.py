"""독립 검토 그림(읽기만): 지금 정본을 직접 읽어 눈높이 그림. 왼쪽 백업(쓰기 전) / 오른쪽 지금 정본.
python -I -X utf8 s4_그림.py [보기이름...]  → CLI작업장/Preview/15-2/망루_정본검토_<이름>.png"""
import sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/15-2/검토2/5판'))
import h_read as H, b70_render as R
PV = WS/'Preview/15-2'; BK = WS/'백업/15-2/망루_전/region'
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s)
# 이름: (카메라 x, y(None=땅+1.62), z, 목표 x, y, z, 설명, 거리, 화각)
VIEWS = {
    '북_황혼숲': (1990, None, 2000, 1962, 152, 2172, '북쪽 황혼 숲 쪽 약 175칸(무너진 쪽 정면)', 300, 55),
    '북_가까이': (1970, None, 2100, 1962, 150, 2172, '북쪽 비탈 약 72칸(무너진 V·잔해)', 160, 65),
    '남서': (1830, None, 2300, 1962, 150, 2172, '남서쪽 약 185칸(남은 벽 조각 쪽)', 300, 55),
    '서_가까이': (1922, None, 2208, 1962, 148, 2172, '남서쪽 비탈 약 54칸(밑동·비탈 끝)', 120, 70),
    '남_문앞': (1966, None, 2206, 1962, 142, 2172, '남쪽 문 앞 약 34칸(오르는 입구)', 120, 70),
}
names = sys.argv[1:] or list(VIEWS)
PL = ('short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'firefly_bush', 'dandelion', 'poppy', 'cornflower', 'wildflowers', 'oxeye_daisy',
      'azure_bluet', 'allium', 'lily_of_the_valley', 'sunflower', 'short_dry_grass', 'tall_dry_grass', 'sweet_berry_bush', 'dead_bush', 'pink_petals', 'moss_carpet')
def short(k): return k.split('[')[0].split(':')[-1]
for nm in names:
    cx, cy, cz, tx, ty, tz, desc, md, fov = VIEWS[nm]
    dx, dz = tx-cx, tz-cz; hd = math.hypot(dx, dz)
    far = (cx+dx/hd*md, cz+dz/hd*md)
    x0, x1 = int(min(cx, tx, far[0]))-60, int(max(cx, tx, far[0]))+60; z0, z1 = int(min(cz, tz, far[1]))-60, int(max(cz, tz, far[1]))+60
    y0, y1 = 60, 200
    A1 = H.read_crop(x0, z0, x1, z1, y0, y1).astype(np.int32); A0 = A1.copy()
    ix0, iz0, ix1, iz1 = max(x0, 1536), max(z0, 2048), min(x1, 2047), min(z1, 2559)
    A0[:, iz0-z0:iz1-z0+1, ix0-x0:ix1-x0+1] = H.read_crop(ix0, iz0, ix1, iz1, y0, y1, base=BK)
    KEYS = list(H.keys())
    air = np.array([short(k).endswith('air') for k in KEYS]); pm = np.array([short(k) in PL or 'tulip' in k for k in KEYS])
    tree = np.array([('leaves' in k) or short(k).endswith('_log') for k in KEYS])
    if cy is None:
        col = A1[:, cz-z0, cx-x0]; g = ~air[col] & ~pm[col] & ~tree[col]
        gy = y0+int(np.nonzero(g)[0].max()); cy = gy+1+1.62
        at = [KEYS[A1[gy+1-y0+k, cz-z0, cx-x0]] for k in (0, 1)]
    else: at = []
    pitch = -math.degrees(math.atan2(ty-cy, hd)); yaw = math.degrees(math.atan2(-dx, dz))
    ims = []
    for tag, A in (('전(백업)', A0), ('후(지금 정본)', A1)):
        B = A.copy(); B[pm[B]] = 0
        im, _ = R.raycast(B, KEYS, (cx+0.5, cy, cz+0.5), yaw, pitch, W=760, H=460, fov=fov, maxd=md, step=0.3, origin=(x0, y0, z0))
        dr = ImageDraw.Draw(im); dr.rectangle((0, 0, 150, 30), fill=(0, 0, 0)); dr.text((8, 2), tag, fill=(255, 255, 255), font=F(18)); ims.append(im)
    cv = Image.new('RGB', (760*2+8, 460+34), (255, 255, 255)); cv.paste(ims[0], (0, 34)); cv.paste(ims[1], (768, 34))
    ImageDraw.Draw(cv).text((6, 6), f'망루 정본 독립 검토 · {desc}  카메라 /tp {cx} {cy:.0f} {cz} → 망루(1962, 2172)', fill=(0, 0, 0), font=F(16))
    cv.save(PV/f'망루_정본검토_{nm}.png'); print(nm, 'yaw', round(yaw), 'pitch', round(pitch, 1), 'cy', round(cy, 1), '카메라칸', at, flush=True)
