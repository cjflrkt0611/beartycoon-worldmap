"""22-0 산장 독립검토 7: 점 이름 (읽기만)"""
import sys, json
from pathlib import Path
import numpy as np
WS = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
H = Path(__file__).parent
V, o = L.read_box(3680, 300, 3839, 447); K = io.REG.keys
exp = json.load(open(H/'_exp.json', encoding='utf8'))
for y in range(140, 146):
    print(y, [(z, K[V[y+64, z-o[1], 3798-o[0]]].replace('minecraft:', '')) for z in range(338, 343)])
print('log 3798,130,340 전후', exp.get('3798,130,340'), exp.get('3798,141,340'))
for x, zs in ((3774, range(388, 397)), (3712, range(399, 410))):
    for z in zs:
        col = [K[V[y+64, z-o[1], x-o[0]]].replace('minecraft:', '')[:14] for y in range(148, 162)]
        print(x, z, col)
