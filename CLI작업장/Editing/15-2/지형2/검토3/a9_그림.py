"""독립 검토 a9: 설계자 그림에 없는 자리에서 눈높이 전/후(구멍 테두리에서 동쪽, 벼랑 마루, 북쪽 골 끝, 높은 곳 조감) + 확대 위 그림(골 바닥 칠·벼랑). 읽기만, 그림은 검토3 폴더에."""
import os, json, numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE)
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
def loadr(r):
    d = np.load(os.path.join(UP, r, '판독.npz')); s = np.load(os.path.join(UP, r, '설계.npz'))
    return d, s
def colors(H, d, s, after):
    G = s['G']; WAT, TREE, ART = d['WAT'], d['TREE'], d['ART']
    Hp = np.pad(H, 1, mode='edge'); steep = np.maximum(np.abs(Hp[2:, 1:-1]-Hp[:-2, 1:-1]), np.abs(Hp[1:-1, 2:]-Hp[1:-1, :-2]))
    C = np.zeros(H.shape+(3,)); C[:] = (0.42, 0.62, 0.30)
    C[steep >= 4] = (0.52, 0.52, 0.52)
    C[TREE & (np.abs(H-G) < 1)] = (0.20, 0.40, 0.17)
    if after:
        bed = s['BED'] & (steep <= 3); cn = s['CDN']
        C[bed & (cn > 0.45)] = (0.56, 0.53, 0.50); C[bed & (cn > -0.2) & (cn <= 0.45)] = (0.45, 0.35, 0.24)
        C[s['ROCKM']] = (0.47, 0.47, 0.47)
    gz, gx = np.gradient(H.astype(float)); lam = np.clip(0.85+(-gx*0.5+gz*0.35)*0.12, 0.45, 1.25); C = C*lam[..., None]
    C[WAT] = (0.25, 0.45, 0.80); C[ART] = (0.30, 0.28, 0.28)
    if after: C[s['WLV'] > -999] = (0.22, 0.42, 0.82)
    return np.clip(C, 0, 1)
def render(H, C, BX0, BZ0, ex, ez, eye_h, yaw, pitch=0.0, W=860, Hs=400, fov=80, far=700, eye_abs=None):
    SZ, SX = H.shape; sky = np.array([0.78, 0.86, 0.95]); img = np.ones((Hs, W, 3))*sky; ybuf = np.full(W, Hs)
    rel = np.radians(np.linspace(-fov/2, fov/2, W)); ang = np.radians(yaw)+rel; f = (W/2)/np.tan(np.radians(fov/2)); hz = Hs*0.55+np.tan(np.radians(pitch))*f
    ey = (H[int(ez-BZ0), int(ex-BX0)]+eye_h) if eye_abs is None else eye_abs
    for dist in np.arange(1.5, far, 0.75):
        xs = ex+np.cos(ang)*dist; zs = ez+np.sin(ang)*dist
        xi = np.clip((xs-BX0).astype(int), 0, SX-1); zi = np.clip((zs-BZ0).astype(int), 0, SZ-1)
        inb = (xs >= BX0) & (xs < BX0+SX) & (zs >= BZ0) & (zs < BZ0+SZ)
        h = H[zi, xi]+1; sy = (hz-(h-ey)*f/(dist*np.cos(rel))).astype(int); fog = min(dist/far, 1)*0.45
        for i in np.nonzero(inb & (sy < ybuf))[0]:
            top = max(sy[i], 0); img[top:ybuf[i], i] = C[zi[i], xi[i]]*(1-fog)+sky*fog; ybuf[i] = top
    return Image.fromarray((img*255).astype(np.uint8))
VIEWS = {'빈1': [('구멍 테두리(난간 밖)에서 동쪽을 봄', 3262, 2318, 2, 0, 0, None), ('구멍 테두리에서 남동쪽 벼랑 마루를 봄', 3250, 2350, 2, 45, 0, None),
                 ('북쪽 골 끝(구멍 앞 평지)에서 골 위쪽(북)을 봄', 3245, 2265, 2, -95, 0, None), ('북동 언덕 위 높은 곳에서 남쪽 벼랑 전체를 내려다봄', 3420, 2120, 30, 95, -12, None),
                 ('벼랑 밑(동쪽 내려앉은 땅) 남쪽 끝에서 북쪽 벼랑 줄을 봄', 3330, 2600, 2, -75, 0, None)],
         '빈2': [('가운데 빈 들(석재 바닥 동쪽)에서 남쪽 구릉을 봄', 2340, 2250, 2, 100, 0, None), ('가운데 구릉 꼭대기에서 북서를 봄', 2330, 2420, 2, -150, 0, None),
                 ('북서 구릉과 북 구릉 사이에서 동쪽을 봄', 2290, 2140, 2, -20, 0, None)]}
for r in ('빈1', '빈2'):
    d, s = loadr(r); BX0, BZ0 = [int(v) for v in s['origin']]; G = s['G'].astype(float); N = s['NEW'].astype(float); PW = s['WLV'] > -999
    H1 = np.where(PW, s['WLV'], N).astype(float)
    C0, C1 = colors(G, d, s, False), colors(H1, d, s, True)
    rows = []
    for i_, (t, ex, ez, eh, yaw, pitch, ea) in enumerate(VIEWS[r]):
        a = render(G, C0, BX0, BZ0, ex, ez, eh, yaw, pitch); b = render(H1, C1, BX0, BZ0, ex, ez, eh, yaw, pitch)
        im = Image.new('RGB', (1740, 440), 'white'); im.paste(a, (0, 36)); im.paste(b, (880, 36)); dd = ImageDraw.Draw(im)
        dd.text((5, 6), f'{i_+1}. 지금 — {t} (/tp @s {ex} {int(G[ez-BZ0, ex-BX0])+eh} {ez}, 방향 {yaw}°)', fill='black', font=FS); dd.text((885, 6), f'{i_+1}. 시안', fill='darkred', font=FB)
        rows.append(im)
    big = Image.new('RGB', (1740, 440*len(rows)), 'white')
    for i, im in enumerate(rows): big.paste(im, (0, 440*i))
    big.save(os.path.join(HERE, f'검토_{r}_눈높이_다른자리.png'))
# 확대 위 그림(빈1 북쪽 골, 벼랑 북쪽 절반)
d, s = loadr('빈1'); BX0, BZ0 = [int(v) for v in s['origin']]; G = s['G'].astype(float); N = s['NEW'].astype(float); PW = s['WLV'] > -999
H1 = np.where(PW, s['WLV'], N).astype(float); C1 = colors(H1, d, s, True); C0 = colors(G, d, s, False)
for nm_, (x0, z0, x1, z1), k in (('북쪽골', (3200, 1980, 3520, 2310), 3), ('벼랑', (3240, 2180, 3520, 2600), 2)):
    sl = (slice(z0-BZ0, z1-BZ0), slice(x0-BX0, x1-BX0))
    A = Image.fromarray((C0[sl]*255).astype(np.uint8)).resize(((x1-x0)*k, (z1-z0)*k), Image.NEAREST)
    B = Image.fromarray((C1[sl]*255).astype(np.uint8)).resize(((x1-x0)*k, (z1-z0)*k), Image.NEAREST)
    # 등고선(2칸 간격) 덧그림
    can = Image.new('RGB', (A.size[0]*2+20, A.size[1]+40), 'white'); can.paste(A, (0, 30)); can.paste(B, (A.size[0]+20, 30)); dr = ImageDraw.Draw(can)
    dr.text((5, 5), f'지금 ({x0},{z0})–({x1},{z1}), 1칸={k}px', fill='black', font=FS); dr.text((A.size[0]+25, 5), '시안: 갈색 거친 흙, 회갈 자갈, 회색 바위·4칸↑ 면, 파랑 못', fill='darkred', font=FS)
    for x in range((x0//50+1)*50, x1, 50):
        for off in (0, A.size[0]+20): dr.line([(off+(x-x0)*k, 30), (off+(x-x0)*k, 36)], fill='black'); dr.text((off+(x-x0)*k+2, 30), str(x), fill='black', font=FS)
    for z in range((z0//50+1)*50, z1, 50):
        for off in (0, A.size[0]+20): dr.line([(off, 30+(z-z0)*k), (off+6, 30+(z-z0)*k)], fill='black'); dr.text((off+8, 30+(z-z0)*k-8), str(z), fill='black', font=FS)
    can.save(os.path.join(HERE, f'검토_빈1_확대_{nm_}.png'))
print('끝')
