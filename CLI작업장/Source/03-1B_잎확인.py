"""짝 없는 잎 위치 확인(읽기 전용): 백업과 지금 블록, 보존 마스크 여부. 실행: python -I Source/03-1B_잎확인.py"""
import sys
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import numpy as np
from b31_io import *
pm = np.load(WS/'Editing/03-1A_보존마스크3.npz'); pres = pm['preserve']; names = list(pm['names'])
h6 = np.load(WS/'Editing/03-1A_설계높이_6차.npy'); g0 = np.load(WS/'Editing/03-1A_현황.npz')['ground']
REGION = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
for x, zc in ((4874, 1182), (4875, 1151)):
    rn = f'r.{x//512}.{zc//512}.mca'; i = 32*((zc//16) % 32)+(x//16) % 32
    va = chunk_volume(parse(payload((REGION/rn).read_bytes(), i))[1]); vb = chunk_volume(parse(payload((WS/'백업/03-1'/rn).read_bytes(), i))[1])
    print((x, zc), '보존', bool(pres[zc, x]), [n for k, n in enumerate(names) if pm[f'm{k}'][zc, x]], '설계변경', bool(h6[zc, x] != g0[zc, x]))
    for y in range(74, 90):
        a = REG.keys[va[y+64, zc % 16, x % 16]]; b = REG.keys[vb[y+64, zc % 16, x % 16]]
        if 'air' not in a or 'air' not in b: print('  y', y, '전', b.split(':')[1][:40], '후', a.split(':')[1][:40])
