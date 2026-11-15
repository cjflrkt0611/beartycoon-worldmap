"""05-0B3 조사 그림(읽기만): B3 창 지금 바이옴 / 05-0A 설계 바이옴 / 눈 바닥·지역 경계. Preview/05-0B3_조사_*.png"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image, ImageDraw
from b50_공통 import *
from b50_그림 import label, font
src3 = (Path(__file__).resolve().parent/'05-0A_그림.py').read_text(encoding='utf8'); i0 = src3.index('BCOL = {'); i1 = src3.index('\n', src3.index("'?': (0, 0, 0)}"))
G3 = {}; exec(src3[i0:i1], G3); BCOL = G3['BCOL']
X0, Z0, X1, Z1 = 1536, 384, 4176, 5200
S, names, bn = load_read('05-0B3_전')
sl = (slice(Z0, Z1), slice(X0, X1))
b4 = np.array(bn, dtype=object)[S['bio'][sl][2::4, 2::4]]
g4 = S['g'][sl][2::4, 2::4].astype(np.float32); gz, gx = np.gradient(g4); sh = np.clip(1.0-0.025*gx-0.03*gz, 0.7, 1.2)[..., None]
wat = (S['fl'][sl] > S['g'][sl])[2::4, 2::4]
def img(b):
    rgb = np.array([[BCOL.get(n, (255, 0, 255)) for n in row] for row in b], np.float32)*sh
    rgb[wat] = rgb[wat]*0.55 + np.array([40, 70, 160])*0.45
    return rgb
BZ = np.load(ED/'05-0A_바이옴설계.npz'); BNL = list(BZ['names'])
bnew = np.array(BNL, dtype=object)[BZ['new'][Z0//4:Z1//4, X0//4:X1//4]]
NN = np.array(names, dtype=object)
snow = (NN[S['cov'][sl]] == 'snow')[2::4, 2::4] | np.isin(NN[S['gid'][sl]], ['snow_block', 'powder_snow'])[2::4, 2::4]
RM = region_map()[0][sl][2::4, 2::4]
ims = []
for nm, b in (('지금', b4), ('05-0A 설계', bnew)):
    rgb = img(b)
    edge = np.zeros(RM.shape, bool); edge[:, 1:] |= RM[:, 1:] != RM[:, :-1]; edge[1:, :] |= RM[1:, :] != RM[:-1, :]
    rgb[edge] = (0, 0, 0)
    for k in range(0, rgb.shape[1], 128): rgb[:, k] = (90, 90, 90)
    for k in range((512-Z0) % 512//4, rgb.shape[0], 128): rgb[k, :] = (90, 90, 90)
    im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255))); label(im, f'{nm} X{X0}–{X1} Z{Z0}–{Z1} 1px=4블록', sz=16); ims.append(im)
rgb = img(b4)*0.5 + 127; rgb[snow] = (255, 255, 255); rgb[wat] = (40, 70, 160)
im = Image.fromarray(np.uint8(np.clip(rgb, 0, 255))); label(im, '눈 바닥(흰색)', sz=16); ims.append(im)
c = Image.new('RGB', (sum(i.width for i in ims)+16, ims[0].height), (255, 255, 255)); ox = 0
for i in ims: c.paste(i, (ox, 0)); ox += i.width+8
used = sorted(set(np.unique(b4)) | set(np.unique(bnew)))
leg = Image.new('RGB', (c.width, 30*((len(used)+5)//6)+10), (255, 255, 255)); dl = ImageDraw.Draw(leg); f = font(15)
for k, n in enumerate(used):
    xx, yy = 10+(k % 6)*300, 6+(k//6)*30; dl.rectangle([xx, yy, xx+20, yy+20], fill=BCOL.get(n, (255, 0, 255)), outline=(0, 0, 0)); dl.text((xx+28, yy+2), n, font=f, fill=(0, 0, 0))
c2 = Image.new('RGB', (c.width, c.height+leg.height), (255, 255, 255)); c2.paste(c, (0, 0)); c2.paste(leg, (0, c.height))
c2.save(PV/'05-0B3_조사_바이옴.png'); print('ok', c2.size)
