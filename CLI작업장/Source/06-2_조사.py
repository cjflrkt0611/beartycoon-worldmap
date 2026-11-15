"""06-2 조사(읽기만): 섬 덩어리·무게중심·블록 구성, 높이 음영 그림.
실행: python -I Source/06-2_조사.py"""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'
A = np.load(ED/'06-2_전판독.npz'); NM = json.loads((ED/'06-2_전이름.json').read_text(encoding='utf8'))
BN, BIO = NM['블록'], NM['바이옴']
X0, Z0 = 2560, 4096
g = A['g'].astype(int); fl = A['fl'].astype(int); top = A['top'].astype(int)
print('블록', BN); print('바이옴', BIO)
water = fl > g
land = (g >= 62) & ~water
lab, n = nd.label(land)
sizes = nd.sum(land, lab, range(1, n+1))
order = np.argsort(-sizes)
out = {}
for k in order[:12]:
    i = k+1; m = lab == i
    zz, xx = np.nonzero(m)
    out[int(i)] = dict(면적=int(sizes[k]), 중심=[round(xx.mean()+X0, 1), round(zz.mean()+Z0, 1)], X=[int(xx.min()+X0), int(xx.max()+X0)], Z=[int(zz.min()+Z0), int(zz.max()+Z0)], 최고=int(g[m].max()))
    print(i, out[int(i)])
# 블록 구성(땅)
cnt = np.bincount(A['gid'][land], minlength=len(BN))
print('지면 블록', sorted([(BN[i], int(c)) for i, c in enumerate(cnt) if c], key=lambda t: -t[1])[:30])
cntb = np.bincount(A['bio'][land], minlength=len(BIO)); print('바이옴', [(BIO[i], int(c)) for i, c in enumerate(cntb) if c])
# 수심
dep = np.where(water, fl-g, 0)
print('수면 높이 분포', np.unique(fl[water], return_counts=True))
# 음영
def shade(gg, wat):
    gy, gx = np.gradient(gg.astype(float))
    hs = np.clip(0.75 - 0.35*gx - 0.35*gy, 0.2, 1.2)
    rgb = np.zeros(gg.shape+(3,))
    t = np.clip((gg-60)/120, 0, 1)
    rgb[..., 0] = 0.35+0.45*t; rgb[..., 1] = 0.55+0.25*t; rgb[..., 2] = 0.25+0.3*t
    rgb *= hs[..., None]
    d = np.clip((62-gg)/30, 0, 1)
    rgb[wat] = np.stack([0.15+0*d, 0.35-0.2*d, 0.65-0.25*d], -1)[wat]
    return (np.clip(rgb, 0, 1)*255).astype(np.uint8)
img = Image.fromarray(shade(g, water))
d = ImageDraw.Draw(img)
for v in range(0, 1536, 128):
    d.line([(v, 0), (v, 1535)], fill=(255, 255, 255)); d.line([(0, v), (1535, v)], fill=(255, 255, 255))
    d.text((v+2, 2), str(v+X0), fill=(255, 255, 0)); d.text((2, v+2), str(v+Z0), fill=(255, 255, 0))
img.save(PV/'06-2_조사_전체.png')
(QA/'06-2_조사.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
