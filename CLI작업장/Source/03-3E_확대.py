"""03-3E 확대 그림(읽기만): 판독 창에서 지정 상자를 1:S 로 음영+물+길+인공 블록. 인자: tag x0 z0 x1 z1 [축척] [이름]
실행: python -I Source/03-3E_확대.py 전 1250 3250 1950 4100 1 협곡"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; PV = WS/'Preview'
tag = sys.argv[1]; x0, z0, x1, z1 = map(int, sys.argv[2:6]); up = int(sys.argv[6]) if len(sys.argv) > 6 else 1; nm = sys.argv[7] if len(sys.argv) > 7 else f'{x0}_{z0}'
A = np.load(ED/f'03-3E_{tag}판독.npz'); NM = json.loads((ED/f'03-3E_{tag}이름.json').read_text(encoding='utf8'))
X0, Z0 = A['창'][:2]
sl = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
g = A['g'][sl].astype(float); fl = A['fl'][sl]; names = np.array(NM['블록']); gn = names[A['gid'][sl]]; tn = names[A['tid'][sl]]; top = A['top'][sl]
gx = np.gradient(g, axis=1); gz = np.gradient(g, axis=0)
sh = np.clip(0.8+0.25*(-gx-gz), 0.25, 1.35)
hn = np.clip((g-55)/60, 0, 1)
band = (np.floor(g) % 4 == 0)*0.06
rgb = np.stack([0.3+0.55*hn, 0.5+0.4*hn, 0.25+0.55*hn], -1)*(sh-band)[..., None]
w = fl > A['g'][sl]
d = (fl-A['g'][sl])
rgb[w] = np.stack([0.1+0.02*np.clip(6-d[w], 0, 6), 0.3+0.06*np.clip(6-d[w], 0, 6), 0.8*np.ones(w.sum())], -1)
art_kw = ('planks', 'fence', 'stairs', 'slab', 'door', 'lantern', 'torch', 'brick', 'bell', 'banner', 'chain', 'wool', 'cobblestone_wall', 'stripped', 'polished', 'chiseled', 'smooth_stone')
isart = np.vectorize(lambda n: any(k in n for k in art_kw))
path = gn == 'dirt_path'
rgb[path] = (0.95, 0.85, 0.2)
a1 = isart(gn) & ~path; rgb[a1] = (1.0, 0.25, 0.25)
a2 = isart(tn) & (top > A['g'][sl]) & ~a1; rgb[a2] = (1.0, 0.5, 0.8)
log = np.vectorize(lambda n: n.endswith('_log') or n.endswith('_wood'))(tn)
img = (np.clip(rgb, 0, 1)*255).astype(np.uint8)
im = Image.fromarray(img).resize(((x1-x0)*up, (z1-z0)*up), Image.NEAREST)
dr = ImageDraw.Draw(im)
try: ft = ImageFont.truetype('malgun.ttf', 11)
except Exception: ft = None
step = 50 if (x1-x0) <= 800 else 100
for x in range((x0//step+1)*step, x1, step):
    dr.line([((x-x0)*up, 0), ((x-x0)*up, im.height)], fill=(60, 60, 60)); dr.text(((x-x0)*up+2, 2), str(x), fill=(255, 255, 255), font=ft)
for z in range((z0//step+1)*step, z1, step):
    dr.line([(0, (z-z0)*up), (im.width, (z-z0)*up)], fill=(60, 60, 60)); dr.text((2, (z-z0)*up+2), str(z), fill=(255, 255, 255), font=ft)
im.save(PV/f'03-3E_확대_{nm}.png'); print(PV/f'03-3E_확대_{nm}.png', im.size)
