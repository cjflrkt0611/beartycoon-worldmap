"""검토2보정 그림(읽기만): 위에서 본 전/후·차이, 눈높이 전/후, 만 바이옴 칸. → CLI작업장/Preview/16-0/검토2보정_*.png
python -I -X utf8 g1_그림.py"""
import json
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).parent; PV = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0'); PV.mkdir(parents=True, exist_ok=True)
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 18); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 14)
D = np.load(HERE/'설계_검토2보정.npz', allow_pickle=True)
MAT = {'grass_block': (0.42, 0.62, 0.30), 'sand': (0.86, 0.80, 0.58), 'gravel': (0.55, 0.53, 0.52), 'stone': (0.52, 0.52, 0.52), 'calcite': (0.88, 0.88, 0.84),
       'tuff': (0.42, 0.43, 0.38), 'andesite': (0.58, 0.58, 0.58), 'cobblestone': (0.45, 0.45, 0.45), 'mossy_cobblestone': (0.40, 0.48, 0.38),
       'dirt': (0.50, 0.37, 0.25), 'coarse_dirt': (0.47, 0.35, 0.24), 'podzol': (0.42, 0.30, 0.18), 'moss_block': (0.36, 0.50, 0.22), 'clay': (0.62, 0.65, 0.72),
       'mud': (0.30, 0.27, 0.26), 'rooted_dirt': (0.55, 0.42, 0.30), 'snow_block': (0.95, 0.95, 0.97)}
def colors(s, k):
    H = D[f'{s}_H{k}'].astype(float); G = D[f'{s}_G{k}']; T = D[f'{s}_T{k}']
    C = np.zeros(H.shape+(3,)); C[:] = (0.45, 0.58, 0.33)
    for n, c in MAT.items(): C[T == n] = c
    gz, gx = np.gradient(H); lam = np.clip(0.85+(-gx*0.6+gz*0.35)*0.09, 0.45, 1.3); C = C*lam[..., None]
    W = H > G; C[W] = np.stack([0.18+0*H, 0.38+0.002*(H-62), 0.78+0*H], -1)[W]
    return H, np.clip(C, 0, 1)
def crop(a, s, x0, z0, x1, z1):
    X0, Z0 = D[s+'_o']; return a[z0-Z0:z1-Z0+1, x0-X0:x1-X0+1]
def top3(s, box, title, fn, k=4, marks=()):
    x0, z0, x1, z1 = box
    H0, C0 = colors(s, 0); H1, C1 = colors(s, 1)
    A, B = crop(C0, s, *box), crop(C1, s, *box); dH = crop(H1-H0, s, *box)
    Dc = np.ones(dH.shape+(3,))*0.93
    Dc[dH > 0] = np.array([1, 0.93, 0.93])-np.clip(dH[dH > 0, None]/6, 0, 1)*np.array([0, 0.75, 0.75])
    Dc[dH < 0] = np.array([0.93, 0.93, 1])-np.clip(-dH[dH < 0, None]/6, 0, 1)*np.array([0.75, 0.75, 0])
    ims = [Image.fromarray((x*255).astype(np.uint8)).resize((x.shape[1]*k, x.shape[0]*k), Image.NEAREST) for x in (A, B, Dc)]
    w_, h_ = ims[0].size
    out = Image.new('RGB', (w_*3+40, h_+80), 'white'); dr = ImageDraw.Draw(out)
    dr.text((10, 6), title, fill='black', font=FB)
    for i, (im, t) in enumerate(zip(ims, ('전(지금 정본)', '후(칸 설계)', '차이: 빨강 올림·파랑 깎음(진할수록 6칸)'))):
        out.paste(im, (10+i*(w_+10), 56)); dr.text((10+i*(w_+10), 34), t, fill='black', font=FS)
        for x in range((x0//10+1)*10, x1+1, 10):
            px = 10+i*(w_+10)+(x-x0)*k; dr.line([(px, 56), (px, 62)], fill='black')
            if x % 20 == 0: dr.text((px-14, 56+h_-16), str(x), fill='black', font=FS)
        for z in range((z0//10+1)*10, z1+1, 10):
            pz = 56+(z-z0)*k; dr.line([(10+i*(w_+10), pz), (16+i*(w_+10), pz)], fill='black')
            if z % 20 == 0: dr.text((18+i*(w_+10), pz-8), str(z), fill='black', font=FS)
        for (mx, mz, lab) in marks:
            px, pz = 10+i*(w_+10)+(mx-x0)*k, 56+(mz-z0)*k; dr.ellipse([px-4, pz-4, px+4, pz+4], outline='red', width=2)
            if i == 0: dr.text((px+6, pz-8), lab, fill='red', font=FS)
    out.save(PV/fn); print(fn, out.size)
def render(s, k, ex, ez, eye, yaw, W=760, Hs=360, fov=70, far=160, hzf=0.55):
    H, C = colors(s, k); X0, Z0 = D[s+'_o']; SZ, SX = H.shape
    sky = np.array([0.78, 0.86, 0.95]); img = np.ones((Hs, W, 3))*sky; yb = np.full(W, Hs)
    rel = np.radians(np.linspace(-fov/2, fov/2, W)); ang = np.radians(yaw)+rel; hz = Hs*hzf; f = (W/2)/np.tan(np.radians(fov/2))
    ey = H[int(ez-Z0), int(ex-X0)]+eye
    for dist in np.arange(1.5, far, 0.5):
        xs = ex+np.cos(ang)*dist; zs = ez+np.sin(ang)*dist
        inb = (xs >= X0) & (xs < X0+SX) & (zs >= Z0) & (zs < Z0+SZ)
        xi = np.clip((xs-X0).astype(int), 0, SX-1); zi = np.clip((zs-Z0).astype(int), 0, SZ-1)
        h = H[zi, xi]+1; sy = (hz-(h-ey)*f/(dist*np.cos(rel))).astype(int); fog = min(dist/far, 1)*0.45
        for i in np.nonzero(inb & (sy < yb))[0]:
            t = max(sy[i], 0); img[t:yb[i], i] = C[zi[i], xi[i]]*(1-fog)+sky*fog; yb[i] = t
    return Image.fromarray((img*255).astype(np.uint8))
def eye2(s, ex, ez, eye, yaw, title, fn, hzf=0.55):
    a, b = render(s, 0, ex, ez, eye, yaw, hzf=hzf), render(s, 1, ex, ez, eye, yaw, hzf=hzf)
    out = Image.new('RGB', (a.size[0]*2+30, a.size[1]+60), 'white'); dr = ImageDraw.Draw(out)
    dr.text((10, 6), title, fill='black', font=FB)
    out.paste(a, (10, 50)); out.paste(b, (20+a.size[0], 50))
    dr.text((10, 30), '전', fill='black', font=FS); dr.text((20+a.size[0], 30), '후', fill='black', font=FS)
    out.save(PV/fn); print(fn)
# R7 빈4
top3('B4', (1760, 2622, 1810, 2718), 'R7가 빈4 벼랑 x1782 남북 토막: 열 옮김으로 굽힘(높이 그대로)', '검토2보정_R7가_위.png', k=5)
top3('B4', (1872, 2545, 1914, 2606), 'R7나 빈4 벼랑 x1893 남북 토막', '검토2보정_R7나_위.png', k=6)
top3('B4', (1692, 2706, 1758, 2742), 'R7다 빈4 벼랑 z2725 동서 토막', '검토2보정_R7다_위.png', k=5)
eye2('B4', 1806, 2668, 1.6, 180, 'R7가 아랫단(1806,2668)에서 서쪽 벼랑을 봄', '검토2보정_R7가_눈높이.png')
eye2('B4', 1910, 2578, 1.6, 180, 'R7나 아랫단(1910,2578)에서 서쪽을 봄', '검토2보정_R7나_눈높이.png')
eye2('B4', 1727, 2742, 1.6, 270, 'R7다 구덩이 바닥(1727,2742)에서 북쪽 벼랑을 봄', '검토2보정_R7다_눈높이.png')
# R5 고원 밑 C
top3('C', (5028, 2388, 5136, 2426), 'R5 고원 밑 C 남쪽 테두리: (나)z2400·(다)z2416 테두리 굽힘, (가)z2410 벽 단 나눔(턱·물 높이 그대로)', '검토2보정_R5_위.png', k=6,
     marks=((5117, 2410, '가'), (5057, 2400, '나'), (5083, 2416, '다')))
top3('C', (5030, 2392, 5098, 2422), 'R5 (나)·(다) 확대: 테두리(회색 줄) 굽힘', '검토2보정_R5_나다확대.png', k=9, marks=((5057, 2400, '나'), (5083, 2416, '다')))
top3('C', (5100, 2402, 5132, 2418), 'R5 (가) 확대: 벽 앞 무너진 단·턱받이·홈', '검토2보정_R5_가확대.png', k=14)
eye2('C', 5117, 2428, 14, 270, 'R5(가) 남쪽(5117,2428) 14칸 위에서 북쪽 벽을 봄', '검토2보정_R5가_눈높이.png')
eye2('C', 5083, 2428, 12, 270, 'R5(다)·(나) 남쪽(5083,2428) 12칸 위에서 북쪽 계단 웅덩이를 봄', '검토2보정_R5다_눈높이.png')
# R6 동해안
top3('EB', (5688, 1970, 5728, 2028), 'R6 만 B 서쪽 물가 x5708: 모래·물가 선 굽힘', '검토2보정_R6B_위.png', k=6)
top3('EA', (5694, 1420, 5756, 1450), 'R6 만 A 남쪽 1칸 단 z1434: 굽힘', '검토2보정_R6A_위.png', k=6)
eye2('EB', 5692, 1999, 8, 0, 'R6 만 B 서쪽 땅(5692,1999) 8칸 위에서 동쪽 물가를 내려다봄', '검토2보정_R6B_눈높이.png', hzf=0.1)
eye2('EA', 5725, 1450, 8, 270, 'R6 만 A 남쪽(5725,1450) 8칸 위에서 북쪽 만을 내려다봄', '검토2보정_R6A_눈높이.png', hzf=0.1)
# R1 바이옴 칸
cells = json.load(open(HERE/'바이옴칸_만바이옴.json', encoding='utf8'))['칸']
E = np.load(Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\동쪽정리')/'동해안_전후지도.npz')
EX0, EZ0 = [int(v) for v in E['origin']]; C1 = E['C1']; W1 = E['W1']
if C1.max() > 1.5: C1 = C1/255.0
print('동해안 지도', EX0, EZ0, C1.shape, float(C1.max()))
for bay, (x0, z0, x1, z1) in {'만A': (5670, 1330, 5830, 1450), '만B': (5680, 1950, 5870, 2135)}.items():
    cc = C1[z0-EZ0:z1-EZ0+1, x0-EX0:x1-EX0+1].copy(); ww = (W1 >= E['H1'])[z0-EZ0:z1-EZ0+1, x0-EX0:x1-EX0+1]
    cc[ww] = cc[ww]*0.35+np.array([0.15, 0.35, 0.75])*0.65
    a = (np.clip(cc, 0, 1)*255).astype(np.uint8)
    k = 3; im = Image.fromarray(a).resize((a.shape[1]*k, a.shape[0]*k), Image.NEAREST).convert('RGBA')
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
    cnt = 0
    for c in cells:
        if c['만'] != bay: continue
        col = (255, 120, 0, 70) if c.get('범위') else (255, 0, 160, 40)
        px, pz = (c['x']-x0)*k, (c['z']-z0)*k; dr.rectangle([px, pz, px+4*k-1, pz+4*k-1], fill=col); cnt += 1
    im = Image.alpha_composite(im, ov).convert('RGB')
    out = Image.new('RGB', (max(im.size[0]+20, 760), im.size[1]+70), 'white'); d2 = ImageDraw.Draw(out)
    d2.text((10, 6), f'R1 {bay} 바이옴 칸(4×4) {cnt}칸 (x{x0}–{x1}, z{z0}–{z1})', fill='black', font=FS); d2.text((10, 26), '분홍 = Y48–63 snowy_taiga → 바다 바이옴, 주황 = 물가 Y64–67 → 위 땅 바이옴', fill='black', font=FS)
    out.paste(im, (10, 50)); out.save(PV/f'검토2보정_R1_{bay}.png'); print(bay, out.size)
