"""06-5 쌍둥이산 단면(읽기만): 블록 단면 그림. 실행: python -I Source/06-5_쌍둥이단면.py [world]"""
import sys, json
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41_vol import load_box, clear_cache
from b65_img import panel, grid_of, patch_colors
import b41_render as BR
src = WS/'백업/06-5'
box = (1690, 3740, 1880, 3940, 55, 255)
V = load_box(*box, src=src)
patch_colors(); T = BR.tables()
x0, z0, x1, z1, y0, y1 = box
def sec(axis, k, title):
    sl = V[:, :, k-x0] if axis == 'x' else V[:, k-z0, :]
    c = T['col'][sl].copy(); kd = T['kind'][sl]
    c[kd == 0] = (235, 240, 250)
    img = c[::-1].astype(np.uint8)
    return panel(img, title, 3)
pans = [sec('x', 1792, '남북 단면 X=1792(협곡 축, 왼쪽=북 Z3740)'), sec('x', 1770, '남북 단면 X=1770(바닥 중심)'),
        sec('z', 3800, '동서 단면 Z=3800(북쪽 고리, 왼쪽=서 X1690)'), sec('z', 3852, '동서 단면 Z=3852(바닥 중심)'), sec('z', 3905, '동서 단면 Z=3905(남쪽 고리)')]
grid_of(pans, 1).save(WS/'Preview/06-5_조사_쌍둥이산_단면.png')
P = props(); nm = np.array(REG.names)
# 북쪽 입구 처마: X1780–1805, Z3790–3815 에서 아래가 비고 위가 바위인 열
for z in range(3788, 3816, 3):
    row = []
    for x in range(1776, 1808, 2):
        col = V[:, z-z0, x-x0]
        sol = P['solid'][col] & ~P['plant'][col]
        ys = np.nonzero(sol)[0]
        top = ys.max()+y0 if len(ys) else -1
        # 밑에서 첫 빈칸 위 첫 고체(처마 밑면)
        emp = ~sol
        row.append(f'{top}')
    print(z, ' '.join(row))
