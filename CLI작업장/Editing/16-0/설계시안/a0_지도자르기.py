# 전체 지도에서 볼 곳 잘라 보기 (읽기만)
import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = r'C:\Users\처리\Desktop\베어타이쿤 월드맵'
src = ROOT + r'\output\월드맵_전체지도\전체지도_20261128_이름표.png'
out = ROOT + r'\CLI작업장\Editing\16-0\설계시안\지도'
import os
os.makedirs(out, exist_ok=True)
im = Image.open(src)
W = im.size[0]
s = W / 6000.0
def crop(name, x0, z0, x1, z1, maxw=1400):
    c = im.crop((int(x0*s), int(z0*s), int(x1*s), int(z1*s)))
    if c.size[0] > maxw:
        c = c.resize((maxw, int(c.size[1]*maxw/c.size[0])), Image.LANCZOS)
    c.save(out + '\\' + name + '.png')
    print(name, c.size)
crop('전체', 0, 0, 6000, 6000, 1500)
crop('가운데들', 1700, 1500, 4100, 3000)
crop('바람밑', 4000, 1100, 6000, 3000)
crop('늪', 1000, 3700, 2600, 5400)
