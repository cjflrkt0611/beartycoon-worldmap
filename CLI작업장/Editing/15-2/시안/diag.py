"""남은 턱 원인 보기"""
import json, collections
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); OUT = WS/'Editing/15-2/시안'
C = np.load(WS/'Editing/15-0/길/길칸.npz'); OX, OZ = [int(v) for v in C['origin']]; ROAD = C['ROAD']
D = np.load(OUT/'design_A.npz'); Q = json.load(open(OUT/'design_A_수치.json', encoding='utf8'))
S = np.load(OUT/'scan.npz'); HB = S['HB']; H2 = D['H2']
cnt = collections.Counter()
for e in Q['남은턱']:
    x, z = e['x'], e['z']; i, j = z-OZ, x-OX
    st = []
    for di, dj in ((0, 0), (0, 1), (1, 0), (0, -1), (-1, 0)):
        a, b = i+di, j+dj
        st.append(('R' if ROAD[a, b] else '')+('F' if D['FREE'][a, b] else '')+('L%d' % D['LOCKR'][a, b] if D['LOCK'][a, b] else '')+('Z' if D['ZONE'][a, b] else ''))
    why = 'free' if 'F' in st[0] else ('road' if 'R' in st[0] else ('lock' if 'L' in st[0] else ('zone밖' if 'Z' not in st[0] else 'zone')))
    cnt[why] += e['칸']
    print(x, e['y'], z, e['칸'], e['최대높이차'], st, int(H2[i, j]), [int(H2[i+di, j+dj]) for di, dj in ((0, 1), (1, 0), (0, -1), (-1, 0))])
print(cnt)
