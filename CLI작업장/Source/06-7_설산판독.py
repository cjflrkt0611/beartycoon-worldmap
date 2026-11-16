"""06-7 03-1 설산 A·B 판독(읽기만): 지면 높이·윗면 블록·눈층·바이옴 쪽 정보·잠금·탐험 요소 → Editing/06-7_설산_{전|후}.npz, Preview/06-7_판독_설산.png
창 X4560–4900 Z860–1330 (A (4715,196,982) · B (4723,201,1212) 포함). 전 = 백업/06-7, 후 = 작업장 월드.
실행: python -I Source/06-7_설산판독.py 전|후"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b41_lib import *
from b41_vol import load_box, clear_cache
ED = WS/'Editing'; QA = WS/'QA'; PV = WS/'Preview'
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
which = sys.argv[1]
X0, Z0, X1, Z1, Y0, Y1 = 4560, 860, 4900, 1330, 90, 262
V = load_box(X0, Z0, X1, Z1, Y0, Y1, src=WS/'백업/06-7' if which == '전' else REGION, fallback=REGION)
P = props()
nm = np.array(REG.names, dtype=object)
terr = P['solid'][V] & ~P['plant'][V] & ~P['art'][V]
g = np.where(terr.any(0), V.shape[0]-1-np.argmax(terr[::-1], 0)+Y0, Y0-1).astype(np.int16)
zi, xi = np.mgrid[0:Z1-Z0, 0:X1-X0]
gid = V[np.clip(g-Y0, 0, None), zi, xi]
cov = V[np.clip(g-Y0+1, 0, V.shape[0]-1), zi, xi]
anyart = P['art'][V].any(0)
road = (nm[gid] == 'dirt_path') | (nm[V].reshape(V.shape) == 'dirt_path').any(0) if False else (nm[gid] == 'dirt_path')
logm = P['log'][V].any(0); leaf = P['leaf'][V].any(0)
ice = np.isin(nm[V], ['ice', 'packed_ice', 'blue_ice']).any(0)
water = P['water'][V].any(0)
np.savez_compressed(ED/f'06-7_설산_{which}.npz', 창=np.array([X0, Z0, X1, Z1, Y0, Y1]), g=g, gid=gid, cov=cov, art=anyart, road=road, log=logm, leaf=leaf, ice=ice, water=water)
(ED/f'06-7_설산_{which}_이름.json').write_text(json.dumps(dict(블록=list(REG.names)), ensure_ascii=False), encoding='utf8')
np.save(ED/f'06-7_설산_{which}_V.npy', V)
print('ok', g.min(), g.max(), {n: int(c) for n, c in zip(*np.unique(nm[gid], return_counts=True)) if c > 200})
