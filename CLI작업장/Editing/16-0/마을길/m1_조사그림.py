"""판독 확인 그림(조사용): 지면·건물·문·흙길·설치 상자. python -I -X utf8 m1_조사그림.py <마을> [x0 z0 x1 z1] [배율]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import ImageDraw
import mg_lib as M
VIL = sys.argv[1]; D = M.load(VIL); X0, Z0 = D['X0'], D['Z0']; SZ, SX = D['GN'].shape
box = [int(v) for v in sys.argv[2:6]] if len(sys.argv) >= 6 else [X0, Z0, X0+SX, Z0+SZ]
sc = float(sys.argv[6]) if len(sys.argv) >= 7 else 1.0
names = D['names']
dp = np.array([n == 'dirt_path' for n in names]+[False])[D['GB']]
im = M.top_image(D, hl=[(dp, (255, 60, 200), 0.55), (D['TRK'], (70, 40, 20), 0.8), (D['ART'], (230, 40, 40), 0.5)])
im = im.crop((box[0]-X0, box[1]-Z0, box[2]-X0, box[3]-Z0)).resize((int((box[2]-box[0])*sc), int((box[3]-box[1])*sc)))
d = ImageDraw.Draw(im); f = M.FN(12, True)
P = lambda x, z: ((x-box[0])*sc, (z-box[1])*sc)
for r in M.recs_in(D):
    a, b = P(r['x0'], r['z0']); c, e = P(r['x1']+1, r['z1']+1)
    d.rectangle([a, b, c, e], outline=(255, 255, 0), width=1)
    d.text((a+2, b+2), f"{r['i']} {r['이름']}", fill=(255, 255, 0), font=f, stroke_width=2, stroke_fill=(0, 0, 0))
for o in D['doors']:
    a, b = P(o['x']+0.5, o['z']+0.5)
    d.ellipse([a-3, b-3, a+3, b+3], fill=(255, 0, 0))
M.ticks(im, box[0], box[1], sc, 50)
out = M.PV/f'마을길_조사_{VIL}.png'; im.save(out); print(out, im.size)
