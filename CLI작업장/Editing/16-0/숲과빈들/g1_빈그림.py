"""16-0 가운데 들 빈3·빈4 칸 설계 그림(읽기만, 15-2 h1_그림.py 복사): 위에서 본 전/후/차이, 눈높이 전/후, 단면.
python -I -X utf8 g1_빈그림.py 빈3|빈4
설계 높이(NEW)가 아니라 '칸' 단계에서 얹은 뒤 땅 높이(얹은뒤_땅높이.npy)가 있으면 그것으로 그림."""
import os, sys, json, numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
REGN = sys.argv[1]; FOLD = REGN; TAGV = ''
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), FOLD); PV = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0'
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 20); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 15)
s = np.load(os.path.join(HERE, '설계.npz')); S_ = s; st = json.load(open(os.path.join(HERE, '설계_수치.json'), encoding='utf8'))
BX0, BZ0 = [int(v) for v in s['origin']]; G = s['G'].astype(float); NEW = s['NEW'].astype(float); PROT = s['PROT']; WLV = s['WLV']; RK = s['ROCKM']
WAT, TREE, ART = s['WAT'], s['TREE'], s['ART']; SZ, SX = G.shape
if os.path.exists(os.path.join(HERE, '얹은뒤_땅높이.npy')): NEW = np.load(os.path.join(HERE, '얹은뒤_땅높이.npy')).astype(float)
PW = WLV > -999
def col(H, after):
    gz, gx = np.gradient(H); sl = np.hypot(gx, gz)
    C = np.zeros(H.shape+(3,)); C[:] = (0.42, 0.62, 0.30); C[sl > 2.5] = (0.56, 0.55, 0.52)
    C[TREE & (sl <= 2.5)] = (0.20, 0.40, 0.17)
    if after:
        C[RK] = (0.47, 0.47, 0.47)
        if 'MUDB' in S_: C[S_['MUDB']] = (0.36, 0.30, 0.26); C[S_['SUG']] = (0.55, 0.75, 0.35)
    lam = np.clip(0.8+(-gx*0.5+gz*0.3)*0.08, 0.45, 1.25); C = C*lam[..., None]
    C[WAT] = (0.25, 0.45, 0.80); C[ART] = (0.35, 0.33, 0.33)
    if after: C[PW] = (0.22, 0.42, 0.82); C[S_['LILY']] = (0.2, 0.55, 0.2)
    return np.clip(C, 0, 1)
def surf(H, after):
    return np.where(PW, WLV, H).astype(float) if after else H
def render(H, C, ex, ez, eye_h, yaw, W=900, Hs=430, fov=80, far=1000, vx=1.0):
    sky = np.array([0.78, 0.86, 0.95]); img = np.ones((Hs, W, 3))*sky; ybuf = np.full(W, Hs)
    rel = np.radians(np.linspace(-fov/2, fov/2, W)); ang = np.radians(yaw)+rel; hz = Hs*0.62; f = (W/2)/np.tan(np.radians(fov/2))
    ey = H[int(ez-BZ0), int(ex-BX0)]+eye_h
    for dist in np.arange(2, far, 1.0):
        xs = ex+np.cos(ang)*dist; zs = ez+np.sin(ang)*dist
        xi = np.clip((xs-BX0).astype(int), 0, SX-1); zi = np.clip((zs-BZ0).astype(int), 0, SZ-1)
        inb = (xs >= BX0) & (xs < BX0+SX) & (zs >= BZ0) & (zs < BZ0+SZ)
        h = H[zi, xi]; sy = (hz-(h-ey)*vx*f/(dist*np.cos(rel))).astype(int)
        fog = min(dist/far, 1)*0.5
        for i in np.nonzero(inb & (sy < ybuf))[0]:
            top = max(sy[i], 0); img[top:ybuf[i], i] = C[zi[i], xi[i]]*(1-fog)+sky*fog; ybuf[i] = top
    return Image.fromarray((img*255).astype(np.uint8))
# ---------------- 위에서 본 전/후/차이
def shade(H, after):
    C = col(H, after); return Image.fromarray((C*255).astype(np.uint8))
k = 0.75 if max(SX, SZ) > 900 else 0.9
w_, h_ = int(SX*k), int(SZ*k)
A = shade(G, False).resize((w_, h_)); B = shade(surf(NEW, True), True).resize((w_, h_))
D = NEW-G; Dc = np.ones((SZ, SX, 3))*0.93
Dc[D > 0] = (np.array([1, 0.93, 0.93])-np.clip(D[D > 0, None]/14, 0, 1)*np.array([0, 0.75, 0.75]))
Dc[D < 0] = (np.array([0.93, 0.93, 1])-np.clip(-D[D < 0, None]/12, 0, 1)*np.array([0.75, 0.75, 0]))
Dc[PW] = (0.2, 0.75, 0.95); Dc[RK] = (0.3, 0.3, 0.3); Dc[PROT & ~PW] = Dc[PROT & ~PW]*0.85
Dc = Image.fromarray((np.clip(Dc, 0, 1)*255).astype(np.uint8)).resize((w_, h_))
top = Image.new('RGB', (w_*3+40, h_+110), 'white'); dr = ImageDraw.Draw(top)
for i, (im, t) in enumerate(((A, '지금'), (B, '시안(칸 설계)'), (Dc, '차이: 빨강 올림(진할수록 +14), 파랑 깎음(−12), 하늘 못, 검정 바위'))):
    top.paste(im, (10+i*(w_+10), 40)); dr.text((10+i*(w_+10), 8), t, fill='black', font=FB if i < 2 else FS)
def P(x, z, i=1): return (10+i*(w_+10)+(x-BX0)*k, 40+(z-BZ0)*k)
for i in (0, 1, 2):
    for x in range((BX0//100+1)*100, BX0+SX, 100):
        dr.line([P(x, BZ0, i), P(x, BZ0+8, i)], fill='black'); dr.text(P(x-14, BZ0+8, i), str(x), fill='black', font=FS) if x % 200 == 0 else None
    for z in range((BZ0//100+1)*100, BZ0+SZ, 100):
        dr.line([P(BX0, z, i), P(BX0+8, z, i)], fill='black'); dr.text(P(BX0+10, z-9, i), str(z), fill='black', font=FS) if z % 200 == 0 else None
VIEWS = {'빈3': [('남쪽 언덕 비탈에서 북쪽 못 무리(가운데)를 내려다봄', 1470, 1945, 2, 268), ('길 남쪽 들에서 북서쪽 못 무리를 봄', 1430, 1700, 2, 245),
                 ('동쪽 열린 들에서 서쪽 젖은 들을 봄', 1800, 1800, 2, 185)],
         '빈4': [('윗단 가장자리에서 동쪽(영묘·성문 쪽)을 내려다봄', 1775, 2680, 2, 5), ('아랫단 들(남동)에서 북서쪽 벼랑을 봄', 1900, 2760, 2, 225),
                 ('북쪽에서 남쪽으로 벼랑 줄을 따라 봄', 1985, 2450, 2, 120)]}
for i_, (t, ex, ez, eh, yaw) in enumerate(VIEWS[REGN]):
    for i in (0, 1):
        x0, z0 = P(ex, ez, i); dr.ellipse([x0-6, z0-6, x0+6, z0+6], outline='magenta', width=3)
        a = np.radians(yaw); dr.line([x0, z0, x0+np.cos(a)*45, z0+np.sin(a)*45], fill='magenta', width=3); dr.text((x0+8, z0-22), str(i_+1), fill='magenta', font=FB)
dr.text((10, h_+50), f"{REGN}: 바뀐 열 {st['바뀐열']:,} (올림 {st['올림열']:,}, 최대 +{st['올림최대']} / 깎음 {st['깎음열']:,}, 최대 −{st['깎음최대']}), 못 {st['못칸']:,}칸, 바위 {st['바위칸']:,}칸. "
        f"지킬 곳 바뀜 {sum(st['지킬곳_바뀐열'].values())}, 물 샘 {st['물샘']}, 새 닫힌 웅덩이(2칸↑) {st['새닫힌웅덩이_2칸이상']}, 새 곧은 턱 {st['곧은턱16칸']['새로']}. 분홍 동그라미 = 눈높이 그림 자리·방향", fill='black', font=FS)
top.save(os.path.join(PV, f'숲과빈들_{REGN}_위.png'))
# ---------------- 눈높이 전/후
C0, C1 = col(G, False), col(NEW, True); H0, H1 = G, surf(NEW, True)
rows = []
for i_, (t, ex, ez, eh, yaw) in enumerate(VIEWS[REGN]):
    a = render(H0, C0, ex, ez, eh, yaw); b = render(H1, C1, ex, ez, eh, yaw)
    im = Image.new('RGB', (1820, 480), 'white'); im.paste(a, (0, 45)); im.paste(b, (920, 45)); dd = ImageDraw.Draw(im)
    dd.text((5, 8), f'{i_+1}. 지금 — {t}  (/tp @s {ex} {int(G[ez-BZ0, ex-BX0])+eh} {ez}, 높이 과장 없음)', fill='black', font=FS)
    dd.text((925, 8), f'{i_+1}. 시안', fill='darkred', font=FB); rows.append(im)
eye = Image.new('RGB', (1820, 480*len(rows)), 'white')
for i, im in enumerate(rows): eye.paste(im, (0, 480*i))
eye.save(os.path.join(PV, f'숲과빈들_{REGN}_눈높이.png'))
print('그림', os.path.join(PV, f'숲과빈들_{REGN}_위.png'), os.path.join(PV, f'숲과빈들_{REGN}_눈높이.png'))
# ---------------- 단면(빈1: 구멍에서 동쪽으로 벼랑을 가로질러 / 빈2: 구릉 긴 축을 따라)
CUTS = {'빈3': [('큰 못 동서', 1420, 1845, 0, 180), ('북쪽 못 남북', 1505, 1480, 90, 160), ('서쪽 못 무리 대각', 1330, 1700, 40, 260)],
        '빈4': [('벼랑 가로질러(북서→남동) 남쪽', 1640, 2690, 40, 260), ('가로질러 가운데', 1730, 2580, 40, 260), ('가로질러 북쪽', 1830, 2500, 40, 240)]}
cw, chh = 600, 260; cut = Image.new('RGB', (cw*3+40, chh+60), 'white'); dc = ImageDraw.Draw(cut)
for i, (t, x0, z0, a, Lc) in enumerate(CUTS[REGN]):
    r = np.arange(0, Lc); xs = np.clip((x0+np.cos(np.radians(a))*r-BX0).astype(int), 0, SX-1); zs = np.clip((z0+np.sin(np.radians(a))*r-BZ0).astype(int), 0, SZ-1)
    g0, g1 = G[zs, xs], NEW[zs, xs]; wl = WLV[zs, xs]
    lo, hi = min(g0.min(), g1.min())-3, max(g0.max(), g1.max())+3; sy = (chh-30)/max(hi-lo, 20)
    ox = 10+i*(cw+10); P_ = lambda k, h: (ox+k*(cw-20)/Lc, 40+(hi-h)*sy)
    for k in range(Lc-1):
        dc.line([P_(k, g0[k]), P_(k+1, g0[k+1])], fill=(150, 150, 150), width=2)
        dc.line([P_(k, g1[k]), P_(k+1, g1[k+1])], fill=(180, 30, 30), width=2)
        if wl[k] > -999: dc.line([P_(k, wl[k]), P_(k+1, wl[k])], fill=(40, 90, 220), width=3)
    dc.text((ox, 8), f'{t} (회색 지금, 빨강 시안, 파랑 못 물) 세로 {sy:.1f}배', fill='black', font=FS)
    for h in range(int(lo)//5*5+5, int(hi), 5): dc.text((ox+cw-40, P_(0, h)[1]-8), str(h), fill='gray', font=FS)
cut.save(os.path.join(PV, f'숲과빈들_{REGN}_단면.png'))
