"""15-0 거인 뼈 5차 설치 전: 옛 뼈(1차) 자리를 설치 전 상태(백업 가운데들_전)로 되돌림.
범위: 새 뼈 판 + 둘레 24칸 상자. 지금≠백업인 열만, 15-0 새 길 칸(+2칸)은 뺌. 되돌리기 전 지금 상태를 백업/15-0/뼈5차_전/region 에.
실행: python -I -X utf8 Source/15-0_뼈5차되돌림.py [plan|write]"""
import sys, json, shutil, subprocess
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
x0, x1, z0, z1 = 2680 - 24, 2825 + 24, 1864 - 24, 2296 + 24
V, (X0, Z0) = L.read_box(x0, z0, x1, z1); V0 = V.copy()
B, _ = L.read_box(x0, z0, x1, z1, base=WS/'백업/15-0/가운데들_전/region')
d = np.load(WS/'Editing/15-0/길/길칸.npz'); ox, oz = d['origin']
RD = d['ROAD'][Z0 - oz:Z0 - oz + V.shape[1], X0 - ox:X0 - ox + V.shape[2]]
road = nd.binary_dilation(RD, iterations=2)
diff = (V != B).any(0) & ~road
V[:, diff] = B[:, diff]
nm = [n.split('[')[0].split(':')[-1] for n in io.REG.names]
bone = np.isin(V, [i for i, n in enumerate(nm) if n == 'bone_block']).sum()
regs = sorted({f'r.{(X0 + j) >> 9}.{(Z0 + i) >> 9}.mca' for i, j in zip(*np.nonzero(diff))})
st = dict(되돌린열=int(diff.sum()), 길이라뺀열=int(((V0 != B).any(0) & road).sum()), 되돌린뒤뼈블록=int(bone), 리전=regs)
print(json.dumps(st, ensure_ascii=False))
if MODE == 'write':
    BK = WS/'백업/15-0/뼈5차_전/region'; BK.mkdir(parents=True, exist_ok=True)
    for r in regs:
        if not (BK/r).exists(): shutil.copy2(L.AR/r, BK/r)
    L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
json.dump(st, open(WS/f'QA/15-0/뼈5차되돌림_{MODE}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
