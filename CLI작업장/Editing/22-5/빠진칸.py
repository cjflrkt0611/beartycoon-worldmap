"""22-5 작은 손질: 설치 기록 건물의 설계 칸 중 세계와 다른 칸 목록(읽기만). python -I -X utf8 빠진칸.py <기록번호...>"""
import sys, json, collections
from pathlib import Path
HERE = Path(__file__).parent; WS = HERE.parents[1]
sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/22-0'))
import b94_lib as L, b31_io as io
import 건물대조 as G
E = G.log_entries(); keys = io.REG.keys; out = {}
for i in map(int, sys.argv[1:]):
    d = E[i]; b = d['box']; x1, x2, z1, z2, y1 = min(b['x1'], b['x2']), max(b['x1'], b['x2']), min(b['z1'], b['z2']), max(b['z1'], b['z2']), b['y1']
    item = sorted(G.BYLABEL[d['label']], key=lambda p: p['n'] != d.get('n'))[0]; S = G.load_struct(item); W, Lz = item['W'], item['L']
    V, (ox, oz) = L.read_box(x1 - 2, z1 - 2, x2 + 2, z2 + 2)
    sol = [(c, s) for c, s in S.items() if not s.endswith(':air') and 'structure_void' not in s]; best = None
    for k in range(4):
        if ((W, Lz) if k % 2 == 0 else (Lz, W)) != (x2 - x1 + 1, z2 - z1 + 1): continue
        for dy in (0, -1, 1, item.get('bot', 0), -item.get('bot', 0)):
            same = sum(keys[V[y1 + y + dy + 64, z1 + z - oz, x1 + x - ox]].split('[')[0] == s.split('[')[0] for c, s in sol for (x, y, z) in [G.rot(c, k, W, Lz)])
            if best is None or same > best[0]: best = (same, k, dy)
    _, k, dy = best; diff = []
    for c, s in sol:
        x, y, z = G.rot(c, k, W, Lz); wx, wy, wz = x1 + x, y1 + y + dy, z1 + z
        w = keys[V[wy + 64, wz - oz, wx - ox]]
        if w.split('[')[0] != s.split('[')[0]:
            diff.append(dict(x=wx, y=wy, z=wz, 지금=w, 설계=s, 돌림=k))
    out[i] = dict(이름=d['label'], 돌림=k, 다른칸=diff)
    print(i, d['label'], len(diff), collections.Counter((e['설계'].split('[')[0].split(':')[-1], e['지금'].split('[')[0].split(':')[-1]) for e in diff).most_common(8))
json.dump(out, open(HERE/'빠진칸.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
