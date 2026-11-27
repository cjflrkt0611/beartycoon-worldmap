import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
from collections import Counter
W = World(BK); log = json.load(open(E / '기록_전.json', encoding='utf8'))
for i in (7, 16, 19, 17):
    e = log[i]; cm = place_cmds(e['n'], e['r'], e['gm'])
    P1, K1, _, _ = expected(e['n'], e['r'], e['gm'], e['x'], e['y'], e['z'], 1); P0, K0, _, _ = expected(e['n'], e['r'], e['gm'], e['x'], e['y'], e['z'], 0)
    Pg, Kg = P1[len(P0):], K1[len(P0):]; A = world_keys(W, Pg); d = base(A) != base(Kg)
    print(i, e['n'], e['label'], '지면 조각 칸', len(Kg), '세계와 다름', int(d.sum()), Counter((base(A[d]) + '→' + base(Kg[d])).tolist()).most_common(5), '| 지면 구성', Counter(base(Kg).tolist()).most_common(4))
