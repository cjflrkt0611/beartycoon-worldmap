"""06-1 높이 음영 그림(읽기만). 인자: 판독 태그(전|후) [자리이름 x0 z0 x1 z1 배율]...
자리 없이 부르면 전체(1/4) + 항목 자리 확대를 Preview/06-1_조사_*.png 로.
실행: python -I Source/06-1_음영.py 전"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; PV = WS/'Preview'
def font(sz):
    for f in ('malgun.ttf', 'C:/Windows/Fonts/malgun.ttf'):
        try: return ImageFont.truetype(f, sz)
        except Exception: pass
    return ImageFont.load_default()
def shade(g, water, az=315, alt=40, zf=2.0):
    gy, gx = np.gradient(g.astype(np.float32))
    a = np.radians(az); e = np.radians(alt)
    sl = np.arctan(zf*np.hypot(gx, gy)); asp = np.arctan2(-gx, gy)
    hs = np.sin(e)*np.cos(sl)+np.cos(e)*np.sin(sl)*np.cos(a-asp)
    hs = np.clip(hs, 0, 1)
    t = np.clip((g-60)/180.0, 0, 1)
    base = np.stack([0.35+0.45*t, 0.55+0.25*t, 0.30+0.55*t], -1)
    rgb = base*(0.35+0.75*hs[..., None])
    rgb[water] = (0.20, 0.35, 0.65)*(0.7+0.3*hs[water][:, None])
    return np.clip(rgb*255, 0, 255).astype(np.uint8)
def load(tag):
    A = np.load(ED/f'06-1_{tag}판독.npz')
    g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32)
    water = (fl > g) & ~A['flv']
    return g, water
def crop(tag, name, x0, z0, x1, z1, sc=1, g=None, water=None, marks=()):
    if g is None: g, water = load(tag)
    gg = g[z0:z1, x0:x1]; ww = water[z0:z1, x0:x1]
    im = Image.fromarray(shade(gg, ww))
    if sc != 1: im = im.resize((int((x1-x0)*sc), int((z1-z0)*sc)), Image.NEAREST if sc > 1 else Image.BILINEAR)
    d = ImageDraw.Draw(im); f = font(14)
    d.text((4, 4), f'{name} X{x0}–{x1} Z{z0}–{z1}', fill=(255, 255, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0))
    for (mx, mz, lab) in marks:
        px, pz = (mx-x0)*sc, (mz-z0)*sc
        d.ellipse((px-4, pz-4, px+4, pz+4), outline=(255, 0, 0), width=2); d.text((px+6, pz-6), lab, fill=(255, 255, 0), font=f, stroke_width=2, stroke_fill=(0, 0, 0))
    return im
if __name__ == '__main__':
    tag = sys.argv[1]
    g, water = load(tag)
    PV.mkdir(exist_ok=True)
    if len(sys.argv) > 2:
        a = sys.argv[2:]
        for i in range(0, len(a), 6):
            nm, x0, z0, x1, z1, sc = a[i], *map(int, a[i+1:i+5]), float(a[i+5])
            crop(tag, nm, x0, z0, x1, z1, sc, g, water).save(PV/f'06-1_조사_{nm}_{tag}.png')
    else:
        im = Image.fromarray(shade(g[::2, ::2], water[::2, ::2])).resize((1024, 1280), Image.BILINEAR)
        d = ImageDraw.Draw(im); f = font(12)
        for k in range(0, 4097, 512): d.line([(k/4, 0), (k/4, 1280)], fill=(255, 255, 255), width=1)
        for k in range(0, 5121, 512): d.line([(0, k/4), (1024, k/4)], fill=(255, 255, 255), width=1)
        for rx in range(8):
            for rz in range(10): d.text((rx*128+3, rz*128+3), f'r.{rx}.{rz}', fill=(255, 255, 0), font=f)
        im.save(PV/f'06-1_조사_전체_{tag}.png')
