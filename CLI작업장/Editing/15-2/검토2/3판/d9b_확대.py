"""검토2-9b: 위에서 본 확대(전·후 나란히, 지면만). python -I -X utf8 d9b_확대.py 이름 x0 z0 x1 z1 배율"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b70_render as R
OUT = Path(__file__).parent
nm_ = sys.argv[1]; x0, z0, x1, z1, sc = map(int, sys.argv[2:7])
d = np.load(OUT/'d8_지면.npz'); ox, oz = d['origin']
keys = json.load(open(OUT/'d8_keys_후.json', encoding='utf8')); LUT = R.lut(keys)
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s)
def img(tag):
    S = d[f'S_{tag}'].astype(float); T = d[f'TOP_{tag}']; W = d[f'W_{tag}']; G = d[f'G_{tag}']
    rgb = LUT[T].copy(); rgb[W >= G] = (50, 95, 200)
    gz, gx = np.gradient(S); rgb *= np.clip(1.0-0.09*gx-0.11*gz, 0.45, 1.5)[..., None]
    rgb = rgb[z0-oz:z1-oz, x0-ox:x1-ox]
    im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255))); return im.resize((im.width*sc, im.height*sc), Image.Resampling.NEAREST)
a, b = img('전'), img('후')
cv = Image.new('RGB', (a.width*2+10, a.height+28), (255, 255, 255)); cv.paste(a, (0, 28)); cv.paste(b, (a.width+10, 28))
ImageDraw.Draw(cv).text((4, 4), f'{nm_} x{x0}–{x1} z{z0}–{z1}  왼쪽 전 / 오른쪽 후 (지면만, 1칸={sc}px)', fill=(0, 0, 0), font=F(16))
cv.save(OUT/f'그림_확대_{nm_}.png'); print(cv.size)
