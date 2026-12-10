"""15-2 엘프 가지 정본 검토 4 (읽기만): 뜬 땅 덩어리(1255,75,2586) 둘레 전/후 단면과 덩어리 비교."""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
HERE = Path(__file__).parent; BK = WS/'백업/15-2/엘프가지_전/region'
D = np.load(WS/'Editing/15-2/지형2/가지/설계.npz'); G, NEW, PROT = D['G'], D['NEW'], D['PROT']; BX0, BZ0 = [int(v) for v in D['origin']]
x0, z0, x1, z1 = 1240, 2575, 1270, 2598
Va, (X0, Z0) = L.read_box(x0, z0, x1, z1, base=BK); Vb, _ = L.read_box(x0, z0, x1, z1)
nm = io.REG.names
ab = lambda n: '.' if n in ('air', 'cave_air') else n[:2] if not n.endswith('_leaves') else 'Lf'
for z in (2585, 2586, 2587):
    print('== z', z, 'G', [int(G[z-BZ0, x-BX0]) for x in range(1248, 1262)], 'NEW', [int(NEW[z-BZ0, x-BX0]) for x in range(1248, 1262)], 'PROT', [int(PROT[z-BZ0, x-BX0]) for x in range(1248, 1262)])
    for tag, V in (('전', Va), ('후', Vb)):
        print(tag)
        for y in range(84, 66, -1):
            print(y, ' '.join(ab(nm[V[y+64, z-Z0, x-X0]]).ljust(2) for x in range(1248, 1262)))
