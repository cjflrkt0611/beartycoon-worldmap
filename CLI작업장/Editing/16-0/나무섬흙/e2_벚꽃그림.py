"""16-0 나무섬흙 14: 벚꽃나무 전/후 그림(읽기만): 눈높이 4곳 + 선반 위에서. python -I -X utf8 e2_벚꽃그림.py [설계 npz 이름] [그림 꼬리]"""
import sys, json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); HERE = Path(__file__).parent; sys.path.insert(0, str(HERE))
import b31_io as io, vox
NPZ = sys.argv[1] if len(sys.argv) > 1 else 'e1_전후겉.npz'; TAIL = sys.argv[2] if len(sys.argv) > 2 else '벚꽃'
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 15)
d = np.load(HERE/NPZ)
def to_ids(keys):
    u, inv = np.unique(keys, return_inverse=True); out = []
    for k in u:
        nm = k.split('[')[0]; pr = dict(kv.split('=') for kv in k[k.index('[')+1:-1].split(',')) if '[' in k else {}
        out.append(io.REG.get(nm, **pr))
    return np.array(out)[inv]
P0 = (d['x0'], d['y0'], d['z0'], to_ids(d['k0']), d['t0']); P1 = (d['x1'], d['y1'], d['z1'], to_ids(d['k1']), d['t1'])
dd_ = np.load(HERE/'d1_쌍둥이.npz'); H = dd_['H']; X0, Z0 = dd_['origin']
st = json.load(open(HERE/'e1_수치.json', encoding='utf8')); T = st['나무']
def gy(x, z): return int(H[z-Z0, x-X0])
def look(c, t):
    yaw = math.degrees(math.atan2(t[2]-c[2], t[0]-c[0])); hd = math.hypot(t[0]-c[0], t[2]-c[2]); return yaw, math.degrees(math.atan2(t[1]-c[1], hd))
def spot(tx, tz, ty, rmin, rmax, prefer=None):
    """나무를 막힘 없이 보는 땅 자리(지면 높이가 나무 밑과 ±4, 눈높이 선이 땅에 걸리지 않음)."""
    best = None
    for r in range(rmin, rmax+1, 3):
        for a in range(0, 360, 10):
            ar = math.radians(a); x, z = int(tx+math.cos(ar)*r), int(tz+math.sin(ar)*r)
            if not (0 <= x-X0 < H.shape[1] and 0 <= z-Z0 < H.shape[0]) or dd_['water'][z-Z0, x-X0]: continue
            g = int(H[z-Z0, x-X0])
            if abs(g-(ty-8)) > 5: continue
            ey = g+2.6; clear = True
            for k in range(2, r-3):
                t_ = k/r; px, pz = int(x+(tx-x)*t_), int(z+(tz-z)*t_)
                if H[pz-Z0, px-X0] > ey+(ty-ey)*t_-1: clear = False; break
            if not clear: continue
            sc = r+(0 if prefer is None else abs(((a-prefer+180) % 360)-180)*0.2)
            if best is None or sc < best[0]: best = (sc, (x, ey, z))
    return best[1] if best else None
m = T[0]; tm = (m['x'], m['밑Y']+10, m['z'])
VIEWS = []
c = (1846, gy(1846, 3866)+2.6, 3866); VIEWS.append(('동봉 분기점에서 연못 건너 어머니 벚나무(동)', c, *look(c, tm)))
c = spot(m['x'], m['z'], m['밑Y']+8, 34, 60, prefer=35); VIEWS.append(('선반 남동쪽에서 어머니 벚나무·동봉(북서)', c, *look(c, tm)))
c = (2160, 150, 4080); VIEWS.append(('남동 먼 들에서 동봉 선반(북서)', c, *look(c, (1890, 140, 3850))))
for s in [t for t in T if t['이름'] == '서봉 중턱']:
    c = spot(s['x'], s['z'], s['밑Y']+8, 26, 56)
    if c: VIEWS.append((f"서봉 중턱 작은 벚나무({s['x']},{s['z']})", c, *look(c, (s['x'], s['밑Y']+5, s['z'])))); break
rows = []
for i, (t, c, yaw, pitch) in enumerate(VIEWS):
    a = vox.render(P0, c, yaw, pitch, fov=72, W=820, H=500, far=900); b = vox.render(P1, c, yaw, pitch, fov=72, W=820, H=500, far=900)
    im = Image.new('RGB', (1660, 550), 'white'); im.paste(a, (0, 45)); im.paste(b, (840, 45)); dr = ImageDraw.Draw(im)
    dr.text((5, 4), f'{i+1}. 지금 — {t}', fill='black', font=FB)
    dr.text((5, 26), f'/tp @s {int(c[0])} {int(c[1]-1.6)} {int(c[2])}  방향 {yaw:.0f}°(0=동,90=남) 위로 {pitch:.0f}°', fill='black', font=FS)
    dr.text((845, 4), f'{i+1}. 심은 뒤', fill='darkred', font=FB); rows.append(im)
out = Image.new('RGB', (1660, 550*len(rows)), 'white')
for i, im in enumerate(rows): out.paste(im, (0, 550*i))
out.save(WS/f'Preview/16-0/나무섬흙_쌍둥이_{TAIL}_눈높이.png')
# 위에서(선반)
def top(P, x0, z0, x1, z1):
    xs, ys, zs, ids, tp = P; m = (xs >= x0) & (xs < x1) & (zs >= z0) & (zs < z1)
    o = np.argsort(ys[m]); col, tr = vox.tables(); img = np.zeros((z1-z0, x1-x0, 3))
    img[zs[m][o]-z0, xs[m][o]-x0] = col[ids[m][o]]*np.where(tp[m][o], 1, 0.8)[:, None]
    return Image.fromarray((np.clip(img, 0, 1)*255).astype(np.uint8)).resize(((x1-x0)*4, (z1-z0)*4), Image.NEAREST)
a = top(P0, 1820, 3800, 1990, 3920); b = top(P1, 1820, 3800, 1990, 3920)
im = Image.new('RGB', (a.width*2+20, a.height+40), 'white'); im.paste(a, (0, 40)); im.paste(b, (a.width+20, 40)); dr = ImageDraw.Draw(im)
dr.text((5, 8), '사토리 선반 지금(위에서, x1820–1990 z3800–3920)', fill='black', font=FB); dr.text((a.width+25, 8), '벚꽃 심은 뒤', fill='darkred', font=FB)
im.save(WS/f'Preview/16-0/나무섬흙_쌍둥이_{TAIL}_선반위.png'); print('저장')
for v in VIEWS: print(v[0], [round(q, 1) for q in v[1]], round(v[2]), round(v[3]))
