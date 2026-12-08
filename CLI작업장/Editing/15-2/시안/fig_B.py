"""시안 B 그림(읽기만): design_B.npz 의 전/후로 D1 머리 옆모습(남쪽·북쪽에서)과 위에서 본 그림.
python -I -X utf8 fig_B.py 서|동"""
import sys, re, importlib.util
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
WS = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장'); OUT = WS/'Editing/15-2/시안'
sp = importlib.util.spec_from_file_location('g', str(WS/'Source/09-2_그림.py')); G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
io = G.io
side = sys.argv[1]
d = np.load(OUT/'design_B.npz'); X0, Z0 = int(d['X0']), int(d['Z0'])
def kid(k):
    m = re.match(r'([^\[]+)(?:\[(.*)\])?$', k); props = dict(p.split('=') for p in m.group(2).split(',')) if m.group(2) else {}
    return io.REG.get(m.group(1), **props)
lut = np.array([kid(str(k)) for k in d['keys']])
A = lut[d['V0']]; B = lut[d['V']]; SUP = d['SUP']
xa, xb = (3928, 3980) if side == '서' else (4058, 4110)
ya, yb = 56, 80
col, air = G.pal()
N = io.REG.names
see = np.array([not (n in ('air', 'cave_air', 'void_air', 'short_grass', 'tall_grass')) for n in N])
def elev(V, zfrom, zto, step):
    H_, W_ = yb-ya+1, xb-xa+1
    img = np.zeros((H_, W_, 3), np.float32); img[:] = (200, 220, 245)
    for xi, x in enumerate(range(xa, xb+1)):
        for yi, y in enumerate(range(yb, ya-1, -1)):
            for k, z in enumerate(range(zfrom, zto, step)):
                v = V[y+64, z-Z0, x-X0]
                if see[v]:
                    c = col[v]*(1-min(k, 10)*0.03)
                    if N[v] == 'water': c = c*0.6+np.array([200, 220, 245])*0.4
                    img[yi, xi] = c; break
    s = 10
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize(((xb-xa+1)*s, (yb-ya+1)*s), Image.NEAREST)
    dr = ImageDraw.Draw(im)
    for y in range(ya, yb+1, 5): dr.line([(0, (yb-y)*s+s//2), (8, (yb-y)*s+s//2)], fill=(0, 0, 0))
    for x in range(xa - xa % 10 + 10, xb+1, 10): dr.line([((x-xa)*s+s//2, im.height-8), ((x-xa)*s+s//2, im.height)], fill=(0, 0, 0))
    return im
def topv(V):
    sub = V[:, 2730-Z0:2771-Z0, xa-X0:xb+1-X0]
    return G.top_img(sub).resize(((xb-xa+1)*10, 41*10), Image.NEAREST)
try: FT = ImageFont.truetype('malgun.ttf', 16); FS = ImageFont.truetype('malgun.ttf', 13)
except Exception: FT = FS = None
import math
def eye(V, cam, tgt):
    dx, dz = tgt[0]-cam[0], tgt[2]-cam[2]; yaw = math.degrees(math.atan2(-dx, dz)); pitch = math.degrees(math.atan2(cam[1]-tgt[1], math.hypot(dx, dz)))
    return G.eye_img(V, X0, -64, Z0, cam, yaw, pitch, W=w_eye, H=300, fov=70, far=90)
w_eye = (xb-xa+1)*10
if side == '서': cs, ts, cn, tn_ = (3988, 70, 2776), (3958, 66, 2754), (3988, 70, 2727), (3958, 66, 2746)
else: cs, ts, cn, tn_ = (4046, 70, 2776), (4080, 65, 2754), (4046, 70, 2727), (4080, 65, 2746)
rows = [('남쪽에서 본 옆모습 (정면, z2761→북으로 처음 닿는 블록)', elev(A, 2761, 2730, -1), elev(B, 2761, 2730, -1)),
        ('북쪽에서 본 옆모습 (정면, z2739→남, 좌우 그대로 서→동)', elev(A, 2739, 2770, 1), elev(B, 2739, 2770, 1)),
        (f'남쪽 강가에서 본 눈높이 카메라 {cs}', eye(A, cs, ts), eye(B, cs, ts)),
        (f'북쪽 강가에서 본 눈높이 카메라 {cn}', eye(A, cn, tn_), eye(B, cn, tn_)),
        ('위에서 본 그림 (z2730–2770)', topv(A), topv(B))]
w = rows[0][1].width; H = 40+sum(r[1].height+26 for r in rows)
cv = Image.new('RGB', (w*2+30, H), (250, 250, 250)); dr = ImageDraw.Draw(cv)
nb = int((d['V'] != d['V0']).sum())
dr.text((10, 8), f'D1 다리 {side}쪽 머리 받침  x{xa}–{xb}  Y{ya}–{yb}  (왼쪽 전=지금 정본 / 오른쪽 후=시안, 바뀐 칸 전체 {nb})  눈금: Y 5칸, x 10칸', fill=(0, 0, 0), font=FT)
y = 36
for t, a, b in rows:
    dr.text((10, y), t+'  전', fill=(0, 0, 0), font=FS); dr.text((w+20, y), t+'  후', fill=(0, 0, 0), font=FS)
    cv.paste(a, (10, y+18)); cv.paste(b, (w+20, y+18)); y += a.height+26
p = WS/'Preview/15-2'/f'시안_D1받침_{side}.png'; cv.save(p); print(p)
