"""판독 자료로 한 상자를 위에서 본 그림(인공=보라, 흙길=주황 강조). python -I -X utf8 look.py x0 z0 x1 z1 이름 [배율]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import vis
x0, z0, x1, z1 = map(int, sys.argv[1:5]); name = sys.argv[5]; k = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
D = np.load(HERE/'판독2.npz'); OX, OZ = [int(v) for v in D['origin']]
sl = (slice(z0-OZ, z1-OZ), slice(x0-OX, x1-OX))
G = D['G'][sl]; GB = D['GB'][sl]; W = D['W'][sl]; TR = D['TR'][sl]; ART = D['ART'][sl]
tb = vis.table(D['gnames']); Cl = tb[GB]
im = np.array(vis.top_img(G, Cl, W, TR)).astype(np.float32)
im[ART] = im[ART]*0.4 + np.array([200, 60, 200])*0.6
dp = D['gnames'][np.clip(GB, 0, None)] == 'dirt_path'
im[dp] = (255, 140, 0)
I = Image.fromarray(im.astype(np.uint8))
if k != 1: I = I.resize((int(I.width*k), int(I.height*k)), Image.NEAREST)
dr = ImageDraw.Draw(I)
for x in range((x0//100+1)*100, x1, 100):
    X = (x-x0)*k; dr.line([X, 0, X, 10], fill='white', width=2); dr.text((X+2, 10), str(x), fill='white', font=vis.FT, stroke_width=2, stroke_fill='black')
for z in range((z0//100+1)*100, z1, 100):
    Z = (z-z0)*k; dr.line([0, Z, 10, Z], fill='white', width=2); dr.text((12, Z-7), str(z), fill='white', font=vis.FT, stroke_width=2, stroke_fill='black')
out = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0')/f'길정리_조사_{name}.png'
I.save(out); print(out, I.size)
