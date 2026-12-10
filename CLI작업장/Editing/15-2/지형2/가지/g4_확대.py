"""가지 능선 위에서 본 확대(지금 | 칸 설계), 읽기만."""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont
H_ = os.path.dirname(os.path.abspath(__file__)); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 16)
s = np.load(os.path.join(H_, '설계.npz')); G = s['G'].astype(float); N = s['NEW'].astype(float); BX0, BZ0 = [int(v) for v in s['origin']]
def hs(H):
    gz, gx = np.gradient(H); return np.clip(0.6+(-gx-gz)*0.12, 0.1, 1.2)
A, B = hs(G), hs(N); rows = []; w = 340
for nm, x0, z0 in (('215°', 440, 2380), ('50°', 1080, 3020), ('310°·335°', 1100, 2380), ('265°', 700, 2260)):
    a = A[z0-BZ0:z0-BZ0+w, x0-BX0:x0-BX0+w]; b = B[z0-BZ0:z0-BZ0+w, x0-BX0:x0-BX0+w]
    rows.append((nm, np.concatenate([np.dstack([a]*3), np.ones((w, 8, 3)), np.dstack([b]*3)], 1)))
im = np.concatenate([np.concatenate([r, np.ones((8, r.shape[1], 3))], 0) for _, r in rows], 0)
I = Image.fromarray((np.clip(im, 0, 1)*255).astype(np.uint8)); dr = ImageDraw.Draw(I)
for i, (nm, _) in enumerate(rows): dr.text((6, 6+i*(w+8)), nm+' 지금', fill=(200, 0, 0), font=FS); dr.text((w+14, 6+i*(w+8)), nm+' 칸 설계', fill=(200, 0, 0), font=FS)
I.save(os.path.join(H_, 'g4_확대.png')); print('ok')
