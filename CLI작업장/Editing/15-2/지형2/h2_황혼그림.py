"""황혼 남쪽 테 지금 모습(읽기만): 위에서 본 음영 + 가운데 들에서 북쪽을 본 눈높이 + 분화구 안에서 남쪽을 본 눈높이."""
import os, numpy as np, importlib.util
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); PV = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-2'
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
d = np.load(os.path.join(HERE, '황혼/남쪽판독.npz')); G = d['G'].astype(float); W = d['W']; TR = d['TR']; X0, Z0 = [int(v) for v in d['origin']]
CX, CZ = 2800, 1440
def col(H):
    gz, gx = np.gradient(H); sl = np.hypot(gx, gz)
    C = np.zeros(H.shape+(3,)); C[:] = (0.55, 0.45, 0.60); C[sl > 2.5] = (0.55, 0.55, 0.53); C[TR & (sl <= 2.5)] = (0.40, 0.25, 0.42)
    C = C*np.clip(0.8+(-gx*0.5+gz*0.3)*0.08, 0.45, 1.25)[..., None]; C[W] = (0.25, 0.45, 0.80); return np.clip(C, 0, 1)
def render(H, C, ex, ez, yaw, W_=900, Hs=420, fov=90, far=1000):
    img = np.ones((Hs, W_, 3))*np.array([0.78, 0.86, 0.95]); ybuf = np.full(W_, Hs); a_ = np.radians(np.linspace(-fov/2, fov/2, W_))
    ang = np.radians(yaw)+a_; hz = Hs*0.66; f = (W_/2)/np.tan(np.radians(fov/2)); ey = H[int(ez-Z0), int(ex-X0)]+2
    for dist in np.arange(2, far, 1.0):
        xs = ex+np.cos(ang)*dist; zs = ez+np.sin(ang)*dist
        inb = (xs >= X0) & (xs < X0+H.shape[1]-1) & (zs >= Z0) & (zs < Z0+H.shape[0]-1)
        xi = np.clip((xs-X0).astype(int), 0, H.shape[1]-1); zi = np.clip((zs-Z0).astype(int), 0, H.shape[0]-1)
        sy = (hz-(H[zi, xi]-ey)*f/(dist*np.cos(a_))).astype(int); fog = min(dist/far, 1)*0.55
        for i in np.nonzero(inb & (sy < ybuf))[0]:
            t = max(sy[i], 0); img[t:ybuf[i], i] = C[zi[i], xi[i]]*(1-fog)+np.array([0.78, 0.86, 0.95])*fog; ybuf[i] = t
    return Image.fromarray((img*255).astype(np.uint8))
C = col(G); ims = []
for ex, ez, yaw, t in [(2730, 2080, 270, '가운데 들(2730,2080)에서 북쪽 — 황혼 분화구 남쪽 테'), (2780, 1650, 95, '분화구 안(2780,1650)에서 남쪽 — 가운데 들 쪽')]:
    im = render(G, C, ex, ez, yaw); can = Image.new('RGB', (im.width, im.height+30), 'white'); can.paste(im, (0, 30))
    ImageDraw.Draw(can).text((6, 4), '지금 — '+t+', 눈높이', fill='black', font=FB); ims.append(can)
gz, gx = np.gradient(G); hs = np.clip(0.75+(-gx-gz)*0.05, 0.3, 1.2); top = np.dstack([hs*0.62, hs*0.52, hs*0.66]); top[W] = (0.25, 0.45, 0.8)
q = np.floor(G/10); e = (q != np.roll(q, 1, 0)) | (q != np.roll(q, 1, 1)); top[e] *= 0.7
ti = Image.fromarray((np.clip(top, 0, 1)*255).astype(np.uint8)); ti = ti.resize((ti.width*9//10, ti.height*9//10))
dr = ImageDraw.Draw(ti)
for a in (84, 112):
    r = np.radians(a); dr.line([((CX+300*np.cos(r)-X0)*0.9, (CZ+300*np.sin(r)-Z0)*0.9), ((CX+560*np.cos(r)-X0)*0.9, (CZ+560*np.sin(r)-Z0)*0.9)], fill=(255, 230, 0), width=3)
dr.text(((2700-X0)*0.9, (1900-Z0)*0.9), '이미 낮은 남쪽 테\n84–112°, Y87–98', fill='white', font=FB, stroke_width=3, stroke_fill='black')
dr.text(((2505-X0)*0.9, (1873-Z0)*0.9), '분홍 샘', fill='white', font=FS, stroke_width=3, stroke_fill='black')
dr.text(((CX-X0)*0.9, (CZ-Z0)*0.9), '분화구 안', fill='white', font=FS, stroke_width=3, stroke_fill='black')
Wd = max(ti.width, ims[0].width); can = Image.new('RGB', (ti.width+ims[0].width+10, max(ti.height+30, ims[0].height*2)), 'white')
can.paste(ti, (0, 30)); ImageDraw.Draw(can).text((6, 4), '황혼 분화구 지금(위에서, 등고선 10칸, 노란 선 = 낮은 남쪽 테 양 끝)', fill='black', font=FB)
can.paste(ims[0], (ti.width+10, 0)); can.paste(ims[1], (ti.width+10, ims[0].height))
p = os.path.join(PV, '황혼남쪽테_지금.png'); can.save(p); print(p)
