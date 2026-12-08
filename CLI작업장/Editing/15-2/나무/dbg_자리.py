"""심은 밑동 자리 점 그림(창 경계 줄·격자 확인용). python -I -X utf8 dbg_자리.py <지역>"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
nm = sys.argv[1]
P = []
for f in sorted((HERE/'w').glob(f'B_{nm}_*.npz')):
    P += json.loads(str(np.load(f)['extra']))['placed']
xs = [p['x'] for p in P]; zs = [p['z'] for p in P]
x0, z0 = min(xs)-10, min(zs)-10; W, H = max(xs)-x0+10, max(zs)-z0+10
im = Image.new('RGB', (W, H), (255, 255, 255)); D = ImageDraw.Draw(im)
for gx in range((x0//128+1)*128, x0+W, 128): D.line([gx-x0, 0, gx-x0, H], fill=(220, 220, 255))
for gz in range((z0//128+1)*128, z0+H, 128): D.line([0, gz-z0, W, gz-z0], fill=(220, 220, 255))
col = {'소': (200, 160, 0), '중': (0, 140, 0), '대': (0, 90, 200), '거대': (160, 0, 160), '초대형': (220, 0, 0)}
for p in P:
    r = max(1, p['w']//4); c = col[p['tcls']]
    D.ellipse([p['x']-x0-r, p['z']-z0-r, p['x']-x0+r, p['z']-z0+r], outline=c)
im.save(HERE/f'dbg_자리_{nm}.png'); print(len(P), im.size)
