# -*- coding: utf-8 -*-
"""12-20 출구에서 고원 윗면을 걸어(높이 지도, 1칸 턱 허용·내림 3칸) 정상·다리까지 닿는지, 그리고 고원 윗면이 바깥 저지와 동굴 없이 이어지는지(읽기만)."""
import sys, os, json, collections
from pathlib import Path
import numpy as np
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵')
ED = ROOT/'CLI작업장'/'Editing'/'12-20'
sys.path.insert(0, str(ROOT/'CLI작업장'/'Editing'/'12-2'))
os.environ['C12_REGION'] = str(ROOT/'output'/'월드정본'/'BearTycoon_W07_건축배치_정본_20261130_1502'/'dimensions'/'minecraft'/'overworld'/'region')
import c12
c12.ED = ED
CASES = {'C1': ((3900, 1600, 4700, 2350), (4423, 1898), {'정상①(4460,1951)': (4460, 1951), 'C 다리 서끝(4658,1894)': (4658, 1894)}),
         'C2': ((5000, 1900, 5900, 2800), (5482, 2153), {'정상②(5433,2215)': (5433, 2215), '다리3 남끝(5278,2096)': (5278, 2096)})}
out = {}
for name, (box, ex, targets) in CASES.items():
    d = c12.read_box('바깥_'+name, *box); x0, z0, x1, z1 = box
    g = d['top'].astype(int)   # 다리 상판·잎 위도 설 수 있음(맨 윗 블록)
    gg = d['ground'].astype(int)
    h = np.where(d['tree'], gg, g)   # 나무는 밑동 지면으로
    H, Wd = h.shape
    sx, sz = ex[0]-x0, ex[1]-z0
    seen = np.zeros(h.shape, bool); seen[sz, sx] = True; q = collections.deque([(sx, sz)])
    while q:
        x, z = q.popleft()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = x+dx, z+dz
            if 0 <= a < Wd and 0 <= b < H and not seen[b, a] and -3 <= h[b, a]-h[z, x] <= 1:
                seen[b, a] = True; q.append((a, b))
    low = np.load(ED/f'바깥_{name}_닿음.npy')
    r = dict(출구=[ex[0], int(h[sz, sx]), ex[1]], 윗면_닿은열=int(seen.sum()), 저지와_겹침=int((seen & low).sum()), 윗면_최저=int(h[seen].min()))
    for k, (tx, tz) in targets.items():
        a, b = tx-x0, tz-z0
        win = seen[max(0, b-4):b+5, max(0, a-4):a+5]
        r[k] = '닿음' if win.any() else '못 닿음'
    out[name] = r; print(name, json.dumps(r, ensure_ascii=False))
    np.save(ED/f'윗면_{name}_닿음.npy', seen)
json.dump(out, open(ED/'윗면.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
