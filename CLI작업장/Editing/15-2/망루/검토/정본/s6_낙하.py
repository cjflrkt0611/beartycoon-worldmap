"""4층(Y164)에서 무너진 쪽으로 떨어질 때 닿는 바닥 높이(읽기만). python -I -X utf8 s6_낙하.py"""
import sys
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/15-2/검토2/5판'))
import h_read as H
X0, Z0 = 1956, 2166
A = H.read_crop(X0, Z0, 1968, 2178, 130, 166); K = H.keys()
def solid(s):
    n = s.split('[')[0].replace('minecraft:', ''); return not (n.endswith('air') or n in ('ladder', 'lantern'))
print('탑 안 칸마다 Y164 아래 첫 단단 칸 높이(=떨어져 서는 높이-1). 행 z, 열 x', X0, '→')
cnt = {}
for z in range(2167, 2178):
    row = []
    for x in range(1957, 1968):
        col = [y for y in range(163, 130, -1) if solid(K[A[y-130, z-Z0, x-X0]])]
        f = col[0] if col else None; row.append(f'{f:4d}' if f else '   -'); cnt[f] = cnt.get(f, 0)+1
    print(z, ''.join(row))
print({k: v for k, v in sorted(cnt.items(), key=lambda t: (t[0] is None, t[0]))})
