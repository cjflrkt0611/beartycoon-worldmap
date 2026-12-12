# 점검: c3_F 의 서는 높이 숫자표 + 걸어 닿는 칸 표시(*) — 인자 x0 x1 z0 z1 ylo
import sys, json
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; OLD = HERE.parent/'화산동굴'
sys.path.insert(0, str(OLD))
import w보정_검사 as Q
D = np.load(HERE/(sys.argv[6] if len(sys.argv) > 6 else 'c3_F.npz')); F = D['F']; X0, Z0, Y0 = [int(v) for v in D['origin']]
A = np.load(OLD/'w보정_판독.npz')['A']
K = json.load(open(HERE/'c2_표.json', encoding='utf8'))['keys']; C = Q.cls(K)
x0, x1, z0, z1, ylo = [int(a) for a in sys.argv[1:6]]
_, _, walkw = Q.traps(A, F, K)
sub = F[ylo-Y0:200-Y0, z0-Z0:z1-Z0, x0-X0:x1-X0]
st = np.zeros(sub.shape, bool); st[1:-2] = C['PASS'][sub[1:-2]] & C['PASS'][sub[2:-1]] & C['SUP'][sub[:-3]]
print('     '+''.join(f'{x%100:4d}' for x in range(x0, x1)))
for z in range(z1-z0):
    row = []
    for x in range(x1-x0):
        col = sub[:, z, x]
        lv = np.nonzero(C['LAVA'][col])[0]; s = np.nonzero(st[:, z, x])[0]
        if len(lv) and (not len(s) or lv[0] < s[0]): row.append('  ~~'); continue
        if not len(s): row.append('  ##'); continue
        y = s[0]+ylo
        nm = K[col[s[0]-1]].split('[')[0].split(':')[-1][:1]
        row.append(f"{'*' if (x+x0, y, z+z0) in walkw else ' '}{y%100:2d}{nm}")
    print(f'{z+z0:5d}'+''.join(row))
