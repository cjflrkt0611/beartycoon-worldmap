import sys, os
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import entrycheck as E
k = sys.argv[1]; x0, x1, y0, y1, z0, z1 = map(int, sys.argv[2:8])
B = load(k)
C = Counter()
for (x, y, z), s in B.items():
    if x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1:
        C[E.nm(s) + ('(통과)' if E.passable(s) else '')] += 1
print(k, C.most_common(30))
print('건물 전체 유리', Counter(E.nm(s) for s in B.values() if 'glass' in s or 'bars' in s))
