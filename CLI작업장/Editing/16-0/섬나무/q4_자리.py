"""한 자리 둘레 설계 블록 보기(읽기만): q4_자리.py <섬> x y z [r]"""
import sys; sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\섬나무')
import n0, numpy as np, json
C = n0.C; io = n0.io
NM, x, y, z = sys.argv[1], *map(int, sys.argv[2:5]); R = int(sys.argv[5]) if len(sys.argv) > 5 else 2
V, X0, Z0, _, _ = n0.load(NM); Vn = n0.loadVn(NM); N = io.REG.names
for yy in range(y+3, y-5, -1):
    row = []
    for dz in range(-R, R+1):
        row.append(' '.join(f'{N[Vn[yy-C.YLO, z+dz-Z0, x+dx-X0]][:9]:9s}' + ('*' if Vn[yy-C.YLO, z+dz-Z0, x+dx-X0] != V[yy-C.YLO, z+dz-Z0, x+dx-X0] else ' ') for dx in range(-R, R+1)))
    print(yy, ' | '.join(row))
T = json.load(open(n0.HERE/f'나무_{NM}.json', encoding='utf8'))['나무']
print(sorted([(abs(t['x']-x)+abs(t['z']-z), t) for t in T], key=lambda a: a[0])[:3])
