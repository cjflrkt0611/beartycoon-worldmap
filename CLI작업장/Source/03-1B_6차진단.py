"""6차 높이장 진단(읽기 전용). 실행: python -I Source/03-1B_6차진단.py X Z [r]"""
import sys
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'
z = np.load(ED/'03-1A_현황.npz'); g0 = z['ground'].astype(int); sea = z['sea']
pm = np.load(ED/'03-1A_보존마스크3.npz'); pres = pm['preserve']
h = np.load(ED/'03-1A_설계높이_6차.npy').astype(int)
AX = np.load(ED/'03-1A_설계6_보조.npz'); RAMP = AX['ramp']
b = h[1150:1500, 4850:5300]; print('basin Y<=100 %.3f' % ((b <= 100).mean()*100))
x, zc = int(sys.argv[1]), int(sys.argv[2]); r = int(sys.argv[3]) if len(sys.argv) > 3 else 6
for zz in range(zc-r, zc+r+1):
    row = []
    for xx in range(x-r, x+r+1):
        f = 'P' if pres[zz, xx] else ('R' if RAMP[zz, xx] else ('s' if sea[zz, xx] else ('*' if h[zz, xx] != g0[zz, xx] else ' ')))
        row.append(f'{h[zz, xx]:3d}{f}')
    print(zz, ' '.join(row))
