"""05-0B2 조사 그림 3(읽기만): B2 창 바이옴 지금 vs 05-0A 설계(new), 1픽셀=4블록. 출력 Preview/05-0B2_조사_바이옴.png"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image, ImageDraw
from b50_공통 import *
from b50_그림 import label, font
src3 = (Path(__file__).resolve().parent/'05-0A_그림.py').read_text(encoding='utf8'); i0 = src3.index('BCOL = {'); i1 = src3.index('\n', src3.index("'?': (0, 0, 0)}"))
G3 = {}; exec(src3[i0:i1], G3); BCOL = G3['BCOL']
A, na, ba = load_read('05-0B2_전')
BZ = np.load(ED/'05-0A_바이옴설계.npz'); BNL = list(BZ['names'])
cur = np.array(ba, dtype=object)[A['bio'][2:2560:4, 2:2048:4]]
new = np.array(BNL, dtype=object)[BZ['new'][:640, :512]]
wat = (A['fl'] > A['g'])[2:2560:4, 2:2048:4]
ims = []
used = set()
for nm, b in (('지금', cur), ('05-0A 설계', new)):
    rgb = np.array([[BCOL.get(n, (255, 0, 255)) for n in row] for row in b], np.float32); used |= set(np.unique(b))
    rgb[wat] = rgb[wat]*0.55 + np.array([40, 70, 160])*0.45
    im = Image.fromarray(np.uint8(rgb)).resize((1024, 1280), Image.Resampling.NEAREST); label(im, nm, sz=22); ims.append(im)
c = Image.new('RGB', (2056, 1280+40*((len(used)+5)//6)+10), (255, 255, 255)); c.paste(ims[0], (0, 0)); c.paste(ims[1], (1032, 0))
d = ImageDraw.Draw(c); f = font(18)
for k, n in enumerate(sorted(used)):
    xx, yy = 10+(k % 6)*340, 1288+(k//6)*40; d.rectangle([xx, yy, xx+26, yy+26], fill=BCOL.get(n, (255, 0, 255)), outline=(0, 0, 0)); d.text((xx+34, yy+2), str(n), font=f, fill=(0, 0, 0))
c.save(PV/'05-0B2_조사_바이옴.png')
print(sorted(used), BZ.files)
