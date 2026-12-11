# 전체 큰판에서 화산 쪽을 잘라 본다 (읽기만)
import sys
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
src = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\output\월드맵_전체지도\전체지도_20261128_큰판.jpg'
out = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산\_지도_화산.png'
x0, z0, x1, z1 = 150, 100, 2300, 2300
im = Image.open(src).crop((x0, z0, x1, z1))
sc = 0.5
im = im.resize((int((x1 - x0) * sc), int((z1 - z0) * sc)), Image.LANCZOS)
d = ImageDraw.Draw(im)
for g in range(0, 6001, 100):
    if x0 <= g <= x1:
        X = (g - x0) * sc
        d.line([(X, 0), (X, im.size[1])], fill=(255, 255, 255) if g % 500 == 0 else (90, 90, 90), width=1)
        if g % 500 == 0:
            d.text((X + 2, 2), str(g), fill=(255, 255, 0))
    if z0 <= g <= z1:
        Y = (g - z0) * sc
        d.line([(0, Y), (im.size[0], Y)], fill=(255, 255, 255) if g % 500 == 0 else (90, 90, 90), width=1)
        if g % 500 == 0:
            d.text((2, Y + 2), str(g), fill=(255, 255, 0))
# 설정집 실측 상자
d.rectangle([(256 - x0) * sc, (227 - z0) * sc, (1940 - x0) * sc, (2010 - z0) * sc], outline=(255, 0, 255), width=2)
im.save(out)
print(im.size)
