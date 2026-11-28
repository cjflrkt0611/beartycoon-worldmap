import sys, os, pickle
HERE = os.path.dirname(os.path.abspath(__file__))
P7 = os.path.join(os.path.dirname(HERE), '12-7')
sys.path.insert(0, P7)
from lib7 import *
from kit2 import Build
for d in (os.path.join(P7, 'schem'), os.path.join(P7, 'schem_보정전'), os.path.join(HERE, 'schem')):
    p = os.path.join(d, 'bt_aka_h5_beacon.schem')
    if os.path.exists(p):
        print(d[-20:], Schem(p).get(0, 21, -11), os.path.getmtime(p), os.path.getsize(p))
B = Schem(os.path.join(HERE, 'schem', 'bt_vol_v11_stack.schem')).blocks()
b = Build('c', 1); b.b = B
fl = b.floating()
print('뜬 블록', [(p, B[p], [(q, B.get(q)) for q in ((p[0], p[1] - 1, p[2]), (p[0], p[1] + 1, p[2]))]) for p in fl])
