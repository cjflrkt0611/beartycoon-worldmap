"""상자 위에서 본 표: 맨 위 비공기(식물 제외) 블록 높이·이름 앞 4자, 전/후. python e_덤프.py x0 z0 x1 z1 [after|before]"""
import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\재검토')
from rlib import *
import scan151 as S
x0, z0, x1, z1 = map(int, sys.argv[1:5]); w = sys.argv[5] if len(sys.argv) > 5 else 'after'
V, (X0, Z0) = read_box(x0, z0, x1, z1, w); T = S.tables(); nm = io.REG.names
m = ~(T['air'][V] | T['plant'][V])
h = np.where(m.any(0), 383-np.argmax(m[::-1], 0), 0)
print('     ' + ''.join(f'{x:>9d}' for x in range(x0, x1+1)))
for z in range(z0, z1+1):
    r = f'{z:5d}'
    for x in range(x0, x1+1):
        zz, xx = z-Z0, x-X0; b = V[h[zz, xx], zz, xx]; n = nm[b]
        ab = nm[V[h[zz, xx]+1, zz, xx]]
        r += f' {h[zz, xx]-64:3d}{n.replace("mossy_", "m").replace("cobblestone", "cob").replace("stripped_", "s")[:4]:4s}{"+" if not T["air"][V[h[zz, xx]+1, zz, xx]] else " "}'
    print(r)
