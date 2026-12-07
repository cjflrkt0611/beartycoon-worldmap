"""길디버그 <자리> <축 x|z> <고정값> <시작> <끝> : 줄 따라 설칸·닿은칸 y 와 블록"""
import sys, numpy as np
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
tag, ax, fix, a0, a1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
y0 = int(sys.argv[6]) if len(sys.argv) > 6 else None; y1 = int(sys.argv[7]) if len(sys.argv) > 7 else None
D = np.load(Path(__file__).parent/f'{tag}.npz'); st, seen, ylo, X0, Z0 = D['st'], D['seen'], int(D['ylo']), int(D['X0']), int(D['Z0'])
for t in range(a0, a1 + 1):
    x, z = (t, fix) if ax == 'x' else (fix, t)
    i, j = z - Z0, x - X0
    s = [int(y + ylo - 64) for y in np.nonzero(st[:, i, j])[0]]; r = [int(y + ylo - 64) for y in np.nonzero(seen[:, i, j])[0]]
    if y0 is not None:
        V, (vx, vz) = L.read_box(x, z, x, z)
        col = ' '.join(f"{y}:{io.REG.keys[V[y + 64, z - vz, x - vx]].split(':')[-1].split('[')[0][:14]}" for y in range(y1, y0 - 1, -1))
    else: col = ''
    print(x, z, '설', s[-6:], '닿', r[-6:], col)
