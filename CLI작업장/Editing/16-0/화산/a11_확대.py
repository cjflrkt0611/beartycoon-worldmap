# 상자 확대 위에서 본 그림(맨 위 블록 색 + 음영) + 높이 숫자 격자 (읽기만). 인자: 이름 x0 z0 x1 z1 [배율]
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc
from hc import io, L, CAT
nm_ = sys.argv[1]; x0, z0, x1, z1 = map(int, sys.argv[2:6]); k = int(sys.argv[6]) if len(sys.argv) > 6 else 4
V, (RX, RZ) = L.read_box(x0, z0, x1, z1); CAT.refresh()
sub = V[:, z0-RZ:z1-RZ+1, x0-RX:x1-RX+1]
na = ~CAT.air[sub]
t = hc.top_index(na)
zz, xx = np.mgrid[0:sub.shape[1], 0:sub.shape[2]]
top = sub[np.maximum(t, 0), zz, xx]
g = hc.top_index(CAT.ground[sub] | CAT.art[sub] | CAT.fluid[sub])
names = io.REG.names
rgb = np.array([hc.color_of(n) for n in names], np.float32)[top]
h = (g-64).astype(float); gz, gx = np.gradient(h)
lam = np.clip(1+(-gx*0.5-gz*0.5)*0.12, 0.45, 1.5)
rgb = np.clip(rgb*lam[..., None], 0, 255).astype(np.uint8)
im = Image.fromarray(rgb).resize((rgb.shape[1]*k, rgb.shape[0]*k), Image.NEAREST); d = ImageDraw.Draw(im)
FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 11)
step = max(1, 40//k)
for j in range(0, h.shape[0], step):
    for i in range(0, h.shape[1], step):
        d.text((i*k+1, j*k), str(int(h[j, i])), fill='yellow', font=FS, stroke_width=1, stroke_fill='black')
for g_ in range((x0//10+1)*10, x1+1, 10):
    d.line([((g_-x0)*k, 0), ((g_-x0)*k, 4)], fill='white')
    if g_ % 50 == 0: d.text(((g_-x0)*k, 5), str(g_), fill='white', font=FS, stroke_width=2, stroke_fill='black')
for g_ in range((z0//10+1)*10, z1+1, 10):
    d.line([(0, (g_-z0)*k), (4, (g_-z0)*k)], fill='white')
    if g_ % 50 == 0: d.text((5, (g_-z0)*k), str(g_), fill='white', font=FS, stroke_width=2, stroke_fill='black')
im.save(hc.HERE/f'_확대_{nm_}.png'); print(im.size)
