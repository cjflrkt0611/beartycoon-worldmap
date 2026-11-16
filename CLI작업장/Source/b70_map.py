"""07-0A 지도 그림 공용: 작업장 판독 열(npz) → 높이 음영 + 물 + 인공(길·다리) + 격자."""
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
from b70_render import font, label
WS = Path(__file__).resolve().parents[1]

def load(tag):
    d = dict(np.load(WS/f'Editing/07-0A_작업장_{tag}.npz'))
    d['keys'] = list(d['keys']); d['bnames'] = list(d['bnames']); d['X0'] = int(d['X0']); d['Z0'] = int(d['Z0'])
    return d

def base_map(d, x0, x1, z0, z1, sc=1, grid=100, lo=None, hi=None):
    X0, Z0 = d['X0'], d['Z0']; sl = (slice(z0-Z0, z1-Z0+1), slice(x0-X0, x1-X0+1))
    g = d['ground'][sl].astype(np.float32); fl = d['fluid'][sl]; art = d['artc'][sl] > 0; logs = d['logc'][sl] > 0
    lo = np.percentile(g, 1) if lo is None else lo; hi = np.percentile(g, 99.5) if hi is None else hi
    t = np.clip((g-lo)/(hi-lo+1e-6), 0, 1); gz, gx = np.gradient(g)
    sh = np.clip(0.9-0.06*gx-0.07*gz, 0.45, 1.3)
    stops = np.array([[0, 90, 120, 70], [0.3, 130, 150, 85], [0.6, 165, 160, 130], [0.85, 200, 200, 200], [1, 245, 245, 250]])
    rgb = np.stack([np.interp(t, stops[:, 0], stops[:, i]) for i in (1, 2, 3)], -1)*sh[..., None]
    rgb[logs] = rgb[logs]*0.65+np.array([30, 70, 30])*0.35
    wet = fl > d['ground'][sl]; rgb[wet] = (55, 95, 175)
    rgb[art] = (215, 140, 60)
    im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255)))
    if sc != 1: im = im.resize((im.width*sc, im.height*sc), Image.Resampling.NEAREST)
    dr = ImageDraw.Draw(im); f = font(12)
    if grid:
        for gx_ in range((x0//grid+1)*grid, x1, grid):
            dr.line([((gx_-x0)*sc, 0), ((gx_-x0)*sc, im.height)], fill=(255, 255, 0)); dr.text(((gx_-x0)*sc+2, 2), str(gx_), font=f, fill=(255, 255, 0))
        for gz_ in range((z0//grid+1)*grid, z1, grid):
            dr.line([(0, (gz_-z0)*sc), (im.width, (gz_-z0)*sc)], fill=(255, 255, 0)); dr.text((2, (gz_-z0)*sc+2), str(gz_), font=f, fill=(255, 255, 0))
    return im, dr

def rect(dr, x0, z0, a, b, c, e, sc, col, w=2):
    dr.rectangle([(a-x0)*sc, (c-z0)*sc, (b-x0+1)*sc-1, (e-z0+1)*sc-1], outline=col, width=w)
