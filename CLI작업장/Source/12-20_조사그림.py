# -*- coding: utf-8 -*-
"""12-20 조사 그림(읽기만): 지정 상자를 Y 층마다 위에서 자른 평면(바위/공기/물/기포/사다리·덩굴/서는 자리/경로).
사용: 12-20_조사그림.py C1 x0 z0 x1 z1 y1,y2,... 이름"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import importlib.util
sp = importlib.util.spec_from_file_location('w', str(Path(__file__).resolve().parent/'12-20_걷기.py')); W = importlib.util.module_from_spec(sp); sp.loader.exec_module(W)
ED = W.ED; OUT = ED.parent.parent/'Preview'/'12-20'; OUT.mkdir(parents=True, exist_ok=True)
FN = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s)
name = sys.argv[1]; bx = [int(v) for v in sys.argv[2:6]]; ys = [int(v) for v in sys.argv[6].split(',')]; tag = sys.argv[7]
Z = np.load(ED/f'판독_{name}.npz'); V = Z['V']; keys = [str(k) for k in Z['keys']]; x0, z0, x1, z1, y0, y1 = [int(v) for v in Z['box']]
T = W.tables(keys); B = np.array(T['b'])
NC = T['nocol'][V]
path = json.load(open(ED/f'{name}_경로칸_M1J.json', encoding='utf8'))
S = 5
tiles = []
for y in ys:
    a = V[y-y0, bx[1]-z0:bx[3]-z0, bx[0]-x0:bx[2]-x0]
    nc = NC[y-y0, bx[1]-z0:bx[3]-z0, bx[0]-x0:bx[2]-x0]
    below = ~NC[y-1-y0, bx[1]-z0:bx[3]-z0, bx[0]-x0:bx[2]-x0]
    b = B[a]
    img = np.zeros(a.shape+(3,), np.uint8); img[:] = (95, 95, 95)
    img[nc] = (25, 25, 30)
    img[nc & below] = (150, 120, 80)       # 이 높이에 설 수 있는 바닥
    img[np.isin(b, ['water'])] = (40, 80, 210)
    img[np.isin(b, ['bubble_column'])] = (80, 220, 240)
    img[T['climb'][a]] = (60, 200, 60)
    img[np.isin(b, ['ladder'])] = (230, 170, 40)
    im = Image.fromarray(img).resize((img.shape[1]*S, img.shape[0]*S), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for q in path:
        if abs(q['y']-y) <= 1.5 and bx[0] <= q['x'] < bx[2] and bx[1] <= q['z'] < bx[3]:
            px, pz = (q['x']-bx[0])*S+S//2, (q['z']-bx[1])*S+S//2
            d.ellipse([px-2, pz-2, px+2, pz+2], fill=(255, 40, 40))
    for gx in range((bx[0]//10+1)*10, bx[2], 10):
        d.line([((gx-bx[0])*S, 0), ((gx-bx[0])*S, 6)], fill=(255, 255, 255)); d.text(((gx-bx[0])*S+1, 6), str(gx), fill=(255, 255, 255), font=FN(10)) if gx % 20 == 0 else None
    for gz in range((bx[1]//10+1)*10, bx[3], 10):
        d.line([(0, (gz-bx[1])*S), (6, (gz-bx[1])*S)], fill=(255, 255, 255)); d.text((7, (gz-bx[1])*S-6), str(gz), fill=(255, 255, 255), font=FN(10)) if gz % 20 == 0 else None
    d.text((8, im.height-22), f'Y{y}', fill=(255, 255, 0), font=FN(16))
    tiles.append(im)
cols = 3; w, h = tiles[0].size
sheet = Image.new('RGB', (cols*w+(cols-1)*6, ((len(tiles)+cols-1)//cols)*(h+6)+30), 'white')
for i, t in enumerate(tiles): sheet.paste(t, ((i % cols)*(w+6), 30+(i//cols)*(h+6)))
ImageDraw.Draw(sheet).text((6, 4), f'{name} 층 평면 X{bx[0]}–{bx[2]} Z{bx[1]}–{bx[3]} (회색 바위·검정 빈 곳·갈색 그 높이 설 바닥·파랑 물·하늘색 기포·초록 덩굴·노랑 사다리·빨강 경로) — 북쪽이 위', fill=(0, 0, 0), font=FN(16))
sheet.save(OUT/f'조사_{tag}.png')
print(OUT/f'조사_{tag}.png')
