# 서는 높이 숫자표(읽기만): 인자 x0 x1 z0 z1 — 칸마다 밑에서 첫 서는 높이 끝 두 자리, 용암 '~~', 폭포 'FF', 막힘 '##'
import sys, json
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; OLD = HERE.parent/'화산동굴'
sys.path.insert(0, str(OLD))
import w보정_검사 as Q
TD = np.load(OLD/'w보정_T.npz'); T = TD['T']; X0, Z0, Y0 = [int(v) for v in TD['origin']]
K = json.load(open(OLD/'w보정_T_표.json', encoding='utf8'))['keys']; C = Q.cls(K)
x0, x1, z0, z1 = [int(a) for a in sys.argv[1:5]]
ylo = int(sys.argv[5]) if len(sys.argv) > 5 else 125
sub = T[ylo-Y0:200-Y0, z0-Z0:z1-Z0, x0-X0:x1-X0]
st = np.zeros(sub.shape, bool); st[1:-2] = C['PASS'][sub[1:-2]] & C['PASS'][sub[2:-1]] & C['SUP'][sub[:-3]]
fallk = np.array(['level=8' in k for k in K])
print('     '+''.join(f'{x%100:3d}' for x in range(x0, x1)))
for z in range(z1-z0):
    row = []
    for x in range(x1-x0):
        col = sub[:, z, x]
        if fallk[col].sum() > 5: row.append(' FF'); continue
        lv = np.nonzero(C['LAVA'][col])[0]
        s = np.nonzero(st[:, z, x])[0]
        if len(lv) and (not len(s) or lv[0] < s[0]): row.append(' ~~'); continue
        row.append(f'{(s[0]+ylo)%100:3d}' if len(s) else ' ##')
    print(f'{z+z0:5d}'+''.join(row))
