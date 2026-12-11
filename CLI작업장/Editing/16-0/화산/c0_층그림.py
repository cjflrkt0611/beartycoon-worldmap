# 높이 Y 한 층의 블록 그림(건물 문·통로 찾기) (읽기만). 인자: 이름 x0 z0 x1 z1 y1,y2,.. 배율
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc
from hc import io, L, CAT
nm = sys.argv[1]; x0, z0, x1, z1 = map(int, sys.argv[2:6]); ys = [int(v) for v in sys.argv[6].split(',')]; k = int(sys.argv[7])
V, (RX, RZ) = L.read_box(x0, z0, x1, z1); CAT.refresh()
FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 12)
ims = []
for y in ys:
    sl = V[y+64, z0-RZ:z1-RZ+1, x0-RX:x1-RX+1]
    rgb = np.array([hc.color_of(n) for n in io.REG.names], np.float32)[sl]
    rgb[CAT.air[sl]] = (255, 255, 255)
    names = np.array(io.REG.names)[sl]
    door = np.char.find(names.astype(str), 'door') >= 0
    rgb[door] = (255, 0, 0)
    im = Image.fromarray(rgb.astype(np.uint8)).resize(((x1-x0+1)*k, (z1-z0+1)*k), Image.NEAREST); d = ImageDraw.Draw(im)
    d.text((2, 2), f'Y{y} (빨강=문, 흰=공기)', fill='black', font=FS)
    for g in range((x0//10+1)*10, x1+1, 10): d.text(((g-x0)*k, 14), str(g), fill='blue', font=FS) if g % 20 == 0 else None
    for g in range((z0//10+1)*10, z1+1, 10): d.text((2, (g-z0)*k), str(g), fill='blue', font=FS) if g % 20 == 0 else None
    ims.append(im)
W = sum(i.size[0] for i in ims)+10*len(ims); H = max(i.size[1] for i in ims)
out = Image.new('RGB', (W, H), 'gray'); x = 0
for i in ims: out.paste(i, (x, 0)); x += i.size[0]+10
out.save(hc.HERE/f'_층_{nm}.png'); print(out.size)
