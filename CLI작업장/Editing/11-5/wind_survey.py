r"""11-5 바람 고원 조사(읽기만): wind.npz → 고원 덩어리별 높이·재질·바이옴, 그림 Preview/11-5/바람_조사.png. python -I -X utf8 -B wind_survey.py"""
import json, os
import numpy as np
from scipy import ndimage as nd
from collections import Counter
from PIL import Image, ImageDraw, ImageFont
WS = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'
A = np.load(WS + r'\Editing\11-5\wind.npz'); N = json.load(open(WS + r'\Editing\11-5\wind_names.json', encoding='utf8'))
X0, Z0 = 4096, 1024
g = A['g'].astype(int); top = A['top'].astype(int); gid = A['gid']; cov = A['cov']; tid = A['tid']; bio = A['bio']; fl = A['fl'].astype(int)
BL, BI = N['블록'], N['바이옴']
water = fl > g
pl = nd.binary_opening(g >= 185, iterations=3)
lab, n = nd.label(pl); sz = np.bincount(lab.ravel()); sz[0] = 0
keep = [i for i in np.argsort(-sz) if sz[i] > 5000][:8]
R = []
for i in keep:
    m = lab == i; zz, xx = np.nonzero(m)
    hs = g[m]
    R.append(dict(가운데=[int(xx.mean() + X0), int(zz.mean() + Z0)], 넓이=int(sz[i]), 높이_최저중간최고=[int(hs.min()), int(np.median(hs)), int(hs.max())],
                  맨위땅=Counter(BL[k] for k in gid[m].ravel()).most_common(5), 덮개=Counter(BL[k] for k in cov[m].ravel()).most_common(5),
                  꼭대기블록=Counter(BL[k] for k in tid[m].ravel()).most_common(5), 바이옴=Counter(BI[k] for k in bio[m].ravel()).most_common(3),
                  물칸=int((water & m).sum()), 구조물높이칸_꼭대기_땅보다6위=int(((top - g) > 6)[m].sum())))
low = (g < 150) & (g > 40) & ~water
R.append(dict(저지대=True, 맨위땅=Counter(BL[k] for k in gid[low].ravel()).most_common(5), 바이옴=Counter(BI[k] for k in bio[low].ravel()).most_common(4)))
os.makedirs(WS + r'\QA\11-5', exist_ok=True); os.makedirs(WS + r'\Preview\11-5', exist_ok=True)
json.dump(R, open(WS + r'\QA\11-5\바람_조사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for r in R: print(json.dumps(r, ensure_ascii=False))
# 그림: 음영 + 재질 색
hs_ = nd.gaussian_filter(g.astype(float), 0.8); gz, gx = np.gradient(hs_)
L = np.clip(0.55 + (-gx * 0.6 - gz * 0.6) / np.sqrt(1 + gx * gx + gz * gz), 0, 1)
C = {'grass_block': (100, 150, 70), 'stone': (130, 130, 130), 'andesite': (140, 140, 140), 'calcite': (220, 220, 215), 'snow_block': (240, 240, 245), 'snow': (240, 240, 245),
     'coarse_dirt': (120, 90, 60), 'dirt': (130, 95, 65), 'gravel': (140, 135, 130), 'moss_block': (90, 120, 50), 'podzol': (110, 80, 40), 'tuff': (110, 112, 100), 'water': (60, 100, 200)}
col = np.array([C.get(BL[k].replace('minecraft:', '').split('[')[0], (180, 80, 180)) for k in range(len(BL))], float)
rgb = col[gid] * (0.45 + 0.8 * L[..., None]); rgb[water] = (60, 100, 200)
im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)
d = ImageDraw.Draw(im)
try: f = ImageFont.truetype('malgun.ttf', 15)
except Exception: f = None
for k, r in enumerate(R[:-1]):
    cx, cz = r['가운데']; px, pz = (cx - X0) / 2, (cz - Z0) / 2
    d.text((px - 30, pz), f"고원{k + 1} Y{r['높이_최저중간최고'][1]}", fill=(255, 255, 0), font=f)
for v in range(0, 2048, 256):
    d.text((v / 2 + 2, 2), str(X0 + v), fill=(255, 255, 255), font=f); d.text((2, v / 2 + 2), str(Z0 + v), fill=(255, 255, 255), font=f)
im.save(WS + r'\Preview\11-5\바람_조사.png'); print('그림')
