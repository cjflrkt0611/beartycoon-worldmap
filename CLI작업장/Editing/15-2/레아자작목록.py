"""15-2 레아루카리아 상자(b000) 안 자작 나무 → 참나무(같은 모양, 잎·줄기 종류만). 읽기만 → Editing/15-2/고침_레아자작.json
자작 원목·껍질·잎만 바꾼다(판자·계단 등 건축 재료는 그대로). 속성(axis, persistent, distance, waterlogged)은 유지."""
import sys, json, collections
from pathlib import Path
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import numpy as np, b94_lib as L, b31_io as io
MAP = {'birch_log': 'oak_log', 'birch_wood': 'oak_wood', 'stripped_birch_log': 'stripped_oak_log', 'stripped_birch_wood': 'stripped_oak_wood', 'birch_leaves': 'oak_leaves'}
V, (X0, Z0) = L.read_box(1549, 4524, 1868, 4914); keys = io.REG.keys
ids = [i for i, k in enumerate(keys) if k.split('[')[0].split(':')[1] in MAP]
cells = []; c = collections.Counter()
for (a, b, d) in np.argwhere(np.isin(V, ids)):
    k = keys[V[a, b, d]]; base = k.split('[')[0].split(':')[1]; new = 'minecraft:'+MAP[base]+(k[k.index('['):] if '[' in k else '')
    x, z = int(X0+d), int(Z0+b)
    if not (1549 <= x <= 1868 and 4524 <= z <= 4914): continue
    cells.append(dict(x=x, y=int(a-64), z=z, 전=k, 후=new, 왜='레아 자작 → 참나무')); c[base] += 1
json.dump({'칸': cells}, open(WS/'Editing/15-2/고침_레아자작.json', 'w', encoding='utf8'), ensure_ascii=False)
print(len(cells), dict(c))
# 상자 밖 맵 전체 자작 잎이 있는지는 15-1 나무시안 표본(1/4 청크)에서 레아 상자 안뿐이었다.
