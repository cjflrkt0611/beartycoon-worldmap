"""06-7 조사(읽기만): 유성의 폭포 고원①·② 윗면 높이, 다리(인공 상판) 자리, 06-5 출구 계단, 흙길, 위성 부지.
→ QA/06-7_동굴조사.json, Preview/06-7_조사_고원{1,2}.png
실행: python -I Source/06-7_동굴조사.py"""
import sys, json, math
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41_vol import load_box
from b65_img import panel, grid_of, shade
QA = WS/'QA'; PV = WS/'Preview'; BK = WS/'백업/06-7'
OUT = {}
AREAS = {'1': (4280, 1800, 4780, 2080), '2': (5150, 1940, 5650, 2340)}
P = props()
nm = np.array(REG.names, dtype=object)
for part, (x0, z0, x1, z1) in AREAS.items():
    V = load_box(x0, z0, x1, z1, 150, 260, src=BK)
    P = props()
    terr = P['solid'][V] & ~P['plant'][V] & ~P['art'][V]
    g = np.where(terr.any(0), V.shape[0]-1-np.argmax(terr[::-1], 0)+150, 149)
    art = P['art'][V] & ~P['stairs'][V]          # 계단 블록은 06-5 계단 제외
    plank = np.isin(V, [i for i, n in enumerate(REG.names) if n in ('spruce_planks', 'spruce_slab', 'spruce_fence', 'dark_oak_planks', 'spruce_stairs')])
    br = plank.any(0)
    path = np.isin(V, [i for i, n in enumerate(REG.names) if n == 'dirt_path']).any(0)
    lab, n = nd.label(br, structure=np.ones((3, 3)))
    comps = []
    for i in range(1, n+1):
        zz, xx = np.nonzero(lab == i)
        if len(zz) < 30: continue
        ys = [int(np.nonzero(plank[:, z, x])[0].max())+150 for z, x in zip(zz[::7], xx[::7])]
        comps.append(dict(열=int(len(zz)), X=[int(xx.min()+x0), int(xx.max()+x0)], Z=[int(zz.min()+z0), int(zz.max()+z0)], 상판Y=[min(ys), max(ys)]))
    OUT[part] = dict(창=[x0, z0, x1, z1], 다리덩어리=comps, 흙길열=int(path.sum()))
    print(part, comps)
    im = shade(g, 150, 250)
    im[br] = (200, 120, 40); im[path] = (230, 230, 120)
    J = json.loads((QA/f'06-5_동굴{part}_설계.json').read_text(encoding='utf8'))
    for q in J['출구']['중심선']:
        xi, zi = int(q[0])-x0, int(q[1])-z0
        if 0 <= xi < x1-x0 and 0 <= zi < z1-z0: im[zi, xi] = (255, 0, 0)
    np.savez_compressed(WS/f'Editing/06-7_조사_고원{part}.npz', g=g, br=br, path=path)
    sc = 2 if part == '1' else 2
    marks = [(int(J['출구']['시작'][0]), int(J['출구']['시작'][2]), '계단시작', (255, 0, 0)), (int(J['출구']['끝'][0]), int(J['출구']['끝'][2]), '지금 출구', (255, 0, 0))]
    panel(im, f'고원{part} 윗면 높이(Y150–250), 주황=다리 상판, 노랑=흙길, 빨강=06-5 출구 계단', sc, ext=(x0, z0), marks=marks, grid=50).save(PV/f'06-7_조사_고원{part}.png')
(QA/'06-7_동굴조사.json').write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding='utf8')
