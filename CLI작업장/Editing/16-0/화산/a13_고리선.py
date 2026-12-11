# 나선 턱길 중심선 뽑기: 각도 1°마다 턱 칸의 반지름·높이 (읽기만) → 고리선.json
import sys, json
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc
D = np.load(hc.HERE/'판독.npz'); X0, Z0 = [int(v) for v in D['origin']]
HG = D['HG'].astype(float); LN = D['LN']
H = nd.uniform_filter(HG, 3); gz, gx = np.gradient(H); sl = np.hypot(gx, gz)
big = nd.uniform_filter(sl, 25)
flat = (sl < 0.2) & (big > 0.4)
cx, cz = 1060, 1100
out = {}
for nm, r0, r1 in (('바깥', 230, 400), ('안', 110, 215)):
    pts = []
    for a in range(0, 360):
        rr = np.arange(r0, r1)
        xs = np.round(cx+np.cos(np.radians(a))*rr).astype(int)-X0; zs = np.round(cz+np.sin(np.radians(a))*rr).astype(int)-Z0
        f = flat[zs, xs]; lv = LN[zs, xs] > 0
        if f.sum() < 3:
            pts.append((a, None, None, int(lv.any()))); continue
        # 가장 긴 연속 턱 구간
        lab, n = nd.label(f); best = max(range(1, n+1), key=lambda i: (lab == i).sum())
        ii = np.nonzero(lab == best)[0]
        r = int(rr[ii].mean()); h = int(np.median(HG[zs[ii], xs[ii]]))
        pts.append((a, r, h, int(lv.any())))
    out[nm] = pts
    s = ''.join('.' if p[1] is None else ('L' if p[3] else '#') for p in pts)
    print(nm)
    for k in range(0, 360, 60): print(f'  {k:3d}: {s[k:k+60]}')
    print('  높이', [(p[0], p[1], p[2]) for p in pts if p[0] % 10 == 0])
json.dump(out, open(hc.HERE/'고리선.json', 'w', encoding='utf8'))
