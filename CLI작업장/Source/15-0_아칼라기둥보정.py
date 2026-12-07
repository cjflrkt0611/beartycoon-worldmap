"""15-0 3번 보정(독립 검토 review/claude/15-0_아칼라기둥_검토.md): 물에 뜬 가문비 배 밑에 잘못 박힌 새 기둥 3개(7칸)를 백업 그대로(물)로 되돌림.
실행: python -I CLI작업장/Source/15-0_아칼라기둥보정.py [plan|write]"""
import sys, subprocess
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
MODE = sys.argv[1] if len(sys.argv) > 1 else 'plan'
if MODE == 'write' and 'javaw.exe' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower(): sys.exit('게임이 켜져 있음')
P = [(3652, 4463, (68,)), (3790, 4487, (74, 75, 76)), (3791, 4491, (74, 75, 76))]
n = 0
for x, z, ys in P:
    V, (X0, Z0) = L.read_box(x, z, x, z); V0 = V.copy()
    B, _ = L.read_box(x, z, x, z, base=WS/'백업/15-0/아칼라_전/region'); N = io.REG.names
    for y in ys:
        a = N[V[64 + y, z - Z0, x - X0]]; b = N[B[64 + y, z - Z0, x - X0]]
        assert 'mangrove_log' in a, (x, y, z, a)
        V[64 + y, z - Z0, x - X0] = B[64 + y, z - Z0, x - X0]; n += 1
        print(x, y, z, a, '→', b)
    if MODE == 'write': L.write_box(V, V0, (X0, Z0), log=lambda *a: None)
print('되돌린 칸', n, MODE)
