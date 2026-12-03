"""14-0 심볼 시안을 중앙(3070,170,3219)에 놓은 눈높이 그림(읽기만, 메모리에서 t367을 빼고 시안을 얹음). 출력 Preview/14-0/심볼_자리_*.png"""
import sys, importlib.util, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
spec = importlib.util.spec_from_file_location('g', WS/'Source/09-2_그림.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
CX, CZ, GY = 3070, 3219, 169
base, X0, Z0 = g.load(g.AR, CX-200, CZ-200, 400, 400, y0=60, y1=320)
# t367 빼기(모형 칸)
T = np.load(WS/'Editing/14-0/t367_07.npz'); dx, dz = T['dx'].astype(int), T['dz'].astype(int); rx, rz = dz, -dx
ys = T['dy'].astype(int) + GY + 1 - 60
ok = T['p'] > 0
base[ys[ok], (rz + CZ - Z0)[ok], (rx + CX - X0)[ok]] = io.AIR
PL = np.array([n in ('short_grass', 'tall_grass', 'fern', 'bush', 'dandelion', 'poppy', 'oxeye_daisy', 'cornflower', 'azure_bluet', 'wildflowers', 'leaf_litter') or n.endswith('tulip') for n in io.REG.names])
def place(V, nm):
    D = np.load(WS/f'Editing/14-0/심볼_{nm}.npz'); A, keys, G0, R = D['V'], [str(k) for k in D['keys']], int(D['ground']), int(D['R'])
    ids = []
    for k in keys:
        n = k.split('[')[0]; p = dict(kv.split('=', 1) for kv in k[:-1].split('[', 1)[1].split(',')) if '[' in k else {}
        ids.append(io.REG.get(n, **p))
    ids = np.array(ids)
    y_, z_, x_ = np.nonzero(A > 0)
    V[y_ - G0 + GY + 1 - 60, z_ - R + CZ - Z0, x_ - R + CX - X0] = ids[A[y_, z_, x_]]
    # 기단 밑 땅 비움 없이: 기단 위 공간의 풀 지움
    return V
CAMS = [('스폰에서_서쪽(뒤돌아봄)', (3092.5, 172.6, 3219.5, 90, -6)), ('남쪽길에서', (3071.5, 172.6, 3262.5, 180, -8)), ('분수너머에서', (3165, 178, 3214, 90, -10))]
ft = ImageFont.truetype('malgun.ttf', 18)
TT = {'S1': '① 시작의 종탑', 'S2': '② 시작의 불꽃 제단', 'S3': '③ 길잡이 정자'}
for cn, (x, y, z, yw, pt) in CAMS:
    row = []
    for nm in ('S1', 'S2', 'S3'):
        V = base.copy(); place(V, nm); PL2 = np.array([n in ('short_grass', 'tall_grass', 'fern', 'bush', 'dandelion', 'poppy', 'oxeye_daisy', 'cornflower', 'azure_bluet', 'wildflowers', 'leaf_litter') or n.endswith('tulip') for n in io.REG.names]); V[PL2[V]] = io.AIR
        row.append(g.eye_img(V, X0, 60, Z0, (x, y, z), yw, pt, W=520, H=360, fov=75, far=200))
    cv = Image.new('RGB', (520*3+20, 400), (250, 250, 250)); d = ImageDraw.Draw(cv)
    for k, (nm, im) in enumerate(zip(('S1', 'S2', 'S3'), row)):
        cv.paste(im, (k*530, 36)); d.text((k*530+6, 6), f'{TT[nm]} — {cn}', fill=(0, 0, 0), font=ft)
    cv.save(WS/f'Preview/14-0/심볼_자리_{cn.split("(")[0]}.png'); print('그림', cn)
