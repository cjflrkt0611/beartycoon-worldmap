"""07-0A 읽기만: 덩어리 라벨 위에서 본 그림 + 50칸 격자·좌표(부분 나누기용)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from PIL import Image, ImageDraw
from b70_render import top_view, label, font
WS = Path(__file__).resolve().parents[1]
name, tag = sys.argv[1], sys.argv[2]; ids = [int(v) for v in sys.argv[3].split(',')]; sc = int(sys.argv[4]) if len(sys.argv) > 4 else 3
d = np.load(WS/f'Editing/07-0A_{name}_{tag}_vol.npz'); vol = d['vol']; keys = list(d['keys']); X0, Y0, Z0 = int(d['X0']), int(d['Y0']), int(d['Z0'])
lab = np.load(WS/f'Editing/07-0A_{name}_lab.npz')['lab']
m = np.isin(lab, ids)
zz, xx = np.nonzero(m.any(0)); za, zb, xa, xb = zz.min()-8, zz.max()+9, xa_ if (xa_ := xx.min()-8) > 0 else 0, xx.max()+9
v = vol[:, za:zb, xa:xb]; mm = m[:, za:zb, xa:xb]
im, topy = top_view(v, keys, sc, solid_mask=mm)
dr = ImageDraw.Draw(im); f = font(13)
ox, oz = X0+xa, Z0+za
for gx in range((ox//50+1)*50, ox+v.shape[2], 50):
    px = (gx-ox)*sc; dr.line([(px, 0), (px, im.height)], fill=(255, 255, 0), width=1); dr.text((px+2, 2), str(gx), font=f, fill=(255, 255, 0))
for gz in range((oz//50+1)*50, oz+v.shape[1], 50):
    pz = (gz-oz)*sc; dr.line([(0, pz), (im.width, pz)], fill=(255, 255, 0), width=1); dr.text((2, pz+2), str(gz), font=f, fill=(255, 255, 0))
im.save(WS/f'Preview/_07-0A_격자_{name}_{sys.argv[3].replace(",", "_")}.png'); print(im.size)
