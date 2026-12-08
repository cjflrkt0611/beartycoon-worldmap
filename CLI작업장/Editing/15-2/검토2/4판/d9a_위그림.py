"""검토2-9a: 위에서 본 전·후(지면만, 나무 걷음) — 지형 상자 전체 + 개울·구멍 확대 + 높이 변화 지도."""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b70_render as R
OUT = Path(__file__).parent
d = np.load(OUT/'d8_지면.npz'); ox, oz = d['origin']
keys = json.load(open(OUT/'d8_keys_후.json', encoding='utf8'))
LUT = R.lut(keys)
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s)
def img(tag, sl=None, sc=1):
    S = d[f'S_{tag}'].astype(float); T = d[f'TOP_{tag}']; W = d[f'W_{tag}']; G = d[f'G_{tag}']
    rgb = LUT[T].copy()
    wet = W >= G
    rgb[wet] = (50, 95, 200)
    gz, gx = np.gradient(S); sh = np.clip(1.0-0.09*gx-0.11*gz, 0.45, 1.5)
    rgb *= sh[..., None]
    q = np.floor(S/5); e = (q != np.roll(q, 1, 0)) | (q != np.roll(q, 1, 1)); rgb[e] *= 0.72
    if sl is not None: rgb = rgb[sl]
    im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255)))
    if sc != 1: im = im.resize((im.width*sc, im.height*sc), Image.Resampling.NEAREST)
    return im
def pair(sl, sc, title, fn, marks=()):
    a, b = img('전', sl, sc), img('후', sl, sc)
    cv = Image.new('RGB', (a.width, a.height*2+70), (255, 255, 255)); cv.paste(a, (0, 30)); cv.paste(b, (0, a.height+66))
    dr = ImageDraw.Draw(cv)
    dr.text((6, 4), f'{title}  위: 전(백업)  아래: 후(정본)   등고선 5칸, 파랑=물, 나무 걷고 지면만', fill=(0, 0, 0), font=F(18))
    dr.text((6, a.height+38), '후', fill=(0, 0, 0), font=F(18))
    z0, x0 = sl[0].start or 0, sl[1].start or 0
    for (mx, mz, t) in marks:
        for oy in (30, a.height+66):
            px, py = (mx-ox-x0)*sc, (mz-oz-z0)*sc+oy
            dr.ellipse((px-4, py-4, px+4, py+4), outline=(255, 0, 0), width=2); dr.text((px+6, py-10), t, fill=(255, 0, 0), font=F(14))
    cv.save(OUT/fn); print(fn, cv.size)
M = [(1960, 2170, '왕의 언덕'), (2505, 1873, '분홍 샘'), (2697, 1866, '큰길 밑'), (2750, 2090, '거인 뼈'), (3230, 2324, '큰 구멍')]
pair((slice(0, None), slice(0, None)), 1, '가운데 들 지형 상자 x1632–3287 z1792–2447', '그림_위_전체_전후.png', M)
pair((slice(1840-oz, 2000-oz), slice(2490-ox, 2960-ox)), 3, '개울 윗부분 x2490–2960 z1840–2000', '그림_위_개울위_전후.png', M)
pair((slice(1950-oz, 2380-oz), slice(2840-ox, 3260-ox)), 2, '개울 아랫부분·구멍 x2840–3260 z1950–2380', '그림_위_개울아래_전후.png', M)
# 높이 변화 지도
D = d['G_후'].astype(int)-d['G_전'].astype(int)
rgb = np.full(D.shape+(3,), 235, np.uint8)
pos = D > 0; neg = D < 0
rgb[pos] = np.stack([255-np.clip(D[pos]*5, 0, 200), 255-np.clip(D[pos]*5, 0, 200), np.full(pos.sum(), 255)], -1).astype(np.uint8)
rgb[neg] = np.stack([np.full(neg.sum(), 255), 255-np.clip(-D[neg]*25, 0, 200), 255-np.clip(-D[neg]*25, 0, 200)], -1).astype(np.uint8)
im = Image.fromarray(rgb); dr = ImageDraw.Draw(im)
dr.text((6, 4), '높이 변화(후−전): 파랑=올림(진할수록 큼), 빨강=내림, 회색=그대로', fill=(0, 0, 0), font=F(18))
im.save(OUT/'그림_위_높이변화.png'); print('높이변화')
