"""07-0A 읽기만: 한 열(x,z)의 블록을 위→아래로 나열(구간 압축)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from b70_save import short
WS = Path(__file__).resolve().parents[1]
name, tag = sys.argv[1], sys.argv[2]
d = np.load(WS/f'Editing/07-0A_{name}_{tag}_vol.npz'); vol = d['vol']; keys = list(d['keys']); X0, Y0, Z0 = int(d['X0']), int(d['Y0']), int(d['Z0'])
for xz in sys.argv[3:]:
    x, z = map(int, xz.split(','))
    col = vol[:, z-Z0, x-X0]; out = []; prev = None; start = None
    for y in range(len(col)-1, -1, -1):
        n = short(keys[col[y]])
        if n != prev:
            if prev is not None and prev != 'air' or (prev == 'air' and start != len(col)-1+Y0): out.append(f'{prev}:{start}-{y+1+Y0}' if start != y+1+Y0 else f'{prev}:{start}')
            prev = n; start = y+Y0
    out.append(f'{prev}:{start}-{Y0}')
    print(f'({x},{z})', ' | '.join(out[:40]))
