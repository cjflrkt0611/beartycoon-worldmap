"""구역 칠 시안 위에서 본 색 지도(읽기만): 왼쪽 지금 / 오른쪽 시안. 풀·잎은 바이옴 색. 1px = 2칸.
python -I -X utf8 z4_지도.py [판] → Preview/15-2/구역칠_<판>_지도.png"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
OUT = Path(__file__).parent; sys.path.insert(0, str(OUT))
import z_tint as T
import b70_render as R
PV = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-2'); VER = sys.argv[1] if len(sys.argv) > 1 else '1'
D = np.load(OUT / '판독.npz'); E = np.load(OUT / f'설계_{VER}.npz')
OX, OZ = [int(v) for v in D['origin']]; BX0, BZ0 = [int(v) for v in D['bio_origin']]
keys = [str(k) for k in D['keys']]; nm = np.array([R.short(k) for k in keys])
g, gid, up, top, tree3, art, wet = D['g'], D['gid'], D['up'], D['top'], D['tree3'], D['art'], D['wet']
H, W = g.shape
FLOW = {'dandelion': (240, 210, 40), 'poppy': (200, 40, 30), 'red_tulip': (210, 50, 40), 'orange_tulip': (235, 130, 40), 'wildflowers': (240, 200, 60), 'cornflower': (70, 90, 200),
        'oxeye_daisy': (235, 235, 225), 'azure_bluet': (225, 230, 235), 'short_dry_grass': (190, 170, 100), 'tall_dry_grass': (195, 175, 105), 'dead_bush': (130, 95, 50),
        'pale_moss_carpet': (150, 155, 145), 'leaf_litter': (150, 100, 50)}
def render(bnames, NG, NU):
    gm, fm = T.tint_maps(bnames)
    gm = gm[OZ - BZ0:OZ - BZ0 + H, OX - BX0:OX - BX0 + W]; fm = fm[OZ - BZ0:OZ - BZ0 + H, OX - BX0:OX - BX0 + W]
    L = R.lut(keys)
    gname = np.where(NG != '', NG, nm[gid]); uname = np.where(NU != '', NU, nm[up])
    col = np.zeros((H, W, 3), np.float32)
    isg = gname == 'grass_block'
    col[isg] = gm[isg] * 0.78
    for n in np.unique(gname[~isg]):
        m = (gname == n) & ~isg
        col[m] = np.array(R.color('minecraft:' + n), np.float32)
    for n, c in FLOW.items():
        m = uname == n; col[m] = col[m] * 0.35 + np.array(c, np.float32) * 0.65
    hi = (top > g + 1)
    tr = hi & tree3; col[tr] = fm[tr] * 0.6
    ar = hi & ~tree3; col[ar] = col[ar] * 0.4 + 140 * 0.6
    col[wet] = (70, 110, 190)
    hh = g.astype(np.float32); gz, gx = np.gradient(nd.uniform_filter(hh, 3))
    sh = np.clip(1.0 - 0.10 * gx - 0.12 * gz, 0.6, 1.3)
    col *= sh[..., None]
    im = Image.fromarray(np.uint8(np.clip(col, 0, 255))).resize((W // 2, H // 2), Image.Resampling.BOX)
    return im
cur = E['cur']; aft = E['after']
none = np.full((H, W), '', object)
a = render(cur, none, none); b = render(aft, E['NG'], E['NU'])
zc = E['zone_c']
dr = ImageDraw.Draw(b); f = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 22)
# 구역 경계선(바이옴 칸 기준)
for z, c in (('가', (255, 230, 0)), ('나', (200, 120, 255)), ('다', (255, 120, 40))):
    m = zc == z
    if not m.any(): continue
    e = m & ~nd.binary_erosion(m)
    iy, ix = np.nonzero(e)
    for y, x in zip(iy, ix):
        px, py = (BX0 + x * 4 - OX) // 2, (BZ0 + y * 4 - OZ) // 2
        dr.rectangle((px, py, px + 1, py + 1), fill=c)
    cy, cx = np.argwhere(m).mean(0); dr.text(((BX0 + cx * 4 - OX) // 2, (BZ0 + cy * 4 - OZ) // 2), z, fill=c, font=f, stroke_width=2, stroke_fill=(0, 0, 0))
cv = Image.new('RGB', (a.width, a.height * 2 + 60), (255, 255, 255)); cv.paste(a, (0, 30)); cv.paste(b, (0, a.height + 60))
d2 = ImageDraw.Draw(cv); f2 = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 18)
d2.text((6, 4), f'위: 지금 정본(x{OX}–{OX + W - 1}, z{OZ}–{OZ + H - 1}, 1px=2칸, 위가 북, 풀·잎 색은 바이옴 근사)', fill=(0, 0, 0), font=f2)
d2.text((6, a.height + 34), f'아래: 구역 칠 시안 {VER}판(세계 쓰기 0). 노랑 가 쓰러진 거인 들(old_lakebed) · 보라 나 옛 왕국 전쟁터(pale_garden) · 주황 다 녹슨 기계 꽃들(copper)', fill=(0, 0, 0), font=f2)
cv.save(PV / f'구역칠_{VER}_지도.png'); print('저장', cv.size)
