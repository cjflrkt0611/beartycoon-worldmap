"""설원 오솔길: 위에서 본 그림 + 덩이 사이 틈."""
import sys, json, math
from pathlib import Path
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np, b94_lib as L, b31_io as io, scan151
from PIL import Image, ImageDraw
QA = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\22-2'); OUT = Path(__file__).parent
nm = lambda s: s.split('[')[0].split(':')[-1]
lst = json.load(open(QA/'설원.json', encoding='utf8'))
TR = ('coarse_dirt', 'dirt_path', 'podzol', 'packed_mud')
tc = {(e['x'], e['z']): e['y'] for e in lst if nm(e['후']) in TR}
X0, Z0, X1, Z1 = 3694, 321, 3818, 423
V, (ox, oz) = L.read_box(X0, Z0, X1, Z1); T = scan151.tables(); N = io.REG.names
sol = ~(T['air'] | T['plant'] | T['leaf'] | T['fluid'])
W, H = X1 - X0 + 1, Z1 - Z0 + 1
img = np.zeros((H, W, 3), np.uint8); gy = np.zeros((H, W), int)
COL = {'snow_block': (235, 235, 240), 'snow': (235, 235, 240), 'stone': (120, 120, 120), 'grass_block': (90, 140, 70), 'dirt': (120, 90, 60), 'coarse_dirt': (140, 100, 60),
       'dirt_path': (170, 140, 90), 'podzol': (110, 70, 40), 'packed_mud': (150, 110, 80), 'spruce_leaves': (30, 70, 40), 'water': (50, 80, 200), 'ice': (160, 200, 240)}
for z in range(Z0, Z1 + 1):
    for x in range(X0, X1 + 1):
        col = V[:, z - oz, x - ox]; s = ~(T['air'])[col]
        t = 383 - int(np.argmax(s[::-1])); n = N[col[t]]
        t2 = 383 - int(np.argmax(sol[col][::-1])); gy[z - Z0, x - X0] = t2 - 64
        c = COL.get(n)
        if c is None: c = (200, 60, 60) if T['art'][col[t]] else (100, 100, 100)
        sh = 0.75 + 0.25 * ((t2 - 64 - 140) / 40)
        img[z - Z0, x - X0] = np.clip(np.array(c) * sh, 0, 255)
for (x, z) in tc: img[z - Z0, x - X0] = (255, 140, 0)
sc = 6
im = Image.fromarray(img).resize((W * sc, H * sc), Image.NEAREST); d = ImageDraw.Draw(im)
ends = [(3744, 415), (3719, 414), (3770, 402), (3734, 376), (3792, 328)]
for i, (x, z) in enumerate(ends):
    d.ellipse(((x - X0) * sc - 6, (z - Z0) * sc - 6, (x - X0) * sc + 6, (z - Z0) * sc + 6), outline=(0, 0, 255), width=2); d.text(((x - X0) * sc + 8, (z - Z0) * sc - 6), f'끝{i}', fill=(0, 0, 255))
for i in range(0, W, 10): d.text((i * sc, 0), str(X0 + i), fill=(0, 0, 0))
for j in range(0, H, 10): d.text((0, j * sc), str(Z0 + j), fill=(0, 0, 0))
im.save(OUT/'오솔길_위.png')
# 덩이와 틈
seen = set(); comps = []
for c in tc:
    if c in seen: continue
    st = [c]; seen.add(c); comp = []
    while st:
        a = st.pop(); comp.append(a)
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                q = (a[0] + dx, a[1] + dz)
                if q in tc and q not in seen: seen.add(q); st.append(q)
    comps.append(comp)
comps.sort(key=len, reverse=True)
for i, a in enumerate(comps):
    best = None
    for j, b in enumerate(comps):
        if i == j: continue
        for p in a:
            for q in b:
                dd = math.hypot(p[0] - q[0], p[1] - q[1])
                if best is None or dd < best[0]: best = (dd, p, q, j)
    print(i, len(a), 'x', min(p[0] for p in a), max(p[0] for p in a), 'z', min(p[1] for p in a), max(p[1] for p in a), '가까운덩이', best[3], round(best[0], 1), best[1], best[2],
          '틈 땅', [N[V[gy[z - Z0, x - X0] + 64, z - oz, x - ox]] for (x, z) in [best[1], best[2]]])
# 경사: 길 칸 높이 범위와 최대 이웃차
print('높이', min(tc.values()), max(tc.values()))
