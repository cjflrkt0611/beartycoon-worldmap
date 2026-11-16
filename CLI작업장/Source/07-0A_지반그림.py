"""07-0A 읽기만: 세이브 자연 지반(돌·흙 최상단) 높이 음영 + 등고선 10칸 + 인공 블록 윤곽 + 50칸 격자."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from PIL import Image, ImageDraw
from b70_render import font, label
WS = Path(__file__).resolve().parents[1]
name = sys.argv[1]; x0, x1, z0, z1 = map(int, sys.argv[2:6]); sc = int(sys.argv[6]) if len(sys.argv) > 6 else 2
d = np.load(WS/f'Editing/07-0A_{name}_열.npz'); X0, Z0 = int(d['X0']), int(d['Z0'])
g = d['gtop'][z0-Z0:z1-Z0+1, x0-X0:x1-X0+1].astype(np.float32); art = d['art'][z0-Z0:z1-Z0+1, x0-X0:x1-X0+1]
g[g < -999] = np.nan; lo, hi = np.nanpercentile(g, 1), np.nanpercentile(g, 99.5)
t = np.clip((g-lo)/(hi-lo+1e-6), 0, 1); gz, gx = np.gradient(np.nan_to_num(g, nan=lo))
sh = np.clip(0.85-0.05*gx-0.06*gz, 0.4, 1.3)
rgb = np.stack([60+170*t, 110+110*t, 60+150*t], -1)*sh[..., None]
rgb[np.isnan(g)] = (20, 20, 30)
im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255))).resize(((x1-x0+1)*sc, (z1-z0+1)*sc), Image.Resampling.NEAREST)
dr = ImageDraw.Draw(im)
for lv in range(int(lo//10*10), int(hi)+10, 10):
    e = np.nan_to_num(g, nan=-999) >= lv; edge = (e ^ np.roll(e, 1, 0)) | (e ^ np.roll(e, 1, 1))
    for z, x in zip(*np.nonzero(edge)): dr.rectangle([x*sc, z*sc, x*sc+sc-1, z*sc+sc-1], fill=(30, 30, 30) if lv % 50 else (200, 30, 30))
a = art > 0; edge = a & ~(np.roll(a, 1, 0) & np.roll(a, -1, 0) & np.roll(a, 1, 1) & np.roll(a, -1, 1))
for z, x in zip(*np.nonzero(edge)): dr.rectangle([x*sc, z*sc, x*sc+sc-1, z*sc+sc-1], fill=(255, 0, 255))
f = font(13)
for gx_ in range((x0//50+1)*50, x1, 50):
    dr.line([((gx_-x0)*sc, 0), ((gx_-x0)*sc, im.height)], fill=(255, 255, 0)); dr.text(((gx_-x0)*sc+2, 2), str(gx_), font=f, fill=(255, 255, 0))
for gz_ in range((z0//50+1)*50, z1, 50):
    dr.line([(0, (gz_-z0)*sc), (im.width, (gz_-z0)*sc)], fill=(255, 255, 0)); dr.text((2, (gz_-z0)*sc+2), str(gz_), font=f, fill=(255, 255, 0))
label(im, f'{name} 자연 지반 높이 Y{lo:.0f}–{hi:.0f} (등고선 10, 빨강 50) 분홍=인공', (6, im.height-24), sz=15)
im.save(WS/f'Preview/_07-0A_지반_{name}.png'); print(im.size, lo, hi)
