"""1 검사: 새 판 대조(다른 칸 목록)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
import cmpw
from collections import Counter
W = World(WD); log = json.load(open(E / '기록_전.json', encoding='utf8')); rep = {}
for i in [int(a) for a in sys.argv[1:]] or (7, 16, 4, 19):
    e = log[i]; res, P, K, A = cmpw.cmp(W, e['n'], e['r'], e['gm'], e['x'], e['y'], e['z'], 1, 20)
    noprop = np.array(['[' not in k for k in K]); dn = base(A) != base(K); ds = (A != K) & ~dn & ~noprop
    res['상태만다름'] = int(ds.sum()); res['상태다름_예'] = Counter((A[ds] + '→' + K[ds]).tolist()).most_common(30)
    res['이름다름_자리'] = [(*map(int, P[j]), A[j].split('[')[0][10:], K[j].split('[')[0][10:]) for j in np.nonzero(dn)[0][:40]]
    rep[f"{i}_{e['n']}"] = res
    print('####', i, e['n'], e['label'], '칸', res['칸'], '이름 다름', res['이름다름'], '상태만 다름', res['상태만다름'])
    for a in res['이름다름_자리']: print('   ', a)
    for a in res['상태다름_예']: print('   s', a[1], a[0][10:260])
json.dump(rep, open(Q / ('1_새판대조' + ('_' + '_'.join(sys.argv[1:]) if sys.argv[1:] else '') + '.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
