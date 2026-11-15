"""05-0B3 진단 그림(읽기만): 설계 전(CUR)/후(FIN) 바이옴 확대, 눈 칸 밝게, 묶음 경계(ZM) 검은 점. Preview/05-0B3_조사_진단.png"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image
from b50_공통 import *
src = (Path(__file__).resolve().parent/'05-0A_그림.py').read_text(encoding='utf8'); i0 = src.index('BCOL = {'); i1 = src.index('\n', src.index("'?': (0, 0, 0)}"))
G = {}; exec(src[i0:i1], G); BC = G['BCOL']
J = json.loads((ED/'05-0B3_설계.json').read_text(encoding='utf8')); Z = np.load(ED/'05-0B3_설계.npz'); BNL = J['BIONAMES']
x0, z0 = J['창']['x0'], J['창']['z0']
BOX = [tuple(map(int, a.split(','))) for a in sys.argv[1:]] or [(3300, 600, 3700, 1400), (2300, 850, 2750, 1100)]
def crop(a, X0, Z0, X1, Z1): return a[(Z0-z0)//4:(Z1-z0)//4, (X0-x0)//4:(X1-x0)//4]
ims = []
for X0, Z0, X1, Z1 in BOX:
    for k in ('CUR', 'FIN'):
        a = crop(Z[k], X0, Z0, X1, Z1); rgb = np.array([[BC.get(BNL[v], (255, 0, 255)) for v in r] for r in a], np.uint8)
        sc = crop(Z['SNOWCELL'], X0, Z0, X1, Z1); rgb[sc] = (rgb[sc]*0.5+127).astype(np.uint8)
        zm = crop(Z['ZM'][2::4, 2::4], X0, Z0, X1, Z1); e = zm ^ np.roll(zm, 1, 1); rgb[e] = (0, 0, 0)
        ims.append(Image.fromarray(rgb).resize((a.shape[1]*3, a.shape[0]*3), Image.NEAREST))
c = Image.new('RGB', (sum(i.width for i in ims)+10*len(ims), max(i.height for i in ims)), (255, 255, 255)); ox = 0
for i in ims: c.paste(i, (ox, 0)); ox += i.width+10
c.save(PV/'05-0B3_조사_진단.png'); print(c.size)
