"""여러곳.py <판이름> <이름|x|y|z|반폭|눈거리|눈높이|dx|dz> ... : 지금 정본을 자리마다 한 장(dx,dz = 눈 방향 -1/1)"""
import sys, os
H = os.path.dirname(os.path.abspath(__file__))
for q in ('26-0', '28-0'): sys.path.insert(0, os.path.join(H, '..', '..', q))
from 그림도구 import *
import importlib.util
s_ = importlib.util.spec_from_file_location('gt', os.path.join(H, '..', '..', '26-0', '공통.py')); C0 = importlib.util.module_from_spec(s_); s_.loader.exec_module(C0)
I = []
for a in sys.argv[2:]:
    nm, *v = a.split('|'); x, y, z, r, d, h, dx, dz = map(float, v); r = int(r); b = (int(x)-r, int(x)+r, int(z)-r, int(z)+r, max(int(y)-18, -64), int(y)+34)
    V = C0.C.load_box(Path(C0.L.AR), *b); S = Sc(V, (b[0], b[4], b[2]))
    I.append(pic(S, (x+d*.7*dx, y+h, z+d*.7*dz), (x, y, z), 70, size=(700, 420), title=f'{nm} ({int(x)},{int(y)},{int(z)})'))
C0.grid_im(I, 2).save(os.path.join(H, f'그림_{sys.argv[1]}.png'))
