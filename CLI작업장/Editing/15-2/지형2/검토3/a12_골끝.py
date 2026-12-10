"""독립 검토 a12: 골 깊이(원래 바닥−새 바닥)가 2칸·1칸 아래로 떨어지는 마지막 자리와 구멍까지 거리. a3의 경로 함수를 다시 씀. 읽기만."""
import os, json, numpy as np
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'a3_골.py'), encoding='utf8').read()
exec(src[:src.index('out = {}')])
res = {}
for nm_, ctrl, sd, amp in GULLY:
    Q = path(ctrl, sd, amp)
    k = next((i for i, (x, z) in enumerate(Q) if at(dP, x, z) < 2 or at(HOLE, x, z)), len(Q)); Qs = Q[:max(k, 5)]
    dep = []
    for x, z in Qs:
        iz, ix = int(round(z))-BZ0, int(round(x))-BX0; sl = (slice(max(iz-3, 0), iz+4), slice(max(ix-3, 0), ix+4))
        dep.append(G[sl].min()-NEW[sl].min())
    dep = np.array(dep); hole_d = np.hypot(Qs[:, 0]-3230, Qs[:, 1]-2324)
    i2 = int(np.nonzero(dep >= 2)[0].max()) if (dep >= 2).any() else -1; i1 = int(np.nonzero(dep >= 1)[0].max()) if (dep >= 1).any() else -1
    res[nm_] = dict(깊이2이상_마지막자리=[int(Qs[i2][0]), int(Qs[i2][1])], 그자리_구멍중심거리=round(float(hole_d[i2]), 1), 그뒤_골길이=int((len(Qs)-1-i2)*2),
                    깊이1이상_마지막_구멍중심거리=round(float(hole_d[i1]), 1), 끝_구멍중심거리=round(float(hole_d[-1]), 1), 깊이_마지막60칸=[round(float(v), 1) for v in dep[-30::3]])
print(json.dumps(res, ensure_ascii=False)); json.dump(res, open(os.path.join(HERE, 'a12_결과.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
