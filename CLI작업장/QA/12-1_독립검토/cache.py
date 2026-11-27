import sys
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\12-1_독립검토')
from rv import *
C = cells(); tot = 0
for k in BOX:
    a, b, (x0, x1, z0, z1, y0, y1) = get(k)
    n = int((a != b).sum()); tot += n
    print(k, a.shape, '바뀐 칸', n, '청크 없음', int((a < 0).sum()), flush=True)
print('상자 합', tot, '전체', len(C))
import collections
print(collections.Counter(names()[np.unique(np.concatenate([np.unique(get(k)[0]) for k in BOX]))]).keys())
