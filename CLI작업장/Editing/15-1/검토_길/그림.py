"""검토 그림(읽기만). 인자: 이름 x0 z0 w h 위스케일 [cx,cy,cz,yaw,pitch ...]
위: 길 전(백업)/지금 위에서 본 그림 + 길 테두리(빨강)·결함(자홍=노면·머리, 주황=새 턱, 하늘=새 잔디층, 노랑=높이차)
아래: 카메라마다 전/지금 눈높이 그림."""
import sys, json, importlib.util
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
sp = importlib.util.spec_from_file_location('g92', WS/'Source/09-2_그림.py'); G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
BK = WS/'백업/15-0/길_전/region'
name = sys.argv[1]; x0, z0, w, h, sc = [int(v) for v in sys.argv[2:7]]
cams = [tuple(float(v) for v in c.split(',')) for c in sys.argv[7:]]
C = np.load(WS/'Editing/15-0/길/길칸.npz'); OX, OZ = [int(v) for v in C['origin']]; ROAD = C['ROAD']
R = json.load(open(WS/'QA/15-1/검토_길.json', encoding='utf8'))
ft = ImageFont.truetype('malgun.ttf', 16)
tops = []
for base in (BK, G.AR):
    V, X0, Z0 = G.load(base, x0, z0, w, h, y0=-64, y1=320)
    im = G.top_img(V).convert('RGB'); a = np.asarray(im).copy()
    rd = np.zeros(V.shape[1:], bool)
    zi0, xi0 = Z0-OZ, X0-OX
    sub = ROAD[max(0, zi0):zi0+V.shape[1], max(0, xi0):xi0+V.shape[2]]
    rd[max(0, -zi0):max(0, -zi0)+sub.shape[0], max(0, -xi0):max(0, -xi0)+sub.shape[1]] = sub
    edge = rd & ~nd.binary_erosion(rd)
    a[edge] = (230, 30, 30)
    if base is not BK:
        for key, colr in (('새흙잔디층', (60, 200, 255)), ('손댄끝단차2이상', (255, 255, 0)), ('노면끊김', (255, 0, 255)), ('머리위막힘', (255, 0, 255)), ('높이차', (255, 255, 0))):
            for e in R['결함'][key]:
                i, j = e['z']-Z0, e['x']-X0
                if 0 <= i < a.shape[0] and 0 <= j < a.shape[1]: a[i, j] = colr
    tops.append((Image.fromarray(a).resize((a.shape[1]*sc, a.shape[0]*sc), Image.NEAREST), V, X0, Z0))
eyes = []
for (cx, cy, cz, yaw, pit) in cams:
    row = []
    for (_, V, X0, Z0) in tops:
        row.append(G.eye_img(V, X0, -64, Z0, (cx, cy, cz), yaw, pit, W=560, H=320, far=160))
    eyes.append(row)
Wd = tops[0][0].width*2+30; Ht = tops[0][0].height+40+sum(r[0].height+30 for r in eyes)
W = max(Wd, 560*2+30)
cv = Image.new('RGB', (W, Ht+10), (250, 250, 250)); d = ImageDraw.Draw(cv)
d.text((10, 8), f'{name}  창 x{X0}–{X0+w} z{Z0}–{Z0+h}  (왼쪽: 길 깔기 전 백업 / 오른쪽: 지금 정본)  빨강=길 테두리, 자홍=노면·머리 막힘, 노랑=높이차·끝 단차, 하늘=새 잔디층', fill=(0, 0, 0), font=ft)
cv.paste(tops[0][0], (10, 40)); cv.paste(tops[1][0], (tops[0][0].width+20, 40))
y = 40+tops[0][0].height+10
for (cam, row) in zip(cams, eyes):
    d.text((10, y), f'눈높이 카메라 x{cam[0]:.0f} y{cam[1]:.0f} z{cam[2]:.0f} 방향{cam[3]:.0f}° (왼쪽 전 / 오른쪽 지금)', fill=(0, 0, 0), font=ft)
    cv.paste(row[0], (10, y+22)); cv.paste(row[1], (row[0].width+20, y+22)); y += row[0].height+30
out = WS/f'Preview/15-1/검토_길_{name}.png'; cv.save(out); print(out)
