"""15-2 엘프 고리 정본 검토 4 (읽기만): 새로 뜬 잎 무리 둘레를 전/후로 자세히 본다."""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
HERE = Path(__file__).parent; BK = WS/'백업/15-2/엘프고리_전/region'
D = np.load(WS/'Editing/15-2/지형2/엘프/설계.npz'); G, NEW, PROT = D['G'], D['NEW'], D['PROT']; BX0, BZ0 = [int(v) for v in D['origin']]
for (cx, cy, cz) in [(879, 157, 3158), (1134, 208, 3194), (1327, 89, 3063), (1219, 127, 2671)]:
    Va, (X0, Z0) = L.read_box(cx-12, cz-12, cx+12, cz+12, base=BK); Vb, _ = L.read_box(cx-12, cz-12, cx+12, cz+12)
    nm = io.REG.names; ks = io.REG.keys
    print('====', cx, cy, cz, '설계 G/NEW', G[cz-BZ0, cx-BX0], NEW[cz-BZ0, cx-BX0], 'PROT', PROT[cz-BZ0, cx-BX0])
    print('이 칸 키 전/후', ks[Va[cy+64, cz-Z0, cx-X0]], '|', ks[Vb[cy+64, cz-Z0, cx-X0]])
    # 둘레 12칸 안 원목 칸 수 전/후, 밑동(원목 밑이 땅) 위치 전/후
    for tag, V in (('전', Va), ('후', Vb)):
        lg = np.array([n.endswith(('_log', '_wood')) for n in nm])[V]; lf = np.array([n.endswith('_leaves') for n in nm])[V]
        nat = np.array([n not in ('air', 'cave_air') and not n.endswith(('_leaves', '_log', '_wood')) for n in nm])[V]
        base = lg[1:] & nat[:-1]; yy, zz, xx = np.nonzero(base)
        bs = sorted({(int(x+X0), int(y-63), int(z+Z0)) for y, z, x in zip(yy, zz, xx)}, key=lambda p: abs(p[0]-cx)+abs(p[2]-cz))[:6]
        print(tag, '원목', int(lg.sum()), '잎', int(lf.sum()), '밑동(가까운)', bs)
        sl = V[cy+64-3:cy+64+4, cz-Z0, cx-X0-4:cx-X0+5]
        for row in sl[::-1]: print('  ', ' '.join(nm[q][:6].ljust(6) for q in row))
