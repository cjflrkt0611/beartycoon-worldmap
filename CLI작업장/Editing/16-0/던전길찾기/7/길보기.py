import sys, json, pathlib; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from 걷기7길 import Wd, S
ENT = (3051, 33, 4311); V = (3036, -5, 4332)
for tag, a, b in (('가는 길', ENT, V), ('돌아오는 길', V, ENT)):
    w = Wd(); p = w.path(a, b); print(tag, len(p))
    last = None
    for i, q in enumerate(p):
        if i % 6 == 0 or i == len(p) - 1 or (last and abs(q[1]-last[1]) > 1): print('  ', q, S(q[0], q[1]-1, q[2])[:25])
        last = q
