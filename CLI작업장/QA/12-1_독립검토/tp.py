import sys, re
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\12-1_독립검토')
from rv import *
P = ROOT/'review'/'claude'/'12-1_검토.md'; s = P.read_text(encoding='utf8')
def box_of(x, z):
    for k, (x0, x1, z0, z1, y0, y1) in BOX.items():
        if x0 <= x < x1 and z0 <= z < z1: return k
cache = {}
def fix(m):
    x, y, z = int(m.group(1)), int(m.group(2)), int(m.group(3)); k = box_of(x, z)
    if k not in cache: cache[k] = get(k)
    a, b, (x0, x1, z0, z1, y0, y1) = cache[k]; N = names()
    col = b[:, z-z0, x-x0]; ok = ~tab(lambda n: AIRF(n) or PLANT(n) or n == 'water')[col]; top = int(np.nonzero(ok)[0].max())
    # 물 위면 수면 위
    wt = np.nonzero(~tab(AIRF)[col])[0].max(); feet = max(top, int(wt) if N[col[wt]] == 'water' else top)+y0+1
    print(m.group(0), '→ Y', feet, '발밑', N[col[feet-1-y0]], '(적은 Y', y, ')')
    return '/tp @s %d %d %d' % (x, feet, z)
s2 = re.sub(r'/tp @s (\d+) (\d+) (\d+)', fix, s)
if '--write' in sys.argv: P.write_text(s2, encoding='utf8'); print('고쳐 씀')
