"""엘프 가지 능선 3판: 바깥 들에서 본 눈높이 전/후 + 곧은 턱 재기(읽기만)."""
import os, json, numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); PV = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-2'
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
d = np.load(os.path.join(HERE, '판독.npz')); s = np.load(os.path.join(HERE, '설계.npz')); st = json.load(open(os.path.join(HERE, '설계_수치.json'), encoding='utf8'))
BX0, BZ0 = [int(v) for v in s['origin']]; G = s['G'].astype(float); NEW = s['NEW'].astype(float); PROT = s['PROT']
WAT, TREE = d['WAT'], d['TREE']; CX, CZ = 960, 2880
def col(H):
    gz, gx = np.gradient(H); sl = np.hypot(gx, gz)
    C = np.zeros(H.shape+(3,)); C[:] = (0.42, 0.62, 0.30); C[sl > 2.5] = (0.55, 0.55, 0.53)
    C[TREE & (sl <= 2.5)] = (0.20, 0.40, 0.17)
    lam = np.clip(0.8+(-gx*0.5+gz*0.3)*0.08, 0.45, 1.25); C = C*lam[..., None]; C[WAT] = (0.25, 0.45, 0.80)
    return np.clip(C, 0, 1)
def render(H, C, ex, ez, eye_h, yaw, W=900, Hs=420, fov=90, far=900):
    img = np.ones((Hs, W, 3))*np.array([0.78, 0.86, 0.95]); ybuf = np.full(W, Hs)
    ang = np.radians(yaw)+np.radians(np.linspace(-fov/2, fov/2, W)); hz = Hs*0.66; f = (W/2)/np.tan(np.radians(fov/2))
    ey = H[int(ez-BZ0), int(ex-BX0)]+eye_h
    for dist in np.arange(2, far, 1.0):
        xs = ex+np.cos(ang)*dist; zs = ez+np.sin(ang)*dist
        xi = np.clip((xs-BX0).astype(int), 0, H.shape[1]-1); zi = np.clip((zs-BZ0).astype(int), 0, H.shape[0]-1)
        inb = (xs >= BX0) & (xs < BX0+H.shape[1]) & (zs >= BZ0) & (zs < BZ0+H.shape[0])
        h = H[zi, xi]; sy = (hz-(h-ey)*f/(dist*np.cos(np.radians(np.linspace(-fov/2, fov/2, W))))).astype(int)
        fog = min(dist/far, 1)*0.55
        for i in np.nonzero(inb & (sy < ybuf))[0]:
            top = max(sy[i], 0); img[top:ybuf[i], i] = C[zi[i], xi[i]]*(1-fog)+np.array([0.78, 0.86, 0.95])*fog; ybuf[i] = top
    return Image.fromarray((img*255).astype(np.uint8))
C0, C1 = col(G), col(NEW); outs = []
for g_ in st['가지']:
    a0 = g_['각']; t = np.radians(a0+18); r = g_['절벽끝r']+g_['길이']+90
    x, z = CX+r*np.cos(t), CZ+r*np.sin(t)
    x = float(np.clip(x, BX0+5, BX0+G.shape[1]-6)); z = float(np.clip(z, BZ0+5, BZ0+G.shape[0]-6))
    tx, tz = CX+(g_['절벽끝r']+g_['길이']*0.3)*np.cos(np.radians(a0)), CZ+(g_['절벽끝r']+g_['길이']*0.3)*np.sin(np.radians(a0))
    yaw = float(np.degrees(np.arctan2(tz-z, tx-x)))
    a = render(G, C0, x, z, 2, yaw, far=700); b = render(NEW, C1, x, z, 2, yaw, far=700)
    can = Image.new('RGB', (a.width, a.height*2+70), 'white'); can.paste(a, (0, 30)); can.paste(b, (0, a.height+60))
    dr = ImageDraw.Draw(can); dr.text((6, 4), f'지금 — 바깥 들({int(x)},{int(z)})에서 {a0}° 가지 쪽, 눈높이', fill='black', font=FB); dr.text((6, a.height+34), '가지 능선 3판 칸 설계', fill=(170, 0, 0), font=FB)
    p = os.path.join(PV, f'엘프가지_3판_눈높이_{a0}.png'); can.save(p); outs.append(p); print(p)
step = lambda H: np.pad(np.abs(np.diff(H, axis=0)) >= 3, ((0, 1), (0, 0))) | np.pad(np.abs(np.diff(H, axis=1)) >= 3, ((0, 0), (0, 1)))
CH = nd.binary_dilation(NEW != G, np.ones((9, 9), bool))
def straight(M):
    return sum(int((nd.binary_erosion(M, k) & CH).sum()) for k in [np.ones((1, 16), bool), np.ones((16, 1), bool), np.eye(16, dtype=bool), np.eye(16, dtype=bool)[::-1]])
res = dict(곧은턱16칸_전=straight(step(G) & CH), 곧은턱16칸_후=straight(step(NEW) & CH), 새곧은턱=straight(step(NEW) & ~step(G) & CH))
print(json.dumps(res, ensure_ascii=False)); json.dump(res, open(os.path.join(HERE, '눈높이_곧은재기.json'), 'w', encoding='utf8'), ensure_ascii=False)
