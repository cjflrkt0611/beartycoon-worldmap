"""05-0B4 진단 확대 그림(읽기만): 자리마다 지금 바이옴 | 설계 바이옴 | 눈 바닥(흰)·편집 칸(초록)·잠금(빨강)·물(파랑)·03-1 고정(보라). 인자: x,z 쌍들. Preview/05-0B4_진단확대.png"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image
from b50_공통 import *
from b50_그림 import label
Z = np.load(ED/'05-0B4_설계.npz'); J = json.loads((ED/'05-0B4_설계.json').read_text(encoding='utf8')); BNL = J['BIONAMES']; w = J['창']; X0, Z0 = w['x0'], w['z0']
src = (Path(__file__).resolve().parent/'05-0A_그림.py').read_text(encoding='utf8'); i0 = src.index('BCOL = {'); i1 = src.index('\n', src.index("'?': (0, 0, 0)}"))
G = {}; exec(src[i0:i1], G); BC = G['BCOL']; BC.setdefault('cold_ocean', (40, 70, 140)); BC.setdefault('deep_cold_ocean', (25, 45, 110))
LUT = np.array([BC.get(n, (255, 0, 255)) for n in BNL], np.uint8)
S, names, bn = load_read('05-0B4_전'); NI = {n: i for i, n in enumerate(names)}
pts = [tuple(map(int, a.split(','))) for a in sys.argv[1:]]
rows = []
for x, z in pts:
    R = 120; xs, zs = slice(x-R-X0, x+R-X0), slice(z-R-Z0, z+R-Z0)
    cur = np.repeat(np.repeat(LUT[Z['CUR'][(z-R-Z0)//4:(z+R-Z0)//4, (x-R-X0)//4:(x+R-X0)//4]], 4, 0), 4, 1)
    fin = np.repeat(np.repeat(LUT[Z['FIN'][(z-R-Z0)//4:(z+R-Z0)//4, (x-R-X0)//4:(x+R-X0)//4]], 4, 0), 4, 1)
    gid = S['gid'][z-R:z+R, x-R:x+R]; cov = S['cov'][z-R:z+R, x-R:x+R]; g = S['g'][z-R:z+R, x-R:x+R]; fl = S['fl'][z-R:z+R, x-R:x+R]
    m = np.full(gid.shape + (3,), 70, np.uint8)
    m[Z['EDIT'][zs, xs]] = (40, 140, 40); m[Z['LOCK'][zs, xs] & ~Z['EDIT'][zs, xs]] = (150, 40, 40)
    sn = (cov == NI['snow']) | np.isin(gid, [NI.get('snow_block', -1), NI.get('powder_snow', -1)]); m[sn] = (235, 235, 245)
    m[np.isin(gid, [NI.get('ice', -1), NI.get('packed_ice', -1)])] = (160, 200, 250)
    m[Z['ADDSNOW'][zs, xs]] = (255, 255, 120); m[fl > g] = (40, 70, 200)
    bf = np.repeat(np.repeat(Z['BIOFIX'][(z-R-Z0)//4:(z+R-Z0)//4, (x-R-X0)//4:(x+R-X0)//4], 4, 0), 4, 1); m[bf & ((np.add.outer(np.arange(2*R), np.arange(2*R)) % 6) == 0)] = (200, 0, 255)
    ims = [Image.fromarray(a).resize((360, 360), Image.Resampling.NEAREST) for a in (cur, fin, m)]
    for im, t in zip(ims, ('지금', '설계', '눈흰·새눈층노랑·편집초록·잠금빨강')): label(im, f'{t} ({x},{z})', sz=13)
    row = Image.new('RGB', (360*3+12, 360), (255, 255, 255))
    for k, im in enumerate(ims): row.paste(im, (k*366, 0))
    rows.append(row)
out = Image.new('RGB', (rows[0].width, 366*len(rows)), (255, 255, 255))
for k, r in enumerate(rows): out.paste(r, (0, k*366))
out.save(PV/'05-0B4_진단확대.png'); print('ok')
