"""모서리로만 매달린 덩이 가운데 잎·줄기가 아닌 것(울타리·판자·돌·흙 등)과 유리만인 것을 솎기 전과 견줌"""
import sys, json, collections
sys.path.insert(0, '../../26-0')
from 공통 import *
o = json.load(open('면뜬_숲.json', encoding='utf8'))
B = (600, 1420, 2500, 3240, -40, 230)
A = C.load_box(Path('../솎기전'), *B); V = C.load_box(Path(L.AR), *B); T = C.tables(); N = np.array(io.REG.names+['?']); n = len(N)
g = lambda k: np.resize(T[k], n); so = ~(g('air') | g('fluid') | g('plant')); so[-1] = 0
S = np.ones((3, 3, 3), bool)
tree = lambda k: k.endswith(('_leaves', '_log', '_wood'))
glass = lambda k: 'stained_glass' in k or k in ('glowstone', 'shroomlight') or k.endswith('froglight')
def ring(e, W):
    x, y, z = e['lo']; x -= B[0]; y -= B[4]; z -= B[2]; a, b, c = e['size']
    s = (slice(max(y-1, 0), y+b+1), slice(max(z-1, 0), z+c+1), slice(max(x-1, 0), x+a+1)); q = so[W[s]]; return int(q.sum())
for t, f in (('잎·줄기·유리가 하나도 없는 것', lambda e: not any(tree(k) or glass(k) for k in e['kind'])), ('유리만', lambda e: all(glass(k) for k in e['kind']))):
    q = [e for e in o if f(e) and e['lo'][1] < 225]; print('==', t, len(q), sum(e['n'] for e in q))
    for e in sorted(q, key=lambda e: (ring(e, V)-ring(e, A), -e['n']))[:70]: print(e['n'], e['lo'], e['size'], e['kind'], '모서리', e['c26'], '둘레 단단한 칸 솎기 전', ring(e, A), '지금', ring(e, V))
