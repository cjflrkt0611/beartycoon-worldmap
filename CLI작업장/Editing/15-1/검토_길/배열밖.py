"""R4 노선 중 길칸 배열(z1500) 밖 구간의 실제 윗블록(읽기만)."""
import sys, json, collections
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import b94_lib as L, b31_io as io
J = json.load(open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\15-0\길노선.json', encoding='utf8'))
r = next(r for r in J['노선'] if r['이름'].startswith('화산 아랫마을 남쪽'))
pts = [p for p in r['점'] if p[1] < 1504]
xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
V, (vx, vz) = L.read_box(min(xs)-4, min(zs)-4, max(xs)+4, max(zs)+4); N = io.REG.names
OPEN = ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'leaf_litter', 'dandelion', 'poppy', 'wildflowers', 'snow')
cnt = collections.Counter(); rows = []
for (x, z) in pts:
    tops = []
    for dx in range(-2, 3):
        col = V[:, z-vz, x+dx-vx]
        y = max(i for i in range(384) if N[col[i]] not in OPEN and not N[col[i]].endswith('_leaves'))
        tops.append(N[col[y]]); cnt[N[col[y]]] += 1
    rows.append((x, z, y-64, tops[2]))
print('구간 점', len(pts), pts[0], pts[-1]); print(cnt.most_common(10)); print(rows[::6])
