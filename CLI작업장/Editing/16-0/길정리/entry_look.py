"""로비 진입로 지금 모습(판독 자료): 비스듬히 내려다본 그림 여러 장. python -I -X utf8 entry_look.py"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import vis
D = np.load(HERE/'판독.npz'); OX, OZ = [int(v) for v in D['origin']]
x0, z0, x1, z1 = 2100, 2600, 4000, 3500
sl = (slice(z0-OZ, z1-OZ), slice(x0-OX, x1-OX))
G = D['G'][sl].astype(np.float32); GB = D['GB'][sl]; W = D['W'][sl]; TR = D['TR'][sl]
tb = vis.table(D['gnames']); Cl = tb[GB]
dp = D['gnames'][np.clip(GB, 0, None)] == 'dirt_path'
Cl[dp] = (235, 160, 50)
Cl = Cl*vis.shade(G)[..., None]
Cl[TR] = Cl[TR]*0.5+np.array([30, 80, 30])*0.5
H = np.where(W > G, W, G).astype(np.float32); Cl[W > G] = (63, 118, 228)
VIEWS = [('서쪽 들에서 동쪽(진입로 오르막)을 봄', 2330, 3300, 40, 0, -0.35),
         ('서쪽 진입로 위 망루 앞에서 서쪽(내리막)을 봄', 2600, 3300, 30, 180, -0.35),
         ('북동 망루 앞에서 북동(내리막)을 봄', 3520, 2900, 35, -40, -0.35),
         ('북동 강 다리 서쪽 끝에서 남서(오르막)를 봄', 3920, 2700, 45, 160, -0.35)]
rows = []
for t, ex, ez, eh, yaw, pt in VIEWS:
    im = vis.eye(H, Cl, x0, z0, ex, ez, eh, yaw, W=900, Hs=440, fov=70, far=420, pitch=pt)
    c = Image.new('RGB', (900, 475), 'white'); c.paste(im, (0, 35)); ImageDraw.Draw(c).text((6, 6), f'{t}  (눈 {ex},{ez} 땅+{eh})', fill='black', font=vis.FS); rows.append(c)
out = Image.new('RGB', (1810, 960), 'white')
for i, r in enumerate(rows): out.paste(r, ((i % 2)*910, (i//2)*480))
p = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0')/'길정리_조사_진입로비스듬.png'; out.save(p); print(p)
