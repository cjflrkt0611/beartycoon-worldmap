"""강바닥·둑 윗면 재질 확대 그림(물 무시) + 다리 칸 걷어 낸 모습."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent))
OUT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\15-1\검토_D1')
PV = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-1')
import render as Rr
d = np.load(OUT/'cache.npz'); V, B, X0, Z0 = d['V'], d['B'], int(d['X0']), int(d['Z0'])
N = Rr.N
D = json.load(open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\15-0\D1다리_설계.json', encoding='utf8'))['블록']
DC = {tuple(map(int, k.split(','))) for k in D}
skip = np.array([n in Rr.SKIP or n == 'water' or n.endswith(('_leaves', '_log')) for n in N])
def bedmap(A, x0, x1, z0, z1, path, a=6, title='', nobridge=True):
    im = Image.new('RGB', ((x1 - x0) * a, (z1 - z0) * a)); px = im.load(); dr = ImageDraw.Draw(im)
    for z in range(z0, z1):
        for x in range(x0, x1):
            y = 64 + 100
            while y > 0:
                if not skip[A[y, z - Z0, x - X0]] and not (nobridge and (x, y - 64, z) in DC): break
                y -= 1
            i = A[y, z - Z0, x - X0]; c = Rr.col(N[i])
            under = Rr.wat[A[y + 1, z - Z0, x - X0]]
            if under: c = tuple(int(v * .8) for v in c)
            for u in range(a):
                for v in range(a): px[(x - x0) * a + u, (z - z0) * a + v] = c
            if under and (x + z) % 2 == 0: px[(x - x0) * a + a // 2, (z - z0) * a + a // 2] = (40, 80, 200)
    for x in range(x0 - x0 % 10 + 10, x1, 10): dr.line([((x - x0) * a, 0), ((x - x0) * a, 8)], fill=(0, 0, 0)); dr.text(((x - x0) * a + 2, 0), str(x), fill=(0, 0, 0))
    for z in range(z0 - z0 % 5 + 5, z1, 5): dr.line([(0, (z - z0) * a), (8, (z - z0) * a)], fill=(0, 0, 0)); dr.text((10, (z - z0) * a - 5), str(z), fill=(0, 0, 0))
    dr.text((8, (z1 - z0) * a - 14), title, fill=(255, 255, 255)); im.save(path); print(path, im.size)
bedmap(V, 3870, 4140, 2730, 2780, PV/'검토_D1_위_바닥재질_지금.png', a=5, title='지금: 물·다리 걷고 본 바닥 재질(물 밑은 어둡게+파란 점)')
bedmap(B, 3870, 4140, 2730, 2780, PV/'검토_D1_위_바닥재질_전.png', a=5, title='전(백업): 물 걷고 본 바닥 재질', nobridge=False)
