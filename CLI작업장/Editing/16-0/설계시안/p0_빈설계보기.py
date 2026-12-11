"""살펴보기: 빈1·빈2 설계에서 올린/깎은 양(NEW-G)과 지금 길 설계를 겹쳐 봄(읽기만)."""
import sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
import c0_공통 as C
FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
d = np.load(C.HERE/'판독_가운데들.npz'); X0, Z0, X1, Z1 = [int(v) for v in d['box']]
s = np.load(C.HERE/'설계_가운데들길.npz')
for nm in ('빈1', '빈2'):
    f = np.load(C.WS/f'Editing/15-2/지형2/{nm}_2판/설계.npz'); bx, bz = [int(v) for v in f['origin']]
    D = (f['NEW']-f['G']).astype(float); h, w = D.shape
    hg = d['hg'][bz-Z0:bz-Z0+h, bx-X0:bx-X0+w].astype(float)
    gz, gx = np.gradient(hg); sl = np.hypot(gx, gz)
    img = np.zeros((h, w, 3)); img[:] = 200
    t = np.clip(D/16, -1, 1)
    img[..., 0] = np.where(t > 0, 200+55*t, 200+200*t); img[..., 1] = 200-150*np.abs(t); img[..., 2] = np.where(t < 0, 200-55*t, 200-200*t)
    img[sl > 1.5] = img[sl > 1.5]*0.5
    img[f['WLV'] > -999] = (40, 90, 230); img[f['ROCKM']] = (60, 60, 60)
    R = s['ROAD'][bz-Z0:bz-Z0+h, bx-X0:bx-X0+w]; img[R] = (255, 220, 0)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
    for x in range((bx//100+1)*100, bx+w, 100): dr.line([x-bx, 0, x-bx, h], fill=(255, 255, 255)); dr.text((x-bx+2, 2), str(x), fill='black', font=FS)
    for z in range((bz//100+1)*100, bz+h, 100): dr.line([0, z-bz, w, z-bz], fill=(255, 255, 255)); dr.text((2, z-bz+2), str(z), fill='black', font=FS)
    im.save(C.HERE/'지도'/f'빈설계_{nm}.png'); print(nm, bx, bz, w, h)
