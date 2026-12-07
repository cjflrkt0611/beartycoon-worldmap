"""뼈 둘레 땅(뼈 뺀) 높이에서 동서로 곧은 턱(같은 방향 1칸↑ 턱이 x 따라 12칸↑) 전/후 세기"""
import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\재검토')
from rlib import *
import scan151 as S
for w in ('before', 'after'):
    V, (X0, Z0) = read_box(2650, 1840, 2850, 2330, w); T = S.tables()
    g = (T['ground'] & ~T['art'])[V]; h = np.where(g.any(0), 383-np.argmax(g[::-1], 0), 0)
    d = np.diff(h, axis=0); res = []
    for sgn in (1, -1):
        e = (np.sign(d) == sgn)
        for r in range(e.shape[0]):
            c = 0
            for i in range(e.shape[1]+1):
                if i < e.shape[1] and e[r, i]: c += 1
                else:
                    if c >= 12: res.append((c, i-c+X0, int(h[r, i-c]-64), r+Z0, sgn))
                    c = 0
    res.sort(reverse=True)
    print(w, '12칸↑ 곧은 동서 턱', len(res), res[:12])
    print('   16칸↑', sum(r[0] >= 16 for r in res), ' z1972/2102/2129/2146/2017 줄:', [r for r in res if r[3] in (1972, 2102, 2129, 2146, 2017, 1984)])
