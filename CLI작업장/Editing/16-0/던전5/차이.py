r"""시험 서버 세계에서 던전 상자(Y45–89)와 Y-105 아래 복사본을 비교(읽기만). python -I -X utf8 차이.py"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / 'Source'))
import b94_lib as L, b31_io as io
R = HERE / '서버/world/dimensions/minecraft/overworld/region'
if not R.exists(): R = HERE / '서버/world/region'
V, (X0, Z0) = L.read_box(2885, 1295, 2929, 1341, base=R); K = [str(k) for k in io.REG.keys]
n = 0
for y in range(45, 90):
    for z in range(1295, 1342):
        for x in range(2885, 2930):
            a, b = V[y + 64, z - Z0, x - X0], V[y - 105 + 64, z - Z0, x - X0]
            if a != b:
                n += 1
                if n <= 40: print((x, y, z), K[a].replace('minecraft:', ''), '| 기준', K[b].replace('minecraft:', ''))
print('다른 칸', n)
