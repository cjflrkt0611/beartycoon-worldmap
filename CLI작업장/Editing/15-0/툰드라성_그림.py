"""툰드라 성 걷기 전후 그림(읽기만). 전 = 판독_전체_20261207_삼각후, 후 = 정본 r.8.1 다시 읽기."""
import sys, os, math
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L
os.environ['C12_REGION'] = str(L.AR); sys.path.insert(0, str(WS/'Editing/12-2'))
import numpy as np, c12
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', 15)
def main():
    x0, z0, x1, z1 = 4096, 512, 4608, 1024
    A = np.load(WS/'Editing/12-2/판독_전체_20261207.npz' if False else WS/'Editing/12-2/판독_전체_20261207_삼각후.npz')
    B = c12.read_box('툰드라성후', x0, z0, x1, z1, force=True)
    ims = []
    for d, full in ((A, True), (B, False)):
        sl = (slice(z0, z1), slice(x0, x1)) if full else (slice(None), slice(None))
        g = d['ground'][sl].astype(int); t = d['top'][sl].astype(int); fl = d['fluid'][sl].astype(int); art = d['art'][sl]; tr = d['tree'][sl]
        g[g < -60] = -64; h = np.where(art & ~tr, t, g)
        rgb = c12.surf_rgb(d['names'], d['gname'][sl], d['above'][sl], d['biomes'], d['biome'][sl]).copy(); rgb[art & ~tr] = (120, 110, 105)
        can = (np.where(tr, g + 2, 999), np.where(tr, t, -999))
        out = []
        for cam_xz, look in (((4430, 820), (4426, 598)), ((4250, 700), (4426, 598))):
            cx, cz = cam_xz; cam = (cx + .5, max(g[cz - z0, cx - x0], fl[cz - z0, cx - x0]) + 1.6, cz + .5)
            yaw = (math.degrees(math.atan2(-(look[0] - cx), look[1] - cz))) % 360
            out.append(c12.eye_render(h, rgb, x0, z0, cam, yaw, pitch=4, W=520, H=280, fov=70, maxd=400, canopy=can))
        top = Image.fromarray(c12.top_rgb(h, rgb)[0:250, 150:470]).resize((320 * 280 // 250, 280))
        out.append(top); ims.append(out)
    W_ = sum(i.width for i in ims[0]) + 16; cv = Image.new('RGB', (W_, 2 * 310), (25, 25, 25)); dr = ImageDraw.Draw(cv)
    for r, (row, lab) in enumerate(zip(ims, ('걷기 전', '걷은 뒤(정본 다시 읽음)'))):
        x = 0
        for im in row: cv.paste(im, (x, r * 310 + 28)); x += im.width + 8
        dr.text((6, r * 310 + 4), f'{lab} — 왼쪽: 남쪽 길(4430,820)에서 북쪽 / 가운데: 서쪽(4250,700)에서 / 오른쪽: 위에서', fill=(255, 255, 255), font=F)
    cv.save(WS/'Preview/15-0/툰드라성_전후.png'); print(cv.size)

if __name__ == '__main__':
    main()
