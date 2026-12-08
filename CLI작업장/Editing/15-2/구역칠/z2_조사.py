"""판독.npz 조사(읽기만): 구상 구역(가·나·다)별 지금 바이옴·지면·나무 비율과 바이옴 지도 그림."""
import sys, collections, gzip
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
SRC = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source'); sys.path.insert(0, str(SRC))
import b31_io as io
OUT = Path(__file__).parent; PV = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-2')
D = np.load(OUT / '판독.npz'); OX, OZ = D['origin']; BX0, BZ0 = D['bio_origin']
keys = D['keys']; nm = np.array([k.split('[')[0].split(':')[-1] for k in keys]); bn = np.array([b.split(':')[-1] for b in D['bionames']] + ['?'])
g, gid, bio = D['g'], D['gid'], D['bio']
H, W = g.shape
ZZ, XX = np.mgrid[OZ:OZ + H, OX:OX + W]
zone = np.zeros((H, W), int)
zone[np.hypot((XX - 2760) / 260, (ZZ - 2080) / 190) < 1] = 1
zone[(ZZ > 2480) & (XX < 2380)] = 2
zone[(ZZ < 2120) & (XX < 1900)] = 3
bcell = bio[(ZZ - BZ0) // 4, (XX - BX0) // 4]
for k, t in ((1, '가'), (2, '나'), (3, '다'), (0, '그밖')):
    m = zone == k
    print(f'== {t} 칸 {m.sum()}')
    print('  바이옴', [(bn[a], round(c / m.sum() * 100, 1)) for a, c in collections.Counter(bcell[m].tolist()).most_common(8)])
    print('  지면', [(nm[a], round(c / m.sum() * 100, 1)) for a, c in collections.Counter(gid[m].tolist()).most_common(8)])
    print('  나무', round(D['tree3'][m].mean() * 100, 1), '인공', round(D['art'][m].mean() * 100, 1), '물', round(D['wet'][m].mean() * 100, 1), '높이', int(np.percentile(g[m], 5)), int(np.median(g[m])), int(np.percentile(g[m], 95)))
# 바이옴 지도
u = np.unique(bio); pal = {}
rng = np.random.default_rng(3)
for b in u: pal[b] = tuple(int(c) for c in rng.integers(40, 230, 3))
im = np.zeros(bio.shape + (3,), np.uint8)
for b in u: im[bio == b] = pal[b]
img = Image.fromarray(im).resize((bio.shape[1] * 2, bio.shape[0] * 2), Image.NEAREST)
dr = ImageDraw.Draw(img); f = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 13)
y = 4
for b in u:
    cnt = int((bio == b).sum())
    if cnt < 50: continue
    dr.rectangle((4, y, 16, y + 12), fill=pal[b]); dr.text((20, y - 2), f'{bn[b]} {cnt}', fill=(255, 255, 255), font=f); y += 15
img.save(PV / '구역칠_지금바이옴.png'); print('그림', img.size)
