"""엘프 가지 능선 3판 그림(읽기만): e6 설계(가지/설계.npz)를 위·비스듬히·가지마다 가까이 전/후로 그림."""
import os, sys, json, numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
H_ = os.path.dirname(os.path.abspath(__file__)); PV = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\15-2'
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13)
s = np.load(os.path.join(H_, '설계.npz')); d = np.load(os.path.join(H_, '판독.npz')); stj = json.load(open(os.path.join(H_, '설계_수치.json'), encoding='utf8'))
G = s['G'].astype(float); NEW = s['NEW'].astype(float); BX0, BZ0 = [int(v) for v in s['origin']]; WAT = d['WAT']; TREE = d['TREE']
SZ, SX = G.shape; CX, CZ = 960, 2880; info = stj['가지']; CC, NIT, KK = 0.06, 10, 1.0
# 그림: 위 음영 전/후 + 비스듬히(남·북) 전/후
def hill(H):
    gz, gx = np.gradient(H); sl = np.hypot(gx, gz)
    C = np.zeros(H.shape+(3,)); C[:] = (0.42, 0.62, 0.30); C[sl > 1.6] = (0.55, 0.55, 0.53); C[TREE & (sl <= 1.6)] = (0.30, 0.50, 0.24)
    n = np.dstack([-gx, -np.ones_like(H)*1.5, -gz]); n /= np.linalg.norm(n, axis=2, keepdims=True); Lv = np.array([-0.5, -0.7, -0.5]); Lv /= np.linalg.norm(Lv)
    C = C*(np.clip((n*Lv).sum(2), 0, 1)*0.8+0.3)[..., None]; C[WAT] = (0.25, 0.45, 0.8); return np.clip(C, 0, 1)
def oblique(H, C, pitch=38):
    p = np.radians(pitch); nzr, W = H.shape; hmin = H.min()
    sy = np.arange(nzr)[:, None]*np.sin(p)-(H-hmin)*np.cos(p)/2
    sy = sy-sy.min()+10; Hs = int(sy.max())+4
    first = np.full((Hs, W), -1, np.int32); xs = np.arange(W)
    for zi in range(nzr): first[np.round(sy[zi]).astype(int), xs] = zi
    vis = np.maximum.accumulate(first, axis=0)
    img = np.ones((Hs, W, 3))*np.array([0.80, 0.87, 0.95]); ok = vis >= 0; yy, xx = np.nonzero(ok); img[yy, xx] = C[vis[yy, xx], xx]
    return Image.fromarray((img*255).astype(np.uint8))
k = 2; sl2 = (slice(None, None, k), slice(None, None, k))
A0, A1 = hill(G), hill(NEW)
tops = [Image.fromarray((a[sl2]*255).astype(np.uint8)) for a in (A0, A1)]
obs = []
for flip in (False, True):
    for H, A in ((G, A0), (NEW, A1)):
        Hh, Aa = (H[::-1, ::-1], A[::-1, ::-1]) if flip else (H, A)
        obs.append(oblique(Hh[sl2], Aa[sl2]))
W = tops[0].width; can = Image.new('RGB', (W*2+20, tops[0].height+obs[0].height+obs[2].height+120), 'white')
dr = ImageDraw.Draw(can); y = 30
dr.text((6, 4), '지금(엘프 고리 봉우리·안부 쓴 뒤)', fill='black', font=FB); dr.text((W+26, 4), '가지 능선 3판: 등줄기 + 물길 깎기 (칸 설계)', fill=(170, 0, 0), font=FB)
can.paste(tops[0], (0, y)); can.paste(tops[1], (W+20, y)); y += tops[0].height+10
for i in (0, 2):
    can.paste(obs[i], (0, y)); can.paste(obs[i+1], (W+20, y)); dr.text((6, y+2), '남쪽에서' if i == 0 else '북쪽에서', fill='black', font=FS); y += obs[i].height+10
q = lambda x, z: ((x-BX0)/k, 30+(z-BZ0)/k)
for g_ in info:
    t = np.radians(g_['각']); r = g_['절벽끝r']+60; px, py = q(CX+r*np.cos(t), CZ+r*np.sin(t))
    for off in (0, W+20): dr.text((px+off, py), f"{g_['각']}°", fill=(150, 0, 0), font=FS, stroke_width=2, stroke_fill='white')
out = os.path.join(PV, '엘프가지_3판_전체.png'); can.save(out); print(out)
# 가지마다 가까이(바깥에서 테 쪽을 봄): 가지가 보는 사람 쪽(아래)으로 오게 돌림
row = []
for g_ in info:
    t = np.radians(g_['각']); rm = g_['절벽끝r']+g_['길이']*0.35; cx_, cz_ = CX+rm*np.cos(t)-BX0, CZ+rm*np.sin(t)-BZ0; hw = 230
    z0_, z1_, x0_, x1_ = int(max(cz_-hw, 0)), int(min(cz_+hw, SZ)), int(max(cx_-hw, 0)), int(min(cx_+hw, SX))
    ims = []
    for H, A in ((G, A0), (NEW, A1)):
        Hc = H[z0_:z1_, x0_:x1_]; Ac = A[z0_:z1_, x0_:x1_]
        ang = g_['각']-90
        Hr = nd.rotate(Hc, ang, reshape=False, order=1, mode='nearest'); Ar = np.dstack([nd.rotate(Ac[..., c], ang, reshape=False, order=1, mode='nearest') for c in range(3)])
        c0 = Hr.shape[0]//2; hh = int(hw*0.7); Hr = Hr[c0-hh:c0+hh, c0-hh:c0+hh]; Ar = Ar[c0-hh:c0+hh, c0-hh:c0+hh]
        ims.append(oblique(Hr, np.clip(Ar, 0, 1), 32))
    row.append((g_['각'], ims))
Wc = row[0][1][0].width; Hc_ = max(im.height for _, ims in row for im in ims)
can = Image.new('RGB', (Wc*2+20, (Hc_+30)*len(row)+30), 'white'); dr = ImageDraw.Draw(can)
dr.text((6, 4), '가지마다 가까이: 왼쪽 지금 / 오른쪽 칸 설계 (가지가 보는 사람 쪽으로 뻗음, 높이 과장 없음)', fill='black', font=FB)
for i, (a, ims) in enumerate(row):
    y = 30+i*(Hc_+30); can.paste(ims[0], (0, y+22)); can.paste(ims[1], (Wc+20, y+22)); dr.text((6, y+2), f'{a}°', fill=(150, 0, 0), font=FB)
out = os.path.join(PV, '엘프가지_3판_가까이.png'); can.save(out); print(out)
