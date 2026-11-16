"""06-3 설계 확인 그림(읽기만): 전 | 설계 후 높이 음영. 출력 Preview/06-3_설계_<이름>.png
실행: python -I Source/06-3_설계그림.py [이름...]"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; PV = WS/'Preview'
import importlib.util
_spec = importlib.util.spec_from_file_location('sh', WS/'Source/06-1_음영.py'); SH = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(SH)
X0, Z0 = 3072, 0
A = np.load(ED/'06-3_전판독.npz'); D = np.load(ED/'06-3_설계.npz')
g = A['g'].astype(np.int32); fl = A['fl'].astype(np.int32); water = (fl > g) & ~A['flv']
NG = D['NG'].astype(np.int32); NW = D['NWAT']; MOD = D['MOD']
BOX = {'T2c': (3450, 40, 4850, 360, 1.0), 'T2c동': (4400, 120, 4850, 360, 2.0), 'T6산맥': (4620, 280, 5180, 1260, 0.9), 'T6북동': (4940, 890, 5460, 1280, 1.6),
       'T7': (3550, 450, 4350, 1200, 1.0), 'T9': (5380, 3280, 5720, 3640, 1.8), '원뿔': (4170, 170, 4450, 440, 2.0), '동해안': (5250, 2200, 6000, 3400, 0.7),
       '전체': (3072, 0, 6000, 4608, 0.3)}
def tile(h, w_, nm, x0, z0, x1, z1, sc, mod=None):
    sl = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
    rgb = SH.shade(h[sl], w_[sl]).copy()
    if mod is not None:
        e = mod[sl] & ~np.roll(mod[sl], 1, 0) | mod[sl] & ~np.roll(mod[sl], 1, 1)
        rgb[e] = (255, 60, 60)
    im = Image.fromarray(rgb)
    if sc != 1: im = im.resize((int((x1-x0)*sc), int((z1-z0)*sc)), Image.NEAREST if sc > 1 else Image.BILINEAR)
    d = ImageDraw.Draw(im); f = SH.font(14)
    d.text((4, 4), f'{nm} X{x0}–{x1} Z{z0}–{z1}', fill=(255, 255, 255), font=f, stroke_width=2, stroke_fill=(0, 0, 0))
    return im
names = sys.argv[1:] or list(BOX)
for nm in names:
    x0, z0, x1, z1, sc = BOX[nm]
    a = tile(g, water, nm+' 전', x0, z0, x1, z1, sc); b = tile(NG, NW, nm+' 설계 후', x0, z0, x1, z1, sc); c = tile(NG, NW, nm+' 바뀐 범위(빨강 테두리)', x0, z0, x1, z1, sc, MOD)
    vert = (x1-x0) > (z1-z0)*1.6
    if vert:
        im = Image.new('RGB', (a.width, a.height*3+12), (255, 255, 255)); im.paste(a, (0, 0)); im.paste(b, (0, a.height+6)); im.paste(c, (0, 2*a.height+12))
    else:
        im = Image.new('RGB', (a.width*3+12, a.height), (255, 255, 255)); im.paste(a, (0, 0)); im.paste(b, (a.width+6, 0)); im.paste(c, (2*a.width+12, 0))
    im.save(PV/f'06-3_설계_{nm}.png')
print('끝', names)
