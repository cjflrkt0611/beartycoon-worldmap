"""16-0 나무섬흙 14: 사토리 선반의 기존 꽃잎 283칸이 모두 같은 모양(facing=north, flower_amount=3)이라 방향·꽃 수를 섞는다(자리는 그대로, 세계 쓰기 0).
python -I -X utf8 e3_꽃잎다듬기.py → 꽃잎다듬기_칸.json"""
import sys, json, collections
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); HERE = Path(__file__).parent
import b94_lib as L, b31_io as io
rng = np.random.default_rng(1616)
V, (X0, Z0) = L.read_box(1880, 3830, 1950, 3900)
P = L.lut(lambda i, n: n == 'pink_petals')[V]
out = []; c = collections.Counter()
for y, z, x in zip(*np.nonzero(P)):
    cur = io.REG.keys[V[y, z, x]]
    n = int(rng.choice([1, 2, 2, 3, 3, 4])); f = str(rng.choice(['north', 'east', 'south', 'west']))
    new = io.REG.keys[io.REG.get('minecraft:pink_petals', facing=f, flower_amount=str(n))]
    if new != cur: out.append(dict(x=int(x+X0), y=int(y-64), z=int(z+Z0), 전=cur, 후=new, 나무='기존 꽃잎 섞기')); c[(f, n)] += 1
print('기존 꽃잎', int(P.sum()), '바꿀 칸', len(out))
json.dump(dict(설명='사토리 선반 기존 꽃잎(모두 북쪽·3송이) → 방향·송이 수 섞기, 자리 그대로', 칸=out), open(HERE/'꽃잎다듬기_칸.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
