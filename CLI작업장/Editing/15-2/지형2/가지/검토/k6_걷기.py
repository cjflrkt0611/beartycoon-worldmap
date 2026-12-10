"""3판 독립 검토 6: 가지를 따라 걸어 테 마루에 오를 수 있나. 길은 바뀐 칸(+2칸)과 마루 탁자(절벽끝 안쪽)만 지나게 제한, 같은 제한으로 원래 지면도 잼."""
import json
from pathlib import Path
from collections import deque
import numpy as np
from scipy import ndimage as nd
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-2\지형2\가지\검토')
s = np.load(OUT/'사본_설계.npz'); BX0, BZ0 = map(int, s['origin']); G = s['G'].astype(int); N = s['NEW'].astype(int)
L = json.load(open(OUT/'사본_디버그_줄.json')); info = {i['각']: i for i in json.load(open(OUT.parent/'설계_수치.json', encoding='utf8'))['가지']}
near = np.load(OUT/'k1_표.npz')['near_sp']; CHG = N != G
ZZ, XX = np.mgrid[BZ0:BZ0+G.shape[0], BX0:BX0+G.shape[1]]; R = np.hypot(XX-960, ZZ-2880)
res = {}
for l in L:
    a = l['a0']; sp = np.array(l['b'][0]); own = CHG & (near == a)
    allow = nd.binary_dilation(own, iterations=2) | ((R < info[a]['절벽끝r']-3) & (np.abs((np.degrees(np.arctan2(ZZ-2880, XX-960)) % 360-a+180) % 360-180) < 25))
    goal = (int(round(sp[0, 1]))-BZ0, int(round(sp[0, 0]))-BX0)
    foot = own & ~nd.binary_erosion(own) & (N-G <= 1) & (R > info[a]['절벽끝r']+30)
    out = {}
    for nm, H in (('3판', N), ('원래', G)):
        for lim in (1, 2):
            seen = np.zeros(H.shape, bool); prev = {}; q = deque(zip(*np.nonzero(foot))); seen[foot] = True
            while q:
                z, x = q.popleft()
                for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nz, nx = z+dz, x+dx
                    if allow[nz, nx] and not seen[nz, nx] and abs(H[nz, nx]-H[z, x]) <= lim:
                        seen[nz, nx] = True; prev[(nz, nx)] = (z, x); q.append((nz, nx))
            ok = bool(seen[goal]); top = int(H[seen & own].max()) if (seen & own).any() else None
            path_len = None
            if ok:
                c = goal; n = 0
                while c in prev: c = prev[c]; n += 1
                path_len = n
            out[f'{nm}_이웃차≤{lim}'] = dict(마루닿음=ok, 길이=path_len, 닿은최고Y=top, 마루Y=int(H[goal]))
    res[str(a)] = out
json.dump(res, open(OUT/'k6_걷기.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
for k, v in res.items(): print(k, v)
