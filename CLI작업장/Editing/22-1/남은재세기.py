"""22-1 화산 건물 상자 안 콘크리트 가루·자갈 남은 칸 세기(읽기만)."""
import sys, json, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import numpy as np, b94_lib as L, b31_io as io
S = json.load(open(WS/'QA/22-1/재바꿈_요약.json', encoding='utf8'))
E = {}
sys.path.insert(0, str(WS/'Editing/22-0')); import 건물대조 as G
LOG = G.log_entries(); tot = collections.Counter(); where = []
for r in S:
    if '자리' not in r: continue
    b = LOG[r['기록']]['box']; x1, x2, z1, z2, y1, y2 = min(b['x1'], b['x2']), max(b['x1'], b['x2']), min(b['z1'], b['z2']), max(b['z1'], b['z2']), b['y1'], b['y2']
    V, (ox, oz) = L.read_box(x1, z1, x2, z2); k = io.REG.keys
    bad = np.array(['concrete_powder' in s or s.split('[')[0] == 'minecraft:gravel' for s in k])
    sub = V[y1 - 2 + 64:y2 + 65, z1 - oz:z2 - oz + 1, x1 - ox:x2 - ox + 1]
    for yy, zz, xx in np.argwhere(bad[sub]):
        p = (x1 + int(xx), y1 - 2 + int(yy), z1 + int(zz)); tot[r['이름']] += 1; where.append(p)
print('남은 가루·자갈', sum(tot.values()), dict(tot), where[:5])
