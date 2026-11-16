"""06-5 동굴 조사 그림(읽기만): 정상 높이 음영 + 층별 동굴 공기 + 사다리/덩굴. Preview/06-5_조사_동굴{1,2}.png
실행: python -I Source/06-5_동굴조사그림.py 1|2"""
import sys, json
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import props, REG
from b65_img import shade, panel, grid_of
part = sys.argv[1]
J = json.loads((WS/f'QA/06-5_동굴{part}_조사.json').read_text(encoding='utf8'))
x0, z0, x1, z1, y0, y1 = J['상자']
from b41_lib import Box
V = Box('c', x0, z0, x1, z1, y0, y1, src=WS/'백업/06-5').V; top = np.load(WS/f'Editing/06-5_동굴{part}_top.npy')
P = props(); air = P['air'][V]; water = P['water'][V]; climb = P['climb'][V]
levels = {'1': [155, 170, 188, 200, 207, 212], '2': [140, 160, 175, 185, 194, 205, 215, 222]}[part]
marks = [(d['x'][0], d['z'][0], f"{'L' if 'ladder' in d['종류'] else 'V'}{d['y'][0]}-{d['y'][1]}", (255, 0, 0)) for d in J['오름기둥'] if d['칸'] >= 8]
pans = [panel(shade(top, 150, 235), f'동굴{part} 맨위 고체 높이(150–235)', 3, (x0, z0), marks, 20)]
for y in levels:
    iy = y-y0
    img = np.zeros(top.shape+(3,), np.uint8)
    img[~air[iy] & ~water[iy]] = (115, 107, 100)
    img[air[iy] & (top > y+1)] = (255, 240, 150)
    img[air[iy] & (top <= y+1)] = (180, 215, 255)
    img[water[iy]] = (50, 100, 230)
    img[climb[iy]] = (255, 0, 0)
    pans.append(panel(img, f'Y{y}: 바위/동굴 공기(노랑)/하늘 공기(하늘)/물/오름(빨강)', 3, (x0, z0), marks, 20))
grid_of(pans, 3).save(WS/f'Preview/06-5_조사_동굴{part}.png')
print('ok')
