"""판독 npz → 위에서 본 그림(좌표 눈금). 살펴보기용. python -I -X utf8 c2_위그림.py <이름> [축소] [x0 z0 x1 z1] [높이색]"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
import c0_공통 as C
FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
name = sys.argv[1]; k = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
d = np.load(C.HERE/f'판독_{name}.npz'); BX0, BZ0, BX1, BZ1 = [int(v) for v in d['box']]
if len(sys.argv) > 6: x0, z0, x1, z1 = [int(v) for v in sys.argv[3:7]]
else: x0, z0, x1, z1 = BX0, BZ0, BX1, BZ1
mode = sys.argv[7] if len(sys.argv) > 7 else 'rgb'
sl = (slice(z0-BZ0, z1-BZ0), slice(x0-BX0, x1-BX0))
if mode == 'rgb':
    img = C.shade_rgb(d['rgb'][sl], d['vy'][sl])
else:
    h = d['hg'][sl].astype(np.float32); lo, hi = np.percentile(h, 2), np.percentile(h, 99.5)
    t = np.clip((h-lo)/max(hi-lo, 1), 0, 1)
    cm = np.stack([0.2+0.8*t, 0.45+0.45*np.sin(t*np.pi)+0.1*t, 0.75-0.6*t], -1)*255
    img = C.shade_rgb(cm, h, 0.08)
    w = d['wy'][sl] > d['hg'][sl]; img[w] = (40, 90, 220)
    img[d['path'][sl]] = (250, 240, 60); img[d['art'][sl]] = (200, 30, 30)
im = Image.fromarray(img).resize((int((x1-x0)*k), int((z1-z0)*k)), Image.LANCZOS)
pad = 34; can = Image.new('RGB', (im.size[0]+pad, im.size[1]+pad), 'white'); can.paste(im, (pad, pad)); dr = ImageDraw.Draw(can)
step = 100 if (x1-x0) <= 1200 else 250
for x in range((x0//step+1)*step, x1, step):
    X = pad+(x-x0)*k; dr.line([X, pad, X, can.size[1]], fill=(255, 255, 255), width=1); dr.text((X-14, 2), str(x), fill='black', font=FS)
for z in range((z0//step+1)*step, z1, step):
    Z = pad+(z-z0)*k; dr.line([pad, Z, can.size[0], Z], fill=(255, 255, 255), width=1); dr.text((0, Z-8), str(z), fill='black', font=FS)
out = C.HERE/'지도'/f'위_{name}_{x0}_{z0}_{mode}.png'; can.save(out); print(out, can.size)
