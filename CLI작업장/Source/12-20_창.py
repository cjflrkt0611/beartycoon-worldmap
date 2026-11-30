# -*- coding: utf-8 -*-
"""12-20 바깥 절벽으로 뚫린 구멍(입구·채광창) 찾기(읽기만): 덮인 동굴 공기 칸이 바깥 저지 열(하늘 트인 칸)의 공기와 옆으로 맞닿은 곳을 묶는다.
사용: 12-20_창.py C1"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import importlib.util
sp = importlib.util.spec_from_file_location('w', str(Path(__file__).resolve().parent/'12-20_걷기.py')); W = importlib.util.module_from_spec(sp); sp.loader.exec_module(W)
ED = W.ED
AR = {'C1': (3900, 1600), 'C2': (5000, 1900)}
name = sys.argv[1]
Z = np.load(ED/f'판독_{name}.npz'); V = Z['V']; keys = [str(k) for k in Z['keys']]; x0, z0, x1, z1, y0, y1 = [int(v) for v in Z['box']]
T = W.tables(keys); NC = T['nocol'][V]; op = ~NC
NY = V.shape[0]
topop = np.where(op.any(0), NY-1-np.argmax(op[::-1], 0), -1)
sky = np.arange(NY)[:, None, None] > topop[None]
low = np.load(ED/f'바깥_{name}_닿음.npy'); ax, az = AR[name]
lowc = low[z0-az:z1-az, x0-ax:x1-ax]
ext = NC & sky & lowc[None]
inner = NC & ~sky
hit = np.zeros_like(NC)
for ax_, sh in ((1, 1), (1, -1), (2, 1), (2, -1)):
    hit |= inner & np.roll(ext, sh, axis=ax_)
lab, n = nd.label(nd.binary_dilation(hit, iterations=2) & inner)
res = []
for i, s in enumerate(nd.find_objects(lab)):
    m = (lab[s] == i+1) & hit[s]; k = int(m.sum())
    if k < 4: continue
    yy, zz, xx = np.nonzero(m)
    res.append(dict(칸=k, 가운데=[int(xx.mean())+s[2].start+x0, int(yy.mean())+s[0].start+y0, int(zz.mean())+s[1].start+z0],
                    Y=[int(yy.min())+s[0].start+y0, int(yy.max())+s[0].start+y0], 폭X=int(xx.max()-xx.min()+1), 폭Z=int(zz.max()-zz.min()+1)))
res.sort(key=lambda d: d['Y'][0])
json.dump(res, open(ED/f'{name}_구멍.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for r in res: print(json.dumps(r, ensure_ascii=False))
