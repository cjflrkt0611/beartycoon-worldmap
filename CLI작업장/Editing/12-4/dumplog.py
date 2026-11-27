import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib12 import *
p = sys.argv[1] if len(sys.argv) > 1 else str(WD / 'data/bt_place/command_storage.dat')
S = storage(p)
d = S['data']['contents'] if 'contents' in S.get('data', {}) else S
def find(o, k):
    if isinstance(o, dict):
        if k in o: return o[k]
        for v in o.values():
            r = find(v, k)
            if r is not None: return r
s = find(S, 's')
print('열쇠', list(s.keys()))
log = s['log']; print('기록 수', len(log), 'opt', s.get('opt'), '#sel', s.get('sel', {}).get('n'))
for i, e in enumerate(log):
    print(i, {k: e.get(k) for k in ('n', 'label', 'x', 'y', 'z', 'r', 'm', 'gm', 'ym', 'gd', 'v', 'slot', 'u', 't', 'blended')}, 'box', list(e.get('box', {}).values()), 'ex', list(e.get('ex', {}).values()), 'px', e.get('px'), e.get('pz'), [k for k in e if k not in ('n','label','x','y','z','r','m','gm','ym','gd','v','slot','u','t','box','ex','px','pz')])
json.dump(log, open(E / ('기록_' + (sys.argv[2] if len(sys.argv) > 2 else '전') + '.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
