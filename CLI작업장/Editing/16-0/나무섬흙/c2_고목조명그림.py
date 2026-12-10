"""16-0 나무섬흙 1: 고목 빛 줄기 전/후 밤 눈높이 그림(읽기만). python -I -X utf8 c2_고목조명그림.py"""
import sys, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); sys.path.insert(0, str(WS/'Source')); HERE = Path(__file__).parent; sys.path.insert(0, str(HERE))
import b94_lib as L, b31_io as io, vox
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 15)
d = np.load(HERE/'c1_전후겉.npz', allow_pickle=True)
def pts(s):
    ids = np.array([io.REG.idx[k] if k in io.REG.idx else io.REG.get(*([k.split('[')[0]]), **(dict(kv.split('=') for kv in k[k.index('[')+1:-1].split(',')) if '[' in k else {})) for k in d['k'+s]])
    return d['x'+s], d['y'+s], d['z'+s], ids, d['t'+s]
# 키 → 번호(속성 포함) 빠르게
def to_ids(keys):
    u, inv = np.unique(keys, return_inverse=True); out = []
    for k in u:
        nm = k.split('[')[0]; pr = dict(kv.split('=') for kv in k[k.index('[')+1:-1].split(',')) if '[' in k else {}
        out.append(io.REG.get(nm, **pr))
    return np.array(out)[inv]
P0 = (d['x0'], d['y0'], d['z0'], to_ids(d['k0']), d['t0']); P1 = (d['x1'], d['y1'], d['z1'], to_ids(d['k1']), d['t1'])
og, ng = d['oldglow'], d['newglow']
st = json.load(open(HERE/'c1_수치.json', encoding='utf8'))
def ground(x, z):
    V, (X0, Z0) = L.read_box(x, z, x, z)
    col = V[:, z-Z0, x-X0]; ok = [i for i in range(383, -1, -1) if io.REG.names[col[i]] in ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'moss_block', 'stone', 'dirt_path', 'rooted_dirt', 'mud', 'gravel', 'andesite')]
    return ok[0]-64+1 if ok else 80
AX = st['줄기축']
# 지면 높이: 겉 점 중 땅 재질의 최고 Y
GK = ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'moss_block', 'stone', 'dirt_path', 'rooted_dirt', 'mud', 'gravel', 'andesite', 'tuff', 'cobblestone', 'mossy_cobblestone')
nm0 = np.array([k.split('[')[0].split(':')[-1] for k in d['k0']])
gm = np.isin(nm0, GK)
HM = {}
for x_, y_, z_ in zip(d['x0'][gm], d['y0'][gm], d['z0'][gm]):
    if HM.get((x_, z_), -999) < y_: HM[(x_, z_)] = y_
def rim(angle, ymin=140):
    a = np.radians(angle)
    for r in range(90, 330):
        x_, z_ = int(AX[0]+np.cos(a)*r), int(AX[1]+np.sin(a)*r)
        h = HM.get((x_, z_))
        if h is not None and h >= ymin: return x_, int(h)+2, z_
    return None
def look(cx, cy, cz, tx, ty, tz):
    yaw = float(np.degrees(np.arctan2(tz-cz, tx-cx))); hd = np.hypot(tx-cx, tz-cz); return yaw, float(np.degrees(np.arctan2(ty-cy, hd)))
VIEWS = []
for angs, t in (((118, 128, 108, 140, 100), '남서쪽 고리 마루에서 고목을 봄'), ((332, 320, 345, 310), '북동쪽 고리 마루에서 고목을 봄')):
    for ang in angs:
        r = rim(ang, 125)
        if r:
            yw, pt = look(*r, AX[0], 150, AX[1]); VIEWS.append((t, r[0], r[1], r[2], yw, pt)); break
rv = [v for v in st['줄'] if v['종류'] == '뿌리']
v = rv[-1]; sx_, sy_, sz_ = v['시작']; u = np.array([sx_-AX[0], sz_-AX[1]]); u /= np.linalg.norm(u)
cx, cz = int(sx_+u[0]*22), int(sz_+u[1]*22); cy = int(HM.get((cx, cz), 74))+2
yw, pt = look(cx, cy, cz, sx_, sy_+6, sz_); VIEWS.append(('밑동 입구 옆 뿌리를 땅에서 봄', cx, cy, cz, yw, pt))
VIEWS.append(('서쪽 고리 틈 밖에서 고목 전체(동)', 640, 150, 2861, 0.0, 6.0))
rows = []
for i, (t, x, y, z, yaw, pitch) in enumerate(VIEWS):
    a = vox.render(P0, (x, y, z), yaw, pitch, fov=75, W=820, H=540, night=True, glow=og, far=700)
    b = vox.render(P1, (x, y, z), yaw, pitch, fov=75, W=820, H=540, night=True, glow=np.vstack([og, ng]), far=700)
    im = Image.new('RGB', (1660, 590), 'white'); im.paste(a, (0, 45)); im.paste(b, (840, 45)); dd = ImageDraw.Draw(im)
    dd.text((5, 4), f'{i+1}. 지금(밤) — {t}', fill='black', font=FB)
    dd.text((5, 26), f'/tp @s {x} {y} {z}  방향 {yaw:.0f}°(0=동,90=남) 위로 {pitch:.0f}°', fill='black', font=FS)
    dd.text((845, 4), f'{i+1}. 덧붙인 뒤(밤) — 빛 줄기 {st["줄수"]}줄', fill='darkred', font=FB)
    rows.append(im); print(t, x, y, z, round(yaw))
out = Image.new('RGB', (1660, 590*len(rows)), 'white')
for i, im in enumerate(rows): out.paste(im, (0, 590*i))
out.save(WS/'Preview/16-0/나무섬흙_고목조명_밤_눈높이.png'); print('저장')

# 위에서 본 빛 줄기 자리
tv = np.zeros((560, 640, 3)); X0m, Z0m = 700, 2560
top = {}
for x_, y_, z_, k in zip(d['x1'], d['y1'], d['z1'], nm0[:0].tolist() or [None]*0): pass
nm1 = np.array([k.split('[')[0].split(':')[-1] for k in d['k1']])
o = np.lexsort((d['y1'],)); xs1, zs1, ys1 = d['x1'][o], d['z1'][o], d['y1'][o]; n1 = nm1[o]
xi = np.clip(xs1-X0m, 0, 639); zi = np.clip(zs1-Z0m, 0, 559)
cols = np.array([vox.color_of(n) for n in n1])
tv[zi, xi] = cols
im = Image.fromarray((np.clip(tv, 0, 1)*255).astype(np.uint8)).resize((1280, 1120), Image.NEAREST); dd = ImageDraw.Draw(im)
CC = {'뿌리': (255, 80, 40), '줄기': (255, 230, 0), '갈래': (255, 0, 255), '가지밑': (0, 255, 255)}
for i, v in enumerate(st['줄']):
    a_ = v['시작']; b_ = v['끝']; p0 = ((a_[0]-X0m)*2, (a_[2]-Z0m)*2); p1 = ((b_[0]-X0m)*2, (b_[2]-Z0m)*2)
    dd.line([p0, p1], fill=CC[v['종류']], width=5); dd.ellipse([p0[0]-6, p0[1]-6, p0[0]+6, p0[1]+6], outline=CC[v['종류']], width=3)
    dd.text((p0[0]+8, p0[1]-10), f"{i+1} {v['종류']} Y{a_[1]}", fill='white', font=FS)
for t, x, y, z, yaw, pitch in VIEWS:
    if 700 <= x < 1340: dd.ellipse([(x-X0m)*2-7, (z-Z0m)*2-7, (x-X0m)*2+7, (z-Z0m)*2+7], fill='white'); dd.text(((x-X0m)*2+9, (z-Z0m)*2-8), t[:10], fill='white', font=FS)
dd.text((8, 8), f'고목 빛 줄기 {st["줄수"]}줄 자리(위에서 봄, 덧붙인 뒤). 빨강 뿌리·노랑 줄기·분홍 갈래·하늘 가지 밑, 흰 점 = 그림 자리', fill='white', font=FB)
for gx in range(800, 1340, 100): dd.text(((gx-X0m)*2, 1095), str(gx), fill='white', font=FS)
for gz in range(2600, 3120, 100): dd.text((4, (gz-Z0m)*2), str(gz), fill='white', font=FS)
im.save(WS/'Preview/16-0/나무섬흙_고목조명_위.png'); print('위 그림 저장')
