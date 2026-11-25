"""09-4c: 두 건물 다른 칸의 까닭 보기(위 칸 블록·높이 분포). 실행: python -I -X utf8 diffwhy.py"""
import sys, json, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
QA = WS/'QA/09-4c'
d = json.load(open(QA/'두건물_대조.json', encoding='utf8'))
out = {}
for stem, e in d.items():
    bx = e['상자']
    V, (X0, Z0) = L.read_box(bx['x1'] - 2, bx['z1'] - 2, bx['x2'] + 2, bx['z2'] + 2)
    above = collections.Counter(); ys = collections.Counter(); inside = 0
    for x, y, z, want, got in e['블록다른좌표']:
        above[io.REG.names[int(V[y + 65, z - Z0, x - X0])]] += 1; ys[y] += 1
    out[stem] = dict(위칸=dict(above.most_common(12)), 높이=dict(sorted(ys.items())), 예=e['블록다른좌표'][:8])
    print(stem, out[stem])
json.dump(out, open(QA/'두건물_다른칸까닭.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
