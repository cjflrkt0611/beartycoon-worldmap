"""14-1 바람마을 새 건물 2차 10종 그림(25–34) + 모음. 실행: python -I -X utf8 pics2.py"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '07-2_마을건축'))
import wind_village2 as V, pipe09
from kit import render
OUT = os.path.join(HERE, 'out')
FONT = ImageFont.truetype('malgun.ttf', 22)
paths = []
for i, (key, title, fn) in enumerate(V.DESIGNS):
    b, _ = pipe09.build(('바람(마야)', key, title, fn))
    p = os.path.join(OUT, f'{25 + i}_{title.split("(")[0].replace(" ", "")}.png')
    blk = dict(b.b)
    if key == 'maya_sunplaza':                                            # 그림기는 y<0(묻히는 기초)를 그리지 않으므로 바닥 무늬가 보이게 그림에서만 한 칸 올림
        blk = {(x, y + 1, z): v for (x, y, z), v in blk.items()}
    render(blk, p, title, a=7); paths.append(p); print(p, flush=True)
ims = [Image.open(p) for p in paths]
cw = max(i.width for i in ims); ch = max(i.height for i in ims)
s = min(1.0, 700 / cw)
tw, th = int(cw * s), int(ch * s)
can = Image.new('RGB', (tw * 5, th * 2), (255, 255, 255))
for k, im in enumerate(ims):
    im = im.resize((int(im.width * s), int(im.height * s)))
    can.paste(im, ((k % 5) * tw + (tw - im.width) // 2, (k // 5) * th + (th - im.height) // 2))
can.save(os.path.join(OUT, '25-34_새건물2차10종_모음.png'))
