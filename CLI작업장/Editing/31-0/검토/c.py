"""울타리 자리(925-933, 2774-2782) 둘레 블록이 솎기 전/지금 무엇인지"""
import sys, collections
sys.path.insert(0, '../../26-0')
from 공통 import *
for nm, D in (('솎기 전', Path('../솎기전')), ('백업', WS/'백업/15-1/31-0_뜬것_전/region'), ('지금', Path(L.AR))):
    for b in ((925, 934, 2774, 2783, -10, 0), (1163, 1172, 2756, 2768, -8, 2), (769, 778, 2868, 2877, -7, 0)):
        V = C.load_box(D, *b); print(nm, b, collections.Counter(io.REG.names[i] for i in V.ravel()).most_common(9))
