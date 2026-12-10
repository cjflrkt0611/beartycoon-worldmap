"""16-0 나무섬흙 6: 포니섬 흙 고치기 전/후 그림(읽기만). python -I -X utf8 g3_포니흙그림.py"""
import sys, json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); HERE = Path(__file__).parent; sys.path.insert(0, str(HERE))
import b31_io as io, b94_lib as L, vox
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 15)
d = np.load(HERE/'g2_전후겉.npz')
def to_ids(keys):
    u, inv = np.unique(keys, return_inverse=True); out = []
    for k in u:
        nm = k.split('[')[0]; pr = dict(kv.split('=') for kv in k[k.index('[')+1:-1].split(',')) if '[' in k else {}
        out.append(io.REG.get(nm, **pr))
    return np.array(out)[inv]
P0 = (d['x0'], d['y0'], d['z0'], to_ids(d['k0']), d['t0']); P1 = (d['x1'], d['y1'], d['z1'], to_ids(d['k1']), d['t1'])
g = np.load(HERE/'g1_포니.npz'); H = g['H']; X0, Z0 = [int(v) for v in g['origin']]
cells = json.load(open(HERE/'포니흙_칸.json', encoding='utf8'))['칸']
VIEWS = [('동서 협곡 바닥에서 동쪽(양쪽 벽 위 끝)', (2958, 4984), -12, 9, 0),
         ('남북 협곡 바닥에서 북쪽', (3058, 5120), -92, 7, 0),
         ('남쪽 바다에서 섬 절벽', (3010, 5352), -95, 6, 0),
         ('북동 바위 평원(남서 언덕에서 내려다봄)', (3200, 4980), -20, -14, 0)]
names = io.REG.names
DIRTI = np.array([n in ('dirt', 'coarse_dirt', 'rooted_dirt') for n in names])
def mark(P):
    xs, ys, zs, ids, top = P
    return (xs, ys, zs, np.where(DIRTI[ids], io.REG.get('minecraft:magenta_concrete'), ids), top)
_col_of = vox.color_of
vox.color_of = lambda n: (1.0, 0.0, 0.85) if n == 'magenta_concrete' else _col_of(n)
M0, M1 = mark(P0), mark(P1)
rows = []
for title, (cx, cz), yaw, pitch, up in VIEWS:
    gy = int(H[cz-Z0, cx-X0]); cy = max(gy, 62)+2+up
    kw = dict(fov=70, W=600, H=360, far=500)
    imgs = [vox.render(Q, (cx+0.5, cy, cz+0.5), yaw, pitch, **kw) for Q in (M0, M1, P0, P1)]
    rows.append((title, (cx, cy-1, cz), yaw, imgs))
im = Image.new('RGB', (600*4+60, len(rows)*(360+34)+70), 'white'); dr = ImageDraw.Draw(im)
dr.text((5, 8), '포니섬 흙 고치기 — 흙 칸(흙·거친 흙)을 분홍으로 칠한 그림 2장 + 실제 색 2장', fill='black', font=FB)
for i, t in enumerate(('지금(흙 분홍)', '고친 뒤(남은 흙 분홍)', '지금(실제 색)', '고친 뒤(실제 색)')): dr.text((i*620+5, 40), t, fill='darkred' if i % 2 else 'black', font=FS)
y = 64
for title, (tx, ty, tz), yaw, imgs in rows:
    dr.text((5, y), f'{title}  /tp {tx} {ty} {tz} {((yaw-90+180) % 360)-180:.0f} 0  (마인크래프트 방향)', fill='black', font=FS)
    for i, a_ in enumerate(imgs): im.paste(a_, (i*620, y+24))
    y += 360+34
im.save(WS/'Preview/16-0/나무섬흙_포니흙_눈높이.png')
# 위에서: 바꾼 칸 표시
V, (RX, RZ) = L.read_box(2780, 4780, 3420, 5360)
tv, _ = vox.topview(V, (RX, RZ)); A = np.array(tv)
for c in cells: V[c['y']+64, c['z']-RZ, c['x']-RX] = io.REG.idx[c['후']]
tv2, _ = vox.topview(V, (RX, RZ)); B = np.array(tv2).copy()
M = B.copy()
for c in cells:
    nm = c['후'].split('[')[0].split(':')[-1]
    M[c['z']-RZ, c['x']-RX] = (255, 0, 220) if nm in ('grass_block', 'gravel', 'andesite') else (255, 215, 0)
k = 1
W_ = A.shape[1]
im = Image.new('RGB', (W_*3+40, A.shape[0]+50), 'white'); dr = ImageDraw.Draw(im)
for i, arr in enumerate((A, B, M)): im.paste(Image.fromarray(arr), (i*(W_+20), 45))
dr.text((5, 10), '지금', fill='black', font=FB); dr.text((W_+25, 10), '고친 뒤', fill='black', font=FB); dr.text((2*W_+45, 10), '바꾼 칸: 노랑 = 흙 옆면→테라코타, 분홍 = 윗면 흙→잔디·자갈·안산암', fill='black', font=FS)
im.save(WS/'Preview/16-0/나무섬흙_포니흙_위.png')
print('저장', [(r[0], r[1], r[2]) for r in rows])
