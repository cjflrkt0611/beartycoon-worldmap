r"""시험 서버 세계(꺼진 뒤)에서 던전 칸과 y-108 기준 복사본을 블록 하나씩 비교. python -I -X utf8 차이4.py [y...]"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; WS = HERE.parents[3]; sys.path.insert(0, str(WS / 'Source'))
import b31_io as io, b94_lib as L
R = HERE / '서버/world/dimensions/minecraft/overworld/region'
V, (X0, Z0) = L.read_box(1782, 4354, 1859, 4427, base=R); K = [str(k) for k in io.REG.keys]
ys = [int(a) for a in sys.argv[1:]] or range(44, 89)
for y in ys:
    for z in range(4354, 4428):
        for x in range(1782, 1860):
            a, b = K[V[y + 64, z - Z0, x - X0]], K[V[y - 108 + 64, z - Z0, x - X0]]
            if a != b: print((x, y, z), '지금', a, '| 기준', b)
