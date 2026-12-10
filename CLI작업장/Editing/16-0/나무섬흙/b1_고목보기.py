"""16-0 나무섬흙 1: 고목 겉 블록을 뽑아 저장하고 네 방향 낮 그림을 그린다(읽기만).
python -I -X utf8 b1_고목보기.py"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); HERE = Path(__file__).parent; sys.path.insert(0, str(HERE))
import b94_lib as L, b31_io as io, vox
FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 16)
x0, z0, x1, z1 = 700, 2560, 1340, 3140
V, (X0, Z0) = L.read_box(x0, z0, x1, z1)
P = vox.surface(V, (X0, Z0), y_lo=40)
keys = np.array(io.REG.keys)
np.savez_compressed(HERE/'b1_고목겉.npz', xs=P[0], ys=P[1], zs=P[2], keys=keys[P[3]], top=P[4])
print('겉 점', len(P[0]))
cx, cz = 1021, 2861
ims = []
for yaw, t in ((90, '북에서 남쪽을 봄'), (180, '동에서 서쪽을 봄'), (270, '남에서 북쪽을 봄'), (0, '서에서 동쪽을 봄')):
    a = np.radians(yaw); cam = (cx-np.cos(a)*420, 150, cz-np.sin(a)*420)
    im = vox.render(P, cam, yaw, pitch=2, fov=70, W=800, H=520, far=1000)
    d = ImageDraw.Draw(im); d.text((6, 6), f'{t} (눈 {int(cam[0])},{int(cam[1])},{int(cam[2])})', fill='black', font=FS); ims.append(im)
out = Image.new('RGB', (1600, 1040), 'white')
for i, im in enumerate(ims): out.paste(im, ((i % 2)*800, (i//2)*520))
out.save(WS/'Preview/16-0/나무섬흙_고목_네방향_낮.png'); print('그림 저장')
