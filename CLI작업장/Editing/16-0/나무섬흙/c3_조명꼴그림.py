"""16-0 나무섬흙 1: 도감 조명 나무 t289–t298 밤 그림(조명 꼴 판독용, 읽기만) + 고목 빛 줄기 하나 가까이. python -I -X utf8 c3_조명꼴그림.py"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); HERE = Path(__file__).parent; sys.path.insert(0, str(HERE))
import b31_io as io, vox
T = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\review\claude\나무분류\나무')
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 15)
tiles = []
for t in [f't{i}' for i in range(289, 299)]:
    d = np.load(T/f'{t}.npz'); pal = [str(p) for p in d['pal']]
    ids = []
    for p in pal:
        nm = p.split('[')[0]; pr = dict(kv.split('=') for kv in p[p.index('[')+1:-1].split(',')) if '[' in p else {}
        if nm.endswith('_wool'): nm = 'minecraft:air'; pr = {}
        ids.append(io.REG.get(nm, **pr))
    V = np.array(ids)[d['v']]
    P = vox.surface(V, (0, 0), y_lo=-64)
    gl = np.argwhere(np.array(io.REG.names)[V] == 'glowstone'); g = np.c_[gl[:, 2], gl[:, 0]-64, gl[:, 1]]
    ys = P[1]; cy = (ys.min()+ys.max())/2; cx, cz = V.shape[2]/2, V.shape[1]/2
    gy = g[:, 1].mean() if len(g) else cy
    # 발광석 쪽에서 봄
    gx, gz = (g[:, 0].mean(), g[:, 2].mean()) if len(g) else (cx, cz)
    a = np.arctan2(gz-cz, gx-cx); dist = max(V.shape[1], V.shape[2])*1.25
    cam = (cx+np.cos(a)*dist, gy+2, cz+np.sin(a)*dist); yaw = np.degrees(a)+180
    im = vox.render(P, cam, yaw, pitch=8, fov=60, W=330, H=330, night=True, glow=g, far=200)
    dd = ImageDraw.Draw(im); dd.text((5, 5), f'{t} 발광석 {len(g)}', fill='white', font=FB); tiles.append(im)
out = Image.new('RGB', (330*5, 330*2), 'black')
for i, im in enumerate(tiles): out.paste(im, ((i % 5)*330, (i//5)*330))
out.save(WS/'Preview/16-0/나무섬흙_도감조명나무_밤.png'); print('저장')
