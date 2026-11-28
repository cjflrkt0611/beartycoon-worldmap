r"""12-12 2차 비교: 고친 새 판(n2) 스냅 ↔ 1차 때 저장한 옛 판 스냅. python -I -X utf8 dt_cmp2.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runpy
from dt_lib import *
from lib12 import logof
ns = {}
src = open(HERE / 'dt_cmp.py', encoding='utf8').read().split("tags = ['S0'")[0]      # diff() 정의만 가져옴
ns['__file__'] = str(HERE / 'dt_cmp.py'); exec(compile(src, 'dt_cmp_head', 'exec'), ns); diff = ns['diff']
NN = sys.argv[1] if len(sys.argv) > 1 else 'n2'; SN = HERE / 'snap'; rep = {}
clean = lambda e: {k: v for k, v in e.items() if k != 't'}
for t in ('S0', 'S1', 'S2', 'S3', 'S4', 'S5'):
    a, b = SN / f'old_{t}', SN / f'{NN}_{t}'
    if not b.exists(): print(t, '미실행'); rep[t] = '미실행'; continue
    n, ex, be, top = diff(a, b); r = dict(다른칸=n, 블록엔티티차이=be, 예=ex, 종류=top)
    if t != 'S0':
        la, lb = logof(a / 'command_storage.dat'), logof(b / 'command_storage.dat'); r['기록'] = (len(la), len(lb)); r['기록같음'] = [clean(x) for x in la] == [clean(x) for x in lb]
        if not r['기록같음']: r['기록차이'] = [({k: v for k, v in x.items() if clean(y).get(k) != v and k != 't'}, {k: v for k, v in y.items() if clean(x).get(k) != v and k != 't'}) for x, y in zip(la, lb) if clean(x) != clean(y)]
        p, _, _, _ = diff(SN / f'{NN}_S{int(t[1]) - 1}', b); r['그 사례가 바꾼 칸'] = p
    rep[f'옛↔고친 새 판 {t}'] = r; print(t, {k: v for k, v in r.items() if k not in ('예', '종류')}, ex[:3])
a, b = SN / f'{NN}_S0', SN / f'{NN}_U'
if b.exists():
    n, ex, be, top = diff(a, b); lu = logof(b / 'command_storage.dat'); rep['되돌린 뒤 ↔ 설치 전'] = dict(다른칸=n, 블록엔티티차이=be, 예=ex, 기록수=len(lu)); print('되돌린 뒤 ↔ 설치 전: 다른 칸', n, '블록 엔티티 차이', be, '기록', len(lu), ex[:4])
    n2, ex2, be2, _ = diff(SN / 'old_U', b); print('옛 판 되돌린 뒤 ↔ 고친 새 판 되돌린 뒤: 다른 칸', n2, be2); rep['옛 U ↔ 새 U'] = dict(다른칸=n2, 블록엔티티차이=be2)
json.dump(rep, open(HERE / f'dt_비교_2차_{NN}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
