"""06-2 설계 확인 그림(읽기만): 전/설계 후 높이 음영 + 윗면 종류 겹침. 실행: python -I Source/06-2_설계그림.py"""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; PV = WS/'Preview'
A = np.load(ED/'06-2_전판독.npz'); D = np.load(ED/'06-2_설계.npz')
X0, Z0 = 2560, 4096
g = A['g'].astype(int); fl = A['fl'].astype(int)
water = fl > g
MOD = D['MOD']; NG = D['NG'].astype(int); DX = D['DX'].astype(int); DZ = D['DZ'].astype(int); TOPK = D['TOPK']; NW = D['NWAT']
H, W = g.shape
zz, xx = np.mgrid[0:H, 0:W]
sz = np.clip(zz+DZ, 0, H-1); sx = np.clip(xx+DX, 0, W-1)
g2 = np.where(MOD, NG, g)
w2 = np.where(MOD, (water[sz, sx] & ((DX != 0) | (DZ != 0))) | NW | (water & (TOPK == 0) & (DX == 0) & (DZ == 0)), water)
w2 &= g2 < 62 + (fl > 62)*30
def shade(gg, wat):
    gy, gx = np.gradient(gg.astype(float))
    hs = np.clip(0.8-0.3*gx-0.3*gy, 0.25, 1.3)
    t = np.clip((gg-60)/45, 0, 1)
    rgb = np.stack([0.42+0.4*t, 0.6+0.2*t, 0.3+0.25*t], -1)*hs[..., None]
    d = np.clip((62-gg)/14, 0, 1)
    wc = np.stack([0.25-0.1*d, 0.55-0.25*d, 0.85-0.3*d], -1)
    rgb[wat] = wc[wat]
    return (np.clip(rgb, 0, 1)*255).astype(np.uint8)
TK = {4: (240, 225, 160), 5: (150, 140, 135), 1: (120, 110, 100), 2: (90, 90, 95), 6: (90, 170, 70), 7: (110, 110, 115), 8: (215, 200, 140), 9: (60, 120, 60)}
def view(name, x0, z0, x1, z1, s, marks=()):
    sl = (slice(z0-Z0, z1-Z0), slice(x0-X0, x1-X0))
    a = shade(g[sl], water[sl]); b = shade(g2[sl], w2[sl]); c = b.copy()
    for k, col in TK.items():
        m = (TOPK[sl] == k) & MOD[sl]
        c[m] = (0.45*c[m]+0.55*np.array(col)).astype(np.uint8)
    im = Image.new('RGB', ((x1-x0)*s*3+20, (z1-z0)*s+16), (255, 255, 255))
    for i, arr in enumerate((a, b, c)):
        p = Image.fromarray(arr).resize(((x1-x0)*s, (z1-z0)*s), Image.NEAREST)
        d = ImageDraw.Draw(p)
        for v in range((x0//50+1)*50, x1, 50): d.line([((v-x0)*s, 0), ((v-x0)*s, p.height)], fill=(255, 255, 255)); d.text(((v-x0)*s+2, 2), str(v), fill=(255, 255, 0))
        for v in range((z0//50+1)*50, z1, 50): d.line([(0, (v-z0)*s), (p.width, (v-z0)*s)], fill=(255, 255, 255)); d.text((2, (v-z0)*s+2), str(v), fill=(255, 255, 0))
        for (mx, mz, col) in marks: d.ellipse([((mx-x0)*s-4, (mz-z0)*s-4), ((mx-x0)*s+4, (mz-z0)*s+4)], outline=col, width=2)
        im.paste(p, (i*((x1-x0)*s+10), 16))
    ImageDraw.Draw(im).text((4, 2), f'{name}: 전 | 설계 후 | 윗면 종류(모래·자갈·낙석·암벽·잔디·바위·녹색발치)', fill=(0, 0, 0))
    im.save(PV/f'06-2_설계_{name}.png')
view('포니북동', 3220, 4840, 3420, 5060, 3)
view('옛서쪽해변', 2830, 4910, 2990, 5160, 3)
view('아칼라', 3440, 4140, 3970, 4690, 1)
view('네섬', 2800, 4150, 4080, 5340, 1, marks=[(3434, 4756, (255, 0, 0))])
