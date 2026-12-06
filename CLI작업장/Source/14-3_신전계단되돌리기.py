"""14-3 검토 보정: 바람 걷기가 지운 바람 기둥 신전 서쪽 큰 계단(x4877–4881, z1777–1783, y241–245)을 걷기 전 백업에서 되돌림.
걷기 전 백업에서 *_stairs/*_slab 이었고 지금 다른 블록인 칸만 방향 속성까지 그대로 얹는다.
실행: python -I -X utf8 Source/14-3_신전계단되돌리기.py [plan|write] [base=리전폴더]"""
import sys, json, subprocess
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 and '=' not in sys.argv[1] else 'plan'
ARG = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
BASE = Path(ARG['base']) if 'base' in ARG else L.AR
BK = WS/'백업/14-3/정본_바람걷기전/region'
if MODE == 'write' and 'base' not in ARG and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower():
    sys.exit('게임(javaw)이 켜져 있어 쓰지 않음')
X0, X1, Z0, Z1, Y0, Y1 = 4870, 4888, 1770, 1790, 236, 250   # 지적 자리보다 조금 넓게 찾음
B, (bx, bz) = L.read_box(X0, Z0, X1, Z1, base=BK)
V, (vx, vz) = L.read_box(X0, Z0, X1, Z1, base=BASE); V0 = V.copy()
assert (bx, bz) == (vx, vz)
N = io.REG.names
out = []
for y in range(Y0, Y1 + 1):
    for z in range(Z0, Z1 + 1):
        for x in range(X0, X1 + 1):
            b = B[y + 64, z - vz, x - vx]; c = V[y + 64, z - vz, x - vx]
            if b != c and N[b].split('[')[0].endswith(('_stairs', '_slab')):
                out.append((x, y, z, N[b], N[c])); V[y + 64, z - vz, x - vx] = b
other = int(((B != V0) & ~np.isin(np.arange(len(N)), [])[B]).sum()) if False else None
print('되돌릴 칸', len(out)); print('예', out[:5])
print('범위', min(o[0] for o in out), max(o[0] for o in out), min(o[1] for o in out), max(o[1] for o in out), min(o[2] for o in out), max(o[2] for o in out))
from collections import Counter; print('지금 블록', Counter(o[4] for o in out))
if MODE == 'write' or 'base' in ARG:
    L.write_box(V, V0, (vx, vz), base=BASE, log=lambda *a: None)
    V2, _ = L.read_box(X0, Z0, X1, Z1, base=BASE)
    bad = sum(1 for (x, y, z, b, c) in out if N[V2[y + 64, z - vz, x - vx]] != b)
    print('다시 읽기 어긋남', bad)
    json.dump(dict(칸=len(out), 어긋남=bad, 예=out[:10]), open(WS/'QA/14-3/신전계단되돌리기.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
