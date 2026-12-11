"""가운데 들 새 길: 길에서 보이는 목표(삼각형 법칙 확인) + 눈높이 전/후 그림 (읽기만).
python -I -X utf8 p3_가운데들길_시선.py"""
import sys, json, math
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\설계시안')
import c0_공통 as C
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
d = np.load(C.HERE/'판독_가운데들.npz'); X0, Z0, X1, Z1 = [int(v) for v in d['box']]
HG = d['hg'].astype(np.float32); VY = d['vy'].astype(np.float32); RGB = d['rgb']
s = np.load(C.HERE/'설계_가운데들길.npz'); ROAD = s['ROAD']; STEP1 = s['STEP1']
J = json.load(open(C.HERE/'설계_가운데들길.json', encoding='utf8'))
SZ, SX = HG.shape
def topy(x, z, r):
    a, b = z-Z0, x-X0; w = VY[max(a-r, 0):a+r+1, max(b-r, 0):b+r+1]; return float(w.max())
TG = [('거인 뼈', 2740, 2088, 60), ('큰 구멍 테', 3230, 2324, 30), ('부러진 망루', 1962, 2172, 12), ('무너진 성문', 2401, 2557, 30), ('영묘', 2134, 2722, 15),
      ('길가 기사 성상', 3055, 2031, 10), ('전망 망루 1', 3715, 2643, 10), ('순례자 제단', 2636, 2395, 10), ('거석 고리', 2955, 2410, 20),
      ('진입로 망루', 3575, 2870, 15), ('위 못', 3468, 2359, 3), ('아래 못', 3388, 2464, 3), ('옛 석재 바닥', 2280, 2180, 20), ('로비 고원 북쪽 절벽', 3050, 2760, 25)]
TG = [(n, x, z, topy(x, z, r)) for n, x, z, r in TG]
def los(ex, ez, ey, tx, tz, ty):
    L_ = math.hypot(tx-ex, tz-ez); n = int(L_/2)
    if n < 2: return True
    t = np.linspace(0, 1, n)[1:-1]; xs = (ex+(tx-ex)*t).astype(int)-X0; zs = (ez+(tz-ez)*t).astype(int)-Z0
    ok = (xs >= 0) & (xs < SX) & (zs >= 0) & (zs < SZ)
    h = VY[zs.clip(0, SZ-1), xs.clip(0, SX-1)]; line = ey+(ty-ey)*t
    return bool(((h <= line+0.3) | ~ok).all())
out = {}
strip_imgs = []
for r in J['노선']:
    cl = np.array(r['중심선']); n = len(cl); step = 6
    idx = np.arange(0, n, step); vis = np.zeros((len(TG), len(idx)), np.int8)
    for j, i in enumerate(idx):
        x, z = cl[i]; ey = HG[z-Z0, x-X0]+1.62
        for k, (nm, tx, tz, ty) in enumerate(TG):
            dist = math.hypot(tx-x, tz-z)
            if dist > 420: vis[k, j] = -1; continue
            vis[k, j] = 1 if los(x, z, ey, tx, tz, ty-0.5) else 0
    # 드러남(가렸다 보임) 횟수
    rep = {}
    for k, (nm, *_ ) in enumerate(TG):
        v = vis[k]; seen = (v == 1)
        if not seen.any(): continue
        rev = int(((v[1:] == 1) & (v[:-1] == 0)).sum())
        rep[nm] = dict(보이는비율=round(float(seen.mean()), 2), 드러남횟수=rev, 처음보이는길칸=int(idx[np.argmax(seen)]))
    out[r['이름']] = rep
    # 띠 그림
    cw = 2; W_ = len(idx)*cw+170; H_ = len(TG)*18+40
    im = Image.new('RGB', (W_, H_), 'white'); dr = ImageDraw.Draw(im)
    dr.text((5, 4), f"{r['이름']}: 길 따라(왼쪽 = 들머리, {n}칸) 보이는 목표 — 초록 보임 / 회색 가려짐 / 흰색 420칸 밖", fill='black', font=FS)
    for k, (nm, *_ ) in enumerate(TG):
        y = 30+k*18; dr.text((4, y), nm, fill='black', font=FS)
        for j in range(len(idx)):
            c = (60, 170, 80) if vis[k, j] == 1 else (190, 190, 190) if vis[k, j] == 0 else (255, 255, 255)
            dr.rectangle([165+j*cw, y+2, 165+j*cw+cw-1, y+14], fill=c)
    # 들를 점 표시
    for (pn, _, _), (px, pz) in zip(r['점'], r['실제점']):
        dd = np.hypot(cl[:, 0]-px, cl[:, 1]-pz); i = int(dd.argmin()); xg = 165+(i//step)*cw
        dr.line([xg, 26, xg, H_], fill=(230, 60, 160), width=1)
    strip_imgs.append(im)
H = sum(i.size[1] for i in strip_imgs); W = max(i.size[0] for i in strip_imgs)
can = Image.new('RGB', (W, H), 'white'); y = 0
for i in strip_imgs: can.paste(i, (0, y)); y += i.size[1]
can.save(C.PV/'설계시안_가운데들길_시선띠.png')
json.dump(dict(목표=[(n, x, z, ty) for n, x, z, ty in TG], 노선=out), open(C.HERE/'시선_가운데들길.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
# ---------------- 눈높이 전/후
def render(H, Cc, ex, ez, eye_h, yaw, W=860, Hs=420, fov=80, far=700):
    sky = np.array([0.78, 0.86, 0.95]); img = np.ones((Hs, W, 3))*sky; ybuf = np.full(W, Hs)
    rel = np.radians(np.linspace(-fov/2, fov/2, W)); ang = np.radians(yaw)+rel; hz = Hs*0.55; f = (W/2)/np.tan(np.radians(fov/2))
    ey = HG[int(ez-Z0), int(ex-X0)]+1+eye_h
    for dist in np.arange(3.0, far, 1.0):
        xs = ex+np.cos(ang)*dist; zs = ez+np.sin(ang)*dist
        xi = np.clip((xs-X0).astype(int), 0, SX-1); zi = np.clip((zs-Z0).astype(int), 0, SZ-1)
        h = H[zi, xi]; sy = (hz-(h-ey)*f/(dist*np.cos(rel))).astype(int)
        fog = min(dist/far, 1)*0.55
        for i in np.nonzero(sy < ybuf)[0]:
            top = max(sy[i], 0); img[top:ybuf[i], i] = Cc[zi[i], xi[i]]*(1-fog)+sky*fog; ybuf[i] = top
    return Image.fromarray((np.clip(img, 0, 1)*255).astype(np.uint8))
C0 = C.shade_rgb(RGB, VY).astype(np.float32)/255
C1 = C0.copy(); C1[ROAD] = (0.62, 0.48, 0.25); C1[STEP1] = (0.48, 0.32, 0.24)
# 길 칸은 땅 높이(잎 아래)로 보이게
H0 = VY+1; H1 = np.where(ROAD, HG+0.94, VY+1)
def vat(ri, frac, tx, tz, t):
    cl = J['노선'][ri]['중심선']; x, z = cl[int(frac*(len(cl)-1))]
    return (t, x, z, 1.62, int(round(math.degrees(math.atan2(tz-z, tx-x))) % 360))
VIEWS = [vat(0, 0.36, 3230, 2324, '동 노선: 북쪽 언덕을 돌아 나오면 남서쪽에 큰 구멍·벼랑이 드러남'),
         vat(0, 0.555, 3700, 2600, '동 노선: 위 못 동쪽 물가에서 남동쪽(진입로 망루·로비 고원 동쪽)을 봄'),
         vat(0, 0.66, 3440, 2330, '동 노선: 벼랑 밑에서 북쪽, 길이 무너진 풀 비탈로 벼랑 위에 오름'),
         vat(1, 0.80, 2740, 2088, '서 노선: 가운데 구릉 등성이에서 북동쪽(거인 뼈)을 봄'),
         vat(1, 0.22, 1962, 2172, '서 노선: 북서 구릉 등성이를 걸으며 남서쪽(부러진 망루)을 봄')]
rows = []
for t, ex, ez, eh, yaw in VIEWS:
    # 가장 가까운 길 칸으로 붙임
    zz, xx = np.nonzero(ROAD[max(ez-Z0-15, 0):ez-Z0+16, max(ex-X0-15, 0):ex-X0+16])
    if len(zz):
        k = np.argmin((zz-15)**2+(xx-15)**2); ez = int(zz[k]+max(ez-Z0-15, 0)+Z0); ex = int(xx[k]+max(ex-X0-15, 0)+X0)
    a = render(H0, C0, ex, ez, eh, yaw); b = render(H1, C1, ex, ez, eh, yaw)
    im = Image.new('RGB', (1740, 470), 'white'); im.paste(a, (0, 44)); im.paste(b, (880, 44)); dr = ImageDraw.Draw(im)
    dr.text((5, 6), f'지금 — {t}', fill='black', font=FS)
    dr.text((885, 6), f'시안(새 흙길) — /tp @s {ex} {int(HG[ez-Z0, ex-X0])+1} {ez}  게임 방향(F3 yaw) {((yaw-90+180)%360)-180}°', fill='darkred', font=FS)
    rows.append(im)
eye = Image.new('RGB', (1740, 470*len(rows)), 'white')
for i, im in enumerate(rows): eye.paste(im, (0, 470*i))
eye.save(C.PV/'설계시안_가운데들길_눈높이.png'); print('그림 끝')
json.dump([dict(설명=t, x=ex, z=ez, 방향=yaw) for t, ex, ez, eh, yaw in VIEWS], open(C.HERE/'눈높이자리_가운데들길.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
