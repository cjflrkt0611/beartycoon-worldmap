# 고리 방 반지름 방향 단면 살핌(읽기만): 각도마다 r, 서는 높이, 천장 높이, 용암 여부
import sys, json
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; OLD = HERE.parent/'화산동굴'
sys.path.insert(0, str(OLD))
import w보정_검사 as Q
TD = np.load(OLD/'w보정_T.npz'); T = TD['T']; X0, Z0, Y0 = [int(v) for v in TD['origin']]
K = json.load(open(OLD/'w보정_T_표.json', encoding='utf8'))['keys']; C = Q.cls(K)
FEAT = np.load(OLD/'w설계.npz')['FEAT']
OX, OZ = 1070, 1102
angs = [float(a) for a in sys.argv[1:]] or [-125, 40, 60, 180, -60]
for a in angs:
    print('각도', a)
    for r in range(0, 75, 3):
        x = int(round(OX+r*np.cos(np.radians(a)))); z = int(round(OZ+r*np.sin(np.radians(a))))
        col = T[:, z-Z0, x-X0]
        # 아래에서 위로: Y120부터 첫 빈칸(공기/용암) 구간
        s = None; ys = []
        y = 120
        while y < 260:
            v = col[y-Y0]
            if (C['AIR'][v] or C['LAVA'][v]) and s is None: s = y
            if not (C['AIR'][v] or C['LAVA'][v]) and s is not None:
                ys.append((s, y-1, 'L' if C['LAVA'][col[s-Y0]] else 'A')); s = None
            y += 1
        print(f'  r{r:2d} ({x},{z}) F{FEAT[z-Z0, x-X0]} 빈구간', ys[:4])
