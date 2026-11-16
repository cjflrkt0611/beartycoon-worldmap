"""05-0B4 설계 확인 그림(읽기만): 지금 바이옴 | 설계 바이옴(4칸 칸, 빨간 점 = 03-1 설산 눈 바이옴 고정 칸). Preview/05-0B4_설계확인_바이옴.png"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image, ImageDraw
from b50_공통 import *
from b50_그림 import font
Z = np.load(ED/'05-0B4_설계.npz'); J = json.loads((ED/'05-0B4_설계.json').read_text(encoding='utf8')); BNL = J['BIONAMES']
src = (Path(__file__).resolve().parent/'05-0A_그림.py').read_text(encoding='utf8'); i0 = src.index('BCOL = {'); i1 = src.index('\n', src.index("'?': (0, 0, 0)}"))
G = {}; exec(src[i0:i1], G); BC = G['BCOL']
BC.setdefault('cold_ocean', (40, 70, 140)); BC.setdefault('deep_cold_ocean', (25, 45, 110))
LUT = np.array([BC.get(n, (255, 0, 255)) for n in BNL], np.uint8)
fin = Z['FIN'].astype(int); cur = Z['CUR'].astype(int)
a = LUT[cur].copy(); b = LUT[fin].copy()
zz, xx = np.nonzero(Z['BIOFIX']); sel = (zz + xx) % 5 == 0
for im in (a, b): im[zz[sel], xx[sel]] = (255, 0, 0)
c = np.concatenate([a, np.full((a.shape[0], 6, 3), 255, np.uint8), b], 1)
im = Image.fromarray(c)
used = sorted(set(BNL[k] for k in np.unique(fin)) | set(BNL[k] for k in np.unique(cur)))
leg = Image.new('RGB', (im.width, 30*((len(used)+5)//6)+10), (255, 255, 255)); d = ImageDraw.Draw(leg); f = font(15)
for k, n in enumerate(used):
    x, y = 8+(k % 6)*(im.width//6), 6+(k//6)*30; d.rectangle([x, y, x+20, y+20], fill=tuple(int(v) for v in LUT[BNL.index(n)]), outline=(0, 0, 0)); d.text((x+26, y+2), n, font=f, fill=(0, 0, 0))
out = Image.new('RGB', (im.width, im.height+leg.height), (255, 255, 255)); out.paste(im, (0, 0)); out.paste(leg, (0, im.height))
out.save(PV/'05-0B4_설계확인_바이옴.png'); print(used)
