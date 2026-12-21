"""22-1 목록을 얹은 뒤 새 재 칸 중 밑이 빈 칸(뜬 블록)·옆으로도 안 붙은 칸 세기(읽기만)."""
import sys, json, collections
from pathlib import Path
WS = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(WS/'Source'))
import b94_lib as L, b31_io as io, scan151
lst = json.load(open(WS/'QA/22-1/재바꿈.json', encoding='utf8'))
want = {(e['x'], e['y'], e['z']): e['후'] for e in lst}
by = collections.defaultdict(list)
for p in want: by[(p[0] // 64, p[2] // 64)].append(p)
float_ = []; lone = []
for (bx, bz), ps in by.items():
    V, (ox, oz) = L.read_box(bx * 64 - 1, bz * 64 - 1, bx * 64 + 64, bz * 64 + 64); T = scan151.tables(); k = io.REG.keys
    def st(x, y, z):
        return want.get((x, y, z)) or k[V[y + 64, z - oz, x - ox]]
    def empty(s):
        n = s.split('[')[0].split(':')[-1]
        return n in ('air', 'cave_air', 'water', 'lava') or n.endswith(('_carpet', 'torch', 'snow')) or n in ('short_grass', 'fern', 'dead_bush')
    for (x, y, z) in ps:
        if empty(want[(x, y, z)]): continue
        if empty(st(x, y - 1, z)):
            float_.append((x, y, z))
            if all(empty(st(x + a, y + c, z + b)) for a, c, b in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0))):
                lone.append((x, y, z))
print('새 재 칸', sum(1 for v in want.values() if 'air' not in v), '밑이 빈 칸', len(float_), '사방도 빈 외톨이', len(lone))
print(float_[:20]); print(lone[:20])
json.dump(dict(밑빈칸=float_, 외톨이=lone), open(WS/'QA/22-1/받침검사.json', 'w', encoding='utf8'))
