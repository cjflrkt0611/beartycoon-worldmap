"""엘프 고리 칸 설계: 같은 자리 눈높이 전/후(읽기만) + 지킬 곳 둘레 곧은 비탈 재기."""
import os, json, numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); PV = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-2'
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
d = np.load(os.path.join(HERE, '엘프/판독.npz')); s = np.load(os.path.join(HERE, '엘프/설계.npz'))
BX0, BZ0 = [int(v) for v in s['origin']]; G = s['G'].astype(float); NEW = s['NEW'].astype(float); PROT = s['PROT']
WAT, TREE = d['WAT'], d['TREE']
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
VIEWS = [('고리안에서_북동', 1010, 2930, 2, 305, '고리 안 들(1010,2930)에서 북동 테(봉우리 290°·안부 318°) — 하늘선이 테 마루'),
         ('고리안에서_남', 960, 2800, 2, 80, '고리 안 들(960,2800)에서 남쪽 테(봉우리 60°·안부 110°)'),
         ('고리안에서_서북', 1060, 2930, 2, 225, '고리 안 들(1060,2930)에서 서북 테(봉우리 235°·안부 262°)'),
         ('야영지에서_동', 707, 3005, 16, 0, '여행자 야영지(707,3005) 테 위 나무 위(눈 +16)에서 동쪽'),
         ('바깥서남에서_북동', 520, 3330, 2, 300, '서남 바깥 들(520,3330)에서 북동 — 바깥 가지 능선 215°')]
C0, C1 = col(G), col(NEW); outs = []
for nm, x, z, eh, yaw, t in VIEWS:
    a = render(G, C0, x, z, eh, yaw); b = render(NEW, C1, x, z, eh, yaw)
    can = Image.new('RGB', (a.width, a.height*2+70), 'white'); can.paste(a, (0, 30)); can.paste(b, (0, a.height+60))
    dr = ImageDraw.Draw(can); dr.text((6, 4), f'지금 — {t}, 눈높이', fill='black', font=FB); dr.text((6, a.height+34), '칸 설계', fill=(170, 0, 0), font=FB)
    p = os.path.join(PV, f'엘프고리_눈높이_{nm}.png'); can.save(p); outs.append(p); print(p)
# 지킬 곳 둘레 곧은 비탈: 지킬 곳 경계 0–20칸 안 바뀐 양 최대, 그리고 바뀐 양 등고선(2칸 간격)이 곧게 16칸 이상 이어지는 곳
Dl = NEW-G; dP = nd.distance_transform_edt(~PROT)
res = dict(지킬곳20칸안_바뀐양최대=int(np.abs(Dl[(dP > 0) & (dP <= 20)]).max()), 지킬곳20칸안_8칸넘게바뀐열=int(((dP > 0) & (dP <= 20) & (np.abs(Dl) > 8)).sum()))
# 곧은 줄: 새 지면 3칸↑ 턱 칸이 한 줄(가로·세로·대각)로 16칸 이상
step = np.zeros_like(G, bool)
for ax in (0, 1):
    dd_ = np.abs(np.diff(NEW, axis=ax)) >= 3; step |= np.pad(dd_, ((0, 1), (0, 0)) if ax == 0 else ((0, 0), (0, 1)))
step0 = np.zeros_like(G, bool)
for ax in (0, 1):
    dd_ = np.abs(np.diff(G, axis=ax)) >= 3; step0 |= np.pad(dd_, ((0, 1), (0, 0)) if ax == 0 else ((0, 0), (0, 1)))
CH = nd.binary_dilation(NEW != G, np.ones((3, 3), bool))
def straight(M):
    n = 0
    for k in [np.ones((1, 16), bool), np.ones((16, 1), bool), np.eye(16, dtype=bool), np.eye(16, dtype=bool)[::-1]]:
        n += int((nd.binary_erosion(M, k) & CH).sum())
    return n
res['곧은턱16칸_전'] = straight(step0 & CH); res['곧은턱16칸_후'] = straight(step & CH)
print(json.dumps(res, ensure_ascii=False)); json.dump(res, open(os.path.join(HERE, '엘프/눈높이_곧은재기.json'), 'w', encoding='utf8'), ensure_ascii=False)
