"""모든 항목: '후' 재질별 (x+z) 짝수 비율, x 홀짝, z 홀짝 비율, (x+2z)%3 등 규칙 무늬 흔적"""
import sys, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\재검토')
from rlib import *
for it, _ in ORDER:
    cs = cells_of(it); g = collections.defaultdict(list)
    for e in cs: g[e['후'].split('[')[0].split(':')[-1]].append((e['x'], e['z']))
    print('==', it)
    for n, v in sorted(g.items(), key=lambda t: -len(t[1])):
        if len(v) < 30: continue
        a = np.array(v); p = ((a[:, 0]+a[:, 1]) % 2 == 0).mean(); px = (a[:, 0] % 2 == 0).mean(); pz = (a[:, 1] % 2 == 0).mean()
        m3 = np.bincount((a[:, 0]+a[:, 1]) % 3, minlength=3)/len(a); m3b = np.bincount((a[:, 0]-a[:, 1]) % 3, minlength=3)/len(a)
        print(f'  {n:22s} {len(v):5d}  (x+z)짝 {p:.2f}  x짝 {px:.2f}  z짝 {pz:.2f}  (x+z)%3 {np.round(m3, 2)}  (x-z)%3 {np.round(m3b, 2)}')
