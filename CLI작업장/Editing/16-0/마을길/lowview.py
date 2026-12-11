"""낮은 층 위에서 보기(읽기만): 지면+0..+h 사이 맨 위 블록 색. python -I -X utf8 lowview.py x0 z0 x1 z1 ymax 배율 출력이름"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io
import mg_lib as M
from PIL import Image, ImageDraw
x0, z0, x1, z1, ymax = [int(v) for v in sys.argv[1:6]]; sc = int(sys.argv[6]); out = sys.argv[7]
V, (X0, Z0) = L.read_box(x0, z0, x1, z1); V = V[:ymax+65, z0-Z0:z1-Z0+1, x0-X0:x1-X0+1]
N = io.REG.names; air = np.array([n in ('air', 'cave_air') for n in N])
na = ~air[V]; y = V.shape[0]-1-np.argmax(na[::-1], 0); b = np.take_along_axis(V, y[None], 0)[0]
C2 = {'dark_oak_wood': (60, 45, 30), 'dark_oak_planks': (90, 60, 35), 'stone_bricks': (150, 150, 150), 'mossy_cobblestone': (100, 120, 90), 'dirt_path': (200, 150, 80), 'leaf_litter': (150, 110, 60), 'moss_carpet': (90, 120, 50)}
lut = np.array([C2.get(n) or M.color_of(n) for n in N], np.float32)
rgb = lut[b]*(0.6+0.5*M.shade(y.astype(float))[..., None])
im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255))).resize(((x1-x0+1)*sc, (z1-z0+1)*sc), Image.NEAREST)
M.ticks(im, x0, z0, sc, 10)
im.save(M.PV/out); print(M.PV/out)
c = {}
for i in np.unique(b): c[io.REG.keys[i]] = int((b == i).sum())
print(sorted(c.items(), key=lambda t: -t[1])[:25])
