"""노선 확인 그림(조사용). python -I -X utf8 m3b_노선그림.py <마을> x0 z0 x1 z1 배율"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as nd
from PIL import ImageDraw
import mg_lib as M
VIL = sys.argv[1]; D = M.load(VIL); X0, Z0 = D['X0'], D['Z0']
bx = [int(v) for v in sys.argv[2:6]]; sc = float(sys.argv[6])
N = np.load(os.path.join(M.HERE, f'노선_{VIL}.npz')); J = json.load(open(os.path.join(M.HERE, f'노선_{VIL}.json'), encoding='utf8'))
E = json.load(open(os.path.join(M.HERE, f'입구_{VIL}.json'), encoding='utf8'))
names = D['names']; dp = np.array([n == 'dirt_path' for n in names]+[False])[D['GB']]
hl = [(dp, (255, 150, 220), 0.45), (N['OLDNET'], (200, 0, 200), 0.6), (N['ZONE'] & ~np.roll(N['ZONE'], 1, 0) | N['ZONE'] & ~np.roll(N['ZONE'], 1, 1), (255, 255, 255), 0.8),
      (nd.binary_dilation(N['LINE'] & (N['KIND'] == 2)), (255, 220, 0), 1.0), (N['LINE'] & (N['KIND'] == 1), (255, 60, 0), 1.0), (N['LINE'] & (N['KIND'] == 3), (0, 220, 255), 1.0),
      (N['PLAZA'], (255, 120, 0), 0.6), (N['SRC'] & ~N['PLAZA'], (255, 0, 255), 0.7)]
im = M.top_image(D, hl=hl)
im = im.crop((bx[0]-X0, bx[1]-Z0, bx[2]-X0, bx[3]-Z0)).resize((int((bx[2]-bx[0])*sc), int((bx[3]-bx[1])*sc)))
d = ImageDraw.Draw(im); f = M.FN(12, True)
Pp = lambda x, z: ((x-bx[0])*sc, (z-bx[1])*sc)
for e in E:
    a, b = Pp(e['x0'], e['z0']); d.text((a, b-14), f"{e['i']} {e['이름']}", fill=(255, 255, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0))
    for fr in e['입구']:
        a, b = Pp(fr['x']+.5, fr['z']+.5); d.ellipse([a-3, b-3, a+3, b+3], outline=(0, 255, 255), width=2)
M.ticks(im, bx[0], bx[1], sc, 50)
out = M.PV/f'_노선확인_{VIL}.png'; im.save(out); print(out)
