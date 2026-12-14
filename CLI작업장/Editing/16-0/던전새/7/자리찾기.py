import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from 기반 import *
res = []
for zc in range(4400, 4426):
    for x0 in range(2950, 2966):
        bad = sum(G(x, zc - d) != G(x, zc + d) for x in range(x0, x0 + 6) for d in (1, 2, 3))
        bad2 = sum(G(x, zc - d) != G(x, zc + d) for x in range(x0 - 2, x0 + 9) for d in (1, 2, 3, 4))
        res.append((bad, bad2, zc, x0, [G(x, zc) for x in range(x0, x0 + 6)]))
res.sort(); [print(r) for r in res[:15]]
