"""06-2 조사2(읽기만): 섬 확대 재질 지도 + 높이 + 인공 블록 자리.
실행: python -I Source/06-2_조사2.py 포니|아칼라|버려진|멜레"""
import json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'
A = np.load(ED/'06-2_전판독.npz'); NM = json.loads((ED/'06-2_전이름.json').read_text(encoding='utf8'))
BN, BIO = NM['블록'], NM['바이옴']
X0, Z0 = 2560, 4096
BOX = dict(포니=(2820, 4830, 3420, 5350), 아칼라=(3450, 4150, 3960, 4680), 버려진=(2850, 4190, 3330, 4690), 멜레=(3560, 4840, 4080, 5310))
nm = sys.argv[1]; bx0, bz0, bx1, bz1 = BOX[nm]
sl = (slice(bz0-Z0, bz1-Z0), slice(bx0-X0, bx1-X0))
g = A['g'].astype(int)[sl]; fl = A['fl'].astype(int)[sl]; gid = A['gid'][sl]; top = A['top'].astype(int)[sl]; tid = A['tid'][sl]; bio = A['bio'][sl]; cov = A['cov'][sl]
water = fl > g
COL = {'grass_block': (95, 160, 70), 'sand': (230, 215, 150), 'sandstone': (210, 195, 130), 'terracotta': (160, 90, 65), 'red_terracotta': (150, 60, 45), 'orange_terracotta': (190, 110, 50),
       'brown_terracotta': (100, 70, 50), 'white_terracotta': (200, 180, 170), 'dirt_path': (180, 150, 90), 'stone': (130, 130, 130), 'andesite': (150, 150, 150), 'coarse_dirt': (120, 90, 60),
       'moss_block': (80, 120, 50), 'basalt': (60, 60, 65), 'blackstone': (40, 35, 40), 'deepslate': (70, 70, 75), 'gravel': (140, 130, 125), 'tuff': (110, 115, 100), 'cobblestone': (110, 110, 110),
       'mossy_cobblestone': (90, 110, 80), 'dirt': (130, 95, 65), 'stone_brick_stairs': (255, 0, 255), 'spruce_planks': (255, 0, 255), 'spruce_fence': (255, 0, 255)}
rgb = np.zeros(g.shape+(3,), np.uint8)
for i, n in enumerate(BN):
    if n in COL: rgb[gid == i] = COL[n]
gy, gx = np.gradient(g.astype(float))
hs = np.clip(0.85-0.25*gx-0.25*gy, 0.4, 1.3)
rgb = np.clip(rgb*hs[..., None], 0, 255).astype(np.uint8)
d = np.clip((62-g)/25, 0, 1)
wc = np.stack([40+0*d, 110-60*d, 200-80*d], -1).astype(np.uint8)
rgb[water] = wc[water]
# 인공 블록(지면·최상단)
ART = [i for i, n in enumerate(BN) if any(k in n for k in ('planks', 'fence', 'stairs', 'brick'))]
art = np.isin(gid, ART) | np.isin(tid, ART)
rgb[art] = (255, 0, 255)
# 등고선 10칸
c = (g//10) != nd.minimum_filter(g//10, 3)
rgb[c & ~water] = (rgb[c & ~water]*0.6).astype(np.uint8)
S = 2
img = Image.fromarray(rgb).resize((rgb.shape[1]*S, rgb.shape[0]*S), Image.NEAREST)
dr = ImageDraw.Draw(img)
for v in range((bx0//50+1)*50, bx1, 50):
    dr.line([((v-bx0)*S, 0), ((v-bx0)*S, img.height)], fill=(255, 255, 255)); dr.text(((v-bx0)*S+2, 2), str(v), fill=(255, 255, 0))
for v in range((bz0//50+1)*50, bz1, 50):
    dr.line([(0, (v-bz0)*S), (img.width, (v-bz0)*S)], fill=(255, 255, 255)); dr.text((2, (v-bz0)*S+2), str(v), fill=(255, 255, 0))
img.save(PV/f'06-2_조사_{nm}.png')
az, ax = np.nonzero(art)
print('인공 블록 열', len(az), '덩어리:')
lab, n = nd.label(nd.binary_dilation(art, iterations=3))
for i in range(1, n+1):
    m = (lab == i) & art; zz, xx = np.nonzero(m)
    if len(zz): print(' ', [int(xx.min()+bx0), int(zz.min()+bz0), int(xx.max()+bx0), int(zz.max()+bz0)], len(zz), set(BN[t] for t in np.r_[gid[m], tid[m]] if t in ART))
land = ~water & (g >= 62)
print('높이 분위', np.percentile(g[land], [5, 25, 50, 75, 95, 100]))
cnt = np.bincount(gid[land], minlength=len(BN)); print(sorted([(BN[i], int(v)) for i, v in enumerate(cnt) if v], key=lambda t: -t[1]))
cntb = np.bincount(bio[land], minlength=len(BIO)); print([(BIO[i], int(v)) for i, v in enumerate(cntb) if v])
np.save(ED/f'06-2_조사_{nm}_g.npy', g)
