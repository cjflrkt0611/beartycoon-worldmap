"""높이 색 그림(등고선 10칸, 흙길 주황, 인공 보라, 물 파랑). python -I -X utf8 lookh.py x0 z0 x1 z1 이름 [배율] [등고 간격]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import vis
x0, z0, x1, z1 = map(int, sys.argv[1:5]); name = sys.argv[5]; k = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0; ci = int(sys.argv[7]) if len(sys.argv) > 7 else 10
D = np.load(HERE/'판독2.npz'); OX, OZ = [int(v) for v in D['origin']]
sl = (slice(z0-OZ, z1-OZ), slice(x0-OX, x1-OX))
G = D['G'][sl].astype(np.float32); GB = D['GB'][sl]; W = D['W'][sl]; ART = D['ART'][sl]
lo, hi = np.percentile(G[G > -900], 1), np.percentile(G[G > -900], 99.5)
t = np.clip((G-lo)/(hi-lo+1e-6), 0, 1)
cm = np.array([(40, 90, 40), (110, 160, 70), (200, 200, 110), (190, 140, 80), (150, 110, 100), (240, 240, 240)], np.float32)
ti = t*(len(cm)-1); i0 = np.floor(ti).astype(int).clip(0, len(cm)-2); fr = (ti-i0)[..., None]
img = cm[i0]*(1-fr)+cm[i0+1]*fr
img *= vis.shade(G)[..., None]
cont = (np.floor(G/ci) != np.floor(np.roll(G, 1, 0)/ci)) | (np.floor(G/ci) != np.floor(np.roll(G, 1, 1)/ci))
img[cont] *= 0.6
img[W > G] = (63, 118, 228)
img[ART] = img[ART]*0.4+np.array([200, 60, 200])*0.6
dp = D['gnames'][np.clip(GB, 0, None)] == 'dirt_path'; img[dp] = (255, 120, 0)
I = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
if k != 1: I = I.resize((int(I.width*k), int(I.height*k)), Image.NEAREST)
dr = ImageDraw.Draw(I)
step = 100 if (x1-x0) <= 1600 else 250
for x in range((x0//step+1)*step, x1, step):
    X = (x-x0)*k; dr.line([X, 0, X, 10], fill='white', width=2); dr.text((X+2, 10), str(x), fill='white', font=vis.FT, stroke_width=2, stroke_fill='black')
for z in range((z0//step+1)*step, z1, step):
    Z = (z-z0)*k; dr.line([0, Z, 10, Z], fill='white', width=2); dr.text((12, Z-7), str(z), fill='white', font=vis.FT, stroke_width=2, stroke_fill='black')
dr.text((10, I.height-22), f'높이 {lo:.0f}(짙은 초록)~{hi:.0f}(흰), 등고선 {ci}칸, 주황 흙길, 보라 인공', fill='white', font=vis.FS, stroke_width=2, stroke_fill='black')
out = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0')/f'길정리_조사_{name}.png'
I.save(out); print(out, I.size)
