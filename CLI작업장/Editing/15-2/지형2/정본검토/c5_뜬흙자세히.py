"""15-2 엘프 고리 정본 검토 5 (읽기만): 새로 뜬 지면 맨 위 칸·공중 잎 칸의 둘레 단면, 지면까지 높이."""
import sys, json
from pathlib import Path
import numpy as np
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
HERE = Path(__file__).parent; BK = WS/'백업/15-2/엘프고리_전/region'
C2 = json.load(open(HERE/'c2_결과.json', encoding='utf8'))
nmset = lambda: io.REG.names
def col(V, X0, Z0, x, z, y0, y1): return [nmset()[q][:7] for q in V[y0+64:y1+64, z-Z0, x-X0]]
print('== 뜬 지면 맨 위(새) 단면 x 1236..1246, z 2783')
Va, (X0, Z0) = L.read_box(1230, 2775, 1250, 2792, base=BK); Vb, _ = L.read_box(1230, 2775, 1250, 2792)
for tag, V in (('전', Va), ('후', Vb)):
    print(tag)
    for y in range(146, 130, -1):
        print(y, ' '.join(io.REG.names[V[y+64, 2783-Z0, x-X0]][:6].ljust(6) for x in range(1234, 1248)))
print('== 공중 잎 무리: 밑 지면까지')
for e in C2['예']['airb']:
    x, y, z = e['x'], e['y'], e['z']
    V, (X0, Z0) = L.read_box(x, z, x, z); c = V[:, z-Z0, x-X0]; nm = io.REG.names
    sol = [i-64 for i in range(384) if nm[c[i]] not in ('air', 'cave_air') and not nm[c[i]].endswith('_leaves')]
    below = max([s for s in sol if s < y], default=None)
    print(e['x'], e['y'], e['z'], '칸', e['칸'], '밑 고체 Y', below, nm[c[below+64]] if below is not None else '', '뜬 높이', y-below if below is not None else None)
print('== 묻힌 원목 위 풀')
for e in C2['예']['ftop'][4:]:
    x, z, y = e['x'], e['z'], e['y']
    V, (X0, Z0) = L.read_box(x-2, z-2, x+2, z+2)
    print(x, y, z, '열', col(V, X0, Z0, x, z, y-6, y+2), '옆 같은높이', [io.REG.names[V[y+63, z-Z0+a, x-X0+b]] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))])
