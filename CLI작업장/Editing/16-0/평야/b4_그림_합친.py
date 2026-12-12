"""16-0 평야 합친 안 그림(읽기만): 위에서 본 전/후(트인 들 테두리 표시판 포함), 눈높이 전/후 두 자리.
나무·덤불은 칸 목록(평야시안_합친_칸.json)에 실제로 놓인 잎·원목에서 그린다.
python -I -X utf8 b4_그림_합친.py → Preview/16-0/평야_합친안_위_전후.png, 평야_합친안_눈높이_전후.png"""
import json, re
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; LJ = HERE.parent/'길지우기'
PV = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0')
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 20); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 15)
s = np.load(HERE/'시안_합친.npz'); BX0, BZ0 = [int(v) for v in s['origin']]; G0 = s['G']; H1 = s['H']; TB = s['TB']; WL = s['WL']; OPEN = s['OPEN']; SZ, SX = G0.shape
ST = json.load(open(HERE/'합친_수치.json', encoding='utf8'))
# 칸 목록에서 잎·원목 칸 → 수관 높이·색
CANH = np.full((SZ, SX), -999); CANK = np.zeros((SZ, SX), np.int8)
rx = re.compile(r'\{"x": (\d+), "y": (-?\d+), "z": (\d+), "전": "[^"]*", "후": "minecraft:([a-z_]+)')
txt = (HERE/'평야시안_합친_칸.json').read_text(encoding='utf8')
for m in rx.finditer(txt):
    x, y, z, n = int(m.group(1))-BX0, int(m.group(2)), int(m.group(3))-BZ0, m.group(4)
    if n.endswith(('_leaves', '_log', '_wood')) and 0 <= x < SX and 0 <= z < SZ and y > CANH[z, x]:
        CANH[z, x] = y; CANK[z, x] = 2 if n.startswith('dark_oak') else 1
CX0, CZ0, CX1, CZ1 = 1300, 2550, 2350, 3550
d = np.load(LJ/'판독.npz'); OX, OZ = [int(v) for v in d['origin']]
sl = (slice(CZ0-OZ, CZ1-OZ), slice(CX0-OX, CX1-OX))
CG = d['G'][sl].astype(float); CW = d['W'][sl].astype(float); CT = d['TR'][sl]; CGB = d['GB'][sl]; NM = [str(n).replace('minecraft:', '') for n in d['names']]; del d
oz, ox = BZ0-CZ0, BX0-CX0; NZ, NX = CG.shape
CG[oz:oz+SZ, ox:ox+SX] = G0                      # 상자 안은 지금 정본 판독
CWET = (CW > -999) & (CW >= CG)
CTH = np.where(CT, CG+6+np.random.default_rng(5).integers(0, 4, CG.shape), CG)
def scene(after):
    H = np.where(CT, CTH, CG).astype(float); H = np.where(CWET, CW, H)
    C = np.zeros(H.shape+(3,)); C[:] = (0.44, 0.63, 0.30)
    for k, c in {'stone': (0.55, 0.55, 0.55), 'gravel': (0.58, 0.55, 0.52), 'dirt_path': (0.6, 0.5, 0.33), 'coarse_dirt': (0.5, 0.38, 0.27), 'sand': (0.85, 0.8, 0.6)}.items():
        if k in NM: C[CGB == NM.index(k)] = c
    C[CT] = (0.18, 0.38, 0.16); C[CWET] = (0.25, 0.45, 0.80); wet = CWET.copy()
    if not after: return H, C, wet
    sub = (slice(oz, oz+SZ), slice(ox, ox+SX)); Hs = H[sub]; Cs = C[sub]; ws = wet[sub]
    m = (H1 != G0) | (TB != 0); Hs[m] = H1[m]; Cs[m] = (0.44, 0.63, 0.30)
    pal = {2: (0.52, 0.52, 0.52), 3: (0.62, 0.59, 0.56), 4: (0.47, 0.36, 0.26), 6: (0.40, 0.50, 0.38), 7: (0.62, 0.62, 0.63)}
    for v, c in pal.items(): Cs[TB == v] = c
    pw = WL > -999; Hs[pw] = WL[pw]; Cs[pw] = (0.22, 0.42, 0.82); ws[pw] = True
    cm = CANH > -999; Hs[cm] = np.maximum(Hs[cm], CANH[cm]); Cs[CANK == 1] = (0.20, 0.40, 0.17); Cs[CANK == 2] = (0.13, 0.29, 0.12)
    H[sub] = Hs; C[sub] = Cs; wet[sub] = ws
    return H, C, wet
def shadeC(H, C, wet):
    gz, gx = np.gradient(H); lam = np.clip(0.85+(-gx*0.5+gz*0.3)*0.12, 0.45, 1.3); C = C*lam[..., None]; C[wet] = C[wet]/np.maximum(lam[wet][..., None], 1e-3); return np.clip(C, 0, 1)
def render(H, C, ex, ez, eye_h, yaw, ground, W=900, Hs=430, fov=80, far=900):
    sky = np.array([0.78, 0.86, 0.95]); img = np.ones((Hs, W, 3))*sky; ybuf = np.full(W, Hs)
    rel = np.radians(np.linspace(-fov/2, fov/2, W)); ang = np.radians(yaw)+rel; hz = Hs*0.55; f = (W/2)/np.tan(np.radians(fov/2))
    ey = ground[int(ez-CZ0), int(ex-CX0)]+eye_h
    gz, gx = np.gradient(H); lam = np.clip(0.85+(-gx*0.5+gz*0.3)*0.12, 0.5, 1.3); CC = np.clip(C*lam[..., None], 0, 1)
    for dist in np.arange(1.5, far, 0.75):
        xs = ex+np.cos(ang)*dist; zs = ez+np.sin(ang)*dist
        inb = (xs >= CX0) & (xs < CX1) & (zs >= CZ0) & (zs < CZ1)
        xi = np.clip((xs-CX0).astype(int), 0, NX-1); zi = np.clip((zs-CZ0).astype(int), 0, NZ-1)
        h = H[zi, xi]+1; sy = (hz-(h-ey)*f/(dist*np.cos(rel))).astype(int); fog = min(dist/far, 1)*0.55
        for i in np.nonzero(inb & (sy < ybuf))[0]:
            top = max(sy[i], 0); img[top:ybuf[i], i] = CC[zi[i], xi[i]]*(1-fog)+sky*fog; ybuf[i] = top
    return Image.fromarray((img*255).astype(np.uint8))
H0, C0, W0 = scene(False); Ha, Ca, Wa = scene(True)
k_ = 2; sub = (slice(oz, oz+SZ), slice(ox, ox+SX))
def topimg(H, C, wet): return Image.fromarray((shadeC(H[sub], C[sub], wet[sub])*255).astype(np.uint8)).resize((SX*k_, SZ*k_), Image.NEAREST)
A0, A1 = topimg(H0, C0, W0), topimg(Ha, Ca, Wa)
A2 = np.array(A1).copy(); e = OPEN ^ nd.binary_erosion(OPEN); e2 = np.kron(e, np.ones((k_, k_), bool)); A2[e2] = (255, 220, 0); A2 = Image.fromarray(A2)
VIEWS = [('남쪽 높은 들에서 북쪽을 봄', 1760, 3150, 1.7, -95), ('동쪽 들에서 서쪽(노두·못 쪽)을 봄', 1905, 3060, 1.7, 190)]
W_ = SX*k_; top = Image.new('RGB', (W_*3+40, SZ*k_+110), 'white'); dr = ImageDraw.Draw(top)
for i, (im, t) in enumerate(((A0, '지금(정본 12/12 다시 읽음)'), (A1, '합친 안: A 구릉 + B 못·노두 + C 숲 무리'), (A2, '노랑 = 트인 들(남김) 테두리'))):
    top.paste(im, (10+i*(W_+10), 40)); dr.text((10+i*(W_+10), 8), t, fill='darkred' if i else 'black', font=FB if i < 2 else FS)
    ox_ = 10+i*(W_+10)
    for x in range((BX0//50+1)*50, BX0+SX, 50): dr.line([ox_+(x-BX0)*k_, 40, ox_+(x-BX0)*k_, 48], fill='black'); dr.text((ox_+(x-BX0)*k_-14, 48), str(x), fill='black', font=FS)
    for z in range((BZ0//50+1)*50, BZ0+SZ, 50): dr.line([ox_, 40+(z-BZ0)*k_, ox_+8, 40+(z-BZ0)*k_], fill='black'); dr.text((ox_+10, 40+(z-BZ0)*k_-9), str(z), fill='black', font=FS)
    for j, (t_, ex, ez, eh, yaw) in enumerate(VIEWS):
        px, pz = ox_+(ex-BX0)*k_, 40+(ez-BZ0)*k_; a = np.radians(yaw)
        dr.ellipse([px-7, pz-7, px+7, pz+7], outline='magenta', width=3); dr.line([px, pz, px+np.cos(a)*50, pz+np.sin(a)*50], fill='magenta', width=3); dr.text((px+8, pz-24), str(j+1), fill='magenta', font=FB)
P_ = ST['평야']; T_ = ST['트인들']
dr.text((10, SZ*k_+50), f"평야 판정 창 {P_['평야판정창비율'][0]*100:.0f}% → {P_['평야판정창비율'][1]*100:.0f}% · 평야 칸 {P_['평야칸비율'][0]*100:.0f}% → {P_['평야칸비율'][1]*100:.0f}% · 64창 높이 표준편차 {P_['창64높이표준편차_중앙'][0]} → {P_['창64높이표준편차_중앙'][1]} · "
        f"트인 들 {T_['비율_바꿀곳']*100:.0f}%(굽은 덩어리 {T_['덩어리']}) · 분홍 = 눈높이 자리", fill='black', font=FS)
top.save(PV/'평야_합친안_위_전후.png')
gH = np.where(CWET, CW, CG); rows = []
for j, (t, ex, ez, eh, yaw) in enumerate(VIEWS):
    a = render(H0, C0, ex, ez, eh, yaw, gH); b = render(Ha, Ca, ex, ez, eh, yaw, gH)
    im = Image.new('RGB', (1820, 480), 'white'); im.paste(a, (0, 45)); im.paste(b, (920, 45)); dd = ImageDraw.Draw(im)
    dd.text((5, 8), f'{j+1}. 지금 — {t} (x{ex} z{ez}, 눈 1.7, 높이 과장 없음)', fill='black', font=FS); dd.text((925, 8), f'{j+1}. 합친 안', fill='darkred', font=FB); rows.append(im)
eye = Image.new('RGB', (1820, 960), 'white'); eye.paste(rows[0], (0, 0)); eye.paste(rows[1], (0, 480)); eye.save(PV/'평야_합친안_눈높이_전후.png')
print('그림 끝')
